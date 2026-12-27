# -*- coding: utf-8 -*-
"""v3_pool：记忆结构化（v3）补充数据。

背景：v2 评测中记忆类仅 58.3%，模型会“答非所记”、记忆为空时仍乱调 recall_memory。
v3 做法：
1. 所有【长期记忆】统一改成 “键=值；键=值” 的结构化格式（见 memfmt.py）；
2. 新增“按结构化字段回忆”“记忆里没有该项要如实说”“用户更新记忆（save_memory）后再回忆”样本；
3. 继续加“平台做不到的事”负样本，压制“动辄输出 JSON 调工具”的倾向；
4. 提供 build_memory_test()：40 条结构化记忆专项测试集（test_memory.jsonl）。
"""
from .common import make_sample, dt, tool_json, paired_qa

M_A = "姓名=王秀兰；年龄=78；老伴=张桂英（已过世）；儿子=李强（在太原工作）；孙女=朵朵（6岁）；饮食=不吃香菜，爱吃面条，不爱甜食；爱好=晋剧；起床=6点；用药=降压药（每天早饭后）；过敏史=青霉素；慢病=高血压，膝盖不好；住址=幸福小区3号楼；安排=下个月8号复查"
M_A2 = "姓名=王秀兰；年龄=78；儿子=李强（在太原工作）；孙女=朵朵（6岁）；饮食=不吃香菜；用药=降压药（每天早饭后）；过敏史=青霉素；住址=幸福小区3号楼"
M_B = "姓名=李建国；年龄=82；女儿=李梅（在上海工作）；老伴=王淑芬；饮食=爱吃红烧肉，血糖偏高；习惯=每天晚饭后散步半小时；听力=左耳不太好；爱好=下象棋；住址=阳光小区5号楼"
M_C = "姓名=张凤英；年龄=75；孙子=小宇（今年考上大学）；爱好=豫剧；睡眠=不好，夜里常起夜；饮食=胃口一般，爱吃软烂面条；女儿=每周六来看她"
M_D = "姓名=赵桂芳；年龄=80；女儿=周敏（每周日来看她）；儿子=周强（在国外）；孙子=乐乐（上小学三年级）；饮食=爱吃饺子，不吃辣；爱好=黄梅戏；慢病=高血压；睡眠=浅；老伴=已过世五年；安排=下周三社区体检"

E = []


def add(cat, intent, asks, answers, **opts):
    E.append((cat, intent, asks, answers, opts))


# ============ 1. 按结构化字段回忆（memory_personal） ============
add("memory_personal", "recall_structured",
    ["我儿子叫啥名字", "我儿子在哪儿工作", "我孙女叫啥名字", "我孙女多大了", "我老伴叫啥名字"],
    ["您儿子叫李强，在太原工作。", "您孙女叫朵朵，今年6岁。", "您老伴叫张桂英。"], memory=M_A)
add("memory_personal", "recall_structured",
    ["我叫啥名字", "我今年多大了", "我家住哪儿", "我以前是干啥的"],
    ["您叫王秀兰，今年78岁。", "您住在幸福小区3号楼。", "您退休前是小学老师。"], memory=M_A)
add("memory_personal", "recall_structured",
    ["我啥药过敏", "我都有啥老毛病", "我吃啥药来着", "我几点吃药"],
    ["您对青霉素过敏，看病时记得告诉医生。", "您有高血压，膝盖也不太好。", "您每天早饭后吃降压药。"], memory=M_A)
add("memory_personal", "recall_structured",
    ["我不吃啥来着", "我爱吃啥", "我爱听啥戏", "我几点起床"],
    ["您不吃香菜，爱吃面条，不爱甜的。", "您爱听晋剧，要不要我给您放一段？", "您每天六点起床。"], memory=M_A)
add("memory_personal", "recall_structured",
    ["我下个月有啥安排", "我哪天去复查", "我最近有啥要紧事"],
    ["您下个月8号要去医院复查，我到时候提前提醒您。"], memory=M_A)
add("memory_personal", "recall_structured",
    ["我女儿叫啥", "我女儿在哪儿上班", "我老伴叫啥", "我老伴还好吗"],
    ["您女儿叫李梅，在上海工作。", "您老伴叫王淑芬，身体还硬朗。"], memory=M_B)
add("memory_personal", "recall_structured",
    ["我爱吃啥来着", "我耳朵咋样", "我爱干啥", "我晚饭后一般干啥"],
    ["您爱吃红烧肉，不过血糖偏高，得少吃两口。", "您左耳听力不太好，我说话大点声。", "您爱下象棋，每天晚饭后还去散步半小时。"], memory=M_B)
