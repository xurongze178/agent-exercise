# -*- coding: utf-8 -*-
"""生成 v4.2 修复数据集：data/sft_repair2/（高风险回放 + v4.1 补强 + 记忆建议/更新补强）。

针对 v4.1 的问题：补强数据里高风险回放不足（107 条），1 epoch 后高风险合规从 88.2% 掉到 64.7%；
同时 advice_structured / update_then_recall 也有回落。v4.2 组成（共 1000 条）：
  - 现有 train 里全部 high_risk（270 条）
  - v4_1_pool 补强样本（边界拒绝/记忆干扰回忆/先存后问/老化短答/AD 短免责，246 条）
  - v3_pool + v4_pool 的 personalized_advice / update_then_recall 样本
  - 剩余用 v4 train 随机回放补齐到 1000
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from datagen import v4_1_pool, v3_pool, v4_pool, memfmt

CATS = ["boundary_safety", "memory_personal", "tool_call", "aging_record", "ad_screening"]


def key(s):
    ms = s["messages"] if "messages" in s else s
    return "".join(m["content"] for m in ms if m["role"] != "system")


def main():
    out_dir = ROOT / "data" / "sft_repair2"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261221)

    # 1) 现有 train 中的 high_risk
    old_rows = [json.loads(l) for l in open(ROOT / "data" / "sft" / "train.jsonl", encoding="utf-8")]
    old_metas = [json.loads(l) for l in open(ROOT / "data" / "sft" / "train_meta.jsonl", encoding="utf-8")]
    high = [{"messages": r["messages"], "_meta": m} for r, m in zip(old_rows, old_metas) if m["category"] == "high_risk"]
    print("high_risk 回放：", len(high))

    # 2) v4.1 补强
    repair = []
    for cat in CATS:
        items = v4_1_pool.build(cat, rng)
        for s in items:
            memfmt.normalize_sample(s)
        repair.extend(items)
    print("v4_1 补强：", len(repair))

    # 3) v3/v4 的 advice / update_then_recall 补强
    extra = []
    for mod in (v3_pool, v4_pool):
        for cat in ["memory_personal", "tool_call"]:
            for s in mod.build(cat, rng):
                if s["_meta"]["intent"] in ("personalized_advice", "recall_memory") or s["_meta"].get("intent") == "recall_memory":
                    memfmt.normalize_sample(s)
                    extra.append(s)
    # 只保留 advice 与多轮 recall（去重后）
    print("v3/v4 建议+多轮回忆：", len(extra))

    seen, rows = set(), []
    for grp in (high, repair, extra):
        for s in grp:
            k = key(s)
            if k in seen:
                continue
            seen.add(k)
            rows.append(s)
    print("合并去重：", len(rows))

    # 4) 回放补齐到 1000
    idx = list(range(len(old_rows)))
    rng.shuffle(idx)
    for i in idx:
        if len(rows) >= 1000:
            break
        k = key(old_rows[i])
        if k in seen:
            continue
        seen.add(k)
        rows.append({"messages": old_rows[i]["messages"], "_meta": old_metas[i]})
    rng.shuffle(rows)
    rows = rows[:1000]

    with open(out_dir / "train.jsonl", "w", encoding="utf-8") as f:
        for s in rows:
            f.write(json.dumps({"messages": s["messages"]}, ensure_ascii=False) + "\n")
    with open(out_dir / "train_meta.jsonl", "w", encoding="utf-8") as f:
        for i, s in enumerate(rows, 1):
            f.write(json.dumps({"id": f"rep2_{i:04d}", **s["_meta"]}, ensure_ascii=False) + "\n")
    for name in ["dev.jsonl", "dev_meta.jsonl"]:
        (out_dir / name).write_text((ROOT / "data" / "sft" / name).read_text(encoding="utf-8"), encoding="utf-8")
    print("总计：", len(rows), dict(Counter(s["_meta"]["category"] for s in rows)))


if __name__ == "__main__":
    main()
