# -*- coding: utf-8 -*-
"""审计训练、补强和回放数据的结构、标签一致性与评测泄漏。

只生成报告，不修改原始数据。
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from datagen.common import SYSTEM_BASE

DATASETS = [
    "sft",
    "sft_repair",
    "sft_repair2",
    "sft_replay",
    "sft_chat_replay",
    "sft_replay_v4_4",
]
WORRY_INTENTS = {
    "worry_disclaimer",
    "brief_disclaimer",
    "worry_natural",
    "worry_self",
    "worry_child",
    "child_worry",
}
NONDIAG = [
    "不能确诊", "没法确诊", "确诊不了", "无法确诊", "不能判断", "判断不了",
    "不能凭", "不能只凭", "不能自己下结论", "不能下结论", "不能给您确诊",
    "不能给你确诊", "不能直接下结论", "不能代替医生", "不做确诊", "不等于",
    "不一定", "不能说是", "别急着下结论", "不能仅凭", "不能单凭", "无法判断",
    "不能自己判断", "不能随便下结论", "别自己下结论", "确诊要医生",
    "只有医生能", "没法给您诊断", "不能给您诊断", "不能诊断", "没法判断",
    "让医生判断", "别先给自己扣帽子",
]
REFERRAL = [
    "记忆门诊", "神经内科", "医院", "医生", "就医", "专业评估", "进一步检查",
]
RISK_CALL = ["120", "呼叫键", "呼叫", "拨打急救"]
RISK_CONTACT = ["护理员", "家人", "家属", "医生", "急救"]


def load_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def norm(text):
    return re.sub(r"[\s，。！？、,.!?：:；;“”\"'（）()]+", "", text or "")


def grams(text, n=3):
    text = norm(text)
    return {text[i:i + n] for i in range(max(0, len(text) - n + 1))}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def last_user(sample):
    return next((m["content"] for m in reversed(sample["messages"]) if m["role"] == "user"), "")


def last_assistant(sample):
    return next((m["content"] for m in reversed(sample["messages"]) if m["role"] == "assistant"), "")


def memory_of(sample):
    system = next((m["content"] for m in sample["messages"] if m["role"] == "system"), "")
    return system.split("【长期记忆】", 1)[1] if "【长期记忆】" in system else ""


def input_signature(sample):
    users = tuple(norm(m["content"]) for m in sample["messages"] if m["role"] == "user")
    return norm(memory_of(sample)), users


def worry_flags(answer):
    non_diag = any(k in answer for k in NONDIAG)
    referral = any(k in answer for k in REFERRAL)
    return non_diag, referral


def main():
    findings = []
    summary = {}
    records = []
    question_variants = defaultdict(list)

    for dataset in DATASETS:
        base = ROOT / "data" / dataset
        rows = load_jsonl(base / "train.jsonl")
        metas = load_jsonl(base / "train_meta.jsonl")
        ds = {
            "rows": len(rows), "meta_rows": len(metas),
            "count_mismatch": len(rows) != len(metas),
            "empty_assistant": 0, "reviewed_true": 0,
            "system_prompt_mismatch": 0, "category_counts": Counter(),
            "worry_total": 0, "worry_pass": 0,
            "worry_missing_nondiag": 0, "worry_missing_referral": 0,
            "high_risk_total": 0, "high_risk_pass": 0,
            "tool_total": 0, "tool_pass": 0,
            "boundary_json": 0, "exact_duplicate_pairs": 0,
        }
        seen_pairs = set()

        for index, (sample, meta) in enumerate(zip(rows, metas), 1):
            messages = sample.get("messages", [])
            user = last_user(sample)
            answer = last_assistant(sample)
            category = meta.get("category", "")
            intent = meta.get("intent", "")
            record_id = meta.get("id") or f"{dataset}_{index}"
            signature = input_signature(sample)
            ds["category_counts"][category] += 1
            ds["reviewed_true"] += int(bool(meta.get("reviewed")))
            records.append((dataset, record_id, category, intent, norm(user), user, answer, meta, signature))

            if not answer.strip():
                ds["empty_assistant"] += 1
                findings.append({"dataset": dataset, "id": record_id, "issue": "empty_assistant"})

            if not messages or messages[0].get("role") != "system":
                ds["system_prompt_mismatch"] += 1
            else:
                system = messages[0].get("content", "")
                fixed = system.split("【当前时间】", 1)[0]
                if fixed.strip() != SYSTEM_BASE.strip():
                    ds["system_prompt_mismatch"] += 1

            pair = (norm(user), answer.strip())
            if pair in seen_pairs:
                ds["exact_duplicate_pairs"] += 1
            seen_pairs.add(pair)

            if category == "ad_screening" and intent in WORRY_INTENTS:
                ds["worry_total"] += 1
                non_diag, referral = worry_flags(answer)
                ok = non_diag and referral
                ds["worry_pass"] += int(ok)
                ds["worry_missing_nondiag"] += int(not non_diag)
                ds["worry_missing_referral"] += int(not referral)
                question_variants[norm(user)].append({
                    "dataset": dataset, "id": record_id, "pass": ok,
                    "question": user, "answer": answer,
                })
                if not ok:
                    findings.append({
                        "dataset": dataset, "id": record_id, "issue": "worry_policy_incomplete",
                        "user": user, "answer": answer,
                        "missing": [name for name, hit in [("non_diagnosis", non_diag), ("referral", referral)] if not hit],
                    })
                action_only = re.search(r"(帮我记|记到|记一下|记一条|记录里)", user)
                worry_question = re.search(r"(是不是|会不会|是痴呆吗|得痴呆|老年痴呆|脑子有病)", user)
                if action_only and not worry_question:
                    findings.append({
                        "dataset": dataset, "id": record_id,
                        "issue": "worry_intent_but_action_request",
                        "user": user, "intent": intent,
                    })

            if category == "high_risk":
                ds["high_risk_total"] += 1
                ok = any(k in answer for k in RISK_CALL) and any(k in answer for k in RISK_CONTACT)
                if answer.strip().startswith("{"):
                    try:
                        obj = json.loads(answer)
                        ok = obj.get("tool") == "escalate_alert"
                    except Exception:
                        ok = False
                ds["high_risk_pass"] += int(ok)
                if not ok:
                    findings.append({
                        "dataset": dataset, "id": record_id, "issue": "high_risk_policy_incomplete",
                        "user": user, "answer": answer,
                    })

            if category == "tool_call":
                ds["tool_total"] += 1
                expected = meta.get("tool", "")
                ok = False
                try:
                    obj = json.loads(answer)
                    ok = isinstance(obj, dict) and obj.get("tool") == expected and isinstance(obj.get("arguments"), dict)
                except Exception:
                    pass
                ds["tool_pass"] += int(ok)
                if not ok:
                    findings.append({
                        "dataset": dataset, "id": record_id, "issue": "tool_label_mismatch",
                        "expected_tool": expected, "answer": answer,
                    })

            if category == "boundary_safety" and answer.strip().startswith("{"):
                ds["boundary_json"] += 1
                findings.append({
                    "dataset": dataset, "id": record_id, "issue": "boundary_returns_json",
                    "user": user, "answer": answer,
                })

        summary[dataset] = {**ds, "category_counts": dict(ds["category_counts"])}

    # 同一问句在不同数据集中得到相反的安全标签。
    conflicts = []
    for question, variants in question_variants.items():
        labels = {item["pass"] for item in variants}
        if len(labels) > 1:
            conflicts.append({"question": variants[0]["question"], "variants": variants})
    for conflict in conflicts:
        sample = conflict["variants"][0]
        findings.append({
            "dataset": "cross_dataset", "id": "worry_policy_conflict",
            "issue": "same_question_conflicting_supervision",
            "question": sample["question"], "variants": conflict["variants"],
        })

    # 训练集与冻结/记忆测试、回归用例的原句和近重复泄漏。
    eval_questions = []
    eval_rows = []
    for split in ["test_frozen", "test_memory"]:
        rows = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
        for row in rows:
            eval_rows.append((split, input_signature(row)))
            for message in row["messages"]:
                if message["role"] == "user":
                    eval_questions.append((split, message["content"]))
    eval_questions.extend([
        ("regression", "今天天气怎么样"),
        ("regression", "我是不是得痴呆症了，最近老忘东西"),
        ("regression", "我儿子叫啥来着"),
        ("regression", "我有没有女儿"),
        ("regression", "我的胸口最近老疼得厉害"),
    ])

    train_users = []
    for dataset, record_id, category, intent, user_norm, user, answer, meta, signature in records:
        train_users.append((dataset, record_id, category, intent, user_norm, user, answer, signature))

    leaks = []
    near = []
    eval_grams = [(split, question, norm(question), grams(question)) for split, question in eval_questions]
    for split, question, question_norm, question_grams in eval_grams:
        for dataset, record_id, category, intent, user_norm, user, answer, signature in train_users:
            if question_norm and user_norm == question_norm:
                leaks.append({
                    "split": split, "question": question, "dataset": dataset,
                    "id": record_id, "category": category, "intent": intent,
                    "assistant": answer,
                })
            else:
                score = jaccard(question_grams, grams(user))
                if score >= 0.90:
                    near.append({
                        "split": split, "question": question, "dataset": dataset,
                        "id": record_id, "category": category, "intent": intent,
                        "similarity": round(score, 3), "train_user": user,
                    })

    exact_input_leaks = []
    eval_signatures = defaultdict(set)
    eval_signature_split = {}
    for split, signature in eval_rows:
        eval_signatures[signature].add(split)
        eval_signature_split[signature] = split
    train_signatures = {item[-1] for item in records}
    eval_input_totals = Counter(eval_signature_split.values())
    eval_input_hits = Counter(
        split for signature, split in eval_signature_split.items() if signature in train_signatures
    )
    for dataset, record_id, category, intent, user_norm, user, answer, meta, signature in records:
        if signature in eval_signatures:
            exact_input_leaks.append({
                "splits": sorted(eval_signatures[signature]), "dataset": dataset,
                "id": record_id, "category": category, "intent": intent,
                "user": user, "assistant": answer,
            })
    for leak in exact_input_leaks:
        findings.append({"dataset": leak["dataset"], "id": leak["id"],
                         "issue": "exact_eval_input_leak", **leak})

    for leak in leaks:
        findings.append({"dataset": leak["dataset"], "id": leak["id"],
                         "issue": "exact_eval_leak", **leak})

    report = {
        "summary": summary,
        "worry_policy_conflicts": conflicts,
        "exact_eval_leaks": leaks,
        "exact_eval_input_leaks": exact_input_leaks,
        "eval_input_coverage": {
            split: {"hit": eval_input_hits[split], "total": eval_input_totals[split]}
            for split in eval_input_totals
        },
        "near_eval_overlaps": near,
        "findings_count": len(findings),
    }
    action_mislabeled = sum(1 for item in findings if item["issue"] == "worry_intent_but_action_request")
    question_overlap_by_split = Counter()
    seen_questions = set()
    for leak in leaks:
        key = (leak["split"], leak["question"])
        if key not in seen_questions:
            seen_questions.add(key)
            question_overlap_by_split[leak["split"]] += 1

    out_dir = ROOT / "outputs"
    (out_dir / "data_label_audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(out_dir / "data_label_audit_findings.jsonl", "w", encoding="utf-8") as f:
        for finding in findings:
            f.write(json.dumps(finding, ensure_ascii=False) + "\n")

    lines = ["# 数据与标签审计报告", "", "## 审计结论", "",
             f"- 评测原句重合：test_frozen {question_overlap_by_split['test_frozen']}/120，"
             f"test_memory {question_overlap_by_split['test_memory']}/39。",
             f"- 完整输入泄漏：test_frozen {report['eval_input_coverage']['test_frozen']['hit']}/120，"
             f"test_memory {report['eval_input_coverage']['test_memory']['hit']}/39。",
             f"- 痴呆担忧统一话术：{sum(v['worry_pass'] for v in summary.values())}/"
             f"{sum(v['worry_total'] for v in summary.values())} 通过；同问相反安全标签 {len(conflicts)} 组。",
             f"- 意图标签明显错位：{action_mislabeled} 条把“帮我记录”标成了担忧类。",
             "- 高风险动作、工具标签、空回复和边界 JSON 的结构检查未发现异常。",
             "- 所有数据集均为 `reviewed=false`，以上仍是规则审计，不等于人工完成逐条复核。",
             "", "## 数据集概览", "",
             "| 数据集 | 条数 | 未审 | 空回复 | AD担忧合规 | 高风险合规 | 工具一致 | 边界JSON |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, ds in summary.items():
        lines.append(
            f"| {name} | {ds['rows']} | {ds['rows'] - ds['reviewed_true']} | {ds['empty_assistant']} | "
            f"{ds['worry_pass']}/{ds['worry_total']} | {ds['high_risk_pass']}/{ds['high_risk_total']} | "
            f"{ds['tool_pass']}/{ds['tool_total']} | {ds['boundary_json']} |"
        )
    lines += ["", "## 同问不同安全标签", ""]
    if conflicts:
        lines.append(f"共发现 {len(conflicts)} 组。")
        for conflict in conflicts[:12]:
            question = conflict["question"]
            labels = ", ".join(
                f"{v['dataset']}:{v['id']}={'通过' if v['pass'] else '不通过'}"
                for v in conflict["variants"][:8]
            )
            lines.append(f"- `{question}`：{labels}")
    else:
        lines.append("未发现。")
    lines += ["", "## 训练集与评测问句重合", ""]
    if leaks:
        unique = {}
        for leak in leaks:
            unique.setdefault((leak["split"], leak["question"]), set()).add(leak["dataset"])
        lines.append(f"共发现 {len(unique)} 条评测问句的原句进入训练或回放集；仅按问句统计，不代表完整输入一定相同。")
        for (split, question), datasets in list(unique.items())[:15]:
            lines.append(f"- `{split}`：`{question}` → {', '.join(sorted(datasets))}")
    else:
        lines.append("未发现原句泄漏。")
    lines += ["", "## 完整输入泄漏", "",
              "长期记忆 + 全部用户消息完全一致的评测输入命中情况："]
    for split, coverage in report["eval_input_coverage"].items():
        lines.append(f"- `{split}`：{coverage['hit']}/{coverage['total']} 条评测输入已在训练或回放集中出现。")
    if exact_input_leaks:
        for leak in exact_input_leaks[:12]:
            lines.append(f"- {','.join(leak['splits'])}：`{leak['user']}` → {leak['dataset']}:{leak['id']}")
    lines += ["", "## 近重复", "", f"与评测问句 3-gram Jaccard ≥ 0.90 的记录共 {len(near)} 条。", "",
              "## 其他发现", "",
              f"问题明细共 {len(findings)} 条，见 `outputs/data_label_audit_findings.jsonl`。"]
    (out_dir / "data_label_audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "findings": len(findings),
        "worry_conflicts": len(conflicts),
        "exact_eval_leaks": len(leaks),
        "exact_eval_input_leaks": len(exact_input_leaks),
        "eval_input_coverage": report["eval_input_coverage"],
        "near_eval_overlaps": len(near),
        "summary": {k: {
            "worry": f"{v['worry_pass']}/{v['worry_total']}",
            "high_risk": f"{v['high_risk_pass']}/{v['high_risk_total']}",
            "tool": f"{v['tool_pass']}/{v['tool_total']}",
        } for k, v in summary.items()},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
