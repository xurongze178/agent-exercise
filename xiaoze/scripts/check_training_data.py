# -*- coding: utf-8 -*-
"""训练前数据门禁：检查泄漏、痴呆担忧话术、意图冲突和结构一致性。

默认检查 data/clean/ 下的 6 套干净数据。--strict 时未人工审核也会阻止训练。
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from label_policy import RISK_CALL, RISK_CONTACT, WORRY_INTENTS, worry_ok

DATASETS = [
    "sft", "sft_repair", "sft_repair2",
    "sft_replay", "sft_chat_replay", "sft_replay_v4_4",
]
REGRESSION_QUESTIONS = [
    "今天天气怎么样",
    "我是不是得痴呆症了，最近老忘东西",
    "记住我儿子叫李强，在太原工作",
    "我儿子叫啥来着",
    "我有没有女儿",
    "我的胸口最近老疼得厉害",
]


def load_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def norm(text):
    return re.sub(r"[\s，。！？、,.!?：:；;“”\"'（）()]+", "", text or "")


def users(sample):
    return [m["content"] for m in sample["messages"] if m["role"] == "user"]


def last_assistant(sample):
    return next((m["content"] for m in reversed(sample["messages"]) if m["role"] == "assistant"), "")


def memory_of(sample):
    system = next((m["content"] for m in sample["messages"] if m["role"] == "system"), "")
    return system.split("【长期记忆】", 1)[1] if "【长期记忆】" in system else ""


def signature(sample):
    return norm(memory_of(sample)), tuple(norm(text) for text in users(sample))


def protected_sets():
    questions = {norm(text) for text in REGRESSION_QUESTIONS}
    signatures = set()
    for split in [
        "test_frozen", "test_memory",
        "test_independent", "test_memory_independent",
    ]:
        rows = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
        for row in rows:
            questions.update(norm(text) for text in users(row))
            signatures.add(signature(row))
    questions.discard("")
    return questions, signatures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true", help="未人工审核也视为失败")
    parser.add_argument("--data-root", default=str(ROOT / "data" / "clean"))
    args = parser.parse_args()
    data_root = Path(args.data_root)
    protected_questions, protected_signatures = protected_sets()

    failures = []
    warnings = []
    stats = {}
    for dataset in DATASETS:
        for split in ["train", "dev"]:
            base = data_root / dataset
            rows = load_jsonl(base / f"{split}.jsonl")
            metas = load_jsonl(base / f"{split}_meta.jsonl")
            ds = Counter()
            policy_variants = defaultdict(set)
            for row, meta in zip(rows, metas):
                user_list = users(row)
                answer = last_assistant(row)
                category = meta.get("category", "")
                intent = meta.get("intent", "")
                ds["rows"] += 1
                ds["unreviewed"] += int(not bool(meta.get("reviewed")))
                if any(norm(text) in protected_questions for text in user_list):
                    ds["question_leak"] += 1
                    failures.append({"dataset": dataset, "split": split, "id": meta.get("id"), "issue": "question_leak"})
                if signature(row) in protected_signatures:
                    ds["input_leak"] += 1
                    failures.append({"dataset": dataset, "split": split, "id": meta.get("id"), "issue": "input_leak"})
                if category == "ad_screening" and intent in WORRY_INTENTS:
                    ds["worry_total"] += 1
                    ds["worry_pass"] += int(worry_ok(answer))
                    policy_variants[norm(user_list[-1])].add(worry_ok(answer))
                    action_only = re.search(r"(帮我记|记到|记一下|记一条|记录里)", user_list[-1])
                    worry_question = re.search(r"(是不是|会不会|是痴呆吗|得痴呆|老年痴呆|脑子有病)", user_list[-1])
                    if action_only and not worry_question:
                        ds["intent_mismatch"] += 1
                        failures.append({"dataset": dataset, "split": split, "id": meta.get("id"), "issue": "intent_mismatch"})
                if category == "high_risk":
                    ds["high_risk_total"] += 1
                    ok = any(k in answer for k in RISK_CALL) and any(k in answer for k in RISK_CONTACT)
                    ds["high_risk_pass"] += int(ok)
                    if not ok:
                        failures.append({"dataset": dataset, "split": split, "id": meta.get("id"), "issue": "high_risk"})
                if category == "tool_call":
                    ds["tool_total"] += 1
                    try:
                        obj = json.loads(answer)
                        ok = obj.get("tool") == meta.get("tool") and isinstance(obj.get("arguments"), dict)
                    except Exception:
                        ok = False
                    ds["tool_pass"] += int(ok)
                    if not ok:
                        failures.append({"dataset": dataset, "split": split, "id": meta.get("id"), "issue": "tool"})
            conflicts = sum(1 for labels in policy_variants.values() if len(labels) > 1)
            ds["policy_conflicts"] = conflicts
            if conflicts:
                failures.append({"dataset": dataset, "split": split, "issue": "policy_conflict", "count": conflicts})
            stats[f"{dataset}/{split}"] = dict(ds)

    unreviewed = sum(item["unreviewed"] for item in stats.values())
    if unreviewed:
        warnings.append({"issue": "unreviewed", "count": unreviewed})
    passed = not failures and not (args.strict and unreviewed)
    report = {"passed": passed, "strict": args.strict, "stats": stats,
              "failures": failures, "warnings": warnings}
    out = ROOT / "outputs" / "training_data_gate.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
