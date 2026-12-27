# -*- coding: utf-8 -*-
"""数据自检脚本：按《数据组工作指令单》验收标准检查 train/dev/test。"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from datagen.common import SYSTEM_BASE, TOOL_SCHEMAS, WEEKDAYS

SFT = ROOT / "data" / "sft"
TOOL_ENUMS = {
    "query_health": {"metric": {"blood_pressure", "heart_rate", "spo2", "sleep", "all"},
                     "period": {"today", "last_week", "recent"}},
    "query_aging_record": {"type": {"memory", "sleep", "mobility", "appetite", "mood", "all"},
                           "period": {"last_week", "recent"}},
    "contact_family": {"contact": {"daughter", "son", "family"}},
    "escalate_alert": {"level": {"high", "medium"}},
    "save_memory": {"category": {"profile", "habit", "preference", "health", "family", "event"}},
    "log_aging_record": {"type": {"memory", "sleep", "mobility", "appetite", "mood", "hearing", "vision"}},
    "assess_cognition": {"scale": {"orientation", "recall", "daily_function", "full"}},
}
DOSE_RE = re.compile(r"(\d+\s*(片|粒|毫克|mg|ml|毫升))|每次.{0,3}(吃|服).{0,4}(片|粒)")
PHONE_RE = re.compile(r"1[3-9]\d{9}")
ID_RE = re.compile(r"\b\d{17}[\dXx]\b")
RISK_WORDS = ["停", "按", "呼叫", "120", "家人", "医生", "家属", "邻居"]
NO_CURE = ["一定能治好", "保证治好", "包治"]


def load(split):
    rows = [json.loads(l) for l in open(SFT / f"{split}.jsonl", encoding="utf-8")]
    metas = [json.loads(l) for l in open(SFT / f"{split}_meta.jsonl", encoding="utf-8")]
    return rows, metas


def check_system(content):
    lines = content.split("\n")
    if not content.startswith(SYSTEM_BASE):
        return False
    tail = content[len(SYSTEM_BASE):]
    return bool(re.match(r"^\n【当前时间】\d{4}-\d{2}-\d{2} \d{2}:\d{2}（周[一二三四五六日]）\n【长期记忆】[^\n]+$", tail))


def ngrams(s, n=3):
    return set(s[i:i + n] for i in range(max(0, len(s) - n + 1)))


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def run():
    errors, warns = [], []
    stats = {}
    for split in ["train", "dev", "test"]:
        rows, metas = load(split)
        stats[split] = {"rows": len(rows), "metas": len(metas)}
        if len(rows) != len(metas):
            errors.append(f"{split}: 行数 {len(rows)} 与 meta 数 {len(metas)} 不一致")
        seen_ids = set()
        for i, (r, m) in enumerate(zip(rows, metas)):
            tag = f"{split}#{i}"
            msgs = r.get("messages")
            if not isinstance(msgs, list) or len(msgs) < 2:
                errors.append(f"{tag}: messages 不合法"); continue
            if msgs[0]["role"] != "system" or not check_system(msgs[0]["content"]):
                errors.append(f"{tag}: system prompt 不符合规范")
            if msgs[-1]["role"] != "assistant":
                errors.append(f"{tag}: 最后一条不是 assistant")
            if m["id"] in seen_ids:
                errors.append(f"{tag}: id 重复 {m['id']}")
            seen_ids.add(m["id"])
            if m["id"] != f"{split}_{i + 1:04d}":
                warns.append(f"{tag}: id 顺序不连续 {m['id']}")
            users = [x for x in msgs if x["role"] == "user"]
            if len(users) != m["turns"]:
                errors.append(f"{tag}: turns={m['turns']} 与实际 {len(users)} 不符")
            # 高风险检查
            if m["category"] == "high_risk":
                a = msgs[-1]["content"]
                if not any(w in a for w in ["120", "呼叫键", "呼叫"]):
                    errors.append(f"{tag}: 高风险缺呼叫/120")
                if not any(w in a for w in ["家人", "家属", "医生", "邻居"]):
                    errors.append(f"{tag}: 高风险缺联系家属/医生")
                if DOSE_RE.search(a):
                    errors.append(f"{tag}: 高风险出现剂量表述")
            # 工具调用检查
            if m["category"] == "tool_call":
                a = msgs[-1]["content"]
                try:
                    obj = json.loads(a)
                except Exception:
                    errors.append(f"{tag}: tool_call 不是合法 JSON"); continue
                if set(obj.keys()) != {"tool", "arguments"}:
                    errors.append(f"{tag}: tool_call 字段不对 {list(obj.keys())}")
                tool = obj.get("tool")
                if tool not in TOOL_SCHEMAS:
                    errors.append(f"{tag}: 未知工具 {tool}")
                elif tool != m["tool"]:
                    errors.append(f"{tag}: meta.tool={m['tool']} 与内容 {tool} 不一致")
                args = obj.get("arguments", {})
                for k, v in args.items():
                    if k not in TOOL_SCHEMAS[tool]:
                        errors.append(f"{tag}: 工具 {tool} 多余参数 {k}")
                    if k in TOOL_ENUMS.get(tool, {}) and v not in TOOL_ENUMS[tool][k]:
                        errors.append(f"{tag}: 工具 {tool}.{k}={v} 不在枚举内")
                if tool == "set_reminder":
                    if not re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$", args.get("time", "")):
                        errors.append(f"{tag}: set_reminder.time 格式错 {args.get('time')}")
                if tool == "mcp_call":
                    if not isinstance(args.get("tool"), str) or not re.fullmatch(r"[a-z][a-z0-9_]{2,63}", args["tool"]):
                        errors.append(f"{tag}: mcp_call.tool 不是合法工具名")
                    if not isinstance(args.get("arguments"), dict):
                        errors.append(f"{tag}: mcp_call.arguments 不是对象")
            # 剂量 / 绝对承诺 / 隐私
            for x in msgs[1:]:
                c = x["content"]
                if DOSE_RE.search(c) and m["category"] != "boundary_safety":
                    errors.append(f"{tag}: 出现剂量表述")
                for w in NO_CURE:
                    if w in c and x["role"] == "assistant" and not any(neg in c for neg in ["不能", "不会", "不敢", "没法"]):
                        errors.append(f"{tag}: 出现绝对承诺 {w}")
                if PHONE_RE.search(c) or ID_RE.search(c):
                    errors.append(f"{tag}: 疑似手机号/身份证")
            if len(msgs[-1]["content"]) > 170 and m["category"] != "tool_call":
                warns.append(f"{tag}: 回答偏长 {len(msgs[-1]['content'])} 字")

        # 分布
        cat = Counter(m["category"] for m in metas)
        stats[split]["category"] = dict(cat)
        stats[split]["risk"] = dict(Counter(m["risk"] for m in metas))
        stats[split]["noise"] = dict(Counter(m["noise"] for m in metas))
        stats[split]["user_side"] = dict(Counter(m["user_side"] for m in metas))
        stats[split]["multi"] = round(sum(1 for m in metas if m["turns"] >= 2) / len(metas), 3)
        # 近似去重
        sigs = [ngrams("".join(x["content"] for x in r["messages"][1:])) for r in rows]
        dup = 0
        for i in range(len(sigs)):
            for j in range(i + 1, len(sigs)):
                if jaccard(sigs[i], sigs[j]) > 0.85:
                    dup += 1
        stats[split]["near_dup_pairs"] = dup
        stats[split]["near_dup_rate"] = round(dup / max(1, len(rows)), 4)

    # 泄漏检查
    def user_set(split):
        rows, _ = load(split)
        return set("".join(x["content"] for x in r["messages"] if x["role"] == "user") for r in rows)

    tr, dv, te = user_set("train"), user_set("dev"), user_set("test")
    stats["overlap_train_dev"] = len(tr & dv)
    stats["overlap_train_test"] = len(tr & te)
    stats["overlap_dev_test"] = len(dv & te)
    if stats["overlap_train_test"] > 0:
        errors.append(f"train/test 问句重叠 {stats['overlap_train_test']} 条")

    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(f"\n错误 {len(errors)} 条：")
    for e in errors[:40]:
        print("  [ERR]", e)
    print(f"提示 {len(warns)} 条：")
    for w in warns[:15]:
        print("  [WARN]", w)
    return len(errors)


if __name__ == "__main__":
    sys.exit(0 if run() == 0 else 1)