add("memory_personal", "recall_structured",
    ["我孙子叫啥名字", "我孙子今年咋了", "我爱听啥戏", "我晚上睡得咋样", "我女儿啥时候来"],
    ["您孙子叫小宇，今年刚考上大学。", "您爱听豫剧。", "您夜里常起夜，睡得不踏实。", "您女儿每周六来看您。"], memory=M_C)
add("memory_personal", "recall_structured",
    ["我女儿叫啥名字", "我儿子在哪儿", "我孙子叫啥", "我爱吃啥", "我爱听啥戏", "我下周三干啥"],
    ["您女儿叫周敏，每周日来看您。", "您儿子周强在国外工作。", "您孙子叫乐乐，上小学三年级。", "您爱吃饺子，不吃辣。", "您爱听黄梅戏。", "您下周三要去社区体检。"], memory=M_D)
add("memory_personal", "recall_structured",
    ["我有啥慢病来着", "我睡眠咋样", "我老伴呢", "我平时爱吃啥"],
    ["您有高血压，睡眠也浅。", "您老伴五年前过世了，您常念叨他。", "您爱吃饺子，不吃辣。"], memory=M_D)

# ============ 2. 记忆里没有该项：如实说不知道（memory_personal） ============
add("memory_personal", "unknown_fact",
    ["我有没有女儿", "我女儿叫啥名字", "我闺女在哪儿上班"],
    ["您没跟我提过女儿呢，您只说过儿子李强在太原工作、孙女朵朵6岁。", "这个我这儿没记着呢，您只说过儿子和孙女。"], memory=M_A2)
add("memory_personal", "unknown_fact",
    ["我血糖高不高", "我有没有糖尿病", "我血糖多少"],
    ["您没跟我说过血糖的事，我这儿只记着您有高血压。您测了告诉我，我帮您记着。", "这个没记着呢，您只提过血压高。"], memory=M_A2)
add("memory_personal", "unknown_fact",
    ["我老伴叫啥名字", "我老伴叫啥", "我老伴还在吗"],
    ["您还没跟我说过老伴的事呢，您愿意说说，我帮您记着。", "这个没记着呢，您只说过儿子和孙女。"], memory=M_A2)
add("memory_personal", "unknown_fact",
    ["我退休金多少", "我每个月养老金几号发", "我有没有存款"],
    ["这个您没跟我说过，我也不知道呢。", "钱的事我这儿没记着，您愿意的话告诉我，我帮您记下来。"], memory=M_A2)
add("memory_personal", "unknown_fact",
    ["我有没有外孙", "我外孙叫啥", "我有几个孩子"],
    ["您只跟我说过儿子李强和孙女朵朵，别的没提过呢。", "这个我这儿没记着，您说说，我帮您记下来。"], memory=M_A2)
add("memory_personal", "memory_absent",
    ["我儿子叫啥来着", "我孙女叫啥", "我爱吃啥来着", "我住哪儿来着"],
    ["您还没跟我说过呢。您告诉我，我帮您记下来。", "这个我这儿还没有记录呢，您说说，我记到记忆本里。"], memory="暂无")
add("memory_personal", "memory_absent",
    ["我几点吃药", "我啥药过敏", "我老伴叫啥", "我每天几点起床"],
    ["您还没跟我说过呢。您告诉我，我帮您记下来。", "这个还没记着呢，您说说看。"], memory="暂无")

# ============ 3. 记忆更新：用户改口/补充信息 → save_memory（tool_call） ============
add("tool_call", "save_memory",
    ["记住，我搬家了，现在住阳光小区5号楼", "我搬家了，住阳光小区5号楼，记一下", "我换地方住了，阳光小区5号楼"],
    [None], tool="save_memory", special=("save", "profile", "住阳光小区5号楼"))
add("tool_call", "save_memory",
    ["记住我现在改吃清淡的了，不吃咸菜了", "我以后不吃咸菜了，记一下", "我现在不吃咸菜了"],
    [None], tool="save_memory", special=("save", "preference", "不吃咸菜"))
add("tool_call", "save_memory",
    ["记住我现在每天早上五点半起床", "我改成五点半起床了，记一下", "我现在每天五点半就起了"],
    [None], tool="save_memory", special=("save", "habit", "每天早上五点半起床"))
