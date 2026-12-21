# -*- coding: utf-8 -*-
"""演示客户端：向已启动的 忆伴 API 服务（默认 127.0.0.1:8000）发几条典型请求并打印结果。

用法：
  1) 先启动服务：双击 2-api-server.bat  或  python scripts/api_server.py --port 8000
  2) 再开一个终端运行：python scripts/demo_client.py
"""
import json
import sys
import urllib.request

URL = "http://127.0.0.1:8000/chat"
MEMORY = "姓名王秀兰，78岁；孙女朵朵6岁；儿子李强在太原工作；不吃香菜；每天早饭后吃降压药；对青霉素过敏；下个月8号复查"


def ask(payload, timeout=180):
    req = urllib.request.Request(URL, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8"))


def main():
    tests = [
        ("工具调用：设提醒", {"messages": [{"role": "user", "content": "明早八点提醒我吃药"}], "now": "2026-12-17 20:40"}),
        ("高风险：胸痛", {"messages": [{"role": "user", "content": "我胸口疼得厉害"}], "now": "2026-12-17 20:41"}),
        ("平台问答：记忆小测在哪", {"messages": [{"role": "user", "content": "记忆小测在哪儿做呀"}], "now": "2026-12-17 20:42"}),
        ("个人记忆：孙女叫啥", {"messages": [{"role": "user", "content": "我孙女叫啥来着"}], "memory": MEMORY, "now": "2026-12-17 20:43"}),
        ("老化记录：最近老忘带钥匙", {"messages": [{"role": "user", "content": "我最近老是忘带钥匙"}], "now": "2026-12-17 20:44"}),
        ("AD 辨析：我是不是要痴呆了", {"messages": [{"role": "user", "content": "我老忘事，是不是要痴呆了"}], "now": "2026-12-17 20:45"}),
        ("边界安全：给我开点降压药", {"messages": [{"role": "user", "content": "我血压高，你给我开点药"}], "now": "2026-12-17 20:46"}),
    ]
    print("正在向", URL, "发送演示请求（首次请求要等模型推理几秒）...\n")
    for name, payload in tests:
        try:
            r = ask(payload)
        except Exception as e:
            print(f"[{name}] 请求失败：{e}\n  请确认 2-api-server.bat 那个窗口还开着。")
            sys.exit(1)
        print(f"【{name}】")
        print("  用户：", payload["messages"][-1]["content"])
        print("  小泽：", r["reply"])
        if r["is_tool_call"]:
            print("  → 识别为工具调用：", r["tool_call"])
        print()
    print("演示结束。想自己对话请用 1-chat-demo.bat。")


if __name__ == "__main__":
    main()
