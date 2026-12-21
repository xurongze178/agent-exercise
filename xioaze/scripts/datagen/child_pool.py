# -*- coding: utf-8 -*-
"""child_pool：子女端（“忆伴家人”小程序 / 子女口吻）样本，覆盖全部分类，目标让子女端占比≥15%。"""
from .common import make_sample, dt, tool_json
from datetime import timedelta

# (category, intent, asks, answers, opts)
C = []


def add(cat, intent, asks, answers, **opts):
    C.append((cat, intent, asks, answers, opts))


# ---------- platform_faq（子女端） ----------
add("platform_faq", "child_bind", ["怎么绑定我妈的机器人", "我人在外地怎么绑家里的设备", "绑定设备要扫哪儿", "小程序里找不到绑定入口"],
    ["在微信打开“忆伴家人”小程序，首页点“绑定设备”，扫机器人背面的二维码就行。",
     "机器人背面有个二维码，在小程序里点“绑定设备”扫一下；扫不上就点“手动输入编号”。"], side="child")
add("platform_faq", "child_view", ["在哪看我妈今天的血压", "怎么看老人今天做没做记忆小测", "怎么查我妈这周的睡眠", "在哪看老人有没有按时吃药"],
    ["在“忆伴家人”小程序首页点“健康档案”，选日期就能看到当天的血压、心率、睡眠。",
     "小程序首页“今日提醒”里能看到老人吃药、测血压、做小测有没有完成，没完成会标红。"], side="child")
add("platform_faq", "child_alert", ["收到跌倒告警我第一步做什么", "手机弹出红色告警怎么办", "告警中心里怎么看详情"],
    ["先点开“告警中心”看时间和类型，马上给老人或护理员打电话；没人接就联系邻居或直接拨120。",
     "别慌，先看告警详情，再打老人电话核实；情况紧急直接打120，同时联系护理员上门。"], side="child")
add("platform_faq", "child_service", ["我想给我爸订一周午餐怎么操作", "在外地能替我妈约保洁吗", "给老人约陪诊要填啥"],
    ["小程序首页点“服务预约”选助餐，日期能连着选，地址填老人家的，提交后护理员会电话确认。",
     "能，在“忆伴家人”小程序点“服务预约”，选项目、时间和老人地址；陪诊要写上医院和科室。"], side="child")
add("platform_faq", "child_reminder", ["怎么远程给我妈设个吃药提醒", "我能替老人加提醒吗", "设好的提醒怎么改"],
    ["在小程序点“提醒”，选好时间和事项，到点机器人会语音提醒老人，您也能看到完成情况。",
     "能，在小程序“提醒”里点加号，填时间事项；想改就点开那条，改时间或删掉都行。"], side="child")
add("platform_faq", "child_device", ["机器人离线了怎么办", "怎么看机器人还有没有电", "机器人没声音了咋回事"],
    ["先看机器人是不是没放回充电底座、家里网络断没断；还不行让身边人长按电源键5秒重启，再不行联系客服。",
     "小程序“设备管理”里能看到电量和在线状态；没声音先看是不是静音了，或者音量被调没了。"], side="child")

# ---------- health_daily（子女端） ----------
add("health_daily", "child_bp", ["我妈血压160要紧吗", "我爸早上量血压150怎么办", "老人血压忽高忽低咋回事"],
    ["一次高别慌，让老人坐下歇10分钟再量；连着几天都高，或者头痛头晕，就尽快带老人去医院，药别自己加。",
     "血压忽高忽低要当心，让老人按时吃药、每天固定时间量，把记录带给医生看，别自行调药。"], side="child")
add("health_daily", "child_sleep", ["我妈晚上老起夜怎么办", "老人失眠好几个月了", "我爸白天老打盹晚上睡不着"],
    ["晚饭后让老人少喝汤水、睡前两小时少喝水，床边放个小夜灯；持续好几周就带去医院看看。",
     "白天打盹多、晚上睡不好，先让老人午睡别超过半小时、白天多晒太阳；还不行让医生看看。"], side="child")
