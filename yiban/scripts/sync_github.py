# -*- coding: utf-8 -*-
"""把本地 yiban/ 目录同步到 GitHub 仓库的指定分支（通过 Git Data API，绕开 github.com 无法直连的问题）。

用法：python sync_gh.py <owner/repo> <branch> <本地 yiban 路径>
只上传有变化的文本/数据文件；*.safetensors 等大文件按仓库 .gitignore 不上传。
"""
import base64
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

REPO = sys.argv[1]
BRANCH = sys.argv[2]
LOCAL = os.path.abspath(sys.argv[3])
API = f"https://api.github.com/repos/{REPO}"
TOKEN = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()

EXCLUDE_DIRS = {"__pycache__", "checkpoints", ".git"}
EXCLUDE_EXT = {".pyc", ".pyo", ".log", ".tmp"}
EXCLUDE_NAMES = {"smoke"}


def api(method, url, payload=None, raw=False):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
        "Content-Type": "application/json", "User-Agent": "sync-script"})
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read()
        return body if raw else json.loads(body.decode("utf-8"))


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def collect():
    files = {}
    for root, dirs, names in os.walk(LOCAL):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and d not in EXCLUDE_NAMES]
        for n in names:
            p = os.path.join(root, n)
            ext = os.path.splitext(n)[1].lower()
            if ext in EXCLUDE_EXT or ext in {".safetensors"}:
                continue
            rel = os.path.relpath(p, LOCAL).replace("\\", "/")
            with open(p, "rb") as f:
                files["yiban/" + rel] = f.read()
    return files


def main():
    ref = api("GET", f"{API}/git/refs/heads/{BRANCH}")
    parent = ref["object"]["sha"]
    commit = api("GET", f"{API}/git/commits/{parent}")
    base_tree = commit["tree"]["sha"]
    remote_tree = api("GET", f"{API}/git/trees/{base_tree}?recursive=1")["tree"]
    remote = {e["path"]: e["sha"] for e in remote_tree if e["type"] == "blob"}

    files = collect()
    entries, uploaded = [], []
    for path, data in sorted(files.items()):
        sha = git_blob_sha(data)
        if remote.get(path) == sha:
            continue
        blob = api("POST", f"{API}/git/blobs", {"content": base64.b64encode(data).decode("ascii"), "encoding": "base64"})
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        uploaded.append(path)
    print(f"本地文件 {len(files)} 个，需要更新 {len(uploaded)} 个")
    for p in uploaded:
        print("  +", p)
    if not entries:
        print("没有变化，无需提交")
        return
    tree = api("POST", f"{API}/git/trees", {"base_tree": base_tree, "tree": entries})
    msg = sys.argv[4] if len(sys.argv) > 4 else "chore(yiban): sync v2 training results"
    new_commit = api("POST", f"{API}/git/commits", {"message": msg, "tree": tree["sha"], "parents": [parent]})
    api("PATCH", f"{API}/git/refs/heads/{BRANCH}", {"sha": new_commit["sha"], "force": False})
    print("已推送到", BRANCH, "新 commit:", new_commit["sha"][:10])


if __name__ == "__main__":
    main()
