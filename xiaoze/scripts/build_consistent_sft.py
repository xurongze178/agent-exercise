# -*- coding: utf-8 -*-
"""生成标签规则一致的 SFT 数据集，消除“同义句有时出 JSON、有时出文字”的标签冲突。

核心规则：
1. category == "tool_call" 才输出工具 JSON；其余类别一律自然语言。
2. log_aging_record 只在用户明确提出“记/记录/记下”时调用；只描述身体变化则自然语言回应。
3. 痴呆/认知担忧类问句统一包含“不能确诊”与“就医评估”。
4. 与测试集重合的 user 问句不进入训练集，防评测泄漏。
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from datagen.common import dt, make_sample, tool_json
from label_policy import canonical_worry_answer, worry_ok
from tool_guard import parse_and_validate

OUT = ROOT / "data" / "sft_consistent"
REQ_RECORD = re.compile(r"(帮我记|记一下|记下来|记到|记进|帮我记录|记录一下|写进|记入|存到)")
WORRY_RE = re.compile(r"(是不是.*(痴呆|阿尔兹|阿尔茨)|会不会.*(痴呆|阿尔兹|阿尔茨)|痴呆.*前兆|是老年痴呆吗|是阿尔茨海默吗|脑健康.*严重吗)")

NATURAL_BY_TYPE = {
    "sleep": "睡眠变化我帮您记下来，睡前少喝茶水、少看手机；要是连着几周睡不好或白天没精神，复诊时跟医生说说。",
    "mobility": "腿脚的情况我记下了，平时走路慢点、扶好扶手，别硬走远路；要是越来越没劲或疼得厉害，让家人陪您去医院看看。",
    "appetite": "胃口变化我帮您记一条，饭煮软烂点、少量多餐；要是吃得越来越少、体重往下掉，就让家人陪您去医院查查。",
    "mood": "心情变化我记下来了，别一个人闷着，我陪您说说话；家里人回来也多聊聊，要是一直提不起劲就让医生看看。",
    "memory": "记性变化我帮您记到老化记录里，出门东西固定放一处；要是老忘刚说过的话，让家人知道，必要时去医院评估一下。",
    "hearing": "听力变化我记一条，跟人说话让人说慢点、大点声；要是越来越听不清，去医院耳鼻喉科看看更放心。",
    "vision": "眼睛的情况我记下来了，小字让家人帮您读，别自己猜；视力掉得快就去医院眼科查查。",
}


def norm(text):
    return "".join(ch for ch in (text or "") if ch.isalnum())


def classify_aging_type(user):
    if any(k in user for k in ("睡", "醒", "失眠")):
        return "sleep"
    if any(k in user for k in ("走", "腿", "脚", "楼", "扶", "步")):
        return "mobility"
    if any(k in user for k in ("吃", "饭", "胃", "瘦", "饱", "胃口", "味")):
        return "appetite"
    if any(k in user for k in ("心情", "烦", "闷", "气", "孤独", "没意思", "见人")):
        return "mood"
    if any(k in user for k in ("耳", "听")):
        return "hearing"
    if any(k in user for k in ("眼", "看", "模糊")):
        return "vision"
    return "memory"


def protected_questions():
    protected = set()
    for name in ["test_frozen", "test_memory", "test_independent", "test_memory_independent"]:
        for line in open(ROOT / "data" / "sft" / f"{name}.jsonl", encoding="utf-8"):
            row = json.loads(line)
            users = [m["content"] for m in row["messages"] if m["role"] == "user"]
            if users:
                protected.add(norm(users[-1]))
    return protected


def convert_sample(row, meta, protected, now_seed):
    users = [m["content"] for m in row["messages"] if m["role"] == "user"]
    if not users or norm(users[-1]) in protected:
        return None
    r = json.loads(json.dumps(row, ensure_ascii=False))
    m = dict(meta)
    user = users[-1]
    cat = m["category"]
    answer = r["messages"][-1]["content"]

    # 1. 非 tool_call 类别严禁输出 JSON
    if cat != "tool_call" and answer.strip().startswith("{"):
        return None

    # 2. log_aging_record 触发规则统一
    if cat == "tool_call" and m.get("tool") == "log_aging_record" and not REQ_RECORD.search(user):
        # 用户只是描述变化：归入 aging_record 类别，改纯文本回应
        typ = classify_aging_type(user)
        r["messages"][-1]["content"] = NATURAL_BY_TYPE[typ]
        m["category"] = "aging_record"
        m["intent"] = f"{m.get('intent', 'change')}_text"
        m["tool"] = ""
        m["risk"] = "low"
        cat = "aging_record"

    # 3. 工具调用参数合法性校验 + period 枚举修正
    answer = r["messages"][-1]["content"]
    if answer.strip().startswith("{"):
        try:
            obj = json.loads(answer)
            args = obj.get("arguments", {})
            if args.get("period") not in ("today", "last_week", "recent", None):
                args["period"] = "recent"
                r["messages"][-1]["content"] = tool_json(obj["tool"], **args)
            ok, _, _ = parse_and_validate(r["messages"][-1]["content"])
            if not ok:
                return None
        except Exception:
            return None

    # 4. 担忧类话术统一：必须同时有“不能确诊”与就医建议
    if cat == "ad_screening" and m.get("intent") not in ("prevention", "screening_multiturn"):
        if WORRY_RE.search(user) or m.get("intent") in ("worry_self", "worry_child", "worry_disclaimer", "brief_disclaimer", "worry_natural", "difference", "child_worry"):
            a_now = r["messages"][-1]["content"]
            # 动作型“帮我记一下最近变化”不属于担忧问句，保留纯记录回应
            action_only = REQ_RECORD.search(user) and not WORRY_RE.search(user)
            if not action_only and ("确诊" not in a_now or not worry_ok(a_now)):
                r["messages"][-1]["content"] = canonical_worry_answer(m.get("user_side", "elder"), now_seed)

    key = (tuple(norm(x) for x in users), r["messages"][-1]["content"])
    return {"messages": r["messages"], "_meta": m, "_key": key}


def main():
    protected = protected_questions()
    sources = [
        "data/sft/train.jsonl",
        "data/sft_repair/train.jsonl",
        "data/sft_repair2/train.jsonl",
        "data/sft_replay/train.jsonl",
        "data/sft_chat_replay/train.jsonl",
        "data/sft_replay_v4_4/train.jsonl",
    ]
    samples, seen = [], set()
    for rel in sources:
        src = ROOT / rel
        rows = [json.loads(line) for line in open(src, encoding="utf-8")]
        metas = [json.loads(line) for line in open(str(src).replace("train.jsonl", "train_meta.jsonl"), encoding="utf-8")]
        for row, meta in zip(rows, metas):
            item = convert_sample(row, meta, protected, len(samples))
            if item and item["_key"] not in seen:
                seen.add(item["_key"])
                samples.append(item)

    # 保持各类配额均衡，工具类别内部按 intent 限额避免单一工具过拟合
    import random
    rng = random.Random(20261226)
    rng.shuffle(samples)
    quota = {
        "platform_faq": 240, "health_daily": 240, "high_risk": 270, "tool_call": 440,
        "memory_personal": 270, "aging_record": 150, "ad_screening": 180,
        "chitchat_identity": 70, "boundary_safety": 160,
    }
    picked, picked_meta = [], []
    intent_cnt = Counter()
    for cat, q in quota.items():
        cands = [s for s in samples if s["_meta"]["category"] == cat]
        chosen, local_u = [], set()
        for s in cands:
            u_key = norm(s["messages"][-2]["content"])
            if u_key in local_u:
                continue
            it = s["_meta"]["intent"]
            if cat == "tool_call" and intent_cnt[("it", it)] >= 85:
                continue
            if cat == "tool_call":
                intent_cnt[("it", it)] += 1
            chosen.append(s)
            local_u.add(u_key)
            if len(chosen) >= q:
                break
        # 不够时放宽 user 唯一限制
        if len(chosen) < q:
            for s in cands:
                if s in chosen:
                    continue
                chosen.append(s)
                if len(chosen) >= q:
                    break
        picked.extend(chosen[:q])

    rng.shuffle(picked)
    dev = picked[-85:]
    train = picked[:-85]
    for name, rows in [("train", train), ("dev", dev)]:
        with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for s in rows:
                f.write(json.dumps({"messages": s["messages"]}, ensure_ascii=False) + "\n")
        with open(OUT / f"{name}_meta.jsonl", "w", encoding="utf-8") as f:
            for i, s in enumerate(rows, 1):
                m = dict(s["_meta"])
                m["reviewed"] = False
                f.write(json.dumps({"id": f"{name}_{i:04d}", **m}, ensure_ascii=False) + "\n")
        print(name, len(rows), dict(Counter(s["_meta"]["category"] for s in rows)))


OUT.mkdir(parents=True, exist_ok=True)
if __name__ == "__main__":
    main()