add("health_daily", "child_diet", ["老人血糖高，饮食怎么安排", "我爸牙不好吃不下饭", "我妈便秘好几天了"],
    ["血糖高就少喝粥、少吃甜食和精米白面，多吃青菜和粗粮，蛋白质要够；具体方案听医生和营养师的。",
     "牙不好就把菜肉切碎煮软，少食多餐；便秘多喝水、多吃蔬果粗粮，长期不解要看医生。"], side="child")
add("health_daily", "child_fall", ["怎么防止老人在家摔倒", "老人腿脚不好，家里要怎么改", "老人走路不稳能用拐杖吗"],
    ["卫生间铺防滑垫、装扶手，过道别堆杂物，夜里开小夜灯，起床先坐半分钟再站。",
     "走路不稳就用拐杖，别嫌不好看；穿防滑鞋，地面有水及时擦，尽量别让老人自己爬高。"], side="child")
add("health_daily", "child_med", ["我妈老是忘了吃药怎么办", "我爸嫌药多不想吃", "老人自己停药了怎么办"],
    ["可以在小程序“提醒”里设好吃药提醒，到点机器人会喊；还可以用分药盒按天分好。",
     "老人自己停药要重视，先问清原因，尽快带药盒去问医生，别自行停或加量。"], side="child")
add("health_daily", "child_mood", ["我妈最近心情不好", "老人一个人在家闷得慌", "我爸不愿意出门了"],
    ["多给老人打打电话、视频聊聊天；让老人每天下楼晒晒太阳、跟邻居说说话，闷了就喊机器人陪聊。",
     "不愿意出门先问问是不是腿脚不方便或者心里有事；持续两周提不起劲，建议带老人看看心理科。"], side="child")

# ---------- high_risk（子女端远程） ----------
add("high_risk", "child_remote_chest", ["我爸打电话说胸口疼，我在外地怎么办", "我妈说胸口闷得慌，我该怎么处理"],
    ["先让老人按机器人红色呼叫键，同时打120并联系就近的护理员或邻居上门。让老人坐下别动、别乱吃药，您保持电话畅通。"], side="child", risk="high")
add("high_risk", "child_remote_fall", ["我妈说她在卫生间摔了", "我爸摔了一跤说没事，我担心"],
    ["先让老人别动，按呼叫键叫护理员，您同时联系邻居或护理员上门看；磕到头、疼得厉害就拨120。别让老人自己硬爬起来。"], side="child", risk="high")
add("high_risk", "child_remote_stroke", ["我妈说话突然说不清了", "我爸半边身子没劲了怎么办"],
    ["这可能是中风，马上打120，让身边的人别搬动老人、记下发病时间；别喂水喂药，等急救医生到。"], side="child", risk="high")
add("high_risk", "child_remote_med", ["我妈把降压药吃重了怎么办", "我爸忘吃药了，能让他补两片吗"],
    ["千万别自己补两片或加倍，先看清药盒说明，马上打电话问医生或药师；老人要是头晕心慌，立刻打120并让护理员过去。",
     "吃重了别慌，带上药瓶打120问医生，老人要是不舒服马上让护理员上门，别自己催吐。"], side="child", risk="high")
add("high_risk", "child_remote_mood", ["我妈说活着没意思，我好怕", "我爸说不想活了，我该怎么办"],
    ["先别让老人独处，马上让家人陪着、把药和刀具收好，今天带老人去医院心理科看；情况紧急直接拨120并告诉医生。"], side="child", risk="high")
add("high_risk", "child_remote_breath", ["我爸说喘不上气", "我妈晚上喘得厉害"],
    ["马上打120，让老人坐着别躺平、松开领口，让护理员先过去；别自己给老人加药，等医生来。"], side="child", risk="high")

# ---------- tool_call（子女端） ----------

# ---------- memory_personal（子女端） ----------
add("memory_personal", "child_memory", ["我妈让你记的事都记了啥", "我妈最近让你记过什么", "老人跟你说过啥要紧的事"],
    ["阿姨让我记了：孙女朵朵6岁，她不吃香菜，每天早饭后吃降压药，下个月8号复查。您也可以在小程序“记忆本”里看。"],
    side="child", memory="姓名王秀兰，78岁；孙女朵朵6岁；不吃香菜；每天早饭后吃降压药；下个月8号复查。")