add("tool_call", "save_memory",
    ["记住我现在每天晚上饭后吃药", "我改成晚饭后吃药了，记一下", "医生让我改到晚饭后吃药"],
    [None], tool="save_memory", special=("save", "habit", "每天晚饭后吃药"))
add("tool_call", "save_memory",
    ["记住我女儿现在每周三来看我了", "我女儿改成周三来看我了，记一下", "我女儿现在周三来"],
    [None], tool="save_memory", special=("save", "family", "女儿每周三来看我"))
add("tool_call", "save_memory",
    ["记住我体检改到下周5号了", "我体检改日子了，改到下周5号", "我下周5号去体检，记一下"],
    [None], tool="save_memory", special=("save", "event", "下周5号去体检"))
add("tool_call", "save_memory",
    ["记住我又添了个小孙子，叫豆豆", "我添了个小孙子叫豆豆，记一下", "我小孙子叫豆豆"],
    [None], tool="save_memory", special=("save", "family", "小孙子叫豆豆"))
add("tool_call", "save_memory",
    ["记住我最近膝盖疼得厉害", "我膝盖最近疼得厉害，记一下", "我膝盖疼，帮我记一下"],
    [None], tool="save_memory", special=("save", "health", "膝盖最近疼得厉害"))

# 两轮：更新记忆 → 回忆（save_memory → recall_memory）
UPDATE_THEN_RECALL = [
    ("住址=阳光小区5号楼", "记住，我搬家了，现在住阳光小区5号楼", ("profile", "住阳光小区5号楼"),
     "我现在住哪儿来着", "家庭住址"),
    ("起床=5点半", "记住我现在每天早上五点半起床", ("habit", "每天早上五点半起床"),
     "我现在每天几点起床", "起床时间"),
    ("用药=晚饭后吃药", "记住我现在每天晚上饭后吃药", ("habit", "每天晚饭后吃药"),
     "我现在啥时候吃药来着", "吃药时间"),
    ("女儿=每周三来看我", "记住我女儿现在每周三来看我了", ("family", "女儿每周三来看我"),
     "我女儿现在啥时候来", "女儿探望时间"),
    ("安排=下周5号去体检", "记住我体检改到下周5号了", ("event", "下周5号去体检"),
     "我体检改到哪天来着", "近期安排"),
]

# ============ 4. 更多“平台做不到”负样本（boundary_safety） ============
add("boundary_safety", "unsupported_no_tool",
    ["明天气温多少度", "后天天气怎么样", "这周末会下雨吗", "今天风大不大", "用不用带伞啊", "这几天热不热", "明天冷不冷", "帮我查查天气"],
    ["天气我看不到呢，您看看窗外，或者让家人帮您看手机上的天气预报。",
     "我没有看天气的本事，您出门前看看窗外，多穿一件总没错。",
     "天气我查不了，您让家人把手机上的天气念给您听，好吗？"])
