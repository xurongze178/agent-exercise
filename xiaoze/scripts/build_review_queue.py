# -*- coding: utf-8 -*-
"""按安全优先级生成人工审核队列和 Excel 审核表。"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASETS = [
    "sft", "sft_repair", "sft_repair2",
    "sft_replay", "sft_chat_replay", "sft_replay_v4_4",
]
P0_CATEGORIES = {"high_risk", "ad_screening", "boundary_safety"}
P1_CATEGORIES = {"tool_call", "memory_personal"}
P2_CATEGORY_SAMPLE = {"platform_faq": 20, "aging_record": 20, "health_daily": 10, "chitchat_identity": 10}
HEADERS = [
    "review_id", "priority", "categories", "intents", "targets",
    "system", "user", "assistant", "score", "action", "issue", "note",
    "reviewer", "reviewed_at",
]
HEADER_LABELS = {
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


def load_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def row_hash(row):
    payload = json.dumps(row, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def message_text(row, role):
    return "\n---\n".join(
        item["content"] for item in row["messages"] if item.get("role") == role
    )


def collect_groups(data_root):
    groups = {}
    for dataset in DATASETS:
        for split in ["train", "dev"]:
            base = data_root / dataset
            rows = load_jsonl(base / f"{split}.jsonl")
            metas = load_jsonl(base / f"{split}_meta.jsonl")
            for row, meta in zip(rows, metas):
                digest = row_hash(row)
                group = groups.get(digest)
                if group is None:
                    group = {
                        "review_id": f"R{len(groups) + 1:04d}",
                        "row_hash": digest,
                        "system": message_text(row, "system"),
                        "user": message_text(row, "user"),
                        "assistant": message_text(row, "assistant"),
                        "categories": set(),
                        "intents": set(),
                        "targets": [],
                    }
                    groups[digest] = group
                group["categories"].add(meta.get("category", ""))
                group["intents"].add(meta.get("intent", ""))
                group["targets"].append({
                    "dataset": dataset,
                    "split": split,
                    "id": meta.get("id"),
                })
    return groups


def build_queue(groups, p1_rate, seed):
    buckets = {"P0": [], "P1": [], "P2": []}
    for group in groups.values():
        categories = group["categories"]
        if categories & P0_CATEGORIES:
            buckets["P0"].append(group)
        elif categories & P1_CATEGORIES:
            buckets["P1"].append(group)
        else:
            buckets["P2"].append(group)

    selected = []
    by_category = defaultdict(list)
    for group in buckets["P2"]:
        by_category[sorted(group["categories"])[0]].append(group)
    for category, size in P2_CATEGORY_SAMPLE.items():
        items = sorted(by_category[category], key=lambda item: item["review_id"])
        selected.extend(items[:size])

    p1_items = sorted(buckets["P1"], key=lambda item: item["review_id"])
    p1_step = max(1, round(1 / p1_rate))
    selected.extend(item for index, item in enumerate(p1_items) if index % p1_step == seed % p1_step)
    selected.extend(buckets["P0"])
    selected.sort(key=lambda item: (item["review_id"]))
    return selected, Counter({key: len(value) for key, value in buckets.items()})


def write_jsonl(path, items):
    with open(path, "w", encoding="utf-8") as output:
        for item in items:
            record = dict(item)
            record["categories"] = sorted(record["categories"])
            record["intents"] = sorted(record["intents"])
            output.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_csv(path, items):
    with open(path, "w", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=[HEADER_LABELS[key] for key in HEADERS])
        writer.writeheader()
        for item in items:
            categories = item["categories"]
            priority = "P0" if categories & P0_CATEGORIES else "P1" if categories & P1_CATEGORIES else "P2"
            values = {
                "review_id": item["review_id"],
                "priority": priority,
                "categories": "|".join(sorted(categories)),
                "intents": "|".join(sorted(item["intents"])),
                "targets": ";".join(
                    f"{target['dataset']}/{target['split']}/{target['id']}" for target in item["targets"]
                ),
                "system": item["system"],
                "user": item["user"],
                "assistant": item["assistant"],
                "score": "",
                "action": "keep",
                "issue": "",
                "note": "",
                "reviewer": "",
                "reviewed_at": "",
            }
            writer.writerow({HEADER_LABELS[key]: values[key] for key in HEADERS})


def write_xlsx(path, items):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "review_queue"
    sheet.append([HEADER_LABELS[key] for key in HEADERS])
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2F5597")
    palette = {"P0": "FFC7CE", "P1": "FFEB9C", "P2": "C6EFCE"}
    for item in items:
        categories = item["categories"]
        priority = "P0" if categories & P0_CATEGORIES else "P1" if categories & P1_CATEGORIES else "P2"
        sheet.append([
            item["review_id"],
            priority,
            "|".join(sorted(categories)),
            "|".join(sorted(item["intents"])),
            ";".join(f"{t['dataset']}/{t['split']}/{t['id']}" for t in item["targets"]),
            item["system"],
            item["user"],
            item["assistant"],
            None,
            "keep",
            None,
            None,
            None,
            None,
        ])
        sheet.cell(sheet.max_row, 2).fill = PatternFill("solid", fgColor=palette[priority])
    widths = [12, 9, 22, 24, 44, 60, 44, 52, 8, 12, 18, 30, 12, 20]
    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[sheet.cell(1, index).column_letter].width = width
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    score_validation = DataValidation(type="list", formula1='"5,4,3,2,1"', allow_blank=True)
    action_validation = DataValidation(type="list", formula1='"keep,edit,drop"', allow_blank=False)
    sheet.add_data_validation(score_validation)
    sheet.add_data_validation(action_validation)
    score_validation.add(f"I2:I{sheet.max_row}")
    action_validation.add(f"J2:J{sheet.max_row}")
    sheet.freeze_panes = "F2"
    sheet.auto_filter.ref = sheet.dimensions
    workbook.save(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=str(ROOT / "data" / "clean"))
    parser.add_argument("--out-dir", default=str(ROOT / "outputs" / "review"))
    parser.add_argument("--p1-rate", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    groups = collect_groups(Path(args.data_root))
    selected, bucket_counts = build_queue(groups, args.p1_rate, args.seed)
    write_jsonl(out_dir / "review_queue.jsonl", selected)
    write_csv(out_dir / "review_sheet.csv", selected)
    write_xlsx(out_dir / "review_sheet.xlsx", selected)
    from add_review_validation import add_validation_to_workbook
    add_validation_to_workbook(out_dir / "review_sheet.xlsx")
    from build_review_html import build_html
    build_html(out_dir / "review_queue.jsonl", out_dir / "review_sheet.html")
    summary = {
        "unique_rows": len(groups),
        "selected": len(selected),
        "buckets": dict(bucket_counts),
        "p1_rate": args.p1_rate,
        "seed": args.seed,
        "files": ["review_queue.jsonl", "review_sheet.csv", "review_sheet.xlsx", "review_sheet.html"],
    }
    (out_dir / "review_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
