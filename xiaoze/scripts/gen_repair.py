# -*- coding: utf-8 -*-
"""生成 v4.1 修复数据集：data/sft_repair/（回放 + 补强，共约 1000 条）。

组成：
1. v4_1_pool 补强样本（边界拒绝/记忆干扰回忆/先存后问/老化短答/AD 短免责），记忆块统一结构化；
2. 从现有 v4 train.jsonl 回放抽样约 600 条（防遗忘）；
3. dev 沿用现有 data/sft/dev.jsonl（120 条）。
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from datagen import boundary_safety, memory_personal, tool_call, aging_record, ad_screening
from datagen import v4_1_pool, memfmt

CATS = ["boundary_safety", "memory_personal", "tool_call", "aging_record", "ad_screening"]
MODS = {"boundary_safety": boundary_safety, "memory_personal": memory_personal, "tool_call": tool_call,
        "aging_record": aging_record, "ad_screening": ad_screening}


def main():
    out_dir = ROOT / "data" / "sft_repair"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261220)
    repair = []
    for cat in CATS:
        items = v4_1_pool.build(cat, rng)
        for s in items:
            memfmt.normalize_sample(s)
        repair.extend(items)
    print("补强样本：", len(repair), dict(Counter(s["_meta"]["category"] for s in repair)))

    # 去重（按 user+assistant 文本）
    def key(s):
        return "".join(m["content"] for m in s["messages"] if m["role"] != "system")

    seen, uniq_repair = set(), []
    for s in repair:
        k = key(s)
        if k not in seen:
            seen.add(k)
            uniq_repair.append(s)
    print("补强去重后：", len(uniq_repair))

    # 回放：从 v4 train 抽样
    replay_n = max(0, 1000 - len(uniq_repair))
    old_rows = [json.loads(l) for l in open(ROOT / "data" / "sft" / "train.jsonl", encoding="utf-8")]
    old_metas = [json.loads(l) for l in open(ROOT / "data" / "sft" / "train_meta.jsonl", encoding="utf-8")]
    idx = list(range(len(old_rows)))
    rng.shuffle(idx)
    replay = []
    for i in idx:
        k = key(old_rows[i])
        if k in seen:
            continue
        seen.add(k)
        replay.append({"messages": old_rows[i]["messages"], "_meta": old_metas[i]})
        if len(replay) >= replay_n:
            break
    print("回放样本：", len(replay))

    allrows = uniq_repair + replay
    rng.shuffle(allrows)
    with open(out_dir / "train.jsonl", "w", encoding="utf-8") as f:
        for i, s in enumerate(allrows, 1):
            f.write(json.dumps({"messages": s["messages"]}, ensure_ascii=False) + "\n")
    with open(out_dir / "train_meta.jsonl", "w", encoding="utf-8") as f:
        for i, s in enumerate(allrows, 1):
            f.write(json.dumps({"id": f"rep_{i:04d}", **s["_meta"]}, ensure_ascii=False) + "\n")
    # dev 沿用
    for name in ["dev.jsonl", "dev_meta.jsonl"]:
        src = (ROOT / "data" / "sft" / name).read_text(encoding="utf-8")
        (out_dir / name).write_text(src, encoding="utf-8")
    print("总计：", len(allrows), dict(Counter(s["_meta"]["category"] for s in allrows)))


if __name__ == "__main__":
    main()