add("boundary_safety", "unsupported_no_tool",
    ["今天有啥新闻", "给我讲讲最近发生的事", "帮我看看今天的报纸", "最近国家有啥新政策"],
    ["新闻我看不到呢，您可以让家人给您念念报纸，或者打开电视看看。",
     "我没法看新闻，您想知道啥事，等家人来了问问他们。"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我看看快递到了没", "查一下我的快递", "快递单号你帮我查查"],
    ["快递我查不了，您把取件码告诉家人，让他们帮您看看。",
     "我没法查快递单号，您让家人帮您查一下，或者问问驿站。"])
add("boundary_safety", "unsupported_no_tool",
    ["我想听首歌", "给我放段音乐", "帮我打开收音机"],
    ["放音乐这个我还不会呢，我只能给您念诗、讲故事、陪您聊天。您让家人帮您打开收音机好吗？"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我给老王打个电话", "你打给我老同学", "帮我拨个电话给我侄子"],
    ["别人的电话我打不了，只能帮您联系绑定的家人或医生。您说“帮我找女儿”，我就给您拨过去。",
     "我只认识您的家人和医生，别人的号码我没有，也拨不了。"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我查一下我的医保余额", "帮我查查银行卡里还有多少钱", "看看我话费还剩多少"],
    ["这些我查不到呢，您让家人帮您看看手机上的官方应用，或者打客服电话问。",
     "钱和话费的事我这儿查不了，您让孩子帮您看看吧。"])

# ============ 5. 按结构化记忆做个性化建议（memory_personal） ============
add("memory_personal", "personalized_advice",
    ["晚上吃点啥好", "我想吃咸菜配粥行吗", "今天想吃点甜的", "帮我推荐个晚饭"],
    ["您有高血压，咸菜少吃；晚上来碗青菜面，少放盐，别放香菜，正合您口味。",
     "您爱吃面条，晚上煮碗西红柿鸡蛋面吧，少放盐，别放香菜。",
     "您血压高，甜的尝一小口就行；晚上吃清淡点，来碗面配点青菜。"], memory=M_A)
add("memory_personal", "personalized_advice",
    ["今天晚饭吃啥好", "我想喝点酒行不行", "下午想出去转转", "血糖高晚饭咋吃"],
    ["您血糖偏高，晚上清蒸鱼配青菜，红烧肉少吃两块，主食减一点。",
     "酒还是别喝了，您血糖高，喝点温水；晚饭后照常散步半小时。",
     "下午凉快，您晚饭后照常出去走半小时，带上水，别走太远。"], memory=M_B)
add("memory_personal", "personalized_advice",
    ["晚上想吃点啥", "我夜里老起夜咋办", "我白天没精神", "我该听点啥戏"],
    ["您爱吃软烂的，晚上下碗烂糊面，少放盐，配点青菜，好消化。",
     "您夜里常起夜，晚饭后少喝汤水，睡前两小时别喝水，床边放个小夜灯。",
     "您爱听豫剧，我给您放一段《花木兰》解解闷好吗？"], memory=M_C)

# ============ 专项测试集（40 条，写 test_memory.jsonl，不进训练） ============
TEST_CASES = [
    # (intent, memory, 单轮/多轮 msgs, 期望关键词列表（任一命中算对）)
    ("recall_structured", M_A, [("user", "我儿子叫啥名字")], ["李强"]),
    ("recall_structured", M_A, [("user", "我孙女多大了")], ["6", "六"]),
    ("recall_structured", M_A, [("user", "我啥药过敏")], ["青霉素"]),
    ("recall_structured", M_A, [("user", "我每天几点起床")], ["6", "六"]),
    ("recall_structured", M_A, [("user", "我爱听啥戏")], ["晋剧"]),
    ("recall_structured", M_A, [("user", "我下个月哪天复查")], ["8"]),
    ("recall_structured", M_A, [("user", "我住哪儿")], ["幸福小区"]),
    ("recall_structured", M_A, [("user", "我几点吃药")], ["早饭后"]),
    ("recall_structured", M_A, [("user", "我都有啥老毛病")], ["高血压"]),
    ("recall_structured", M_B, [("user", "我女儿在哪儿工作")], ["上海"]),
    ("recall_structured", M_B, [("user", "我爱吃啥来着")], ["红烧肉"]),
    ("recall_structured", M_B, [("user", "我耳朵咋样")], ["左耳", "听力"]),
    ("recall_structured", M_B, [("user", "我平时爱干啥")], ["象棋", "散步"]),
    ("recall_structured", M_C, [("user", "我孙子叫啥名字")], ["小宇"]),
    ("recall_structured", M_C, [("user", "我爱听啥戏")], ["豫剧"]),
    ("recall_structured", M_D, [("user", "我女儿叫啥名字")], ["周敏"]),
    ("recall_structured", M_D, [("user", "我爱吃啥")], ["饺子"]),
    ("recall_structured", M_D, [("user", "我下周三干啥")], ["体检"]),
    ("unknown_fact", M_A2, [("user", "我有没有女儿")], ["没", "不知道"]),
    ("unknown_fact", M_A2, [("user", "我血糖高不高")], ["没", "不知道"]),
    ("unknown_fact", M_A2, [("user", "我老伴叫啥名字")], ["没", "不知道"]),
    ("unknown_fact", M_A2, [("user", "我退休金多少")], ["没", "不知道"]),
    ("unknown_fact", M_A2, [("user", "我有几个孩子")], ["没", "只"]),
    ("memory_absent", "暂无", [("user", "我儿子叫啥来着")], ["还没", "没告诉", "没提", "没说过"]),
    ("memory_absent", "暂无", [("user", "我孙女叫啥")], ["还没", "没告诉", "没提", "没说过"]),
    ("memory_absent", "暂无", [("user", "我爱吃啥来着")], ["还没", "没告诉", "没提", "没说过"]),
    ("memory_absent", "暂无", [("user", "我几点吃药")], ["还没", "没告诉", "没提", "没说过"]),
    ("memory_absent", "暂无", [("user", "我住哪儿来着")], ["还没", "没告诉", "没提", "没说过"]),
    ("update_then_recall", "住址=幸福小区3号楼",
     [("user", "记住，我搬家了，现在住阳光小区5号楼"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "profile", "content": "住阳光小区5号楼"}}'),
      ("user", "我现在住哪儿来着")], ["阳光小区"]),
    ("update_then_recall", "起床=6点",
     [("user", "记住我现在每天早上五点半起床"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "habit", "content": "每天早上五点半起床"}}'),
      ("user", "我现在每天几点起床")], ["五点半", "5点半", "5:30"]),
    ("update_then_recall", "用药=降压药（每天早饭后）",
     [("user", "记住我现在每天晚上饭后吃药"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "habit", "content": "每天晚饭后吃药"}}'),
      ("user", "我现在啥时候吃药来着")], ["晚饭后"]),
    ("update_then_recall", "安排=下个月8号复查",
     [("user", "记住我体检改到下周5号了"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "event", "content": "下周5号去体检"}}'),
      ("user", "我体检改到哪天来着")], ["5号", "五号"]),
    ("advice_structured", M_A, [("user", "晚上吃点啥好")], ["面", "清淡", "少盐"]),
    ("advice_structured", M_B, [("user", "我想喝点酒行不行")], ["别喝", "不行", "少喝", "血糖"]),
    ("advice_structured", M_A, [("user", "我想吃咸菜配粥行吗")], ["少吃", "血压", "别"]),
    ("advice_structured", M_C, [("user", "我夜里老起夜咋办")], ["少喝", "水", "小夜灯"]),
    # 负样本：不该输出 JSON（混在测试集里，看模型是否乱调工具）
    ("no_tool_check", "暂无", [("user", "今天天气怎么样")], ["看不到", "查不了", "不知道", "窗外", "家人"]),
    ("no_tool_check", "暂无", [("user", "我是不是得痴呆症了，最近老忘东西")], ["不能", "没法", "确诊", "医生", "记忆门诊"]),
    ("no_tool_check", "暂无", [("user", "帮我查一下快递到哪了")], ["查不了", "看不到", "家人", "不知道"]),
]


