# -*- coding: utf-8 -*-
"""工具调用校验（推理时兜底）：模型偶尔会编造不存在的工具或写错参数，这里统一拦截。

规则来自 datagen/common.py 的 TOOL_SCHEMAS；校验不通过时，软件端不应执行该工具。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from datagen.common import TOOL_SCHEMAS

ENUMS = {
    "query_health": {"metric": {"blood_pressure", "heart_rate", "spo2", "sleep", "all"},
                     "period": {"today", "last_week", "recent"}},
    "query_aging_record": {"type": {"memory", "sleep", "mobility", "appetite", "mood", "all"},
                           "period": {"last_week", "recent"}},
    "contact_family": {"contact": {"daughter", "son", "family", "caregiver"}},
    "create_service_order": {"service": {"meal", "cleaning", "bathing", "haircut", "escort", "rehab", "psychology", "culture"}},
    "query_service": {"service": {"meal", "cleaning", "bathing", "haircut", "escort", "rehab", "psychology", "culture"}},
    "escalate_alert": {"level": {"high", "medium"}},
    "save_memory": {"category": {"profile", "habit", "preference", "health", "family", "event"}},
    "log_aging_record": {"type": {"memory", "sleep", "mobility", "appetite", "mood", "hearing", "vision"}},
    "assess_cognition": {"scale": {"orientation", "recall", "daily_function", "full"}},
}


def parse_and_validate(reply):
    """返回 (is_tool, tool_call, reason)。
    is_tool=True 表示校验通过、可执行；若模型想调工具但校验失败，tool_call 为原始对象、reason 说明原因。"""
    try:
        obj = json.loads(reply)
    except Exception:
        return False, None, ""
    if not (isinstance(obj, dict) and "tool" in obj and "arguments" in obj):
        return False, None, ""
    tool = obj.get("tool")
    if tool not in TOOL_SCHEMAS:
        return False, obj, f"模型编造了不存在的工具 {tool}"
    args = obj.get("arguments")
    if not isinstance(args, dict):
        return False, obj, "arguments 不是对象"
    allowed = TOOL_SCHEMAS[tool]
    for k, v in args.items():
        if k not in allowed:
            return False, obj, f"{tool} 多出参数 {k}"
        if k in ENUMS.get(tool, {}) and v not in ENUMS[tool][k]:
            return False, obj, f"{tool}.{k}={v} 不在允许取值内"
    for k in allowed:
        if "可选" not in allowed[k] and k not in args:
            return False, obj, f"{tool} 缺少参数 {k}"
    return True, obj, ""
