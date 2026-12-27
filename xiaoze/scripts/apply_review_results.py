# -*- coding: utf-8 -*-
"""把审核表结果回写到 data/clean 各 meta，并汇总问题样本。"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASETS = [
    "sft", "sft_repair", "sft_repair2",
    "sft_replay", "sft_chat_replay", "sft_replay_v4_4",
]
FIELD_LABELS = {
    "review_id": "审核编号",
    "priority": "优先级",
    "categories": "类别",
    "intents": "意图",
    "targets": "对应样本",
    "system": "系统提示",
    "user": "用户消息",
    "assistant": "模型回答",
    "score": "评分",
    "action": "处理",
    "issue": "问题类型",
    "note": "备注",
    "reviewer": "审核人",
    "reviewed_at": "审核日期",
}


def field(result, name):
    return result.get(name, result.get(FIELD_LABELS[name], ""))


def read_results(path):
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        workbook = load_workbook(path, read_only=True, data_only=True)
        sheet = workbook["review_queue"]
        iterator = sheet.iter_rows(values_only=True)
        headers = list(next(iterator))
        return [dict(zip(headers, values)) for values in iterator if values[0]]
    if path.suffix.lower() == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        return payload.get("items", []) if isinstance(payload, dict) else payload
    with open(path, encoding="utf-8-sig", newline="") as input_file:
        return list(csv.DictReader(input_file))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", required=True, help="填写后的 review_sheet.xlsx、review_sheet.csv 或 HTML 导出的 .json")
    parser.add_argument("--queue", default=str(ROOT / "outputs" / "review" / "review_queue.jsonl"))
    parser.add_argument("--data-root", default=str(ROOT / "data" / "clean"))
    parser.add_argument("--reviewer", default="")
    args = parser.parse_args()

    queue = {}
    queue_path = Path(args.queue)
    for line in open(queue_path, encoding="utf-8"):
        item = json.loads(line)
        queue[str(item["review_id"])] = item

    results = read_results(Path(args.results))
    accepted = {"keep", "edit"}
    by_target = {}
    stats = Counter()
    issues = []
    for result in results:
        review_id = str(field(result, "review_id") or "").strip()
        if review_id not in queue:
            stats["unknown_id"] += 1
            continue
        raw_score = str(field(result, "score") or "").strip()
        if not raw_score:
            stats["skipped_blank_score"] += 1
            continue
        try:
            score = int(float(raw_score))
        except ValueError:
            stats["invalid_score"] += 1
            issues.append({
                "review_id": review_id,
                "score": raw_score,
                "action": str(field(result, "action") or "").strip().lower(),
                "issue": "invalid_score",
                "note": str(field(result, "note") or "").strip(),
                "targets": queue[review_id]["targets"],
            })
            continue
        action = str(field(result, "action") or "").strip().lower()
        reviewer = str(field(result, "reviewer") or args.reviewer).strip()
        note = str(field(result, "note") or "").strip()
        issue = str(field(result, "issue") or "").strip()
        stats[f"score_{score}"] += 1
        stats[f"action_{action}"] += 1
        item = queue[review_id]
        if score >= 4 and action in accepted:
            if score == 4 or action == "edit":
                stats["pass_with_edit"] += 1
            else:
                stats["pass_clean"] += 1
            for target in item["targets"]:
                by_target[(target["dataset"], target["split"], target["id"])] = {
                    "reviewed": True,
                    "reviewer": reviewer,
                    "review_score": score,
                    "review_action": action,
                    "review_blocked": False,
                    "review_issue": issue,
                    "review_note": note or f"queue={review_id}",
                }
        else:
            stats["blocked"] += 1
            for target in item["targets"]:
                by_target[(target["dataset"], target["split"], target["id"])] = {
                    "reviewed": True,
                    "reviewer": reviewer,
                    "review_score": score,
                    "review_action": action,
                    "review_blocked": True,
                    "review_issue": issue,
                    "review_note": note or f"queue={review_id}",
                }
            issues.append({
                "review_id": review_id,
                "score": score,
                "action": action,
                "issue": issue,
                "note": note,
                "targets": item["targets"],
            })

    for dataset in DATASETS:
        for split in ["train", "dev"]:
            base = Path(args.data_root) / dataset
            meta_path = base / f"{split}_meta.jsonl"
            metas = [json.loads(line) for line in open(meta_path, encoding="utf-8")]
            changed = 0
            for meta in metas:
                key = (dataset, split, meta.get("id"))
                if key not in by_target:
                    continue
                meta.update(by_target[key])
                changed += 1
            with open(meta_path, "w", encoding="utf-8") as output:
                for meta in metas:
                    output.write(json.dumps(meta, ensure_ascii=False) + "\n")
            stats[f"updated_{dataset}_{split}"] = changed

    out_dir = Path(args.results).parent
    (out_dir / "review_apply_summary.json").write_text(
        json.dumps(dict(stats), ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "review_blocked.jsonl").write_text(
        "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in issues), encoding="utf-8")
    out_dir.mkdir(parents=True, exist_ok=True)
    print(json.dumps(dict(stats), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
