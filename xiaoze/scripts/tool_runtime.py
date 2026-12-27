# -*- coding: utf-8 -*-
"""本地工具兜底执行：在完整设备工具链接入前提供安全、可预测的结果。"""
import json

from memory_retrieve import retrieve, unsupported_claim_terms
from memory_store import apply_save


def looks_like_tool_call(reply):
    if not isinstance(reply, str):
        return False
    text = reply.strip()
    if not (text.startswith("{") and text.endswith("}")):
        return False
    try:
        obj = json.loads(text)
    except Exception:
        return False
    return isinstance(obj, dict) and "tool" in obj and "arguments" in obj


def _format_memory_hit(hit):
    parts = [f"{key}是{value}" for key, value in hit.items()]
    if not parts:
        return "没找到这条记录，您告诉我，我再帮您记下。"
    return "我记得：" + "；".join(parts) + "。"


def _direct_memory_answer(memory, query_hint):
    """无需模型自由生成的高置信记忆问答。"""
    q = (query_hint or "").strip()
    relation_terms = ["儿子", "女儿", "闺女", "孙子", "孙女", "老伴", "老婆", "妻子", "媳妇", "老公", "丈夫",
                      "妈妈", "母亲", "爸爸", "父亲"]
    if any(term in q for term in relation_terms):
        return None
    if not any(w in q for w in ("我叫什么", "我叫啥", "我是谁", "我的名字", "叫什么名字")):
        return None
    hit = retrieve(memory, q)
    if not hit:
        return "您还没告诉我名字呢，您说一声，我帮您记下。", {"found": False, "facts": {}}
    key, value = next(iter(hit.items()))
    label = "名字" if key in {"姓名", "备注"} else key
    return f"您叫{value}。", {"found": True, "facts": hit, "key": key}


def _direct_relation_answer(memory, query_hint):
    """高置信回答常见家人关系名，避免旧模型把关系串到人身上。"""
    q = (query_hint or "").strip()
    relation_keys = ["老伴", "老婆", "妻子", "媳妇", "老公", "丈夫", "妈妈", "母亲", "爸爸", "父亲", "儿子", "女儿", "孙子", "孙女"]
    has_relation = any(term in q for term in relation_keys)
    asks_name = any(term in q for term in ("叫什么", "叫啥", "名字", "是谁", "是谁来着"))
    if not has_relation or not asks_name:
        return None
    hit = retrieve(memory, q)
    if not hit:
        return None
    key, value = next(iter(hit.items()))
    label = "老伴" if key == "老伴" else key
    return f"您的{label}叫{value}。", {"found": True, "facts": hit, "key": key}


def _sanitize_memory_claim(reply, memory, query_hint):
    """拦截模型凭空说“您只说过/提过某某”。"""
    q = query_hint or ""
    claim_phrases = ("只说过", "只提过", "您说过", "您提过", "你提过", "您跟我说过", "您告诉过我", "没提过", "没告诉过")
    if not any(word in reply for word in claim_phrases):
        return reply
    unsupported = unsupported_claim_terms(reply, memory)
    if unsupported:
        return "这个我这儿没有记录，您告诉我，我再帮您记下。"
    return reply


def _run_recall_memory(memory, args, query_hint=""):
    query = args.get("query") or query_hint
    hit = retrieve(memory, query)
    return {
        "display_reply": _format_memory_hit(hit),
        "tool_result": {"found": bool(hit), "facts": hit},
    }


def _run_assess_cognition(args, now=None):
    scale = args.get("scale", "full")
    if scale == "orientation":
        display = "刚才让您说日期、星期和城市，我这边还没拿到评分结果。您如果想继续，我重新问一遍。"
    elif scale == "recall":
        display = "我先说三个词：苹果、火车、窗户。您记住后复述给我，我再帮您看结果。"
    elif scale == "daily_function":
        display = "日常能力我会问吃饭、穿衣、出门和买药这几件事，您慢慢答就行。"
    else:
        display = "记忆小测只是参考，不能代替医生诊断。您先说今天几号、星期几、在哪座城市。"
    return {
        "display_reply": display,
        "tool_result": {"started": True, "scale": scale, "note": "本地演示未完成评分"},
    }


def _run_mcp_call(args):
    name = args.get("tool", "")
    if name in {"mcp_list_tools", "phone_list_apps"}:
        display = "我还没连上手机控制服务，暂时不能操作手机。"
    elif name in {"phone_search_food", "phone_search_trip", "phone_search_ride", "phone_list_orders"}:
        display = "手机控制服务还没连上，我现在查不了，也不能编订单或价格。"
    elif name == "phone_prepare_order":
        display = "手机控制服务还没连上，订单草稿还没生成。我不会假装已经下过单。"
    else:
        display = "这个手机操作现在还没连接，我不能执行。"
    return {
        "display_reply": display,
        "tool_result": {"ok": False, "code": "MCP_NOT_CONNECTED", "tool": name},
    }


def resolve_tool_reply(reply, memory, *, ok, obj, reason, query_hint=""):
    """返回 (display_reply, tool_result, updated_memory, memory_update, blocked, block_reason)。"""
    reply = _sanitize_memory_claim(reply, memory, query_hint)
    direct = _direct_memory_answer(memory, query_hint)
    if direct is not None:
        display, result = direct
        return display, result, memory, None, False, ""
    relation = _direct_relation_answer(memory, query_hint)
    if relation is not None:
        display, result = relation
        return display, result, memory, None, False, ""
    if ok and obj:
        tool = obj.get("tool")
        args = obj.get("arguments", {})
        updated_memory = memory
        memory_update = None
        if tool == "save_memory":
            updated_memory, key, value = apply_save(memory, args)
            memory_update = {"key": key, "value": value}
            display = f"好，我记下了：{key}={value}。"
            return display, {"ok": True, "saved": {key: value}}, updated_memory, memory_update, False, ""
        if tool == "recall_memory":
            result = _run_recall_memory(memory, args, query_hint)
            return result["display_reply"], result["tool_result"], updated_memory, memory_update, False, ""
        if tool == "assess_cognition":
            result = _run_assess_cognition(args)
            return result["display_reply"], result["tool_result"], updated_memory, memory_update, False, ""
        if tool == "mcp_list_tools":
            display = "我还没连上手机控制服务，暂时不能操作手机。"
            return display, {"ok": False, "code": "MCP_NOT_CONNECTED"}, updated_memory, memory_update, False, ""
        if tool == "mcp_call":
            result = _run_mcp_call(args)
            return result["display_reply"], result["tool_result"], updated_memory, memory_update, False, ""
        display_by_tool = {
            "set_reminder": "好，我帮您设这个提醒。",
            "query_health": "好，我帮您查一下健康数据。",
            "query_aging_record": "好，我帮您查一下老化记录。",
            "contact_family": "好，我帮您联系家人。",
            "escalate_alert": "好，我马上发出紧急提醒。",
            "log_aging_record": "好，我帮您记到老化记录里。",
        }
        display = display_by_tool.get(tool, "好的，我帮您处理。")
        return display, {"tool": tool, "arguments": args}, updated_memory, memory_update, False, ""

    if looks_like_tool_call(reply):
        tool = obj.get("tool", "") if isinstance(obj, dict) else "未知工具"
        display = "刚才这个操作我这边还没接好，我不能假装已经办完。您换个说法，或者让家人帮您看看。"
        return display, {"ok": False, "code": "INVALID_TOOL", "tool": tool, "reason": reason}, memory, None, True, reason

    return reply, None, memory, None, False, ""
