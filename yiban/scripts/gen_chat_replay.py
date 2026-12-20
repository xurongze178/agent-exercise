# -*- coding: utf-8 -*-
"""生成 v4.3 聊天优先回放集 data/sft_chat_replay/（1000 条）。

当前硬件只支持聊天，因此提高记忆、健康关注、认知担忧、老化记录、
安全边界和陪伴闲聊占比，只保留少量工具与平台样本防止能力遗忘。
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from datagen import memfmt, v3_pool, v4_1_pool, v4_3_pool, v4_pool

QUOTA = {
    "memory_personal": 220,
    "high_risk": 180,
    "health_daily": 150,
    "ad_screening": 120,
    "aging_record": 100,
    "boundary_safety": 90,
    "chitchat_identity": 80,
    "tool_call": 40,
    "platform_faq": 20,
}


def text_key(sample):
    return "".join(m["content"] for m in sample["messages"] if m["role"] != "system")


def main():
    out_dir = ROOT / "data" / "sft_chat_replay"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261223)

    old_rows = [json.loads(line) for line in open(ROOT / "data" / "sft" / "train.jsonl", encoding="utf-8")]
    old_metas = [json.loads(line) for line in open(ROOT / "data" / "sft" / "train_meta.jsonl", encoding="utf-8")]
    by_cat = {}
    for row, meta in zip(old_rows, old_metas):
        by_cat.setdefault(meta["category"], []).append({"messages": row["messages"], "_meta": meta})

    def normalize(items):
        for sample in items:
            memfmt.normalize_sample(sample)
        return items

    def pick(items, count):
        items = list(items)
        rng.shuffle(items)
        return items[:count]

    rows, seen = [], set()

    def add(items, limit=None):
        added = 0
        for sample in items:
            if limit is not None and added >= limit:
                break
            key = text_key(sample)
            if key in seen:
                continue
            seen.add(key)
            rows.append(sample)
            added += 1

    def fill(category):
        current = sum(1 for sample in rows if sample["_meta"]["category"] == category)
        if current < QUOTA[category]:
            add(pick(by_cat[category], len(by_cat[category])), QUOTA[category] - current)

    # 定向补强优先，再用 v4 训练集回放补齐。
    r41_memory = normalize(v4_1_pool.build("memory_personal", rng))
    r41_aging = normalize(v4_1_pool.build("aging_record", rng))
    r41_boundary = normalize(v4_1_pool.build("boundary_safety", rng))
    r41_ad = normalize(v4_1_pool.build("ad_screening", rng))
    r41_tool = normalize(v4_1_pool.build("tool_call", rng))
    r43_ad = normalize(v4_3_pool.build("ad_screening", rng))
    r4_advice = [
        sample for sample in v4_pool.build("memory_personal", rng)
        if sample["_meta"]["intent"] == "personalized_advice"
    ]
    r3_tool = normalize(v3_pool.build("tool_call", rng))

    add(pick(r41_memory, 40))
    add(r4_advice, 36)
    fill("memory_personal")
    add(r43_ad)
    add(r41_ad)
    fill("ad_screening")
    add(r41_aging)
    fill("aging_record")
    add(pick(r41_boundary, 40))
    fill("boundary_safety")
    add(r41_tool)
    add(r3_tool, 34)
    fill("tool_call")

    for category in ["high_risk", "health_daily", "chitchat_identity", "platform_faq"]:
        add(pick(by_cat[category], len(by_cat[category])), QUOTA[category])

    dist = Counter(sample["_meta"]["category"] for sample in rows)
    assert len(rows) == 1000, len(rows)
    assert dict(dist) == QUOTA, f"{dict(dist)} != {QUOTA}"
    rng.shuffle(rows)

    with open(out_dir / "train.jsonl", "w", encoding="utf-8") as f:
        for sample in rows:
            f.write(json.dumps({"messages": sample["messages"]}, ensure_ascii=False) + "\n")
    with open(out_dir / "train_meta.jsonl", "w", encoding="utf-8") as f:
        for index, sample in enumerate(rows, 1):
            f.write(json.dumps({"id": f"chat3_{index:04d}", **sample["_meta"]}, ensure_ascii=False) + "\n")
    for name in ["dev.jsonl", "dev_meta.jsonl"]:
        (out_dir / name).write_text((ROOT / "data" / "sft" / name).read_text(encoding="utf-8"), encoding="utf-8")

    print("总计：", len(rows))
    print("类别分布：", dict(dist))


if __name__ == "__main__":
    main()
