# -*- coding: utf-8 -*-
"""忆伴 SFT 训练：Qwen2.5-Instruct + LoRA/QLoRA（只训练适配器，不改动基座模型）。

用法：
  python scripts/train_lora.py --model Qwen/Qwen2.5-1.5B-Instruct --epochs 3 --out outputs/adapter_1.5b
可选：
  --load_4bit        用 4bit 量化（3B 模型省显存用，需要 bitsandbytes）
  --max_len 1024     最大序列长度
  --batch 1 --grad_accum 8
"""
import argparse
import json
import os
import time
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from torch.utils.data import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments

ROOT = Path(__file__).resolve().parent.parent


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    p.add_argument("--data_dir", default=str(ROOT / "data" / "sft"))
    p.add_argument("--out", default=str(ROOT / "outputs" / "adapter_1.5b"))
    p.add_argument("--epochs", type=float, default=3.0)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--max_len", type=int, default=1024)
    p.add_argument("--batch", type=int, default=1)
    p.add_argument("--grad_accum", type=int, default=8)
    p.add_argument("--lora_r", type=int, default=16)
    p.add_argument("--lora_alpha", type=int, default=32)
    p.add_argument("--lora_dropout", type=float, default=0.05)
    p.add_argument("--load_4bit", action="store_true")
    p.add_argument("--resume_adapter", default="", help="从已有 LoRA 适配器继续训练（v4.1 补丁式重训）")
    p.add_argument("--no_grad_ckpt", action="store_true", help="关闭梯度检查点（显存够时更快）")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--max_steps", type=int, default=-1, help=">0 时用于快速冒烟测试")
    return p.parse_args()


def load_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def filter_blocked(rows, meta_path):
    if not meta_path.exists():
        return rows, 0
    metas = load_jsonl(meta_path)
    if len(rows) != len(metas):
        raise ValueError(f"{meta_path.name} 与训练数据行数不一致：{len(metas)} != {len(rows)}")
    kept = [row for row, meta in zip(rows, metas) if not meta.get("review_blocked")]
    return kept, len(rows) - len(kept)


def build_features(rows, tok, max_len):
    """把 sharegpt 对话转成 input_ids/labels，只在 assistant 回复上计算 loss。"""
    feats = []
    for r in rows:
        msgs = r["messages"]
        input_ids, labels = [], []
        prefix_msgs = []
        for m in msgs:
            if m["role"] == "assistant":
                prefix_text = tok.apply_chat_template(prefix_msgs, tokenize=False, add_generation_prompt=True)
                full_text = prefix_text + m["content"] + "<|im_end|>\n"
                p_ids = tok(prefix_text, add_special_tokens=False)["input_ids"]
                f_ids = tok(full_text, add_special_tokens=False)["input_ids"]
                if f_ids[:len(p_ids)] != p_ids:  # 模板拼接边界不一致时退化为整段 tokenize
                    f_ids = tok(prefix_text + m["content"] + "<|im_end|>\n", add_special_tokens=False)["input_ids"]
                    p_ids = tok(prefix_text, add_special_tokens=False)["input_ids"]
                input_ids += f_ids
                labels += [-100] * len(p_ids) + f_ids[len(p_ids):]
                prefix_msgs = prefix_msgs + [m]
            else:
                prefix_msgs.append(m)
        if len(input_ids) > max_len:
            input_ids = input_ids[-max_len:]
            labels = labels[-max_len:]
        feats.append({"input_ids": input_ids, "labels": labels, "attention_mask": [1] * len(input_ids)})
    return feats


class ListDataset(Dataset):
    """极简数据集包装，避免依赖 HuggingFace datasets 库。"""
    def __init__(self, items):
        self.items = items

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]


class PadCollator:
    def __init__(self, pad_id):
        self.pad_id = pad_id

    def __call__(self, batch):
        maxlen = max(len(x["input_ids"]) for x in batch)
        out = {"input_ids": [], "labels": [], "attention_mask": []}
        for x in batch:
            pad = maxlen - len(x["input_ids"])
            out["input_ids"].append(x["input_ids"] + [self.pad_id] * pad)
            out["labels"].append(x["labels"] + [-100] * pad)
            out["attention_mask"].append(x["attention_mask"] + [0] * pad)
        return {k: torch.tensor(v, dtype=torch.long) for k, v in out.items()}


def main():
    args = parse_args()
    torch.manual_seed(args.seed)
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "right"

    load_kwargs = dict(torch_dtype=torch.bfloat16, attn_implementation="sdpa", trust_remote_code=True)
    if args.load_4bit:
        from transformers import BitsAndBytesConfig
        load_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True)
        load_kwargs["device_map"] = "auto"
        load_kwargs.pop("torch_dtype")
    model = AutoModelForCausalLM.from_pretrained(args.model, **load_kwargs)
    if args.load_4bit:
        model = prepare_model_for_kbit_training(model)
    model.config.use_cache = False
    if not args.no_grad_ckpt:
        model.gradient_checkpointing_enable()
        model.enable_input_require_grads()

    lora = LoraConfig(
        r=args.lora_r, lora_alpha=args.lora_alpha, lora_dropout=args.lora_dropout, bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    if args.resume_adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, args.resume_adapter, is_trainable=True)
    else:
        model = get_peft_model(model, lora)
    model.print_trainable_parameters()

    data_dir = Path(args.data_dir)
    train_rows = load_jsonl(data_dir / "train.jsonl")
    dev_rows = load_jsonl(data_dir / "dev.jsonl")
    train_rows, train_blocked = filter_blocked(train_rows, data_dir / "train_meta.jsonl")
    dev_rows, dev_blocked = filter_blocked(dev_rows, data_dir / "dev_meta.jsonl")
    train_ds = ListDataset(build_features(train_rows, tok, args.max_len))
    dev_ds = ListDataset(build_features(dev_rows, tok, args.max_len))
    print(f"train={len(train_ds)} dev={len(dev_ds)} 已跳过审核未通过 train={train_blocked} dev={dev_blocked} "
          f"平均长度={sum(len(x['input_ids']) for x in train_ds)/len(train_ds):.0f}")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    targs = TrainingArguments(
        output_dir=str(out_dir / "checkpoints"),
        num_train_epochs=args.epochs,
        max_steps=args.max_steps,
        per_device_train_batch_size=args.batch,
        per_device_eval_batch_size=args.batch,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        lr_scheduler_type="cosine",
        warmup_ratio=0.05,
        logging_steps=10,
        save_strategy="no",
        eval_strategy="no",
        bf16=True,
        optim="adamw_torch",
        report_to="none",
        seed=args.seed,
        gradient_checkpointing=not args.no_grad_ckpt,
        dataloader_num_workers=0,
    )
    trainer = Trainer(model=model, args=targs, train_dataset=train_ds, eval_dataset=dev_ds,
                      data_collator=PadCollator(tok.pad_token_id))
    train_out = trainer.train()
    # 先落盘训练结果，再跑 dev 评测，避免评测中断导致整轮训练丢失。
    model.save_pretrained(str(out_dir))
    tok.save_pretrained(str(out_dir))
    log = {"args": vars(args), "train_loss": train_out.training_loss,
           "train_seconds": round(time.time() - t0, 1), "steps": train_out.global_step}
    with open(out_dir / "train_log.json", "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("训练权重已保存到", out_dir, flush=True)

    metrics = trainer.evaluate()
    print("eval:", metrics)

    log["eval"] = metrics
    with open(out_dir / "train_log.json", "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("训练完成，适配器已保存到", out_dir, "用时", log["train_seconds"], "秒")


if __name__ == "__main__":
    main()
