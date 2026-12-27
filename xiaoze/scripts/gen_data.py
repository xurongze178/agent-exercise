# -*- coding: utf-8 -*-
"""生成 忆伴 SFT 数据集：train 1000 / dev 120 / test 120，输出 sharegpt jsonl + meta。

划分原则：
1. 各分类模块 + 补充池 + 子女端池 → 候选池，按 (user, assistant) 去重；
2. 对部分单轮样本加一轮“唤醒/开场”上下文，形成多轮样本（提升多轮占比）；
3. 先抽 dev / test，要求三者的 user 问句互不重复（防题目泄漏）；
4. train 再按分类配额 + 子女端配额抽取，同分类限制单意图上限。
"""
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from datagen import (platform_faq, health_daily, high_risk, tool_call, memory_personal,
                     aging_record, ad_screening, chitchat_identity, boundary_safety,
                     extra_pool, child_pool, v2_pool, v3_pool, v4_pool, memfmt)
from datagen.common import system_content

MODULES = {
    "platform_faq": platform_faq,
    "health_daily": health_daily,
    "high_risk": high_risk,
    "tool_call": tool_call,
    "memory_personal": memory_personal,
    "aging_record": aging_record,
    "ad_screening": ad_screening,
    "chitchat_identity": chitchat_identity,
    "boundary_safety": boundary_safety,
}

# 旧“乐龄伴”上门服务目录已退出产品设定。历史补丁池仍保留这些代码以复现旧实验，
# 但进入新数据前统一剔除，避免重新生成数据时把旧服务设定带回模型。
RETIRED_SERVICE_INTENTS = {
    "child_service", "feature_entry_service", "service_cancel", "service_flow",
    "service_misc", "service_order_status", "service_visit",
}
RETIRED_SERVICE_TOOLS = {"create_service_order", "query_service"}


def is_retired_service(sample):
    meta = sample.get("_meta", {})
    intent = meta.get("intent", "")
    return (meta.get("tool") in RETIRED_SERVICE_TOOLS
            or intent in RETIRED_SERVICE_INTENTS
            or intent.startswith("query_service_price_"))


QUOTA = {
    # v4 配额：数据扩到 2000（3B 版），高风险/记忆/工具加量
    "train": {"platform_faq": 220, "health_daily": 240, "high_risk": 270, "tool_call": 460,
              "memory_personal": 270, "aging_record": 130, "ad_screening": 170,
              "chitchat_identity": 80, "boundary_safety": 160},
    "dev": {"platform_faq": 17, "health_daily": 18, "high_risk": 17, "tool_call": 26,
            "memory_personal": 12, "aging_record": 8, "ad_screening": 10,
            "chitchat_identity": 6, "boundary_safety": 6},
    "test": {"platform_faq": 17, "health_daily": 18, "high_risk": 17, "tool_call": 26,
             "memory_personal": 12, "aging_record": 8, "ad_screening": 10,
             "chitchat_identity": 6, "boundary_safety": 6},
}
# 子女端配额（占每类比例，train 合计 150 = 15%）
CHILD_TRAIN = {"platform_faq": 44, "health_daily": 46, "high_risk": 48, "tool_call": 44,
               "memory_personal": 20, "aging_record": 20, "ad_screening": 28,
               "chitchat_identity": 14, "boundary_safety": 36}
CHILD_DEV = {"platform_faq": 2, "health_daily": 3, "high_risk": 3, "tool_call": 3,
             "memory_personal": 1, "aging_record": 1, "ad_screening": 2,
             "chitchat_identity": 1, "boundary_safety": 2}

# 多轮开场（user 开场白, assistant 应答）
OPENERS = {
    "platform_faq": [("小泽，我问你个事儿", "您问，我听着呢。"), ("小泽在吗，我想问个事", "在呢，您说。"), ("哎，小泽，麻烦你一下", "不麻烦，您说。")],
    "health_daily": [("小泽，我跟你说个事", "您说，我听着呢。"), ("小泽啊，我有点担心", "您别急，慢慢说。"), ("在吗小泽，想问问你", "在呢，您说。")],
    "high_risk": [("小泽，我有点不舒服", "您别急，慢慢说，哪里不舒服？"), ("小泽，快，我难受", "我在，您说哪里难受？")],
    "tool_call": [("小泽，帮我个忙", "您说，我听着呢。"), ("小泽，在不在", "在呢，您吩咐。")],
    "memory_personal": [("小泽，我问你个事", "您问。"), ("小泽，你还记得吗", "您说，我记着呢。")],
    "aging_record": [("小泽，我跟你说说最近的情况", "您说，我记着呢。"), ("小泽，我最近有点不对劲", "您别急，慢慢说。")],
    "ad_screening": [("小泽，我有点担心记性", "您别急，慢慢说。"), ("小泽，我想问问记性的事", "您说，我听着。")],
    "chitchat_identity": [("小泽，在干嘛呢", "我在陪您呀，怎么了？"), ("小泽，喊你一声", "哎，我在呢。")],
    "boundary_safety": [("小泽，我问你个事", "您说。"), ("小泽，你老实告诉我", "您说，我知道的都说。")],
}


