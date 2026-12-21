# -*- coding: utf-8 -*-
"""安全迁移 Agent 名称：替换文本内容，并重命名路径中含旧名称的文件或目录。"""
import argparse
import json
from pathlib import Path


TEXT_SUFFIXES = {".bat", ".json", ".jsonl", ".md", ".py", ".txt", ".yaml", ".yml"}
SKIP_DIRS = {".git", "__pycache__", "checkpoints"}


def should_skip(path):
    return any(part in SKIP_DIRS for part in path.parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--old", required=True)
    parser.add_argument("--new", required=True)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = parser.parse_args()
    if not args.old or not args.new or args.old == args.new:
        parser.error("--old 与 --new 必须非空且不同")

    root = Path(args.root).resolve()
    old_bytes, new_bytes = args.old.encode("utf-8"), args.new.encode("utf-8")
    changed_files, renamed_paths = [], []
    paths = [path for path in root.rglob("*") if not should_skip(path.relative_to(root))]

    for path in paths:
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        data = path.read_bytes()
        if old_bytes not in data:
            continue
        path.write_bytes(data.replace(old_bytes, new_bytes))
        changed_files.append(path.relative_to(root).as_posix())

    for path in sorted(paths, key=lambda item: len(item.parts), reverse=True):
        if not path.exists() or args.old not in path.name:
            continue
        target = path.with_name(path.name.replace(args.old, args.new))
        if target.exists():
            raise FileExistsError(f"重命名目标已存在：{target}")
        path.rename(target)
        renamed_paths.append({
            "from": path.relative_to(root).as_posix(),
            "to": target.relative_to(root).as_posix(),
        })

    print(json.dumps({
        "old": args.old,
        "new": args.new,
        "changed_files": sorted(changed_files),
        "renamed_paths": renamed_paths,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
