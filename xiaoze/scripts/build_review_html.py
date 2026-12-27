# -*- coding: utf-8 -*-
"""把 review_queue.jsonl 生成为单文件离线 HTML 审核表。"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P0_CATEGORIES = {"high_risk", "ad_screening", "boundary_safety"}
P1_CATEGORIES = {"tool_call", "memory_personal"}


def load_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def priority_of(categories):
    if set(categories) & P0_CATEGORIES:
        return "P0"
    if set(categories) & P1_CATEGORIES:
        return "P1"
    return "P2"


def js_json(value):
    text = json.dumps(value, ensure_ascii=False)
    return text.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build_html(queue_path, out_path):
    from add_review_validation import ISSUE_TYPES, ISSUE_MEANINGS

    queue_path = Path(queue_path)
    queue = load_jsonl(queue_path)
    items = []
    for item in queue:
        categories = sorted(item.get("categories") or [])
        intents = sorted(item.get("intents") or [])
        targets = [
            f"{target['dataset']}/{target['split']}/{target['id']}"
            for target in (item.get("targets") or [])
        ]
        items.append({
            "review_id": str(item["review_id"]),
            "priority": priority_of(categories),
            "categories": categories,
            "intents": intents,
            "targets": targets,
            "system": item.get("system") or "",
            "user": item.get("user") or "",
            "assistant": item.get("assistant") or "",
        })

    fingerprint = hashlib.sha256(
        "\n".join(f"{item['review_id']}:{item['user']}:{item['assistant']}" for item in items).encode("utf-8")
    ).hexdigest()[:12]
    payload = {
        "version": fingerprint,
        "generated_from": queue_path.name,
        "items": items,
        "issues": [{"name": name, "meaning": ISSUE_MEANINGS.get(name, "")} for name in ISSUE_TYPES],
    }

    template = (ROOT / "scripts" / "review_sheet_template.html").read_text(encoding="utf-8")
    html = template.replace("__REVIEW_PAYLOAD__", js_json(payload))
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"HTML 审核表已生成：{out}（{len(items)} 条，version={fingerprint}）")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", default=str(ROOT / "outputs" / "review" / "review_queue.jsonl"))
    parser.add_argument("--out", default=str(ROOT / "outputs" / "review" / "review_sheet.html"))
    args = parser.parse_args()
    build_html(args.queue, args.out)


if __name__ == "__main__":
    main()
