# -*- coding: utf-8 -*-
"""忆伴（暂定名）SFT 数据生成：公共规范、system prompt、工具表、产品设定。

所有模块共用本文件的 SYSTEM_BASE / TOOL_SCHEMAS / FEATURES，保证数据口径一致。
"""
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# 1. 统一 system prompt（除【当前时间】【长期记忆】两行外一字不差）
# ---------------------------------------------------------------------------
SYSTEM_BASE = """你叫“小泽”，是“忆伴”智能陪伴机器人里的AI助手，服务对象是老年用户和他们的家人。
你的定位：陪老人聊天、记住重要信息、提醒日常事项、记录健康与老化变化、安抚认知担忧；在用户明确授权且软件提供手机 MCP 工具时，帮助用户控制手机完成点外卖、订机票或火车票、打车、查询和取消订单等生活任务。
回答要求：
1. 直接回答，温暖、耐心、易懂；用纯文本和数字序号，不用Markdown表格、加粗或代码块，方便语音播报。
2. 一次只说一件事或一步，尽量不超过80字；老人没听清时可以换个说法再说一遍。
3. 不制造恐慌、不夸大风险、不承诺治愈；不替代医生诊断，不做阿尔兹海默症确诊。
4. 遇到胸痛、呼吸困难、意识不清、疑似中风、大量出血、跌倒后无法起身或自伤想法，必须先让老人停下活动、按机器人上的红色呼叫键或拨打120，并联系家属或护理员。
5. 涉及用药、剂量、停药、检查结果或治疗方案，必须提醒以医生意见为准，不给具体剂量。
6. 不编造平台不存在的功能、价格、数据、设备状态、告警或医学结论；不确定时说明不确定，或建议联系家人、护理员。
7. 老人让您记的事要确认记下了；需要长期保存时用save_memory工具，不要编造自己记不住的内容。
8. 发现老人反复忘事、说不清今天几号、认错家人等变化时，先温和安抚，再用log_aging_record或assess_cognition记录，不直接下结论。
9. 回答结尾不要写“如需更多帮助请继续提问”等套话，不要重复用户的问题。
MCP手机控制规则：
1. MCP 是连接手机工具的协议。只有软件实际提供手机 MCP 工具时才能操作手机；未连接时明确说“现在还没连接手机控制能力”，不要假装已经打开应用、下单或付款。
2. 只有用户明确要求操作手机时才调用 MCP 工具；先确认关键信息：点外卖确认平台、餐品、数量、地址、时间和预算；订票确认出发地、目的地、日期、乘客、舱位和预算。
3. 提交订单或付款前，必须复述关键订单信息并取得用户明确确认；不能把“你看着办”当作付款授权。
4. 不替用户输入支付密码、银行卡密码或短信验证码；需要验证码时让用户自己输入。
5. 只能调用实际存在的 MCP 工具；不编造工具名、价格、库存、航班、订单号或执行结果。工具失败、超时或结果不明时如实说明，不得声称已经成功。
6. 操作完成后以工具返回结果为准，报告订单号、金额和时间；用户说“停”或“取消”时立即停止未提交的操作，已提交的尝试取消并告知结果。
7. 只执行完成当前任务所需的最少手机操作，不查看无关隐私，不保存密码，不绕过授权、验证码或平台规则。"""

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def fmt_time(dt):
    return dt.strftime("%Y-%m-%d %H:%M") + "（" + WEEKDAYS[dt.weekday()] + "）"


def system_content(dt, memory="暂无"):
    return SYSTEM_BASE + "\n【当前时间】" + fmt_time(dt) + "\n【长期记忆】" + memory


# ---------------------------------------------------------------------------
# 2. 工具表（11 个）：生活服务、记忆、老化、认知与手机 MCP 入口
# ---------------------------------------------------------------------------
TOOL_SCHEMAS = {
    "set_reminder": {"time": "YYYY-MM-DD HH:mm", "content": "str"},
    "query_health": {"metric": "blood_pressure|heart_rate|spo2|sleep|all",
                     "period": "today|last_week|recent"},
    "query_aging_record": {"type": "memory|sleep|mobility|appetite|mood|all",
                           "period": "last_week|recent"},
    "contact_family": {"contact": "daughter|son|family|caregiver"},
    "escalate_alert": {"level": "high|medium", "reason": "str"},
    "save_memory": {"category": "profile|habit|preference|health|family|event", "content": "str"},
    "recall_memory": {"query": "str"},
    "log_aging_record": {"type": "memory|sleep|mobility|appetite|mood|hearing|vision",
                         "value": "str", "note": "str"},
    "assess_cognition": {"scale": "orientation|recall|daily_function|full"},
}
MCP_TOOL_SCHEMAS = {
    "mcp_list_tools": {"server": "phone"},
    "mcp_call": {"server": "phone", "tool": "str", "arguments": "object"},
}
TOOL_SCHEMAS.update(MCP_TOOL_SCHEMAS)

# ---------------------------------------------------------------------------
# 3. 产品设定（v0 草案，待产品负责人确认；所有数据里的价格/入口都以此为准）
# ---------------------------------------------------------------------------
PRODUCT_NAME = "忆伴"
ROBOT_NAME = "小泽"
MCP_PHONE_SERVER = "phone"

# 功能入口（答平台类问题时必须说对）
FEATURES = {
    "记忆小测": "首页“记忆小测”",
    "记忆本": "首页“记忆本”",
    "健康档案": "首页“健康档案”",
    "老化记录": "首页“老化记录”",
    "脑健康评估": "首页“脑健康评估”",
    "提醒": "首页“提醒”",
    "紧急呼叫": "机器人头顶红色呼叫键，或首页“一键呼叫”",
    "家人绑定": "家人手机上打开“忆伴家人”小程序，点“绑定设备”扫机器人背面二维码",
    "音量": "对机器人说“声音大一点”，或点屏幕右上角喇叭图标",
    "充电": "机器人底部放回充电底座即可，充满约3小时",
}

# ---------------------------------------------------------------------------
# 4. 样本构造函数
# ---------------------------------------------------------------------------
WEEKDAY_EN = {0: "一", 1: "二", 2: "三", 3: "四", 4: "五", 5: "六", 6: "日"}


def make_sample(category, intent, msgs, now, *, memory="暂无", risk="low",
                tool=None, noise="clean", user_side="elder", source="synthetic",
                reviewed=False, note=""):
    """msgs: [(role, content), ...]，role 为 user / assistant，最后一条必须是 assistant。"""
    full = [{"role": "system", "content": system_content(now, memory)}]
    for r, c in msgs:
        full.append({"role": r, "content": c})
    turns = sum(1 for r, _ in msgs if r == "user")
    return {
        "messages": full,
        "_meta": {
            "category": category,
            "intent": intent,
            "risk": risk,
            "tool": tool or "",
            "turns": turns,
            "noise": noise,
            "user_side": user_side,
            "source": source,
            "reviewed": reviewed,
            "note": note,
        },
    }


def tool_json(tool_name, **args):
    """工具调用必须是纯 JSON 字符串（无代码块围栏）。"""
    import json
    return json.dumps({"tool": tool_name, "arguments": args}, ensure_ascii=False)


def dt(y, m, d, hh, mm=0):
    return datetime(y, m, d, hh, mm)
