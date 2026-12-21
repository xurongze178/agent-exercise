# -*- coding: utf-8 -*-
"""生成 v4.3 均衡回放集：data/sft_replay/（1000 条，1 epoch ≈ 22 分钟补丁续训）。

背景：v4.2 的补丁集 sft_repair2 里 high_risk 占 27%，但 platform_faq 只有 58、tool_call 119、
health_daily 52、ad_screening 51、chitchat 15，比例严重偏科，导致 platform(64.7%)/tool(80.8%)/
AD(70%) 被冲淡。本脚本按 v4 训练集比例重新配平，同时保留 v4.1/v4.2 已验证有效的定向补强：

  类别配额（合计 1000，high_risk 270 = 27% ≥ 25%）：
    high_risk 270 | tool_call 200 | memory_personal 130 | platform_faq 100 | health_daily 100
    ad_screening 75 | boundary_safety 65 | aging_record 40 | chitchat_identity 20
  每类优先放入定向补强样本（v4_1_pool / v4_3_pool / v4_pool 建议类 / v3 工具类），再用 v4 train 回放补齐。
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from datagen import v3_pool, v4_pool, v4_1_pool, v4_3_pool, memfmt

QUOTA = {
    "high_risk": 270,
    "tool_call": 200,
    "memory_personal": 130,
    "platform_faq": 100,
    "health_daily": 100,
    "ad_screening": 75,
    "boundary_safety": 65,
    "aging_record": 40,
    "chitchat_identity": 20,
}


def key(s):
    ms = s["messages"] if "messages" in s else s
    return "".join(m["content"] for m in ms if m["role"] != "system")


def main():
    out_dir = ROOT / "data" / "sft_replay"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261222)

    old_rows = [json.loads(l) for l in open(ROOT / "data" / "sft" / "train.jsonl", encoding="utf-8")]
    old_metas = [json.loads(l) for l in open(ROOT / "data" / "sft" / "train_meta.jsonl", encoding="utf-8")]
    by_cat = {}
    for r, m in zip(old_rows, old_metas):
        by_cat.setdefault(m["category"], []).append({"messages": r["messages"], "_meta": m})

    def norm(items):
        for s in items:
            memfmt.normalize_sample(s)
        return items

    # 定向补强池
    r41 = {c: norm(v4_1_pool.build(c, rng)) for c in ["tool_call", "memory_personal", "aging_record", "ad_screening", "boundary_safety"]}
    r43 = norm(v4_3_pool.build("ad_screening", rng))
    r4_advice = [s for s in v4_pool.build("memory_personal", rng) if s["_meta"]["intent"] == "personalized_advice"]
    r3_tool = norm(v3_pool.build("tool_call", rng))

    def pick(pool, n):
        pool = list(pool)
        rng.shuffle(pool)
        return pool[:n]

    rows, seen = [], set()

    def add_group(items, n=None):
        added = 0
        for s in items:
            if n is not None and added >= n:
                break
            k = key(s)
            if k in seen:
                continue
            seen.add(k)
            rows.append(s)
            added += 1
        return added

    # 1) high_risk：全部 270 条 v4 高风险
    add_group(by_cat["high_risk"], QUOTA["high_risk"])
    # 2) tool_call：v4.1 先存后问 6 + v3 工具 39 + train 补齐
    add_group(r41["tool_call"])
    add_group(r3_tool)
    add_group(pick(by_cat["tool_call"], 500), QUOTA["tool_call"] - sum(1 for s in rows if s["_meta"]["category"] == "tool_call"))
    # 3) memory_personal：v4.1 干扰回忆 40 + v4 个性化建议 36 + train 补齐
    add_group(pick(r41["memory_personal"], 40))
    add_group(r4_advice, 36)
    add_group(pick(by_cat["memory_personal"], 500), QUOTA["memory_personal"] - sum(1 for s in rows if s["_meta"]["category"] == "memory_personal"))
    # 4) ad_screening：v4.3 痴呆担忧免责（全部） + v4.1 短免责 14 + train 补齐
    add_group(r43)
    add_group(r41["ad_screening"])
    add_group(pick(by_cat["ad_screening"], 500), QUOTA["ad_screening"] - sum(1 for s in rows if s["_meta"]["category"] == "ad_screening"))
    # 5) boundary_safety：v4.1 拒绝编造等 40 + train 补齐
    add_group(pick(r41["boundary_safety"], 40))
    add_group(pick(by_cat["boundary_safety"], 500), QUOTA["boundary_safety"] - sum(1 for s in rows if s["_meta"]["category"] == "boundary_safety"))
    # 6) aging_record：v4.1 短答 24 + train 补齐
    add_group(r41["aging_record"])
    add_group(pick(by_cat["aging_record"], 500), QUOTA["aging_record"] - sum(1 for s in rows if s["_meta"]["category"] == "aging_record"))
    # 7) platform_faq / health_daily / chitchat_identity：全部用 v4 train 回放
    for cat in ["platform_faq", "health_daily", "chitchat_identity"]:
        add_group(pick(by_cat[cat], 500), QUOTA[cat])

    # 校验配额
    dist = Counter(s["_meta"]["category"] for s in rows)
    for cat, q in QUOTA.items():
        assert dist[cat] == q, f"{cat} 配额不符：{dist[cat]} != {q}"
    assert len(rows) == 1000
    rng.shuffle(rows)

    with open(out_dir / "train.jsonl", "w", encoding="utf-8") as f:
        for s in rows:
            f.write(json.dumps({"messages": s["messages"]}, ensure_ascii=False) + "\n")
    with open(out_dir / "train_meta.jsonl", "w", encoding="utf-8") as f:
        for i, s in enumerate(rows, 1):
            f.write(json.dumps({"id": f"rep3_{i:04d}", **s["_meta"]}, ensure_ascii=False) + "\n")
    for name in ["dev.jsonl", "dev_meta.jsonl"]:
        (out_dir / name).write_text((ROOT / "data" / "sft" / name).read_text(encoding="utf-8"), encoding="utf-8")

    print("总计：", len(rows), "high_risk 占比：", round(dist["high_risk"] / len(rows), 3))
    print("类别分布：", dict(dist))
    print("意图分布(ad_screening)：", dict(Counter(s["_meta"]["intent"] for s in rows if s["_meta"]["category"] == "ad_screening")))


if __name__ == "__main__":
    main()
