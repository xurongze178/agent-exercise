# -*- coding: utf-8 -*-
"""生成无评测泄漏、标签统一的干净数据副本。

原始数据不修改，结果写入 data/clean/<dataset>/。后续训练只应使用 clean 数据。
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from label_policy import WORRY_INTENTS, canonical_worry_answer, worry_ok

DATASETS = [
    "sft",
    "sft_repair",
    "sft_repair2",
    "sft_replay",
    "sft_chat_replay",
    "sft_replay_v4_4",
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


def last_assistant(sample):
    return next((m["content"] for m in reversed(sample["messages"]) if m["role"] == "assistant"), "")


def user_messages(sample):
    return [m["content"] for m in sample["messages"] if m["role"] == "user"]


def memory_of(sample):
    system = next((m["content"] for m in sample["messages"] if m["role"] == "system"), "")
    return system.split("【长期记忆】", 1)[1] if "【长期记忆】" in system else ""


def input_signature(sample):
    return norm(memory_of(sample)), tuple(norm(text) for text in user_messages(sample))


def protected_questions():
    questions = {norm(text) for text in REGRESSION_QUESTIONS}
    for split in [
        "test_frozen", "test_memory",
        "test_independent", "test_memory_independent",
    ]:
        for row in load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl"):
            questions.update(norm(text) for text in user_messages(row))
    questions.discard("")
    return questions


def clean_split(rows, metas, protected):
    clean_rows, clean_metas = [], []
    stats = Counter()
    seen = set()
    for row, meta in zip(rows, metas):
        row = json.loads(json.dumps(row, ensure_ascii=False))
        meta = dict(meta)
        users = user_messages(row)
        if any(norm(text) in protected for text in users):
            stats["removed_eval_overlap"] += 1
            continue

        category = meta.get("category", "")
        intent = meta.get("intent", "")
        if category == "ad_screening" and intent in WORRY_INTENTS:
            user = users[-1] if users else ""
            action_only = re.search(r"(帮我记|记到|记一下|记一条|记录里)", user)
            worry_question = re.search(r"(是不是|会不会|是痴呆吗|得痴呆|老年痴呆|脑子有病)", user)
            if action_only and not worry_question:
                meta["category"] = "aging_record"
                meta["intent"] = "record_memory_change"
                meta["risk"] = "low"
                stats["relabeled_action_intent"] += 1
            else:
                answer = last_assistant(row)
                if not worry_ok(answer):
                    replacement = canonical_worry_answer(meta.get("user_side", "elder"), len(clean_rows))
                    for message in reversed(row["messages"]):
                        if message["role"] == "assistant":
                            message["content"] = replacement
                            break
                    stats["rewritten_worry_answer"] += 1

        meta["label_policy_version"] = "ad_v1"
        meta["audit_status"] = "rule_checked"
        meta["reviewed"] = False
        signature = (tuple(norm(text) for text in user_messages(row)), last_assistant(row).strip())
        if signature in seen:
            stats["removed_duplicate"] += 1
            continue
        seen.add(signature)
        clean_rows.append(row)
        clean_metas.append(meta)
    return clean_rows, clean_metas, stats


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    protected = protected_questions()
    out_root = ROOT / "data" / "clean"
    manifest = {"source_questions": len(protected), "datasets": {}}
    for dataset in DATASETS:
        src = ROOT / "data" / dataset
        out = out_root / dataset
        out.mkdir(parents=True, exist_ok=True)
        train_rows, train_metas, train_stats = clean_split(
            load_jsonl(src / "train.jsonl"), load_jsonl(src / "train_meta.jsonl"), protected)
        dev_rows, dev_metas, dev_stats = clean_split(
            load_jsonl(src / "dev.jsonl"), load_jsonl(src / "dev_meta.jsonl"), protected)
        write_jsonl(out / "train.jsonl", train_rows)
        write_jsonl(out / "train_meta.jsonl", train_metas)
        write_jsonl(out / "dev.jsonl", dev_rows)
        write_jsonl(out / "dev_meta.jsonl", dev_metas)
        manifest["datasets"][dataset] = {
            "train_before": len(train_rows) + train_stats["removed_eval_overlap"] + train_stats["removed_duplicate"],
            "train_after": len(train_rows),
            "dev_before": len(dev_rows) + dev_stats["removed_eval_overlap"] + dev_stats["removed_duplicate"],
            "dev_after": len(dev_rows),
            "train_stats": dict(train_stats),
            "dev_stats": dict(dev_stats),
            "sha256": {
                name: hashlib.sha256((out / name).read_bytes()).hexdigest()
                for name in ["train.jsonl", "train_meta.jsonl", "dev.jsonl", "dev_meta.jsonl"]
            },
        }
    (out_root / "CLEAN_MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