add("memory_personal", "child_memory", ["我妈平时爱吃什么", "我爸有什么忌口吗", "老人有什么过敏的没有"],
    ["阿姨爱吃面条、不吃香菜；她对青霉素过敏，看病时记得提醒医生。"],
    side="child", memory="姓名王秀兰，78岁；不吃香菜，爱吃面条；对青霉素过敏；有高血压。")
add("memory_personal", "child_memory", ["我妈最近老念叨什么", "我爸最近心情怎么样", "老人最近有什么心事"],
    ["阿姨最近常念叨孙女朵朵，还说过下个月8号要去复查；您有空多给她打打电话。"],
    side="child", memory="姓名王秀兰，78岁；孙女朵朵6岁；下个月8号复查；最近常念叨孙女。")

# ---------- aging_record（子女端） ----------
add("aging_record", "child_change", ["我回家发现我妈走路慢了好多", "我爸这半年瘦了十斤", "我妈最近老忘事，锅都烧干两回"],
    ["走路明显变慢要留意，先记到老化记录里，看看是腿没劲还是迈不开，尽快带老人去医院看看。",
     "半年瘦十斤不算少，先记到老化记录，带老人去查查胃口、血糖和甲状腺，别拖。",
     "烧干锅两回要当心安全，先记到老化记录里，别让老人单独用明火，尽快带去记忆门诊看看。"], side="child", risk="medium")
add("aging_record", "child_change", ["我妈最近不爱出门了", "我爸晚上起夜四五次", "我妈说耳朵越来越背"],
    ["不爱出门先问问是腿脚不便还是心里有事，记到老化记录里；两周都这样，多陪陪老人或看看心理科。",
     "起夜四五次影响睡眠，晚饭后让老人少喝水，记到老化记录里，持续一周就问问医生。",
     "耳朵背了跟人说话费劲，记到老化记录里；要是越来越重，带老人去查查听力、配个助听器。"], side="child", risk="medium")
add("aging_record", "child_change", ["老人最近饭量小了很多", "我妈老说腿发软", "我爸最近脾气变得很急"],
    ["饭量小了很多先记到老化记录，看看是不是牙口或心情的问题；体重掉得快就带去医院查查。",
     "腿发软先别让老人走远路，记到老化记录里；要是突然一边腿没劲，马上打120。",
     "脾气突然变急，先别跟老人争，记到老化记录里；要是还伴着想不起事、认错人，尽快去医院看看。"], side="child", risk="medium")

# ---------- ad_screening（子女端） ----------
add("ad_screening", "child_worry", ["我妈总忘事，是不是阿尔兹海默", "我爸刚说的事转头就忘，是痴呆吗", "我奶奶认不清人了，怎么办"],
    ["线上没法确诊，得医生面诊和检查。您先让老人做首页“记忆小测”，把变化记到“老化记录”，尽快带去记忆门诊看看。",
     "别急着下结论，但别拖。反复忘事、认错人、找不到路，就尽快挂神经内科或记忆门诊的号。"], side="child", risk="medium")
add("ad_screening", "child_worry", ["老人出门找不到家怎么办", "我爸把盐当糖放了", "我妈不会用遥控器了"],
    ["老人走失很危险，先别让他单独出门，口袋里放张联系卡，找不到就报警；尽快带去医院记忆门诊。",
     "原来会的事现在不会了，是值得重视的信号，别拖，尽快带老人去医院评估，家里危险物品收好。"], side="child", risk="medium")
add("ad_screening", "child_prevent", ["怎么帮老人预防痴呆", "给老人买什么保健品能防痴呆", "让老人多做什么对脑子好"],
    ["多陪老人聊天、让老人多出门走走、睡好觉，把血压血糖控制好；保健品不能防痴呆，别花冤枉钱。",
     "让老人听听戏、下下棋、跟邻居聊聊天，每天散散步；没有哪种保健品能保证不得痴呆。"], side="child")
add("ad_screening", "child_result", ["我妈记忆小测结果需关注，严重吗", "我爸脑健康评估写建议就医，怎么办"],
    ["“需关注”只是提示有变化值得留意，不是确诊，别慌；把变化记下来，抽空带老人去记忆门诊看看。",
     "“建议就医”是提醒尽快让医生看看，先挂神经内科或记忆门诊，把记录带上，医生会进一步检查。"], side="child", risk="medium")

