# -*- coding: utf-8 -*-
"""结构化记忆的运行时读写（配合 datagen/memfmt.py）。

记忆格式：`键=值；键=值`，例如 “姓名=王秀兰；孙女=朵朵（6岁）；过敏史=青霉素”。
- parse_memory(text) -> dict
- format_memory(dict) -> text
- apply_save(memory_text, args) -> (new_text, key, value)：模型调用 save_memory 后，把内容写入对应键
- load_store(path) / save_store(path, store)：按用户持久化到 JSON 文件
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from datagen.memfmt import format_memory, parse_memory

# 从 content 里识别“写到哪个键”
KNOWN_KEYS = ["姓名", "年龄", "老伴", "妈妈", "母亲", "爸爸", "父亲", "儿子", "女儿", "小孙子", "孙子", "孙女", "饮食", "爱好", "起床",
              "用药", "过敏史", "慢病", "住址", "安排", "习惯", "听力", "睡眠", "近况", "职业"]
CATEGORY_DEFAULT_KEY = {"preference": "饮食", "habit": "习惯", "health": "慢病",
                        "event": "安排", "profile": "备注", "family": "家人"}


def infer_key(content, category):
    c = (content or "").strip()
    if any(c.startswith(prefix) for prefix in ("我的名字", "姓名叫", "姓名是", "我叫")):
        return "姓名"
    if c.startswith("我是"):
        named = re.match(r"^我是([^\s，,。！？]{1,12})(?:[，,。]|$)", c)
        if named and not any(word in named.group(1) for word in ("叫", "一个", "老人", "儿子", "女儿")):
            return "姓名"
    if "名字" in c[:10] and ("叫" in c or "是" in c):
        return "姓名"
    for k in sorted(KNOWN_KEYS, key=len, reverse=True):
        if k in c[:10]:
            return k
    if "住" in c or "搬" in c:
        return "住址"
    if "过敏" in c:
        return "过敏史"
    if "药" in c and ("吃" in c or "服" in c):
        return "用药"
    if "体检" in c or "复查" in c or "医院" in c:
        return "安排"
    return CATEGORY_DEFAULT_KEY.get(category, "备注")


def clean_value(key, content):
    v = (content or "").strip()
    if v.startswith(key):
        v = v[len(key):]
    for p in ("我的名字", "姓名叫", "姓名是", "我叫", "我是", "叫", "是", "为", "："):
        if v.startswith(p):
            v = v[len(p):]
            break
    v = re.sub(r"(你记住了|你记一下|你记好了|记住了|记一下|记好了|请记住|帮我记住|帮我记一下)$", "", v)
    if key == "住址" and v.startswith("住"):
        v = v[1:]
    return v.strip("，,。 ")


def _split_fact_segments(content, category):
    text = (content or "").strip()
    segments = [part.strip() for part in re.split(r"[，,；;]", text) if part.strip()]
    markers = list(KNOWN_KEYS) + ["我叫", "我是", "我的名字"]
    keyed = [part for part in segments if any(marker in part for marker in markers)]
    if len(keyed) >= 2:
        return keyed
    return [text]


def apply_save(memory_text, args):
    """save_memory 工具调用后更新记忆，返回 (新记忆文本, 键, 值)。"""
    d = parse_memory(memory_text)
    category = args.get("category", "")
    content = args.get("content", "")
    entries = []
    for segment in _split_fact_segments(content, category):
        key = infer_key(segment, category)
        value = clean_value(key, segment) or segment
        if value and all(saved_key != key for saved_key, _ in entries):
            entries.append((key, value))
    if not entries:
        return parse_memory(memory_text) and format_memory(d) or memory_text, "备注", content
    for key, value in entries:
        d[key] = value
    if len(entries) == 1:
        key, value = entries[0]
    else:
        key = "、".join(item[0] for item in entries)
        value = "；".join(f"{item[0]}={item[1]}" for item in entries)
    return format_memory(d), key, value


def load_store(path):
    if path and os.path.exists(path):
        try:
            return json.loads(Path(path).read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_store(path, store):
    if not path:
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    Path(path).write_text(json.dumps(store, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    mem = "姓名=王秀兰；年龄=78；儿子=李强（在太原工作）"
    new_mem, k, v = apply_save(mem, {"category": "profile", "content": "住阳光小区5号楼"})
    print(k, v, "->", new_mem)
    new_mem, k, v = apply_save(new_mem, {"category": "family", "content": "孙女叫朵朵"})
    print(k, v, "->", new_mem)
