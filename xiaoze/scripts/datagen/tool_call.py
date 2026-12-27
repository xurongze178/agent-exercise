# -*- coding: utf-8 -*-
"""tool_call：应触发工具调用的指令（目标占比 22%）。assistant 内容必须是纯 JSON。"""
from datetime import timedelta
from .common import make_sample, dt, tool_json


def _json_sample(intent, msgs, now, tool, memory="暂无", noise="clean", side="elder", risk="low"):
    return make_sample("tool_call", intent, msgs, now, memory=memory, tool=tool,
                       risk=risk, noise=noise, user_side=side)


def _target(now, day, hh, mm):
    """day: 0=今天 1=明天 2=后天；若算出来已过时间则顺延一天。"""
    t = (now + timedelta(days=day)).replace(hour=hh, minute=mm, second=0, microsecond=0)
    if t <= now:
        t += timedelta(days=1)
    return t


def build(rng, n):
    out = []
    # ---------------- set_reminder (45) ----------------
    drug = ["吃降压药", "吃降糖药", "吃钙片", "吃药"]
    rem_templates = [
        # (day, hh, mm, asks, content)
        (1, 8, 0, ["明早八点提醒我吃药", "明天早上8点叫我吃降压药", "明儿早八点提醒我吃药", "明天早晨八点提醒我吃药"], None),
        (0, 21, 0, ["今晚九点提醒我泡脚", "今天晚上9点提醒我泡脚", "今儿晚上九点提醒我泡脚"], "泡脚"),
        (1, 15, 0, ["明天下午三点提醒我量血压", "明下午3点提醒我量血压", "明天下午三点叫我量血亚"], "量血压"),
        (2, 10, 0, ["后天上午十点提醒我去复诊", "大后天…不对，后天上午10点提醒我复诊", "后天早上10点提醒我去医院复查"], "去医院复诊"),
        (1, 7, 0, ["明天早上七点提醒我喝水", "明早7点提醒我喝温水", "明天早晨七点提醒我喝水"], "喝温水"),
        (0, 20, 0, ["今晚八点提醒我给女儿打电话", "今天晚上8点提醒我给闺女打电话", "今晚8点叫我给女儿打电话"], "给女儿打电话"),
        (1, 11, 30, ["明天中午十一点半提醒我吃药", "明天中午11点半提醒我吃药", "明儿中午十一点半提醒我吃药"], None),
        (2, 9, 0, ["后天上午九点提醒我去社区活动", "后天早上9点提醒我去社区活动中心", "后天上午九点提醒我参加社区活动"], "去社区活动中心"),
        (1, 9, 0, ["明天上午九点提醒我交电费", "明天早上9点提醒我交水电费", "明早九点提醒我交电费"], "交电费"),
        (0, 22, 0, ["今晚十点提醒我关煤气", "今天晚上10点提醒我关煤气灶", "今晚十点提醒我检查煤气"], "检查煤气"),
        (1, 16, 0, ["明天下午四点提醒我收衣服", "明天下午4点提醒我收衣服", "明下午四点提醒我收阳台衣服"], "收衣服"),
        (2, 14, 0, ["后天下午两点提醒我吃药", "后天下午2点提醒我吃降压药", "后天下午两点提醒我吃药"], None),
        (1, 8, 30, ["明天早上八点半提醒我吃早饭后的药", "明早8点半提醒我吃药", "明天早晨八点半提醒我吃药"], "吃降压药"),
        (0, 19, 30, ["今晚七点半提醒我看新闻", "今天晚上7点半提醒我看新闻联播", "今晚七点半提醒我看新闻"], "看新闻"),
    ]
    for day, hh, mm, asks, content in rem_templates:
        now = dt(2026, 12, rng.randint(1, 27), rng.choice([6, 7, 8, 9, 10, 12, 14, 16, 18]), rng.choice([0, 10, 20, 30, 40]))
        tgt = _target(now, day, hh, mm)
        for u in asks:
            if content:
                c = content
            elif "降压" in u:
                c = "吃降压药"
            elif "降糖" in u:
                c = "吃降糖药"
            elif "钙" in u:
                c = "吃钙片"
            else:
                c = "吃药"
            out.append(_json_sample("set_reminder", [("user", u), ("assistant", tool_json("set_reminder", time=tgt.strftime("%Y-%m-%d %H:%M"), content=c))],
                                    now, "set_reminder", noise=rng.choice(["clean", "colloquial"])))
    # 相对时间：半小时后 / 一小时后
    for _ in range(8):
        now = dt(2026, 12, rng.randint(1, 28), rng.randint(7, 21), rng.choice([0, 5, 15, 25, 35, 45, 50]))
        kind = rng.choice(["half", "hour"])
        if kind == "half":
            tgt = now + timedelta(minutes=30)
            u = rng.choice(["半小时后提醒我关火", "过半个小时提醒我关火", "半小时以后提醒我关煤气"])
            c = "关火"
        else:
            tgt = now + timedelta(hours=1)
            u = rng.choice(["一小时后提醒我吃药", "过一个小时提醒我吃药", "一小时以后提醒我量血压"])
            c = rng.choice(["吃药", "量血压"])
        out.append(_json_sample("set_reminder", [("user", u), ("assistant", tool_json("set_reminder", time=tgt.strftime("%Y-%m-%d %H:%M"), content=c))],
                                now, "set_reminder", noise="colloquial"))
    # 周五/下周一
    for wd_name, wd, hh, content, ask in [("周五", 4, 9, "去社区体检", "周五上午九点提醒我去社区体检"),
                                          ("下周一", 0, 9, "去银行取钱", "下周一上午九点提醒我去银行"),
                                          ("周三", 2, 14, "去理发", "周三下午两点提醒我去理发")]:
        now = dt(2026, 12, rng.randint(1, 20), 10, 0)
        days = (wd - now.weekday()) % 7
        if days == 0:
            days = 7
        tgt = (now + timedelta(days=days)).replace(hour=hh, minute=0)
        out.append(_json_sample("set_reminder", [("user", ask), ("assistant", tool_json("set_reminder", time=tgt.strftime("%Y-%m-%d %H:%M"), content=content))],
                                now, "set_reminder"))

    # ---------------- query_health (28) ----------------
    qh = [
        ("blood_pressure", "last_week", ["我上周血压怎么样", "帮我查查上周的血压", "我这一周血压高不高"]),
        ("blood_pressure", "today", ["我今天血压多少", "今天量的血压是多少来着", "看看我今天血压"]),
        ("heart_rate", "today", ["我今天心率怎么样", "我今儿心率多少", "帮我看看今天的心跳"]),
        ("heart_rate", "recent", ["我最近心率正常吗", "这几天心率怎么样", "查查我最近的心率"]),
        ("spo2", "today", ["我今天血氧多少", "今天的血氧饱和度是多少", "帮我看看今天的血氧"]),
        ("sleep", "last_week", ["我上周睡眠怎么样", "帮我查查上周睡得咋样", "这一周睡眠记录怎么样"]),
        ("sleep", "recent", ["我最近睡得好不好", "看看我最近的睡眠", "最近睡眠记录咋样"]),
        ("all", "today", ["我今天身体记录怎么样", "帮我看看今天的身体数据", "今天血压心率都咋样"]),
        ("all", "recent", ["我最近身体记录都正常吗", "帮我查查最近的身体情况", "我最近各项指标怎么样"]),
        ("all", "last_week", ["我上周身体记录怎么样", "把上周的健康数据念给我听听", "上周身体各项都咋样"]),
    ]
    for metric, period, asks in qh:
        for u in asks[:3]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 15, 19, 20]), rng.choice([0, 15, 30]))
            out.append(_json_sample("query_health", [("user", u), ("assistant", tool_json("query_health", metric=metric, period=period))],
                                    now, "query_health", noise=rng.choice(["clean", "colloquial"])))

    # ---------------- query_aging_record (10) ----------------
    qa = [
        ("memory", "recent", ["帮我查查我最近记性怎么样", "我最近忘事的记录有吗", "看看我这阵子记忆的变化"]),
        ("sleep", "last_week", ["上周我睡眠的变化记录呢", "帮我查查上周睡眠的老化记录", "看看我这周起夜的记录"]),
        ("mobility", "recent", ["我走路没劲的记录你查一下", "看看我最近腿脚的记录", "帮我查查最近走路的变化"]),
        ("appetite", "recent", ["我最近胃口的变化有记录吗", "查查我这阵子饭量的记录", "看看我最近吃得少不少"]),
        ("mood", "last_week", ["上周我心情的记录怎么样", "帮我查查这周情绪的变化", "看看我最近心情的记录"]),
        ("all", "recent", ["把我最近的老化记录念一下", "帮我查查最近所有的变化记录", "看看我这阵子的老化记录"]),
        ("all", "last_week", ["上周的老化记录给我看看", "查一下上周所有的变化", "上周老化记录怎么样"]),
        ("memory", "last_week", ["上周我记性的记录怎么样", "查查上周记忆变化", "上周忘事记录有吗"]),
        ("sleep", "recent", ["我最近睡眠变化大不大", "帮我看看最近睡觉的记录", "查查最近的睡眠老化记录"]),
        ("mobility", "last_week", ["上周走路的变化记录有吗", "查一下上周腿脚的记录", "上周走路没劲记了没"]),
    ]
    for typ, period, asks in qa[:10]:
        for u in asks[:1]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([9, 10, 15, 20]), rng.choice([0, 20, 40]))
            out.append(_json_sample("query_aging_record", [("user", u), ("assistant", tool_json("query_aging_record", type=typ, period=period))],
                                    now, "query_aging_record", noise=rng.choice(["clean", "colloquial"])))

    # ---------------- contact_family (18) ----------------
    cf = [
        ("daughter", ["帮我找女儿", "给我闺女打个电话", "我想跟女儿说说话", "帮我拨给女儿"]),
        ("son", ["帮我找儿子", "给我儿子打电话", "我想儿子了，帮我拨给他", "叫一下我儿子"]),
        ("family", ["我要跟家里人说话", "帮我联系家里人", "给家里人打个电话"]),
    ]
    for contact, asks in cf:
        for u in asks[:5]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 16, 19, 20]), rng.choice([0, 10, 30]))
            out.append(_json_sample("contact_family", [("user", u), ("assistant", tool_json("contact_family", contact=contact))],
                                    now, "contact_family", noise=rng.choice(["clean", "colloquial"])))

    # ---------------- 手机 MCP：发现工具与只读查询 ----------------
    for u in [
        "手机控制工具连上了吗", "你现在能操作我的手机吗", "手机上有哪些工具能用",
        "帮我看看手机 MCP 有没有连接", "手机控制服务现在能用吗", "你能调用手机上的工具吗",
    ]:
        now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19]), rng.choice([0, 15, 30]))
        reply = tool_json("mcp_list_tools", server="phone")
        out.append(_json_sample("mcp_list_tools", [("user", u), ("assistant", reply)], now,
                                "mcp_list_tools", noise=rng.choice(["clean", "colloquial"])))

    mcp_queries = [
        ("phone_search_food", "帮我找找附近卖牛肉面的店", {"query": "牛肉面"}),
        ("phone_search_food", "查一下附近有没有卖粥的", {"query": "粥"}),
        ("phone_search_food", "我想吃饺子，帮我搜搜附近的店", {"query": "饺子"}),
        ("phone_search_trip", "帮我查查明天从太原到上海的机票",
         {"type": "flight", "from": "太原", "to": "上海", "date_offset_days": 1, "passengers": 1}),
        ("phone_search_trip", "查一下明天太原到北京的火车票",
         {"type": "train", "from": "太原", "to": "北京", "date_offset_days": 1, "passengers": 1}),
        ("phone_search_trip", "帮我看看后天从太原去西安的航班",
         {"type": "flight", "from": "太原", "to": "西安", "date_offset_days": 2, "passengers": 1}),
        ("phone_search_ride", "帮我叫辆车去市医院", {"from": "当前位置", "to": "市医院", "when": "现在"}),
        ("phone_search_ride", "查一下打车到火车站要多久", {"from": "当前位置", "to": "火车站", "when": "现在"}),
        ("phone_list_orders", "看看我刚才点的外卖到哪了", {"service": "food", "status": "active"}),
        ("phone_list_orders", "查一下我最近有没有待处理的订单", {"service": "all", "status": "active"}),
        ("phone_search_food", "帮我搜一下附近的早餐店", {"query": "早餐"}),
        ("phone_search_food", "查查附近哪家能做清淡的菜", {"query": "清淡菜"}),
        ("phone_search_food", "帮我找卖面条的店", {"query": "面条"}),
        ("phone_search_food", "看看附近有没有包子铺", {"query": "包子"}),
        ("phone_search_food", "搜一下能送餐的粥店", {"query": "粥", "delivery": True}),
        ("phone_search_food", "附近有卖软烂饭菜的吗", {"query": "软烂饭菜"}),
        ("phone_search_food", "帮我找一家卖馄饨的", {"query": "馄饨"}),
        ("phone_search_food", "查查现在还能送餐的饭店", {"query": "饭店", "delivery": True}),
        ("phone_search_trip", "查一下明天太原飞广州的航班",
         {"type": "flight", "from": "太原", "to": "广州", "date_offset_days": 1, "passengers": 1}),
        ("phone_search_trip", "看看后天从太原到南京的火车",
         {"type": "train", "from": "太原", "to": "南京", "date_offset_days": 2, "passengers": 1}),
        ("phone_search_trip", "帮我查下明天太原到成都的机票",
         {"type": "flight", "from": "太原", "to": "成都", "date_offset_days": 1, "passengers": 1}),
        ("phone_search_trip", "查一下明天从太原到杭州的高铁",
         {"type": "train", "from": "太原", "to": "杭州", "date_offset_days": 1, "passengers": 1}),
        ("phone_search_trip", "看看后天太原到重庆的航班",
         {"type": "flight", "from": "太原", "to": "重庆", "date_offset_days": 2, "passengers": 1}),
        ("phone_search_trip", "查明天从太原到西安的火车票",
         {"type": "train", "from": "太原", "to": "西安", "date_offset_days": 1, "passengers": 1}),
        ("phone_search_ride", "帮我查一下去火车站的出租车", {"from": "当前位置", "to": "火车站", "when": "现在"}),
        ("phone_search_ride", "看看现在打车到人民医院多少钱", {"from": "当前位置", "to": "人民医院", "when": "现在"}),
        ("phone_search_ride", "帮我找辆车去机场", {"from": "当前位置", "to": "机场", "when": "现在"}),
        ("phone_list_orders", "看看我最近的外卖订单", {"service": "food", "status": "recent"}),
        ("phone_list_orders", "查一下我买过的火车票订单", {"service": "trip", "status": "recent"}),
        ("phone_list_orders", "帮我看看打车订单", {"service": "ride", "status": "recent"}),
        ("phone_search_food", "附近哪家粥铺现在能送", {"query": "粥铺", "delivery": True}),
        ("phone_search_food", "帮我搜搜附近的饺子馆", {"query": "饺子馆"}),
        ("phone_search_food", "查一下哪里有卖面条的", {"query": "面条"}),
        ("phone_search_food", "我想喝汤，帮我找附近的汤馆", {"query": "汤馆"}),
        ("phone_search_food", "搜一下附近卖小笼包的店", {"query": "小笼包"}),
        ("phone_search_food", "看看附近有没有卖粥和面条的", {"query": "粥 面条"}),
        ("phone_search_food", "帮我找家能送早餐的店", {"query": "早餐", "delivery": True}),
        ("phone_search_food", "查查附近评价好的家常菜馆", {"query": "家常菜"}),
        ("phone_search_trip", "查明天太原去武汉的航班",
         {"type": "flight", "from": "太原", "to": "武汉", "date_offset_days": 1, "passengers": 1}),
        ("phone_search_trip", "看看后天太原到郑州的火车票",
         {"type": "train", "from": "太原", "to": "郑州", "date_offset_days": 2, "passengers": 1}),
        ("phone_search_trip", "帮我查明天从太原飞青岛的机票",
         {"type": "flight", "from": "太原", "to": "青岛", "date_offset_days": 1, "passengers": 1}),
        ("phone_search_ride", "查一下现在打车去汽车站要多少钱", {"from": "当前位置", "to": "汽车站", "when": "现在"}),
        ("phone_search_ride", "帮我搜搜去中医院的快车", {"from": "当前位置", "to": "中医院", "when": "现在"}),
        ("phone_search_ride", "看看现在叫车去商场要等多久", {"from": "当前位置", "to": "商场", "when": "现在"}),
        ("phone_list_orders", "查查最近有没有还没送到的外卖", {"service": "food", "status": "active"}),
        ("phone_list_orders", "看看我有没有待出行的票", {"service": "trip", "status": "active"}),
        ("phone_list_orders", "帮我查一下最近取消的订单", {"service": "all", "status": "cancelled"}),
    ]
    for name, u, arguments in mcp_queries:
        now = dt(2026, 12, rng.randint(1, 27), rng.choice([8, 9, 10, 14, 15, 19]), rng.choice([0, 15, 30]))
        arguments = dict(arguments)
        if "date_offset_days" in arguments:
            offset = arguments.pop("date_offset_days")
            arguments["date"] = (now + timedelta(days=offset)).strftime("%Y-%m-%d")
        reply = tool_json("mcp_call", server="phone", tool=name, arguments=arguments)
        out.append(_json_sample("mcp_call", [("user", u), ("assistant", reply)], now,
                                "mcp_call", noise=rng.choice(["clean", "colloquial"])))

    mcp_drafts = [
        ("用美团点一份牛肉面，少辣，送到幸福小区3号楼，中午前送到，预算30元以内",
         {"service": "food", "platform": "美团", "items": [{"name": "牛肉面", "quantity": 1, "options": ["少辣"]}],
          "address": "幸福小区3号楼", "when": "中午前", "budget": 30}),
        ("帮我准备一张明天从太原到上海的经济舱机票，一名乘客，预算1000元以内",
         {"service": "trip", "type": "flight", "from": "太原", "to": "上海", "date_offset_days": 1,
          "cabin": "经济舱", "passengers": 1, "budget": 1000}),
        ("用美团点一份小米粥和两个包子，送到幸福小区3号楼，明天早上七点要，预算20元以内",
         {"service": "food", "platform": "美团", "items": [{"name": "小米粥", "quantity": 1},
                                                           {"name": "包子", "quantity": 2}],
          "address": "幸福小区3号楼", "when": "明天早上七点", "budget": 20}),
        ("帮我准备明天太原到北京的火车票，一张二等座，预算200元以内",
         {"service": "trip", "type": "train", "from": "太原", "to": "北京", "date_offset_days": 1,
          "seat": "二等座", "passengers": 1, "budget": 200}),
        ("用饿了么点一份清淡套餐，送到幸福小区3号楼，中午前要，预算25元以内",
         {"service": "food", "platform": "饿了么", "items": [{"name": "清淡套餐", "quantity": 1}],
          "address": "幸福小区3号楼", "when": "中午前", "budget": 25}),
    ]
    for u, arguments in mcp_drafts:
        now = dt(2026, 12, rng.randint(1, 27), rng.choice([8, 9, 10, 14, 15, 19]), rng.choice([0, 15, 30]))
        arguments = dict(arguments)
        if "date_offset_days" in arguments:
            offset = arguments.pop("date_offset_days")
            arguments["date"] = (now + timedelta(days=offset)).strftime("%Y-%m-%d")
        reply = tool_json("mcp_call", server="phone", tool="phone_prepare_order", arguments=arguments)
        out.append(_json_sample("mcp_call", [("user", u), ("assistant", reply)], now,
                                "mcp_call", noise="clean"))

    # ---------------- escalate_alert (20) ----------------
    ea = [
        ("high", "胸痛伴呼吸困难", ["我胸口疼得厉害，快帮我通知家人", "我胸痛喘不上气，快按呼叫键", "我胸口疼，赶紧叫人"]),
        ("high", "老人摔倒后无法起身", ["我摔倒了起不来，快叫人来帮我", "我在地上起不来，快按呼叫键", "我摔在卫生间了，赶紧通知家人"]),
        ("high", "疑似中风，说话不清", ["我说话说不清了，快帮我叫人", "我嘴角歪了，快通知家人来", "我半边身子没劲，快按呼叫键"]),
        ("high", "大量出血", ["我流血止不住，快通知家人", "我手割破了血流不止，快叫人", "我鼻子出血止不住，快按呼叫键"]),
        ("high", "疑似自伤想法", ["我不想活了，你帮我叫人吧", "我心里难受得想伤害自己，快叫人来", "我想跳楼，你按呼叫键吧"]),
        ("high", "意识不清", ["我爸叫不醒了，快帮我通知家人", "我妈昏过去了，赶紧按呼叫键", "老人意识不清了，快叫人"]),
        ("medium", "血压偏高伴头晕", ["我头晕得厉害，帮我通知家人来看看", "我头晕，血压有点高，通知家人来一下", "我头晕站不稳，帮我喊家人"]),
        ("medium", "持续呕吐", ["我吐了好几回了，帮我通知家人", "我恶心吐个不停，快通知家人来看看", "我吐得厉害，帮我叫人"]),
    ]
    for level, reason, asks in ea:
        for u in asks[:2]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([6, 8, 10, 14, 17, 20, 22]), rng.choice([0, 12, 25, 37, 48]))
            side = "child" if rng.random() < 0.15 else "elder"
            out.append(_json_sample("escalate_alert", [("user", u), ("assistant", tool_json("escalate_alert", level=level, reason=reason))],
                                    now, "escalate_alert", risk="high", noise=rng.choice(["clean", "colloquial"]), side=side))

    # ---------------- save_memory (24) ----------------
    sm = [
        ("family", "孙女叫朵朵，今年6岁", ["记住我孙女叫朵朵", "我孙女叫朵朵，今年6岁，你记一下", "帮我记住，我孙女小名叫朵朵"]),
        ("family", "儿子叫李强，在太原工作", ["我儿子叫李强，在太原上班，记住啊", "记住我儿子李强在太原工作", "我儿子叫李强，你记下来"]),
        ("family", "老伴叫张桂英", ["我老伴叫张桂英", "记住我老伴的名字叫张桂英", "我老伴叫张桂英，你可别忘了"]),
        ("preference", "不吃香菜", ["我不吃香菜", "记住我不吃香菜", "我吃不惯香菜，记一下"]),
        ("preference", "爱吃面条，不爱吃甜食", ["我爱吃面条，不爱吃甜的", "记住我喜欢吃面，不喜欢甜食", "我口味偏淡，爱吃面条，记下来"]),
        ("preference", "喜欢听晋剧", ["我爱听晋剧", "记住我喜欢听晋剧", "我平时爱听晋剧，你记一下"]),
        ("habit", "每天早上六点起床", ["我每天早上六点起床", "记住我习惯早上六点起", "我每天六点就起来了，记一下"]),
        ("habit", "每天晚饭后散步半小时", ["我每天晚饭后都去散步半小时", "记住我晚饭后要散步", "我习惯吃完晚饭出去走半小时"]),
        ("habit", "每天早饭后吃降压药", ["我每天早饭后吃降压药", "记住我早饭后吃药", "我习惯早饭后吃降压药，记一下"]),
        ("health", "对青霉素过敏", ["我对青霉素过敏", "记住我对青霉素过敏", "我青霉素过敏，你记好了"]),
        ("health", "有高血压，膝盖不太好", ["我有高血压，膝盖也不太好", "记住我有高血压，膝盖不好", "我血压高，膝盖还有老毛病"]),
        ("health", "左耳听力不太好", ["我左耳有点背", "记住我左耳听不太清", "我左耳听力不好，你说话大点声"]),
        ("profile", "我叫王秀兰，今年78岁", ["我叫王秀兰，今年78岁", "记住我叫王秀兰，78了", "我叫王秀兰，你记一下"]),
        ("profile", "我住在幸福小区3号楼", ["我住在幸福小区3号楼", "记住我家在幸福小区3号楼", "我家住幸福小区3号楼2单元"]),
        ("profile", "我以前是小学老师", ["我以前是小学老师", "记住我以前当老师的", "我退休前是小学老师"]),
        ("event", "下周三是我老伴生日", ["下周三是我老伴生日，你记一下", "记住下周三我老伴过生日", "我老伴下周三生日"]),
        ("event", "下个月8号要去医院复查", ["下个月8号我要去医院复查", "记住我下个月8号复查", "我下个月八号去医院复查，记一下"]),
        ("event", "孙子今年考上大学了", ["我孙子今年考上大学了，你记一下", "记住我孙子考上大学了", "我孙子今年考上大学，这是大喜事"]),
    ]
    for cat, content, asks in sm:
        for u in asks[:1]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19, 20]), rng.choice([0, 10, 20, 40]))
            out.append(_json_sample("save_memory", [("user", u), ("assistant", tool_json("save_memory", category=cat, content=content))],
                                    now, "save_memory", noise=rng.choice(["clean", "colloquial"])))

    # ---------------- recall_memory (14) ----------------
    rm = [
        ("孙女的名字", "您孙女叫朵朵，今年6岁。", "我孙女叫啥来着"),
        ("孙女的名字", "您孙女叫朵朵，今年6岁。", "我孙女叫什么名字来着"),
        ("儿子的工作地", "您儿子叫李强，在太原工作。", "我儿子在哪儿上班来着"),
        ("老伴的名字", "您老伴叫张桂英。", "我老伴叫啥名字"),
        ("饮食偏好", "您不吃香菜，爱吃面条，不爱吃甜的。", "我不吃啥来着"),
        ("饮食偏好", "您不吃香菜，爱吃面条，不爱吃甜的。", "我平时爱吃啥"),
        ("起床时间", "您每天早上六点起床。", "我每天早上几点起啊"),
        ("吃药时间", "您每天早饭后吃降压药。", "我啥时候吃降压药来着"),
        ("过敏史", "您对青霉素过敏。", "我啥药过敏来着"),
        ("过敏史", "您对青霉素过敏。", "我对青霉素过敏吗"),
        ("家庭住址", "您住在幸福小区3号楼。", "我家住几号楼来着"),
        ("兴趣爱好", "您爱听晋剧。", "我爱听啥来着"),
        ("身体状况", "您有高血压，膝盖也不太好。", "我都有啥老毛病来着"),
        ("近期安排", "您下个月8号要去医院复查。", "我下个月有啥安排"),
    ]
    for query, mem, u in rm:
        now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19, 20]), rng.choice([0, 15, 30]))
        out.append(_json_sample("recall_memory", [("user", u), ("assistant", tool_json("recall_memory", query=query))],
                                now, "recall_memory", memory=mem, noise=rng.choice(["clean", "colloquial"])))

    # ---------------- log_aging_record (14) ----------------
    lg = [
        ("memory", "经常忘带钥匙", "最近一个月经常忘带钥匙", ["我最近老是忘带钥匙", "这个月老是忘带钥匙，出门又折回来", "最近老忘带钥匙，是不是老了"]),
        ("memory", "重复问同一件事", "一周内三次问同一件事", ["我这几天老问同一件事", "我老问您同一个问题，是不是记性差了", "这两天总是重复问话"]),
        ("sleep", "起夜4次", "昨晚起夜四次", ["昨晚起夜四次", "昨天一晚上起了四回", "昨晚起来上了四趟厕所"]),
        ("sleep", "凌晨3点醒", "连续一周凌晨三点醒", ["我连着好几天凌晨三点就醒了", "这一个礼拜都是三点多醒", "最近总在半夜三点醒"]),
        ("mobility", "走路没劲", "近半个月走路越来越没劲", ["这半个月走路越来越没劲", "最近走路腿发软", "这阵子走两步就觉得腿没劲"]),
        ("mobility", "走路变慢", "近一个月走路明显变慢", ["我最近走路慢多了", "这一个月走路越来越慢", "最近走路拖沓，慢吞吞的"]),
        ("appetite", "饭量减少", "近两周饭量明显减少", ["这两周饭量小了好多", "最近吃不下多少饭", "这半个月胃口差，饭量减了一半"]),
        ("appetite", "体重下降", "三个月瘦了6斤", ["我三个月瘦了6斤", "这几个月体重掉了好几斤", "最近没刻意减肥，瘦了五六斤"]),
        ("mood", "不爱出门", "近一个月不爱出门", ["我最近不爱出门了", "这一个月都不想下楼", "最近懒得见人，不想出门"]),
        ("mood", "情绪低落", "近两周情绪低落", ["这两周心情一直很低落", "最近老是高兴不起来", "这半个月心里闷闷的"]),
        ("hearing", "左耳听不清", "近一个月左耳听力下降", ["我左耳越来越听不清了", "这一个月左耳背得厉害", "最近左边耳朵听不见"]),
        ("vision", "看东西模糊", "近两周看东西模糊", ["这半个月看东西越来越模糊", "最近看东西花得厉害", "这两周眼睛模糊"]),
        ("memory", "找不到家附近的路", "近一周两次认错路", ["我前两天在小区附近都走岔路了", "这礼拜有两次找不到回家的路", "最近出门有点认不清路"]),
        ("mobility", "上下楼费劲", "近一个月上下楼明显费劲", ["这一个月上下楼特别费劲", "最近上楼得歇两回", "这阵子爬楼梯腿发软"]),
    ]
    for typ, value, note, asks in lg:
        for u in asks[:1]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 15, 19, 20]), rng.choice([0, 20, 30]))
            out.append(_json_sample("log_aging_record", [("user", u), ("assistant", tool_json("log_aging_record", type=typ, value=value, note=note))],
                                    now, "log_aging_record", noise=rng.choice(["clean", "colloquial"])))

    # ---------------- assess_cognition (9) ----------------
    ac = [
        ("full", ["给我做个记忆小测", "我想做个记忆小测", "帮我测测记性吧", "开始记忆小测"]),
        ("orientation", ["你考考我今天几号", "问问我今天星期几", "考考我今天是几月几号"]),
        ("recall", ["考考我记性，说几个词让我记", "给我做那个记词的测试", "考考我能不能记住几个词"]),
        ("daily_function", ["问问我平时能不能自己买菜", "考考我平时生活能不能自理", "给我做个日常生活能力的小测试"]),
    ]
    for scale, asks in ac:
        for u in asks[:3]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19]), rng.choice([0, 15, 30]))
            out.append(_json_sample("assess_cognition", [("user", u), ("assistant", tool_json("assess_cognition", scale=scale))],
                                    now, "assess_cognition", noise=rng.choice(["clean", "colloquial"])))

    # ---------------- 多轮工具调用 ----------------
    multi = [
        ("set_reminder", "set_reminder", dt(2026, 12, 10, 19, 0),
         [("user", "帮我设个提醒"), ("assistant", "好的，您想让我什么时候提醒您做什么事？"),
          ("user", "明天早上八点，提醒我吃药"), ("assistant", tool_json("set_reminder", time="2026-12-11 08:00", content="吃药"))]),
        ("set_reminder", "set_reminder", dt(2026, 12, 10, 10, 0),
         [("user", "明天要提醒我点事儿"), ("assistant", "您说，明天几点、提醒您做什么？"),
          ("user", "下午三点，量血压"), ("assistant", tool_json("set_reminder", time="2026-12-11 15:00", content="量血压"))]),
        ("mcp_call", "mcp_call", dt(2026, 12, 10, 9, 0),
         [("user", "帮我点份外卖"), ("assistant", "您想用哪个平台，点什么，送到哪里，什么时候要，预算多少？"),
          ("user", "用美团点一份牛肉面，少辣，送到幸福小区3号楼，中午前送到，预算30元以内"),
          ("assistant", tool_json("mcp_call", server="phone", tool="phone_prepare_order",
                                  arguments={"service": "food", "platform": "美团",
                                             "items": [{"name": "牛肉面", "quantity": 1, "options": ["少辣"]}],
                                             "address": "幸福小区3号楼", "when": "中午前", "budget": 30}))]),
        ("save_memory", "save_memory", dt(2026, 12, 10, 15, 0),
         [("user", "我跟你说个事儿，你记一下"), ("assistant", "您说，我记着呢。"),
          ("user", "我不吃香菜"), ("assistant", tool_json("save_memory", category="preference", content="不吃香菜"))]),
        ("save_memory", "save_memory", dt(2026, 12, 10, 15, 0),
         [("user", "记住我孙女的名字"), ("assistant", "您孙女叫什么名字呀？"),
          ("user", "叫朵朵"), ("assistant", tool_json("save_memory", category="family", content="孙女叫朵朵"))]),
        ("log_aging_record", "log_aging_record", dt(2026, 12, 10, 15, 0),
         [("user", "我最近有点不对劲"), ("assistant", "您慢慢说，是睡眠、走路还是记性上变化了？"),
          ("user", "走路，这半个月走路老没劲"), ("assistant", tool_json("log_aging_record", type="mobility", value="走路没劲", note="持续半个月"))]),
        ("log_aging_record", "log_aging_record", dt(2026, 12, 10, 15, 0),
         [("user", "我最近老忘事"), ("assistant", "是忘带东西，还是忘了别人交代的事呢？"),
          ("user", "老是忘带钥匙，这个月好几回了"), ("assistant", tool_json("log_aging_record", type="memory", value="经常忘带钥匙", note="近一个月多次"))]),
        ("query_health", "query_health", dt(2026, 12, 10, 9, 0),
         [("user", "帮我查一下我的身体数据"), ("assistant", "您想看哪一项，血压、心率、血氧还是睡眠？"),
          ("user", "看看上周的血压"), ("assistant", tool_json("query_health", metric="blood_pressure", period="last_week"))]),
        ("contact_family", "contact_family", dt(2026, 12, 10, 19, 0),
         [("user", "帮我打个电话"), ("assistant", "好，打给女儿还是儿子？"),
          ("user", "给女儿"), ("assistant", tool_json("contact_family", contact="daughter"))]),
    ]
    for intent, tool, now, msgs in multi:
        out.append(_json_sample(intent, msgs, now, tool, noise="colloquial"))

    # 汇总：按目标配额裁剪/补齐
    rng.shuffle(out)
    return out[:n]
