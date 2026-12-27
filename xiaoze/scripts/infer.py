# -*- coding: utf-8 -*-
"""命令行试聊：加载基座 + 忆伴 LoRA 适配器，模拟机器人对话。

用法：
  python scripts/infer.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs/adapter_1.5b
  python scripts/infer.py --no_adapter            # 对比：不加载适配器（基座模型）
交互命令：/quit 退出；/reset 清空对话；/memory 文本  设置长期记忆
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from datagen.common import SYSTEM_BASE, fmt_time
from tool_guard import parse_and_validate
from tool_runtime import resolve_tool_reply


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="D:/yiban_models/Qwen2.5-1.5B-Instruct")
    p.add_argument("--adapter", default=str(ROOT / "outputs" / "adapter_3b_repair3"))
    p.add_argument("--no_adapter", action="store_true")
    p.add_argument("--load_4bit", action="store_true", help="4bit 加载（3B 模型省显存）")
    p.add_argument("--memory", default="暂无")
    p.add_argument("--max_new_tokens", type=int, default=200)
    p.add_argument("--temperature", type=float, default=0.0, help="0 为贪心解码，结果稳定")
    return p.parse_args()


def main():
    args = parse_args()
    tok = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    load_kwargs = dict(attn_implementation="sdpa", trust_remote_code=True)
    if args.load_4bit:
        from transformers import BitsAndBytesConfig
        load_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True)
        load_kwargs["device_map"] = "auto"
    else:
        load_kwargs["dtype"] = torch.bfloat16
    model = AutoModelForCausalLM.from_pretrained(args.model, **load_kwargs)
    if not args.no_adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, args.adapter)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model if args.load_4bit else model.to(device)
    model.eval()
    print(f"模型已加载（{'基座' if args.no_adapter else '基座+忆伴适配器'}，{device}）。输入 /quit 退出，/memory 文本 设置记忆。")

    memory = args.memory
    history = []
    while True:
        try:
            q = input("\n您：").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            continue
        if q == "/quit":
            break
        if q == "/reset":
            history = []
            print("（对话已清空）")
            continue
        if q.startswith("/memory"):
            memory = q[7:].strip() or "暂无"
            print("（长期记忆已设为：" + memory + "）")
            continue
        now = datetime.now()
        system = SYSTEM_BASE + "\n【当前时间】" + fmt_time(now) + "\n【长期记忆】" + memory
        msgs = [{"role": "system", "content": system}] + history + [{"role": "user", "content": q}]
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = tok(prompt, return_tensors="pt", add_special_tokens=False).to(device)
        gen_kwargs = dict(max_new_tokens=args.max_new_tokens, pad_token_id=tok.pad_token_id)
        if args.temperature > 0:
            gen_kwargs.update(do_sample=True, temperature=args.temperature, top_p=0.9)
        else:
            # 贪心解码：把采样相关参数显式置空，避免 transformers 打印无害警告
            gen_kwargs.update(do_sample=False, temperature=None, top_p=None, top_k=None)
        with torch.no_grad():
            gen = model.generate(**inputs, **gen_kwargs)
        reply = tok.decode(gen[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
        ok, obj, reason = parse_and_validate(reply)
        display_reply, tool_result, memory, memory_update, blocked, block_reason = resolve_tool_reply(
            reply, memory, ok=ok, obj=obj, reason=reason, query_hint=q)
        print("小泽：" + display_reply)
        if blocked:
            print(f"  ⚠ 工具校验未通过（{block_reason}），已改为安全回复。")
        if memory_update:
            print(f"  （已写入长期记忆：{memory_update['key']}={memory_update['value']}）")
        history += [{"role": "user", "content": q}, {"role": "assistant", "content": display_reply}]


if __name__ == "__main__":
    main()
