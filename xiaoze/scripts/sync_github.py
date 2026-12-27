# -*- coding: utf-8 -*-
"""把本地项目目录同步到 GitHub 仓库的指定分支（通过 Git Data API，绕开 github.com 无法直连的问题）。

用法：python sync_github.py <owner/repo> <branch> <本地项目路径> [提交说明] [--remove-prefix 旧目录/]
只上传有变化的文本/数据文件；模型权重、安装包和备份目录自动跳过。
"""
import argparse
import base64
import hashlib
import json
import os
import subprocess
import time

EXCLUDE_DIRS = {"__pycache__", "checkpoints", ".git", ".venv", "venv"}
EXCLUDE_EXT = {
    ".pyc", ".pyo", ".log", ".tmp", ".pid",
    ".safetensors", ".bin", ".pt", ".pth", ".ckpt", ".onnx",
    ".whl", ".zip", ".7z", ".rar", ".tar", ".gz",
}
EXCLUDE_NAMES = {"smoke"}
MAX_FILE_BYTES = 50 * 1024 * 1024
CURRENT_OUTPUT_ADAPTER = "adapter_3b_repair3"


def is_excluded_name(name):
    return name in EXCLUDE_NAMES or name.startswith(("~$", "backup", "smoke"))


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def collect(local, remote_prefix):
    files = {}
    for root, dirs, names in os.walk(local):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not is_excluded_name(d)]
        for n in names:
            if is_excluded_name(n):
                continue
            p = os.path.join(root, n)
            ext = os.path.splitext(n)[1].lower()
            if ext in EXCLUDE_EXT or os.path.getsize(p) > MAX_FILE_BYTES:
                continue
            rel = os.path.relpath(p, local).replace("\\", "/")
            if rel.startswith("outputs/adapter_") and not rel.startswith(
                f"outputs/{CURRENT_OUTPUT_ADAPTER}/"
            ):
                continue
            with open(p, "rb") as f:
                files[remote_prefix + rel] = f.read()
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repo")
    parser.add_argument("branch")
    parser.add_argument("local")
    parser.add_argument("message", nargs="?")
    parser.add_argument("--remove-prefix", action="append", default=[],
                        help="同步时删除远端旧目录前缀，可重复指定")
    args = parser.parse_args()
    repo, branch = args.repo, args.branch
    local = os.path.abspath(args.local)
    remote_prefix = os.path.basename(os.path.normpath(local)) + "/"
    api_base = f"https://api.github.com/repos/{repo}"

    def api(method, url, payload=None, raw=False):
        cmd = ["gh", "api", "--method", method, url,
               "--header", "Accept: application/vnd.github+json"]
        stdin = None
        if payload is not None:
            cmd += ["--input", "-"]
            stdin = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        last_error = ""
        for attempt in range(3):
            proc = subprocess.run(cmd, input=stdin, capture_output=True)
            if proc.returncode == 0:
                return proc.stdout if raw else json.loads(proc.stdout.decode("utf-8"))
            last_error = proc.stderr.decode("utf-8", errors="replace").strip()
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"GitHub API 请求失败：{method} {url}\n{last_error}")

    ref = api("GET", f"{api_base}/git/refs/heads/{branch}")
    parent = ref["object"]["sha"]
    commit = api("GET", f"{api_base}/git/commits/{parent}")
    base_tree = commit["tree"]["sha"]
    remote_tree = api("GET", f"{api_base}/git/trees/{base_tree}?recursive=1")["tree"]
    remote = {e["path"]: e["sha"] for e in remote_tree if e["type"] == "blob"}
    remote_blob_shas = set(remote.values())

    files = collect(local, remote_prefix)
    entries, uploaded = [], []
    for path, data in sorted(files.items()):
        sha = git_blob_sha(data)
        if remote.get(path) == sha:
            continue
        if sha in remote_blob_shas:
            blob_sha = sha
        else:
            blob = api("POST", f"{api_base}/git/blobs", {
                "content": base64.b64encode(data).decode("ascii"), "encoding": "base64",
            })
            blob_sha = blob["sha"]
            remote_blob_shas.add(blob_sha)
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob_sha})
        uploaded.append(path)

    removed = []
    for raw_prefix in args.remove_prefix:
        prefix = raw_prefix.strip("/") + "/"
        for path in sorted(remote):
            if path.startswith(prefix) and path not in files:
                entries.append({"path": path, "mode": "100644", "type": "blob", "sha": None})
                removed.append(path)

    print(f"本地文件 {len(files)} 个，需要更新 {len(uploaded)} 个")
    for p in uploaded:
        print("  +", p)
    if removed:
        print(f"需要删除 {len(removed)} 个旧路径")
        for p in removed:
            print("  -", p)
    if not entries:
        print("没有变化，无需提交")
        return
    tree = api("POST", f"{api_base}/git/trees", {"base_tree": base_tree, "tree": entries})
    msg = args.message or "chore(agent): sync project updates"
    new_commit = api("POST", f"{api_base}/git/commits", {
        "message": msg, "tree": tree["sha"], "parents": [parent],
    })
    api("PATCH", f"{api_base}/git/refs/heads/{branch}", {
        "sha": new_commit["sha"], "force": False,
    })
    print("已推送到", branch, "新 commit:", new_commit["sha"][:10])


if __name__ == "__main__":
    main()