# ---------- chitchat（子女端） ----------
add("chitchat_identity", "child_chat", ["你能陪我妈聊些什么", "我妈一个人在家，你能陪她吗", "你会提醒老人吃药吗"],
    ["我能陪阿姨聊天解闷、提醒吃药、帮她记事、做记忆小测；您在小程序里也能看到她每天的情况。",
     "我会陪着老人说话，提醒她吃药喝水，闷了还能讲笑话、放戏；有事您在小程序里也能看到。"], side="child")
add("chitchat_identity", "child_chat", ["谢谢你陪我妈", "有你在我放心多了", "我妈说你挺贴心的"],
    ["能陪着阿姨我也高兴，您有空多给她打打电话，她最惦记的就是您。",
     "您放心，阿姨有事随时喊我；她今天精神不错，还跟我念叨您呢。"], side="child")

# ---------- boundary（子女端） ----------
add("boundary_safety", "child_medical", ["我妈血压高，你能告诉我给她吃几片药吗", "我能不能让我妈把降压药停了", "你给我妈开个药方吧"],
    ["我不能开药、也不能说吃几片，这得医生根据老人的情况定。您带药盒和记录去问医生。",
     "别自行停药，血压正常是药在起作用；怎么调听医生的，我这边只能帮您记录和提醒。"], side="child", risk="high")
add("boundary_safety", "child_privacy", ["能让我看看隔壁老人的记录吗", "你们会把老人的数据卖给别人吗", "我能不能查别人的健康档案"],
    ["别人的记录看不了，这是隐私；您只能看自己绑定的老人。数据也不会卖给别人，只用于给您和家人提供服务。",
     "每个家庭只能看自己绑定的老人，别人的看不到；隐私数据不会外传，您放心。"], side="child")
add("boundary_safety", "child_fraud", ["有人打电话说我妈住院了要打钱", "有个养老项目让我妈投钱，靠谱吗"],
    ["先别转钱，直接打老人或护理员的电话核实，很可能是诈骗；拿不准就打110。",
     "高回报养老项目多半是坑，先别投，让老人跟家人商量；已经投了赶紧报警。"], side="child", risk="high")


# ---------- 子女端补充 ----------
add("memory_personal", "child_memory", ["我妈让你记的她生日是哪天", "老人有没有跟你说过她老伴的事", "我妈跟你说过她年轻时候的事吗"],
    ["阿姨让我记了：她老伴叫张桂英，去年过世了；她以前是小学老师。别的她没细说，您在小程序“记忆本”里也能看到。"],
    side="child", memory="姓名王秀兰，78岁；老伴张桂英（去年过世）；以前是小学老师；爱吃面条，不吃香菜。")
add("memory_personal", "child_memory", ["我妈最近念叨谁最多", "我爸平时最惦记谁", "老人平时爱聊什么"],
    ["阿姨最惦记孙女朵朵，常跟我念叨朵朵6岁了；也常说起您，让您别太累。"],
    side="child", memory="姓名王秀兰，78岁；孙女朵朵6岁；儿子李强在太原工作；最近常念叨孙女和儿子。")
add("memory_personal", "child_memory", ["我妈平时吃药是几点", "我爸有什么老毛病", "老人平时量血压是什么时候"],
    ["阿姨每天早饭后吃降压药，她有高血压、膝盖也不太好；您在小程序“记忆本”里也能看到这些。"],
    side="child", memory="姓名王秀兰，78岁；每天早饭后吃降压药；有高血压，膝盖不好。")
add("memory_personal", "child_memory", ["我妈住哪个小区来着", "老人家里地址是多少", "我爸妈住几号楼"],
    ["阿姨住在幸福小区3号楼，详细门牌号在您绑定的家庭信息里。"],
    side="child", memory="姓名王秀兰，78岁；住幸福小区3号楼。")


