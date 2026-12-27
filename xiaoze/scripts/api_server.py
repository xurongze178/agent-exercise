# -*- coding: utf-8 -*-
"""忆伴 AI 接口服务（零额外依赖，仅用标准库 http.server）。
软件端 / 小机器人端通过 HTTP 调用这个服务，拿到模型回答（含工具调用 JSON）。

启动：python scripts/api_server.py --port 8000
调用：POST http://127.0.0.1:8000/chat
  body: {"messages":[{"role":"user","content":"明早八点提醒我吃药"}],
         "memory":"姓名王秀兰，78岁；...",   # 可选，长期记忆摘要
         "now":"2026-12-10 08:00"}          # 可选，不传则用服务器当前时间
返回：{"reply":"...", "is_tool_call": false, "tool_call": null}
健康检查：GET http://127.0.0.1:8000/health
"""
import argparse
import json
import sys
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from datagen.common import SYSTEM_BASE, fmt_time
from tool_guard import parse_and_validate
from memory_store import load_store, save_store
from tool_runtime import resolve_tool_reply

STATE = {}
STORE_PATH = str(ROOT / "outputs" / "memory_store.json")


def load(model_path, adapter, load_4bit=False):
    tok = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    load_kwargs = dict(attn_implementation="sdpa", trust_remote_code=True)
    if load_4bit:
        from transformers import BitsAndBytesConfig
        load_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True)
        load_kwargs["device_map"] = "auto"
    else:
        load_kwargs["dtype"] = torch.bfloat16
    model = AutoModelForCausalLM.from_pretrained(model_path, **load_kwargs)
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model if load_4bit else model.to(device)
    STATE["tok"], STATE["model"], STATE["device"] = tok, model.eval(), device
    STATE["lock"] = threading.Lock()


def parse_now(s):
    if not s:
        return datetime.now()
    for f in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s[:len(f) + 2], f)
        except Exception:
            continue
    return datetime.now()


def chat(messages, memory="暂无", now=None, max_new_tokens=200, user_id=None):
    tok, model, device = STATE["tok"], STATE["model"], STATE["device"]
    system = SYSTEM_BASE + "\n【当前时间】" + fmt_time(parse_now(now)) + "\n【长期记忆】" + (memory or "暂无")
    msgs = [{"role": "system", "content": system}] + messages
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    inputs = tok(prompt, return_tensors="pt", add_special_tokens=False).to(device)
    with STATE["lock"], torch.no_grad():
        gen = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False,
                             pad_token_id=tok.pad_token_id)
    reply = tok.decode(gen[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    is_tool, obj, reason = parse_and_validate(reply)
    query_hint = next((m.get("content", "") for m in reversed(messages) if m.get("role") == "user"), "")
    display_reply, tool_result, new_memory, memory_update, blocked, block_reason = resolve_tool_reply(
        reply, memory, ok=is_tool, obj=obj, reason=reason, query_hint=query_hint)
    out = {
        "reply": display_reply,
        "is_tool_call": bool(is_tool and not blocked and obj and obj.get("tool") not in
                             {"save_memory", "recall_memory", "assess_cognition", "mcp_list_tools", "mcp_call"}),
        "tool_call": obj if is_tool and not blocked else None,
        "tool_result": tool_result,
    }
    if blocked:
        out["tool_blocked"] = True
        out["block_reason"] = block_reason
    if memory_update:
        out["memory_updated"] = memory_update
        out["memory"] = new_memory
        if user_id:
            store = load_store(STORE_PATH)
            store[user_id] = new_memory
            save_store(STORE_PATH, store)
    return out


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/health"):
            self._send(200, {"status": "ok", "device": STATE.get("device")})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if not self.path.startswith("/chat"):
            return self._send(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n).decode("utf-8"))
            msgs = data.get("messages")
            if not msgs and data.get("question"):
                msgs = [{"role": "user", "content": data["question"]}]
            if not msgs:
                return self._send(400, {"error": "messages 不能为空"})
            msgs = [m for m in msgs if m.get("role") in ("user", "assistant")][-12:]
            user_id = data.get("user_id")
            memory = data.get("memory")
            if memory is None and user_id:
                memory = load_store(STORE_PATH).get(user_id, "暂无")
            out = chat(msgs, memory or "暂无", data.get("now"), user_id=user_id)
            self._send(200, out)
        except Exception as e:
            self._send(500, {"error": str(e)})

    def log_message(self, fmt, *args):
        sys.stdout.write("[api] " + fmt % args + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="D:/yiban_models/Qwen2.5-1.5B-Instruct")
    p.add_argument("--adapter", default=str(ROOT / "outputs" / "adapter_3b_repair3"))
    p.add_argument("--no_adapter", action="store_true")
    p.add_argument("--load_4bit", action="store_true", help="4bit 加载（3B 模型省显存）")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    args = p.parse_args()
    print("正在加载模型 ...", flush=True)
    load(args.model, None if args.no_adapter else args.adapter, load_4bit=args.load_4bit)
    print(f"服务已启动：http://{args.host}:{args.port}  (device={STATE['device']})", flush=True)
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