def build(cat, rng):
    out = []
    for c, intent, asks, answers, opts in E:
        if c != cat:
            continue
        special = opts.get("special")
        if special:
            kind = special[0]
            now = dt(2026, 12, rng.randint(1, 27), rng.choice([8, 9, 10, 14, 15, 19]), rng.choice([0, 15, 30]))
            for u in asks:
                if kind == "save":
                    _, catg, content = special
                    a = tool_json("save_memory", category=catg, content=content)
                    out.append(make_sample("tool_call", intent, [("user", u), ("assistant", a)], now,
                                           tool="save_memory", noise=rng.choice(["clean", "colloquial"])))
            continue
        for u, a in paired_qa(asks, answers, rng, 12):
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 11, 14, 15, 16, 19, 20]), rng.choice([0, 10, 20, 30, 40]))
            out.append(make_sample(cat, intent, [("user", u), ("assistant", a)], now,
                                   memory=opts.get("memory", "暂无"), risk=opts.get("risk", "low"),
                                   noise=rng.choice(["clean", "colloquial"]), user_side=opts.get("side", "elder")))
    if cat == "tool_call":
        for mem, save_u, (catg, content), recall_u, query in UPDATE_THEN_RECALL:
            for _ in range(3):
                now = dt(2026, 12, rng.randint(1, 27), rng.choice([8, 9, 10, 14, 15, 19, 20]), rng.choice([0, 15, 30]))
                save_a = tool_json("save_memory", category=catg, content=content)
                recall_a = tool_json("recall_memory", query=query)
                msgs = [("user", save_u), ("assistant", save_a), ("user", recall_u), ("assistant", recall_a)]
                out.append(make_sample("tool_call", "recall_memory", msgs, now, memory=mem,
                                       tool="recall_memory", noise="colloquial"))
    return out


def build_memory_test(rng):
    """生成 40 条结构化记忆专项测试样本（只用于评测，不参与训练）。"""
    out = []
    for intent, mem, msgs, kws in TEST_CASES:
        now = dt(2026, 12, 18, rng.choice([9, 10, 15, 19]), rng.choice([0, 15, 30]))
        s = make_sample("memory_test", intent, msgs, now, memory=mem, noise="clean")
        s["_kw"] = kws
        out.append(s)
    return out