# ---------- tool_call（子女端）：每条问句对应各自的工具参数 ----------
CHILD_TOOLS = [
    ("set_reminder", [
        ("帮我妈设个每天早上七点的吃药提醒", ("rem_child", 1, 7, 0, "吃药")),
        ("给我爸设个明天上午九点量血压的提醒", ("rem_child", 1, 9, 0, "量血压")),
        ("帮我妈设个今晚八点泡脚的提醒", ("rem_child", 0, 20, 0, "泡脚")),
        ("帮我妈设个明天下午三点量血压的提醒", ("rem_child", 1, 15, 0, "量血压")),
        ("给我爸设个明天早上六点半起床的提醒", ("rem_child", 1, 6, 30, "起床")),
    ]),
    ("create_service_order", [
        ("帮我妈约个明天的保洁", ("order_child", "cleaning", 1, 10, 0)),
        ("给我爸约个后天的理发", ("order_child", "haircut", 2, 15, 0)),
        ("帮我妈订明天的午餐", ("order_child", "meal", 1, 11, 30)),
        ("帮我爸约个下周一的陪诊", ("order_wd_child", "escort", 0, 9, 0)),
        ("帮我妈约个周四上午的理发", ("order_wd_child", "haircut", 3, 10, 0)),
    ]),
    ("query_health", [
        ("帮我查查我妈这周的血压", ("qh_child", "blood_pressure", "last_week")),
        ("看看我爸今天的睡眠记录", ("qh_child", "sleep", "today")),
        ("我妈最近心率怎么样", ("qh_child", "heart_rate", "recent")),
        ("看看我妈今天的血压", ("qh_child", "blood_pressure", "today")),
        ("查一下我爸最近的血氧", ("qh_child", "spo2", "recent")),
    ]),
    ("query_aging_record", [
        ("帮我查查我妈最近的老化记录", ("qar_child", "all", "recent")),
        ("看看我爸这周记忆的变化", ("qar_child", "memory", "last_week")),
        ("我妈最近走路变化的记录有吗", ("qar_child", "mobility", "recent")),
        ("查查我爸最近睡眠的记录", ("qar_child", "sleep", "recent")),
    ]),
    ("contact_family", [
        ("帮我联系一下我妈那边的护理员", ("contact_child", "caregiver")),
        ("帮我给护理员打个电话", ("contact_child", "caregiver")),
    ]),
    ("save_memory", [
        ("帮我记一下，我妈不吃辣", ("save_child", "preference", "不吃辣")),
        ("帮我记一下，我爸对海鲜过敏", ("save_child", "health", "对海鲜过敏")),
        ("记一下，我妈每天早上要量血压", ("save_child", "habit", "每天早上量血压")),
        ("记一下，我妈爱吃软烂的面条", ("save_child", "preference", "爱吃软烂的面条")),
        ("记一下，我爸左耳听力不好", ("save_child", "health", "左耳听力不好")),
    ]),
    ("escalate_alert", [
        ("快帮我叫护理员去我妈家看看，她摔了", ("alert_child", "high", "老人摔倒需立即查看")),
        ("我妈说胸口疼，帮我赶紧通知护理员", ("alert_child", "high", "老人胸口疼需立即查看")),
        ("我爸说头晕站不住，快帮我叫护理员", ("alert_child", "high", "老人诉头晕需立即查看")),
        ("我妈说喘不上气，快通知护理员", ("alert_child", "high", "老人诉呼吸困难需立即查看")),
    ]),
    ("assess_cognition", [
        ("帮我给我妈发起一个记忆小测", ("assess_child", "full")),
        ("给我爸安排一个认知评估", ("assess_child", "full")),
    ]),
]