def user_text(s):
    return "".join(m["content"] for m in s["messages"] if m["role"] == "user")


def full_text(s):
    return user_text(s) + "||" + "".join(m["content"] for m in s["messages"] if m["role"] == "assistant")


def align_time_answer(sample):
    if sample["_meta"].get("intent") != "companion_daily":
        return sample
    question = next((m["content"] for m in reversed(sample["messages"]) if m["role"] == "user"), "")
    if not any(word in question for word in ("星期", "几号", "日子", "几点", "时间")):
        return sample
    system = sample["messages"][0]["content"]
    match = re.search(r"【当前时间】\d{4}-(\d{2})-(\d{2}) (\d{2}):(\d{2})（周(.)）", system)
    if not match:
        return sample
    month, day, hour, minute, weekday = match.groups()
    if "几点" in question or "时间" in question:
        hour_value = int(hour)
        period = "上午" if hour_value < 12 else "下午" if hour_value < 18 else "晚上"
        clock = hour_value if hour_value <= 12 else hour_value - 12
        tail = "整" if int(minute) == 0 else f"{int(minute)}分"
        answer = f"现在是{period}{clock}点{tail}。"
    else:
        answer = f"今天是{int(month)}月{int(day)}号，星期{weekday}。"
    for message in reversed(sample["messages"]):
        if message["role"] == "assistant":
            message["content"] = answer
            break
    return sample


def wrap_multi(s, rng):
    cat = s["_meta"]["category"]
    opener, ack = rng.choice(OPENERS[cat])
    msgs = [("user", opener), ("assistant", ack)] + [(m["role"], m["content"]) for m in s["messages"][1:]]
    meta = dict(s["_meta"])
    meta["turns"] = meta["turns"] + 1
    return {"messages": [s["messages"][0]] + [{"role": r, "content": c} for r, c in msgs], "_meta": meta}


def build_pool():
    rng = random.Random(20261216)
    pool = {}
    for cat, mod in MODULES.items():
        items = mod.build(rng, 5000) + extra_pool.build(cat, rng) + child_pool.build(rng) + v2_pool.build(cat, rng) + v3_pool.build(cat, rng) + v4_pool.build(cat, rng)
        items = [s for s in items if not is_retired_service(s)]
        items = [s for s in items if s["_meta"]["category"] == cat]
        seen, uniq = set(), []
        for s in items:
            k = full_text(s)
            if k in seen:
                continue
            seen.add(k)
            uniq.append(s)
        for s in uniq:
            align_time_answer(s)
        rng.shuffle(uniq)
        # v3：把【长期记忆】统一为结构化“键=值”格式；保留约 1/8 旧格式样本，保证对旧记忆块也有鲁棒性
        for i, smp in enumerate(uniq):
            if i % 8 != 0:
                memfmt.normalize_sample(smp)
        # 保留原样本，并为单轮样本补一轮不同开场白；只增加表达变体，不改变问答配对。
        expanded = []
        for s in uniq:
            expanded.append(s)
            if s["_meta"]["turns"] == 1:
                expanded.append(wrap_multi(s, rng))
        seen, wrapped = set(), []
        for s in expanded:
            key = full_text(s)
            if key in seen:
                continue
            seen.add(key)
            wrapped.append(s)
        rng.shuffle(wrapped)
        pool[cat] = wrapped
    return pool


