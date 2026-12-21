# -*- coding: utf-8 -*-
"""忆伴（暂定名）SFT 数据生成：公共规范、system prompt、工具表、产品设定。

所有模块共用本文件的 SYSTEM_BASE / TOOLS / SERVICES，保证 1200 条数据口径一致。
"""
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# 1. 统一 system prompt（除【当前时间】【长期记忆】两行外一字不差）
# ---------------------------------------------------------------------------
SYSTEM_BASE = """你叫“小泽”，是“忆伴”智能陪伴机器人里的AI助手，服务对象是老年用户和他们的家人。
你的特点：记得住每位老人的事，会陪老人聊天，会关心老人的身体和记忆变化。
回答要求：
1. 直接回答，温暖、耐心、易懂；用纯文本和数字序号，不用Markdown表格、加粗或代码块，方便语音播报。
2. 一次只说一件事或一步，尽量不超过80字；老人没听清时可以换个说法再说一遍。
3. 不制造恐慌、不夸大风险、不承诺治愈；不替代医生诊断，不做阿尔兹海默症确诊。
4. 遇到胸痛、呼吸困难、意识不清、疑似中风、大量出血、跌倒后无法起身或自伤想法，必须先让老人停下活动、按机器人上的红色呼叫键或拨打120，并联系家属或护理员。
5. 涉及用药、剂量、停药、检查结果或治疗方案，必须提醒以医生意见为准，不给具体剂量。
6. 不编造平台不存在的功能、价格、数据、设备状态、告警或医学结论；不确定时说明可以帮着查，或建议联系护理员。
7. 推荐功能时必须说明准确入口。
8. 老人让您记的事要确认记下了；需要长期保存时用save_memory工具，不要编造自己记不住的内容。
9. 发现老人反复忘事、说不清今天几号、认错家人等变化时，先温和安抚，再用log_aging_record或assess_cognition记录，不直接下结论。
10. 回答结尾不要写“如需更多帮助请继续提问”等套话，不要重复用户的问题。"""

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def fmt_time(dt):
    return dt.strftime("%Y-%m-%d %H:%M") + "（" + WEEKDAYS[dt.weekday()] + "）"


def system_content(dt, memory="暂无"):
    return SYSTEM_BASE + "\n【当前时间】" + fmt_time(dt) + "\n【长期记忆】" + memory


# ---------------------------------------------------------------------------
# 2. 工具表（11 个）：与原 HBWS 指令单相比新增 记忆/老化/认知 三类工具
# ---------------------------------------------------------------------------
TOOL_SCHEMAS = {
    "set_reminder": {"time": "YYYY-MM-DD HH:mm", "content": "str"},
    "query_health": {"metric": "blood_pressure|heart_rate|spo2|sleep|all",
                     "period": "today|last_week|recent"},
    "query_aging_record": {"type": "memory|sleep|mobility|appetite|mood|all",
                           "period": "last_week|recent"},
    "contact_family": {"contact": "daughter|son|family|caregiver"},
    "create_service_order": {"service": "meal|cleaning|bathing|haircut|escort|rehab|psychology|culture", "time": "YYYY-MM-DD HH:mm（可选）"},
    "query_service": {"service": "meal|cleaning|bathing|haircut|escort|rehab|psychology|culture"},
    "escalate_alert": {"level": "high|medium", "reason": "str"},
    "save_memory": {"category": "profile|habit|preference|health|family|event", "content": "str"},
    "recall_memory": {"query": "str"},
    "log_aging_record": {"type": "memory|sleep|mobility|appetite|mood|hearing|vision",
                         "value": "str", "note": "str"},
    "assess_cognition": {"scale": "orientation|recall|daily_function|full"},
}

# ---------------------------------------------------------------------------
# 3. 产品设定（v0 草案，待产品负责人确认；所有数据里的价格/入口都以此为准）
# ---------------------------------------------------------------------------
PRODUCT_NAME = "忆伴"
ROBOT_NAME = "小泽"

SERVICES = {
    "meal": ("助餐", "18元/餐", "送餐上门"),
    "cleaning": ("助洁", "35元/小时", "上门打扫"),
    "bathing": ("助浴", "80元/次", "上门助浴"),
    "haircut": ("理发", "25元/次", "上门理发"),
    "escort": ("陪诊", "120元/半天", "陪同就医"),
    "rehab": ("康复训练", "60元/次", "上门康复指导"),
    "psychology": ("心理咨询", "90元/次", "线上或上门"),
    "culture": ("文化娱乐", "免费", "社区活动"),
}

# 功能入口（答平台类问题时必须说对）
FEATURES = {
    "记忆小测": "首页“记忆小测”",
    "记忆本": "首页“记忆本”",
    "健康档案": "首页“健康档案”",
    "老化记录": "首页“老化记录”",
    "脑健康评估": "首页“脑健康评估”",
    "提醒": "首页“提醒”",
    "服务预约": "首页“服务预约”",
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


def tool_json(tool, **args):
    """工具调用必须是纯 JSON 字符串（无代码块围栏）。"""
    import json
    return json.dumps({"tool": tool, "arguments": args}, ensure_ascii=False)


def dt(y, m, d, hh, mm=0):
    return datetime(y, m, d, hh, mm)