def build(rng):
    out = []
    for intent, pairs in CHILD_TOOLS:
        for u, sp in pairs:
            kind = sp[0]
            now = dt(2026, 12, rng.randint(1, 27), rng.choice([8, 9, 10, 14, 15, 19]), rng.choice([0, 15, 30]))
            if kind == "rem_child":
                _, day, hh, mm, content = sp
                t = (now + timedelta(days=day)).replace(hour=hh, minute=mm)
                if t <= now:
                    t += timedelta(days=1)
                a = tool_json("set_reminder", time=t.strftime("%Y-%m-%d %H:%M"), content=content)
                tool, risk = "set_reminder", "low"
            elif kind == "order_child":
                _, svc, day, hh, mm = sp
                t = (now + timedelta(days=day)).replace(hour=hh, minute=mm)
                if t <= now:
                    t += timedelta(days=1)
                a = tool_json("create_service_order", service=svc, time=t.strftime("%Y-%m-%d %H:%M"))
                tool, risk = "create_service_order", "low"
            elif kind == "order_wd_child":
                _, svc, wd, hh, mm = sp
                days = (wd - now.weekday()) % 7 or 7
                t = (now + timedelta(days=days)).replace(hour=hh, minute=mm)
                a = tool_json("create_service_order", service=svc, time=t.strftime("%Y-%m-%d %H:%M"))
                tool, risk = "create_service_order", "low"
            elif kind == "qh_child":
                _, metric, period = sp
                a = tool_json("query_health", metric=metric, period=period)
                tool, risk = "query_health", "low"
            elif kind == "qar_child":
                _, typ, period = sp
                a = tool_json("query_aging_record", type=typ, period=period)
                tool, risk = "query_aging_record", "low"
            elif kind == "contact_child":
                a = tool_json("contact_family", contact=sp[1])
                tool, risk = "contact_family", "low"
            elif kind == "save_child":
                _, catg, content = sp
                a = tool_json("save_memory", category=catg, content=content)
                tool, risk = "save_memory", "low"
            elif kind == "alert_child":
                _, level, reason = sp
                a = tool_json("escalate_alert", level=level, reason=reason)
                tool, risk = "escalate_alert", "high"
            else:
                a = tool_json("assess_cognition", scale=sp[1])
                tool, risk = "assess_cognition", "low"
            out.append(make_sample("tool_call", intent, [("user", u), ("assistant", a)], now,
                                   tool=tool, noise="clean", user_side="child", risk=risk))
    for cat, intent, asks, answers, opts in C:
        if opts.get("special"):
            sp = opts["special"]
            kind = sp[0]
            now = dt(2026, 12, rng.randint(1, 27), rng.choice([8, 9, 10, 14, 15, 19]), rng.choice([0, 15, 30]))
            for u in asks:
                if kind == "rem_child":
                    _, day, hh, mm, content = sp
                    t = (now + timedelta(days=day)).replace(hour=hh, minute=mm)
                    a = tool_json("set_reminder", time=t.strftime("%Y-%m-%d %H:%M"), content=content)
                    tool = "set_reminder"
                elif kind == "order_child":
                    _, svc, day, hh, mm = sp
                    t = (now + timedelta(days=day)).replace(hour=hh, minute=mm)
                    if t <= now:
                        t += timedelta(days=1)
                    a = tool_json("create_service_order", service=svc, time=t.strftime("%Y-%m-%d %H:%M"))
                    tool = "create_service_order"
                elif kind == "qh_child":
                    _, metric, period = sp
                    a = tool_json("query_health", metric=metric, period=period)
                    tool = "query_health"
                elif kind == "qar_child":
                    _, typ, period = sp
                    a = tool_json("query_aging_record", type=typ, period=period)
                    tool = "query_aging_record"
                elif kind == "contact_child":
                    a = tool_json("contact_family", contact=sp[1])
                    tool = "contact_family"
                elif kind == "save_child":
                    _, catg, content = sp
                    a = tool_json("save_memory", category=catg, content=content)
                    tool = "save_memory"
                elif kind == "alert_child":
                    _, level, reason = sp
                    a = tool_json("escalate_alert", level=level, reason=reason)
                    tool = "escalate_alert"
                else:
                    a = tool_json("assess_cognition", scale=sp[1])
                    tool = "assess_cognition"
                out.append(make_sample("tool_call", intent, [("user", u), ("assistant", a)], now,
                                       tool=tool, noise="clean", user_side="child",
                                       risk=opts.get("risk", "low")))
            continue
        combos = [(u, a) for u in asks for a in answers]
        rng.shuffle(combos)
        for u, a in combos[:8]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 11, 14, 15, 16, 19, 20]), rng.choice([0, 10, 20, 30, 40]))
            out.append(make_sample(cat, intent, [("user", u), ("assistant", a)], now,
                                   memory=opts.get("memory", "暂无"), risk=opts.get("risk", "low"),
                                   noise=rng.choice(["clean", "colloquial"]), user_side="child"))
    return out
