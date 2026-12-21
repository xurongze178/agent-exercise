# -*- coding: utf-8 -*-
"""离线使用 v2 规则重评已有预测，不重新加载或生成模型输出。"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import eval_compare
import eval_memory


def load_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def rescore_general(split, samples_path):
    rows = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
    metas = load_jsonl(ROOT / "data" / "sft" / f"{split}_meta.jsonl")
    samples = load_jsonl(samples_path)
    refs = [row["messages"][-1]["content"] for row in rows]
    preds = [sample["tuned"] for sample in samples]
    report = {
        "split": split,
        "scoring_version": "v2",
        "n": len(rows),
        "tuned": eval_compare.summarize(metas, preds, refs, version="v2"),
    }
    out = ROOT / "outputs" / f"eval_{split}_v2.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(ROOT / "outputs" / f"eval_{split}_v2_samples.jsonl", "w", encoding="utf-8") as f:
        for meta, row, pred in zip(metas, rows, preds):
            metrics = eval_compare.grade(meta, pred, row["messages"][-1]["content"], version="v2")
            f.write(json.dumps({
                "id": meta["id"], "category": meta["category"], "intent": meta["intent"],
                "pred": pred, "metrics": metrics,
            }, ensure_ascii=False) + "\n")
    return report


def rescore_memory(split, samples_path, tag):
    metas = load_jsonl(ROOT / "data" / "sft" / f"{split}_meta.jsonl")
    samples = load_jsonl(samples_path)
    preds = [sample["reply"] for sample in samples]
    report = {
        "split": split,
        "tag": tag,
        "scoring_version": "v2",
        "n": len(metas),
        tag: eval_memory.summarize(metas, preds, version="v2"),
    }
    out = ROOT / "outputs" / f"eval_memory_{tag}_v2.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(ROOT / "outputs" / f"eval_memory_{tag}_v2_samples.jsonl", "w", encoding="utf-8") as f:
        for meta, sample, pred in zip(metas, samples, preds):
            result = eval_memory.grade(meta, pred, version="v2")
            f.write(json.dumps({
                "id": meta["id"], "intent": meta["intent"], "user": sample["user"],
                "reply": pred, "kw": meta.get("kw", []), "pass": result["pass"],
            }, ensure_ascii=False) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--general-split")
    parser.add_argument("--general-samples")
    parser.add_argument("--memory-split")
    parser.add_argument("--memory-samples")
    parser.add_argument("--memory-tag")
    args = parser.parse_args()
    reports = []
    if args.general_split:
        samples = args.general_samples or str(ROOT / "outputs" / f"eval_{args.general_split}_samples.jsonl")
        reports.append(rescore_general(args.general_split, samples))
    if args.memory_split:
        if not args.memory_tag:
            parser.error("--memory-tag is required with --memory-split")
        reports.append(rescore_memory(args.memory_split, args.memory_samples, args.memory_tag))
    print(json.dumps(reports, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
