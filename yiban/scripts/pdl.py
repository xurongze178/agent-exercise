# -*- coding: utf-8 -*-
"""多线程分片下载器 v3（不创建/不删除临时文件，流式追加写入，可断点续传）。

用法：python pdl.py <url> <输出文件> [线程数]
原理：把文件切成 4MB 分片，每个分片单独存为 parts/xxxxx.part；
      curl 以 -o - 流式输出，Python 边读边追加到分片文件；
      已完整的跳过，未完成的从已有字节处续传；全部完成后合并为最终文件。
"""
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def probe_size(url):
    r = subprocess.run(["curl", "-sL", "-r", "0-0", "-D", "-", "-o", "/dev/null", "--max-time", "40", "-A", UA, url],
                       capture_output=True, text=True)
    for line in r.stdout.splitlines():
        low = line.lower()
        if low.startswith("content-range:"):
            try:
                return int(low.split("/")[-1].strip())
            except Exception:
                pass
    r2 = subprocess.run(["curl", "-sIL", "--max-time", "40", "-A", UA, url], capture_output=True, text=True)
    for line in r2.stdout.splitlines():
        low = line.lower()
        if low.startswith("content-length:"):
            return int(line.split(":")[1].strip())
    return 0


def main():
    url, out = sys.argv[1], sys.argv[2]
    conns = int(sys.argv[3]) if len(sys.argv) > 3 else 16
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    size = probe_size(url)
    print("size", size, flush=True)
    if size <= 0:
        raise SystemExit("无法获取文件大小")
    part_dir = out + ".parts"
    os.makedirs(part_dir, exist_ok=True)
    chunk = 4 * 1024 * 1024
    segs = [(i, s, min(s + chunk - 1, size - 1)) for i, s in enumerate(range(0, size, chunk))]
    done = [0]
    lock = threading.Lock()
    t0 = time.time()

    def fetch(seg):
        idx, s, e = seg
        part = os.path.join(part_dir, f"{idx:05d}.part")
        need = e - s + 1
        have = os.path.getsize(part) if os.path.exists(part) else 0
        if have >= need:
            with lock:
                done[0] += need
            return
        for attempt in range(20):
            have = os.path.getsize(part) if os.path.exists(part) else 0
            if have >= need:
                with lock:
                    done[0] += need
                return
            p = subprocess.Popen(["curl", "-sL", "--max-time", "600", "--connect-timeout", "20", "-A", UA,
                                  "-r", f"{s + have}-{e}", "-o", "-", url], stdout=subprocess.PIPE)
            got = 0
            with open(part, "ab") as f:
                while True:
                    buf = p.stdout.read(65536)
                    if not buf:
                        break
                    f.write(buf)
                    got += len(buf)
            p.wait()
            have2 = os.path.getsize(part)
            with lock:
                done[0] += max(0, have2 - have)
            if have2 >= need:
                return
            if got == 0:
                time.sleep(3)

    with ThreadPoolExecutor(max_workers=conns) as ex:
        futs = [ex.submit(fetch, seg) for seg in segs]
        while not all(f.done() for f in futs):
            time.sleep(5)
            el = max(time.time() - t0, 1)
            print(f"进度 {min(done[0], size) / 1e6:.0f}/{size / 1e6:.0f} MB  {done[0] / 1e6 / el:.2f} MB/s  ({el:.0f}s)", flush=True)
    # 校验并合并
    missing = [seg for seg in segs if not os.path.exists(os.path.join(part_dir, f"{seg[0]:05d}.part"))
               or os.path.getsize(os.path.join(part_dir, f"{seg[0]:05d}.part")) < seg[2] - seg[1] + 1]
    if missing:
        print("仍有分片未完成：", len(missing), flush=True)
        raise SystemExit(1)
    with open(out, "wb") as f:
        for idx, s, e in segs:
            with open(os.path.join(part_dir, f"{idx:05d}.part"), "rb") as pf:
                f.write(pf.read(e - s + 1))
    print("完成", os.path.getsize(out), "bytes, 用时", round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    main()
