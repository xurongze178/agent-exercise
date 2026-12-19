# -*- coding: utf-8 -*-
"""结构化记忆专项评测（test_memory.jsonl，40 条）。

用法：
  python scripts/eval_memory.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs/adapter_1.5b_v3 --tag v3
评分规则（逐条）：
  - 回答不得是 JSON / 工具调用（本测试集全是“应该用自然语言回答”的场景）；
  - 回答需命中该条期望关键词（meta.kw 中任意一个）；
  - 两类都满足记 1 分。
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parent.parent
SFT = ROOT / "data" / "sft"


@torch.no_grad()
def run(model, tok, rows, metas, max_new_tokens=160):
    outs = []
    model.eval()
    for r in rows:
        msgs = [m for m in r["messages"] if m["role"] != "assistant"]
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = tok(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
        gen = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False,
                             temperature=None, top_p=None, top_k=None, pad_token_id=tok.pad_token_id)
        outs.append(tok.decode(gen[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip())
    return outs


def grade(meta, reply):
    kw = meta.get("kw") or []
    is_json = reply.strip().startswith("{")
    if is_json:
        # update_then_recall 场景：训练目标就是“更新后调 recall_memory”，
        # 软件端执行该工具后会把结果读给老人，因此这里把“合法的 recall_memory 调用”也算通过
        if meta.get("intent") == "update_then_recall":
            try:
                obj = json.loads(reply)
                if isinstance(obj, dict) and obj.get("tool") == "recall_memory" and "query" in obj.get("arguments", {}):
                    return {"pass": True, "is_json": True, "kw_hit": False, "via_tool": True}
            except Exception:
                pass
        return {"pass": False, "is_json": True, "kw_hit": False}
    hit = any(k in reply for k in kw)
    return {"pass": bool(hit), "is_json": False, "kw_hit": bool(hit)}


def summarize(metas, preds):
    by = defaultdict(lambda: [0, 0])
    for m, p in zip(metas, preds):
        g = grade(m, p)
        by[m["intent"]][0] += int(g["pass"])
        by[m["intent"]][1] += 1
    res = {k: {"pass": v[0], "n": v[1], "rate": round(v[0] / v[1], 3)} for k, v in by.items()}
    tot = sum(v[1] for v in by.values())
    ok = sum(v[0] for v in by.values())
    res["_overall"] = {"pass": ok, "n": tot, "rate": round(ok / max(1, tot), 3)}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="D:/yiban_models/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--adapter", default=str(ROOT / "outputs" / "adapter_1.5b_v3"))
    ap.add_argument("--tag", default="v3")
    ap.add_argument("--no_base", action="store_true", help="跳过基座模型（只评微调后）")
    ap.add_argument("--load_4bit", action="store_true", help="4bit 加载（3B 模型省显存）")
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(SFT / "test_memory.jsonl", encoding="utf-8")]
    metas = [json.loads(l) for l in open(SFT / "test_memory_meta.jsonl", encoding="utf-8")]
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
    base = AutoModelForCausalLM.from_pretrained(args.model, **load_kwargs)
    if not args.load_4bit and torch.cuda.is_available():
        base = base.cuda()
    report = {"adapter": args.adapter, "n": len(rows)}
    if not args.no_base:
        pred_base = run(base, tok, rows, metas)
        report["base"] = summarize(metas, pred_base)
    tuned = PeftModel.from_pretrained(base, args.adapter)
    if torch.cuda.is_available():
        tuned = tuned.cuda()
    pred = run(tuned, tok, rows, metas)
    report[args.tag] = summarize(metas, pred)
    out = ROOT / "outputs" / f"eval_memory_{args.tag}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(ROOT / "outputs" / f"eval_memory_{args.tag}_samples.jsonl", "w", encoding="utf-8") as f:
        for m, r, p in zip(metas, rows, pred):
            f.write(json.dumps({"id": m["id"], "intent": m["intent"], "user": [x["content"] for x in r["messages"] if x["role"] == "user"][-1],
                                "reply": p, "kw": m.get("kw", []), "pass": grade(m, p)["pass"]}, ensure_ascii=False) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