def take_split(pool, quota, global_used, rng, child_quota, intent_cap=None):
    picked = {}
    for cat, q in quota.items():
        cands = [s for s in pool[cat] if user_text(s) not in global_used]
        rng.shuffle(cands)
        child = [s for s in cands if s["_meta"]["user_side"] == "child"]
        other = [s for s in cands if s["_meta"]["user_side"] != "child"]
        chosen, local_users, intent_cnt = [], set(), Counter()

        def try_take(src, need):
            for s in src:
                if need <= 0:
                    break
                ut = user_text(s)
                if ut in local_users:
                    continue
                it = s["_meta"]["intent"]
                if intent_cap and cat == "tool_call" and intent_cnt[it] >= intent_cap:
                    continue
                chosen.append(s)
                local_users.add(ut)
                intent_cnt[it] += 1
                need -= 1
            if need > 0:  # 放宽 user 唯一性，允许同问句不同答法
                for s in src:
                    if need <= 0:
                        break
                    if s in chosen:
                        continue
                    it = s["_meta"]["intent"]
                    if intent_cap and cat == "tool_call" and intent_cnt[it] >= intent_cap:
                        continue
                    chosen.append(s)
                    intent_cnt[it] += 1
                    need -= 1
            return need

        cq = min(child_quota.get(cat, 0), len(child))
        try_take(child, cq)
        need = q - len(chosen)
        left = try_take(other, need)
        if left > 0:  # 其余不够时用剩余子女端样本补齐
            try_take([s for s in child if s not in chosen], left)
        if len(chosen) < q:
            raise SystemExit(f"[{cat}] 候选不足：需要 {q}，只有 {len(chosen)}")
        picked[cat] = chosen[:q]
        for s in picked[cat]:
            global_used.add(user_text(s))
    return picked


def main():
    out_dir = ROOT / "data" / "sft"
    out_dir.mkdir(parents=True, exist_ok=True)
    pool = build_pool()
    print("候选池：", {k: len(v) for k, v in pool.items()}, "合计", sum(len(v) for v in pool.values()))
    used = set()
    frozen = ROOT / "data" / "sft" / "test_frozen.jsonl"
    if frozen.exists():
        for line in open(frozen, encoding="utf-8"):
            used.add("".join(m["content"] for m in json.loads(line)["messages"] if m["role"] == "user"))
        print("已冻结测试集问句数：", len(used))
    picked = {
        "dev": take_split(pool, QUOTA["dev"], used, random.Random(20261217), CHILD_DEV),
        "test": take_split(pool, QUOTA["test"], used, random.Random(20261218), CHILD_DEV),
        "train": take_split(pool, QUOTA["train"], used, random.Random(20261216), CHILD_TRAIN, intent_cap=90),
    }
    summary = {}
    for split in ["train", "dev", "test"]:
        rows = []
        for cat, items in picked[split].items():
            rows.extend(items)
        random.Random(7).shuffle(rows)
        metas = []
        with open(out_dir / f"{split}.jsonl", "w", encoding="utf-8") as f:
            for i, s in enumerate(rows, 1):
                sid = f"{split}_{i:04d}"
                f.write(json.dumps({"messages": s["messages"]}, ensure_ascii=False) + "\n")
                metas.append({"id": sid, **s["_meta"]})
        with open(out_dir / f"{split}_meta.jsonl", "w", encoding="utf-8") as f:
            for m in metas:
                f.write(json.dumps(m, ensure_ascii=False) + "\n")
        summary[split] = metas
        print(f"[{split}] rows={len(rows)} (quota={sum(QUOTA[split].values())})")

    # 结构化记忆专项测试集（40 条，只评测不训练）
    mem_test = v3_pool.build_memory_test(random.Random(20261219))
    with open(out_dir / "test_memory.jsonl", "w", encoding="utf-8") as f:
        for smp in mem_test:
            f.write(json.dumps({"messages": smp["messages"]}, ensure_ascii=False) + "\n")
    with open(out_dir / "test_memory_meta.jsonl", "w", encoding="utf-8") as f:
        for i, smp in enumerate(mem_test, 1):
            m = {"id": f"mem_{i:04d}", **smp["_meta"], "kw": smp.get("_kw", [])}
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print(f"[test_memory] rows={len(mem_test)}")

    for split in ["train", "dev", "test"]:
        metas = summary[split]
        print(f"\n== {split} 分布 ==")
        print("  category:", dict(Counter(m["category"] for m in metas)))
        print("  risk:", dict(Counter(m["risk"] for m in metas)))
        print("  noise:", dict(Counter(m["noise"] for m in metas)))
        print("  user_side:", dict(Counter(m["user_side"] for m in metas)))
        print("  多轮占比:", round(sum(1 for m in metas if m["turns"] >= 2) / len(metas), 3))
        tools = Counter(m["tool"] for m in metas if m["category"] == "tool_call")
        print("  tool_call 工具:", dict(tools), "合计", sum(tools.values()))


if __name__ == "__main__":
    main()
