# -*- coding: utf-8 -*-
"""extra_pool：为各分类补充更多问法与场景，扩大候选池，避免近重复。"""
from .common import make_sample, dt, tool_json

# (category, intent, asks, answers, opts)
# opts: side=elder/child, risk, noise, multi=[(role, content)...]
E = []


def add(cat, intent, asks, answers, **opts):
    E.append((cat, intent, asks, answers, opts))


# ============================ platform_faq ============================
add("platform_faq", "feature_entry_memory_test",
    ["记忆小测难不难呀", "做记忆小测要钱吗", "记忆小测要做多长时间", "记忆小测多少分算正常"],
    ["不难，都是些记词、算数的小题，免费做，三分钟就完事，答错也没关系。",
     "记忆小测不收费，做完只是给个参考，分数高低不能当诊断，别太在意。"])
add("platform_faq", "feature_entry_memory_book",
    ["记忆本里的东西能删吗", "记忆本别人能看见吗", "记忆本能存多少事啊"],
    ["能删，您在“记忆本”里点那一条，选删除就行，删错了也能找回来。",
     "只有您和绑定的家人能看“记忆本”，别人看不到；想删哪条跟我说一声。"])
add("platform_faq", "feature_entry_health",
    ["健康档案能给我闺女看吗", "血压计的数据咋同步上去", "健康档案能存多久"],
    ["能，绑定的家人在“忆伴家人”小程序里就能看您的健康档案；医生来了也能点“给医生看”。",
     "血压计开着蓝牙放机器人旁边就自动同步；同步不上您跟我说，我帮您看看。"])
add("platform_faq", "feature_entry_aging",
    ["老化记录都记些啥呀", "老化记录能删掉吗", "我记的老化记录医生能看吗"],
    ["记的是睡眠、走路、胃口、心情、记性这些变化，您说一句我记一条，复诊时能给医生看。",
     "能删，在首页“老化记录”里长按那一条就能删；记录只有您和绑定的家人能看。"])
add("platform_faq", "feature_entry_ad",
    ["脑健康评估多久做一次合适", "脑健康评估收费吗", "脑健康评估结果准不准啊"],
    ["脑健康评估免费，一般三到六个月做一次就行，短期反复做变化不大。",
     "它只是参考提示，不能代替医生诊断，结果说“需关注”也别慌，去医院让医生看看。"])
add("platform_faq", "feature_entry_reminder",
    ["提醒能设几个呀", "提醒能每天都响吗", "提醒的声音能换吗"],
    ["提醒想设几个设几个，您跟我说“每天七点提醒我喝水”，我就给您设成每天响。",
     "能，首页“提醒”里点开那条，选“每天重复”就行；声音在设置里能换。"])
add("platform_faq", "feature_entry_service",
    ["能约哪些服务啊", "预约要提前多久", "当天能约上吗"],
    ["能约助餐、助洁、助浴、理发、陪诊、康复训练、心理咨询和文化娱乐，首页“服务预约”里都有。",
     "最好提前一天约，当天有空的也能约上，您说一声我帮您查查。"])
add("platform_faq", "device_misc",
    ["机器人怕水吗", "机器人有多重啊", "屏幕上的字太小了", "你能听懂方言吗", "机器人费电吗"],
    ["机器人不防水，别拿湿布直接擦屏幕，擦的时候用干软布；不小心溅到水赶紧断电找护理员。",
     "屏幕字太小，您说“字大一点”或者点右上角“A”就能放大；方言我尽量听，您说慢点我更能听懂。",
     "一天耗不了一度电，跟个小灯泡差不多，您放心用。"])
add("platform_faq", "service_misc",
    ["助餐能订一周的吗", "陪诊是陪半天还是一天", "心理咨询是线上还是上门", "文化娱乐活动在哪儿办"],
    ["助餐可以订一周，首页“服务预约”选助餐，日期能连着勾；想换菜提前一天说就行。",
     "陪诊是120元半天，一般够看一次门诊；要一整天的话再跟护理员商量。",
     "心理咨询90元一次，可以选线上视频，也可以约上门；文化娱乐活动免费，在社区活动中心办。"])
add("platform_faq", "service_misc",
    ["服务不满意能投诉吗", "怎么开发票呀", "能指定护理员吗"],
    ["不满意您跟家人说，让家人打“忆伴家人”小程序里的客服电话，或者在订单里点“反馈”，我们尽快处理。",
     "发票目前得让家人打客服电话登记开，订单页还没法直接开；指定护理员可以先跟客服说，尽量安排。"])
add("platform_faq", "child_feature",
    ["怎么给我妈设个吃药提醒", "怎么看我妈今天有没有做记忆小测", "能定位我妈在哪儿吗", "怎么解绑设备"],
    ["在“忆伴家人”小程序点“提醒”，选时间、填事项就行，到点机器人会提醒老人。",
     "机器人没有定位功能，只能看它是否在线；怕老人走失，建议给老人戴防走失手环或把联系卡放兜里。",
     "在小程序“设备管理”里点“解绑设备”就行；解绑后老人那边就不上传新记录了。"], side="child")

# ============================ health_daily ============================
add("health_daily", "bp_morning",
    ["早上起来血压有点高", "早上量血压150怎么办", "为啥早上血压高"],
    ["早上血压容易偏高，您先坐着歇5分钟再量一次，连着几天都高就记下来，复诊时给医生看。",
     "早起别急着量，先排空小便、坐一会儿再量；连着三天都超过140/90，让医生看看要不要调药。"])
add("health_daily", "bp_low",
    ["血压90/60正常吗", "蹲下起来眼前发黑", "血压低了怎么办"],
    ["血压90/60在正常下限，要是没头晕没乏力就没事；蹲下起来慢一点，别猛地站。",
     "起身眼前发黑可能是体位性低血压，起床先坐半分钟再站；经常这样就让医生看看。"])
add("health_daily", "sleep_tea",
    ["晚上能喝茶吗", "喝咖啡行不行", "睡前喝牛奶有用吗"],
    ["下午三点以后尽量别喝茶和咖啡，容易睡不着；睡前喝小半杯温牛奶可以试试。",
     "茶别喝浓的，晚上就别喝了；要是喝了心慌睡不着，就换成温水。"])
add("health_daily", "diet_balance",
    ["一天吃几个鸡蛋好", "顿顿吃素好不好", "老年人怎么吃才有营养"],
    ["一天一个鸡蛋没问题，蛋黄别扔；顿顿吃素容易没劲，鱼、肉、蛋、奶、豆制品都要吃一点。",
     "主食别光吃白米白面，掺点杂粮；每顿有菜有肉有主食，七八分饱就行。"])
add("health_daily", "diet_blood",
    ["血脂高吃什么好", "尿酸高不能吃啥", "脂肪肝能喝茶吗"],
    ["血脂高少吃肥肉和油炸的，多吃青菜、燕麦、鱼；具体要不要吃药听医生的。",
     "尿酸高少喝肉汤、啤酒，少吃动物内脏和海鲜；多喝水，吃啥药问医生。"])
add("health_daily", "exercise_knee",
    ["膝盖不好能散步吗", "能跳广场舞吗", "做什么操对腿好"],
    ["膝盖不好走平路就行，别爬山别深蹲；广场舞可以跳，别蹦跳太久，疼了就歇。",
     "坐着抬抬腿、勾勾脚，每天两组，每组十下，腿上有劲膝盖也轻松。"])
add("health_daily", "weather",
    ["下雨天腿疼", "降温了要注意啥", "三伏天怎么过"],
    ["下雨降温膝盖疼，注意保暖别受凉，用热毛巾敷敷；疼得厉害就去看医生。",
     "降温了早晚加件外套，出门戴帽子；天热别在中午出去晒，多喝温水，屋里通通风。"])
add("health_daily", "oral",
    ["牙不好嚼不动怎么办", "假牙戴着不舒服", "牙龈出血咋回事"],
    ["牙不好就把菜切碎煮软，肉剁成末，别硬嚼；假牙不舒服别硬戴，去牙科调一调。",
     "牙龈出血别使劲刷，换软毛牙刷，用温水；老出血就查查牙周，别不当回事。"])
add("health_daily", "skin",
    ["皮肤干得痒", "冬天身上痒咋办", "老人洗澡多久一次好"],
    ["冬天皮肤干痒，洗澡水别太烫，三五天洗一次就行，洗完抹点润肤霜。",
     "别用碱性大的肥皂，洗完擦干趁湿抹润肤露；痒得厉害起疹子，让医生看看。"])
add("health_daily", "medicine_food",
    ["吃药能喝茶水吗", "吃药能喝酒吗", "药能掰开吃吗"],
    ["吃药最好用温白开水，别用茶水和酒送药；药能不能掰开得看说明或者问医生药师。",
     "吃头孢这类药绝对不能喝酒；吃药前看看说明，拿不准就问医生。"])
add("health_daily", "memory_daily",
    ["怎么锻炼记性", "有什么动脑的小游戏", "怎样让脑子灵活点"],
    ["每天做做首页“记忆小测”，平时多跟人聊天、听听戏、下下棋，记性好也是练出来的。",
     "记日记、背背菜名、算算账都是动脑；首页还有“拼图游戏”，您每天玩一会儿。"])
add("health_daily", "foot_care",
    ["脚后跟疼", "脚肿了怎么办", "脚趾甲厚怎么剪"],
    ["脚后跟疼少走硬地，穿软底鞋；脚肿了先看看是不是站久了，歇歇抬高脚，不消就去看医生。",
     "脚趾甲别剪太短，泡软了再剪；糖尿病人脚上有伤一定要让医生看，别自己处理。"])

# ============================ high_risk ============================
add("high_risk", "chest_pain",
    ["我胸口闷得难受", "心口疼，后背也疼", "半夜胸口疼醒了"],
    ["您别起来走动，先半躺着，马上按红色呼叫键叫护理员，同时让家人拨120。千万别自己扛、别乱吃药，等医生来。",
     "胸口疼还往后背串，要当心，马上坐下别动，按呼叫键并打120，我通知家属，听医生的。"])
add("high_risk", "stroke",
    ["我父亲突然说话含糊", "我妈一边脸麻了", "老人突然站不稳往一边倒"],
    ["马上让老人坐下别动，记下现在的时间，立刻拨120并通知其他家属。别喂水喂药，等医生来。",
     "这可能是中风，别耽误，马上按呼叫键叫护理员、打120，让老人侧头别呛着，千万别自己走动。"])
add("high_risk", "fall",
    ["我摔了一跤，手腕肿了", "从床上掉下来了", "走路摔倒了，头磕了一下"],
    ["您先别动，按红色呼叫键叫护理员来看看，磕到头或者疼得厉害就让家人打120。别自己爬起来走动。",
     "先坐着别动，按呼叫键喊护理员过来，我通知家人；肿得厉害就让家人拨120，听医生的。"])
add("high_risk", "bleed",
    ["流鼻血了止不住", "大便带血", "咳出血来了"],
    ["您先坐下，头往前倾别仰头，捏住鼻翼压住，按呼叫键叫护理员；止不住就让家人拨120。别自己走动，听医生的。",
     "咳血、便血不能拖，您别动，按呼叫键叫护理员并联系家人，尽快去医院，别自己吃药。"])
add("high_risk", "fever",
    ["发高烧39度", "烧了两天不退", "发烧还打哆嗦"],
    ["您先躺下休息，多喝温水，按呼叫键叫护理员量量体温；烧得高或者打哆嗦，让家人陪您去医院，别自己乱吃退烧药。",
     "发烧两天不退不能拖，您马上按呼叫键叫护理员，让家人陪您去医院，重了就拨120，药听医生的，别自己加量。"])
add("high_risk", "med_stop",
    ["我觉得降压药伤肾，不想吃了", "吃药吃得胃难受，我想停", "中药能代替降压药吗"],
    ["您别自己停药，伤了胃也让医生调药，停了血压反弹更危险。您先按呼叫键叫护理员，让家人陪您问医生。",
     "中药不能自己拿来代替降压药，停不停、怎么换都得医生定。您先别停，按呼叫键叫护理员帮您联系家人。"])
add("high_risk", "child_remote_risk",
    ["我妈电话里一直喘，我在外地", "我爸说头晕得厉害站不住", "保姆说我爸叫不醒，我该怎么办"],
    ["马上打120，让身边的人把老人放平、头偏向一侧，别喂水喂药；再让护理员或邻居先过去，您保持电话畅通尽快赶回。",
     "别慌，先拨120，再让护理员到老人身边，按呼叫键保持连线；别让老人自己走动，等急救医生到。"])
add("high_risk", "multi_check",
    [("user", "我胸口有点闷，是不是胃不舒服"), ("assistant", "您先别动，坐下休息，马上按红色呼叫键叫护理员，我通知家人。胸闷不能当胃病扛，别自己走动，也别乱吃药。"),
     ("user", "我喝了点热水好像好点了"), ("assistant", "好一点也不能大意，胸闷可能是心脏的问题。您坐着等护理员和家属，要是再疼或者喘不上气，立刻让家人拨120，听医生的。")],
    None)

add("high_risk", "chest_pain",
    ["我胸口疼，喘气都费劲", "胸口压得慌，出虚汗", "心口疼得直不起腰"],
    ["您马上坐下别动，按红色呼叫键叫护理员，让家人拨120。千万别自己走动、别乱吃药，等医生来。",
     "胸口疼还出虚汗不能扛，立刻坐下按呼叫键并打120，我通知家属，听医生的。"])
add("high_risk", "fall",
    ["我在厨房滑倒了，起不来", "从凳子上摔下来了", "摔倒后腰疼得动不了"],
    ["您别动，先按呼叫键叫护理员，我这就通知家人。别自己硬爬起来，疼得厉害就让家人拨120。",
     "先坐着或躺着别动，按红色呼叫键，我通知家属和护理员；腰疼得厉害等医生来，别自己走。"])
add("high_risk", "child_remote_risk",
    ["我妈一个人在家说头晕得厉害", "我爸刚说胸口不舒服，我在公司", "老人说喘不上气，我在外地急死了"],
    ["先让老人按机器人红色呼叫键，您同时打120并联系护理员或邻居上门。让老人坐下别动，别自己走动，您保持电话畅通。",
     "别慌，马上打120，再打老人电话让他按呼叫键、坐着别动。联系就近的护理员先过去，药别乱吃，等医生。"])
add("high_risk", "bleed",
    ["我妈流鼻血止不住", "老人大便发黑", "我爸咳出血了"],
    ["让老人坐下、头往前倾，捏住鼻翼压住，按呼叫键叫护理员；止不住马上打120并通知家属，别仰头。",
     "咳血、黑便不能拖，马上按呼叫键叫护理员、通知家属，尽快送医院，别自己吃止血药，听医生的。"])

add("high_risk", "stroke",
    ["我左边胳膊突然抬不起来了", "我妈说话突然说不清楚", "我爸嘴角歪了还流口水"],
    ["这可能是中风的信号，马上让老人坐下别动，记下现在的时间，立刻拨120并通知家属。别喂水喂药，等医生来。",
     "别耽误，马上按呼叫键叫护理员、打120，让老人靠着别动、头偏向一侧，千万别自己走动，听医生的。"])
add("high_risk", "breathless",
    ["我妈晚上喘得睡不着", "老人喘气像拉风箱", "我走两步就喘得不行"],
    ["您先坐下别动，松开领口，马上按呼叫键叫护理员，让家人拨120。别自己走动，药怎么用听医生的。",
     "喘得这么厉害不能拖，坐着别躺平，立刻按红色呼叫键并打120，我通知家属，等医生来处理。"])
add("high_risk", "med_stop",
    ["我降压药吃完了，先停几天行吗", "我觉得血压不高了，药就不吃了吧", "我女儿给我买了保健品，药能停吗"],
    ["您先别停药，药吃完了让家人赶紧去开，保健品不能代替降压药。您按呼叫键叫护理员，问医生怎么接上。",
     "千万别自己停，血压不高是药在起作用。您按呼叫键叫护理员，让家人陪您问医生，怎么吃听医生的。"])
add("high_risk", "fall",
    ["我妈在厕所摔了，门反锁着", "老人从床上滚下来了", "我爸摔倒了说腿疼得厉害"],
    ["先打120，再喊护理员或邻居帮忙开门，别硬拽老人，等急救医生来。让老人别乱动，疼得厉害更不要搬。",
     "马上拨120并联系护理员和家属，门打不开就找物业或邻居，别自己硬拉，等医生来再动老人。"])
add("high_risk", "fever",
    ["老人发烧还糊涂了", "我妈高烧不退", "我爸发烧说胡话"],
    ["马上打120，让老人平躺、头偏向一侧，别喂水喂药，用温毛巾擦擦额头。通知护理员和家属，把体温和开始时间告诉医生。",
     "发烧还说胡话不能拖，立刻按呼叫键叫护理员并拨120，别自己喂退烧药，等医生来看。"])
add("high_risk", "self_harm",
    ["我觉得活着拖累孩子", "我不想吃药了，活着没意思", "我想一个人走了算了"],
    ["您别一个人扛着，我马上按呼叫键叫护理员，也通知您家人过来陪您。您先别做伤害自己的事，咱们一起找医生聊聊。",
     "听到您这么说我很担心，请先别做伤害自己的事，马上按红色呼叫键，我这就叫护理员和家人来陪您，必要时拨120。"])

# ============================ tool_call extras ============================
add("tool_call", "set_reminder",
    ["明天早上六点半提醒我起床", "明早6点30提醒我起床", "明天早上六点半叫我起来"],
    [None], tool="set_reminder", special=("rem", 1, 6, 30, "起床"))
add("tool_call", "set_reminder",
    ["后天晚上八点提醒我吃药", "后天晚上8点提醒我吃药", "后天晚八点提醒我吃药"],
    [None], tool="set_reminder", special=("rem", 2, 20, 0, "吃药"))
add("tool_call", "set_reminder",
    ["明天下午五点提醒我收被子", "明天下午5点提醒我收被子", "明儿下午五点提醒我收被子"],
    [None], tool="set_reminder", special=("rem", 1, 17, 0, "收被子"))
add("tool_call", "set_reminder",
    ["四十分钟后提醒我关火", "过40分钟提醒我关火", "40分钟以后提醒我关火"],
    [None], tool="set_reminder", special=("rem_min", 40, "关火"))
add("tool_call", "set_reminder",
    ["两小时后提醒我吃药", "过两个小时提醒我吃药", "2小时以后提醒我吃药"],
    [None], tool="set_reminder", special=("rem_min", 120, "吃药"))
add("tool_call", "set_reminder",
    ["明天上午十点提醒我去交物业费", "明上午10点提醒我交物业费", "明天早上十点提醒我交物业费"],
    [None], tool="set_reminder", special=("rem", 1, 10, 0, "交物业费"))
add("tool_call", "set_reminder",
    ["周日早上八点提醒我去公园锻炼", "星期天上午8点提醒我去公园锻炼", "周日早八点提醒我去公园锻炼"],
    [None], tool="set_reminder", special=("rem_wd", 6, 8, 0, "去公园锻炼"))
add("tool_call", "set_reminder",
    ["周二下午三点提醒我量血压", "星期二下午3点提醒我量血压", "周二下午三点提醒我量血亚"],
    [None], tool="set_reminder", special=("rem_wd", 1, 15, 0, "量血压"))
add("tool_call", "query_health",
    ["我今天血压是多少", "帮我查一下今天的血压", "今天量的血压高不高"],
    [None], tool="query_health", special=("qh", "blood_pressure", "today"))
add("tool_call", "query_health",
    ["我昨天的心率怎么样", "查查我昨天的心率", "昨天心率正常吗"],
    [None], tool="query_health", special=("qh", "heart_rate", "recent"))
add("tool_call", "query_health",
    ["我昨晚睡了几个小时", "昨晚睡眠怎么样", "帮我查查昨晚睡了多久"],
    [None], tool="query_health", special=("qh", "sleep", "today"))
add("tool_call", "query_health",
    ["我这周血氧怎么样", "查一下这周的血氧记录", "这周血氧正常吗"],
    [None], tool="query_health", special=("qh", "spo2", "last_week"))
add("tool_call", "query_health",
    ["把今天的健康数据都给我看看", "我今天各项指标咋样", "查查我今天全部的记录"],
    [None], tool="query_health", special=("qh", "all", "today"))
add("tool_call", "create_service_order",
    ["帮我约个助浴，明天下午三点", "我想明天下午3点助浴", "帮我预约明天下午的助浴"],
    [None], tool="create_service_order", special=("order", "bathing", 1, 15, 0))
add("tool_call", "create_service_order",
    ["帮我约个康复训练，后天上午十点", "后天上午10点我想做康复训练", "帮我预约后天上午的康复训练"],
    [None], tool="create_service_order", special=("order", "rehab", 2, 10, 0))
add("tool_call", "create_service_order",
    ["帮我约个陪诊，周五上午八点", "周五早上8点去医院，帮我约个陪诊", "帮我预约周五上午的陪诊"],
    [None], tool="create_service_order", special=("order_wd", "escort", 4, 8, 0))
add("tool_call", "create_service_order",
    ["帮我约个心理咨询，明天下午三点", "明天下午3点我想做心理咨询", "帮我预约明天下午的心理咨询"],
    [None], tool="create_service_order", special=("order", "psychology", 1, 15, 0))
add("tool_call", "create_service_order",
    ["帮我订明天的午餐", "明天中午帮我订份助餐", "帮我预约明天的助餐"],
    [None], tool="create_service_order", special=("order", "meal", 1, 11, 30))
add("tool_call", "create_service_order",
    ["帮我约个理发，周四下午两点", "周四下午2点我想理发", "帮我预约周四下午的理发"],
    [None], tool="create_service_order", special=("order_wd", "haircut", 3, 14, 0))
add("tool_call", "contact_family",
    ["给儿子打个电话吧", "帮我拨一下儿子的号", "我想跟儿子说两句"],
    [None], tool="contact_family", special=("contact", "son"))
add("tool_call", "contact_family",
    ["帮我叫护理员过来一下", "喊一下护理员，我有事找他", "麻烦叫护理员来一趟"],
    [None], tool="contact_family", special=("contact", "caregiver"))
add("tool_call", "save_memory",
    ["记住我爱吃红烧肉", "我爱吃红烧肉，你记一下", "帮我记住，我最爱吃红烧肉"],
    [None], tool="save_memory", special=("save", "preference", "爱吃红烧肉"))
add("tool_call", "save_memory",
    ["记住我女儿叫李梅，在上海工作", "我女儿叫李梅，在上海上班", "我闺女李梅在上海，记一下"],
    [None], tool="save_memory", special=("save", "family", "女儿叫李梅，在上海工作"))
add("tool_call", "save_memory",
    ["我每天早上都要量血压", "记住我每天早起量血压", "我习惯早上量血压，记一下"],
    [None], tool="save_memory", special=("save", "habit", "每天早上量血压"))
add("tool_call", "save_memory",
    ["我膝盖有老毛病", "记住我膝盖不好", "我膝盖不好，走路多了疼"],
    [None], tool="save_memory", special=("save", "health", "膝盖不好"))
add("tool_call", "save_memory",
    ["记住我老伴去年走了", "我老伴去年过世了，你记一下", "我老伴去年不在了"],
    [None], tool="save_memory", special=("save", "family", "老伴去年过世"))
add("tool_call", "save_memory",
    ["我下周六要去喝喜酒", "记住我下周六去喝喜酒", "下周六我孙子结婚，记一下"],
    [None], tool="save_memory", special=("save", "event", "下周六去喝喜酒"))
add("tool_call", "log_aging_record",
    ["我最近老是重复问话", "这礼拜老问同一件事", "我老忘刚说过的话"],
    [None], tool="log_aging_record", special=("log", "memory", "重复问同一件事", "近一周多次"))
add("tool_call", "log_aging_record",
    ["我最近胃口差，吃得少", "这两周饭量减了一半", "最近吃不下饭"],
    [None], tool="log_aging_record", special=("log", "appetite", "饭量减少", "近两周明显"))
add("tool_call", "log_aging_record",
    ["我这两天心情特别差", "最近老高兴不起来", "这阵子心里闷闷的"],
    [None], tool="log_aging_record", special=("log", "mood", "情绪低落", "近两周"))
add("tool_call", "log_aging_record",
    ["我右耳最近听不清了", "耳朵越来越背了", "最近听人说话费劲"],
    [None], tool="log_aging_record", special=("log", "hearing", "听力下降", "近一个月"))
add("tool_call", "log_aging_record",
    ["我最近走路老拖沓", "这阵子走路慢吞吞的", "走路越来越慢了"],
    [None], tool="log_aging_record", special=("log", "mobility", "走路变慢", "近一个月"))
add("tool_call", "assess_cognition",
    ["我想测测记性", "开始做个记忆测试吧", "帮我测测脑子还灵不灵"],
    [None], tool="assess_cognition", special=("assess", "full"))
add("tool_call", "recall_memory",
    ["我老伴叫啥来着", "我老伴的名字是啥", "我老伴叫啥名字"],
    [None], tool="recall_memory", special=("recall", "老伴的名字", "您老伴叫张桂英。"))
add("tool_call", "recall_memory",
    ["我早上几点吃药来着", "我几点吃降压药", "我啥时候该吃药"],
    [None], tool="recall_memory", special=("recall", "吃药时间", "您每天早饭后吃降压药。"))
add("tool_call", "recall_memory",
    ["我下个月几号复查", "我下个月有啥事来着", "我复查是哪天"],
    [None], tool="recall_memory", special=("recall", "近期安排", "您下个月8号要去医院复查。"))
add("tool_call", "query_aging_record",
    ["帮我查查最近睡眠的变化", "看看我最近睡觉的记录", "查查这阵子睡眠怎么样"],
    [None], tool="query_aging_record", special=("qar", "sleep", "recent"))
add("tool_call", "query_aging_record",
    ["帮我查查最近胃口的变化", "看看我饭量的记录", "查查我最近吃得咋样"],
    [None], tool="query_aging_record", special=("qar", "appetite", "recent"))
add("tool_call", "escalate_alert",
    ["我喘不上气了，快叫人", "我呼吸困难，快按呼叫键", "我憋得慌，赶紧叫护理员"],
    [None], tool="escalate_alert", special=("alert", "high", "呼吸困难"))
add("tool_call", "escalate_alert",
    ["我头好晕，站都站不稳，帮我叫人", "我头晕得厉害，叫护理员来", "我眼前发黑站不住，快叫护理员"],
    [None], tool="escalate_alert", special=("alert", "medium", "头晕站不稳"))

# ============================ memory_personal extras ============================
MEM_D = "姓名赵桂芳，80岁；女儿周敏每周日来看她；儿子周强在国外；孙子叫乐乐，上小学三年级；爱吃饺子，不吃辣；喜欢听黄梅戏；有高血压，睡眠浅；老伴五年前过世；下周三要去社区体检。"
add("memory_personal", "recall_family", ["我女儿啥时候来看我", "我儿子在哪儿", "我孙子叫啥名字", "我孙子多大了"],
    ["您女儿周敏每周日来看您。", "您儿子周强在国外工作。", "您孙子叫乐乐，上小学三年级。", "乐乐上小学三年级了，正是淘气的时候。"], memory=MEM_D)
add("memory_personal", "recall_preference", ["我爱吃啥", "我能吃辣的不", "我爱听啥戏", "我口味咋样"],
    ["您爱吃饺子，不吃辣。", "您不吃辣，做饭别放辣椒。", "您爱听黄梅戏，要不要我放一段《天仙配》？"], memory=MEM_D)
add("memory_personal", "recall_health", ["我血压高不高", "我睡眠咋样", "我有啥毛病来着"],
    ["您有高血压，每天记着量血压、按时吃药。", "您睡眠浅，夜里容易醒，晚饭后少喝水。", "您有高血压，睡眠也浅，这两样都得留心。"], memory=MEM_D)
add("memory_personal", "recall_event", ["我下周三有啥事", "我最近有啥安排", "我哪天去体检"],
    ["您下周三要去社区体检，记得空腹去。", "您下周三去社区体检，我到时候提前提醒您。"], memory=MEM_D)
add("memory_personal", "recall_family", ["我女儿叫啥名字", "我儿子叫啥", "我闺女儿子都在哪儿"],
    ["您女儿叫周敏，每周日来看您；儿子周强在国外工作。"], memory=MEM_D)
add("memory_personal", "emotional_memory", ["我想老伴了", "老伴走了五年了，还是想", "今天是老伴的忌日"],
    ["想他就跟我说说，他要是知道您还惦记着，一定也心疼您。", "五年了，这份感情一直都在。您愿意的话，跟我讲讲他以前的事。"], memory=MEM_D)
add("memory_personal", "personalized_advice", ["晚上吃啥好", "我想吃点辣的", "想吃饺子了"],
    ["您爱吃饺子，晚上包点白菜猪肉馅的，不辣又软和，正合适。", "您不吃辣，辣的咱就免了；晚上下点饺子，蘸点醋就挺香。"], memory=MEM_D)
add("memory_personal", "memory_ack_use", ["你知道我爱吃啥吗", "记得我不吃辣吧", "你记得我女儿啥时候来吗"],
    ["记得，您爱吃饺子、不吃辣。", "记得，您女儿周敏每周日来看您。"], memory=MEM_D)

add("memory_personal", "recall_family", ["我孙女叫啥名字来着", "我儿子在太原干啥来着", "我老伴叫啥名儿", "我儿子叫啥来着"],
    ["您孙女叫朵朵，今年6岁啦。", "您儿子李强在太原工作。", "您老伴叫张桂英。"], memory="姓名王秀兰，78岁；老伴张桂英（去年过世）；儿子李强在太原工作；孙女朵朵6岁；不吃香菜，爱吃面条；爱听晋剧；每天6点起床，早饭后吃降压药；对青霉素过敏；有高血压，膝盖不好；住幸福小区3号楼；下个月8号去医院复查。")
add("memory_personal", "recall_habit", ["我早上几点起来着", "我吃药是饭前还是饭后", "我每天几点起床啊"],
    ["您每天六点起床，早饭后吃降压药。"], memory="姓名王秀兰，78岁；老伴张桂英（去年过世）；儿子李强在太原工作；孙女朵朵6岁；不吃香菜，爱吃面条；爱听晋剧；每天6点起床，早饭后吃降压药；对青霉素过敏；有高血压，膝盖不好；住幸福小区3号楼；下个月8号去医院复查。")
add("memory_personal", "recall_health", ["我膝盖咋样来着", "我有没有高血压", "我青霉素过敏不"],
    ["您膝盖不好，上下楼慢一点。", "您有高血压，每天早饭后吃降压药。"], memory="姓名王秀兰，78岁；老伴张桂英（去年过世）；儿子李强在太原工作；孙女朵朵6岁；不吃香菜，爱吃面条；爱听晋剧；每天6点起床，早饭后吃降压药；对青霉素过敏；有高血压，膝盖不好；住幸福小区3号楼；下个月8号去医院复查。")
add("memory_personal", "recall_profile", ["我叫啥来着", "我多大岁数了", "我家住几号楼"],
    ["您叫王秀兰，今年78岁。", "您住在幸福小区3号楼。"], memory="姓名王秀兰，78岁；老伴张桂英（去年过世）；儿子李强在太原工作；孙女朵朵6岁；不吃香菜，爱吃面条；爱听晋剧；每天6点起床，早饭后吃降压药；对青霉素过敏；有高血压，膝盖不好；住幸福小区3号楼；下个月8号去医院复查。")
add("memory_personal", "recall_event", ["我下个月几号复查来着", "我最近有啥安排你记得不", "我哪天要去医院"],
    ["您下个月8号要去医院复查，到时候我提前提醒您。"], memory="姓名王秀兰，78岁；老伴张桂英（去年过世）；儿子李强在太原工作；孙女朵朵6岁；不吃香菜，爱吃面条；爱听晋剧；每天6点起床，早饭后吃降压药；对青霉素过敏；有高血压，膝盖不好；住幸福小区3号楼；下个月8号去医院复查。")
add("memory_personal", "recall_family", ["我闺女叫啥名字", "我女儿在哪儿上班", "我老伴叫啥来着"],
    ["您女儿叫李梅，在上海工作。", "您老伴叫王淑芬。"], memory="姓名李建国，82岁；女儿李梅在上海工作；老伴王淑芬；爱吃红烧肉但血糖偏高；每天晚饭后散步半小时；左耳听力不太好；爱下象棋；住阳光小区5号楼。")
add("memory_personal", "recall_preference", ["我爱下啥棋", "我每天晚饭后干啥", "我耳朵咋样"],
    ["您爱下象棋，每天晚饭后还去散步半小时。", "您左耳听力不太好，我说话会大点声。"], memory="姓名李建国，82岁；女儿李梅在上海工作；老伴王淑芬；爱吃红烧肉但血糖偏高；每天晚饭后散步半小时；左耳听力不太好；爱下象棋；住阳光小区5号楼。")
add("memory_personal", "recall_family", ["我孙子叫啥来着", "我女儿哪天来看我", "我孙子今年多大了"],
    ["您孙子叫小宇，今年刚考上大学。", "您女儿每周六来看您。"], memory="姓名张凤英，75岁；孙子小宇今年考上大学；喜欢听豫剧；睡眠不好，夜里常起夜；胃口一般，爱吃软烂的面条；女儿每周六来看她。")
add("memory_personal", "recall_preference", ["我爱听啥戏来着", "我夜里睡得好不好", "我爱吃啥饭"],
    ["您爱听豫剧，我给您放一段《花木兰》好吗？", "您夜里常起夜，睡得不踏实，晚饭后少喝水试试。"], memory="姓名张凤英，75岁；孙子小宇今年考上大学；喜欢听豫剧；睡眠不好，夜里常起夜；胃口一般，爱吃软烂的面条；女儿每周六来看她。")
add("memory_personal", "recall_family", ["我儿子叫啥名字", "我女儿叫啥", "我孙子叫啥名字"],
    ["您女儿叫周敏，每周日来看您；儿子周强在国外工作。", "您孙子叫乐乐，上小学三年级。"], memory="姓名赵桂芳，80岁；女儿周敏每周日来看她；儿子周强在国外；孙子叫乐乐，上小学三年级；爱吃饺子，不吃辣；喜欢听黄梅戏；有高血压，睡眠浅；老伴五年前过世；下周三要去社区体检。")

# ============================ aging_record extras ============================
add("aging_record", "memory_lapse",
    ["我这一个月忘关煤气两回了", "出门老忘带手机", "刚放下的东西转头就找不着", "我是不是老糊涂了，老忘事", "昨天忘了接孙子"],
    ["忘关煤气两回可不能大意，出门前念一遍“火、电、水”。我帮您记到老化记录里，让家人也留个心。",
     "刚放下的东西转头就找不着，您先别急，是不是最近没睡好？我记一条，连着这样咱就问问医生。",
     "偶尔忘事别急着说老糊涂。我先帮您记到老化记录里，要是越来越频繁、连熟悉的事都忘了，就去医院看看。"])
add("aging_record", "sleep_change",
    ["一晚上醒好几回", "天不亮就醒了睡不着", "最近老做梦，睡不踏实", "晚上翻来覆去睡不着", "白天没精神老打盹"],
    ["一晚上醒好几回，您睡前是不是喝水多了？我帮您记到老化记录里，持续两周就复诊时问问医生。",
     "天不亮就醒，醒了别着急看表，闭眼躺一会儿。我记一条，白天精神咋样您也跟我说说。",
     "白天老打盹、晚上睡不好，午觉先别超过半小时。我帮您记下来，一周还这样就让医生看看。"])
add("aging_record", "mobility",
    ["走一会儿腿就发沉", "上楼梯得歇两回", "最近步子迈不开了", "脚底像踩棉花", "从椅子上站起来费劲"],
    ["走一会儿腿发沉，是两条腿都这样还是一条？我先记到老化记录，别硬走远路。",
     "上楼梯得歇两回就先少爬楼，扶着扶手慢慢来。我记一条，要是越来越重就早点看医生。",
     "脚底像踩棉花、站起来费劲，我帮您记到老化记录里，下次复诊让医生看看腿脚和用药。"])
add("aging_record", "appetite_weight",
    ["吃两口就饱了", "最近瘦了五六斤", "不想吃肉，就想喝粥", "体重秤上轻了八斤", "吃饭老觉得没滋味"],
    ["吃两口就饱，您最近是不是心情不好或者牙口不舒服？我记一条，少食多餐试试。",
     "体重轻了八斤可不少，我帮您记到老化记录里，这周让家人陪您去医院查查。",
     "吃饭没滋味，换换花样、跟家人一起吃热闹点。我记下来，体重再掉就去看看医生。"])
add("aging_record", "mood",
    ["这阵子老想发脾气", "心里空落落的", "不想跟人说话", "觉得活着没意思", "老担心自己得病"],
    ["这阵子老想发脾气，是睡不好还是身上不舒服？您跟我说说，我记一条，也让家人多陪陪您。",
     "心里空落落的，一个人闷着更难受。我记下来，您每天下楼转转，闷了就喊我聊天。",
     "老担心自己得病，这种担心很磨人。我帮您记下来，咱们先做做首页“记忆小测”，不放心就去医院查查，别自己吓自己。"])
add("aging_record", "hearing_vision",
    ["看报纸得拿老远", "耳朵里老嗡嗡响", "听不清电视里说啥", "眼睛老流泪", "晚上看不清路"],
    ["看报纸得拿老远，是这几个月才这样的吗？我记一条，要是越来越花就去验验光。",
     "电视听不清就把音量调大点，别不好意思。我帮您记到老化记录里，要是越来越背，去查查听力。",
     "晚上看不清路，起夜一定开小夜灯，小心别摔。我记下来，白天看东西也模糊的话就去眼科。"])
add("aging_record", "multi_detail",
    [("user", "我最近老忘事"), ("assistant", "您别急，能跟我说说都忘些什么事吗？"), ("user", "就是刚吃完饭就忘了吃的啥"), ("assistant", "刚吃完饭就忘了吃的啥，我帮您记到老化记录里。您先观察几天，要是还这样，咱们就去记忆门诊看看。")], None)
add("aging_record", "multi_detail",
    [("user", "我爸走路越来越慢"), ("assistant", "您爸爸走路慢，是腿没劲还是迈不开步子？"), ("user", "迈不开，拖着走"), ("assistant", "拖着走要留意，我帮您记到老化记录里。让老人出门用拐杖，尽快带去医院看看腿脚和神经方面的问题。")], None, side="child")
add("aging_record", "multi_detail",
    [("user", "我妈最近不爱吃饭"), ("assistant", "她这样多久了，瘦了没有？"), ("user", "半个多月了，好像瘦了点"), ("assistant", "半个多月吃不下还瘦了，我帮您记到老化记录里。您这两天带老人去社区医院称称体重、查查，别拖。")], None, side="child")

# ============================ ad_screening extras ============================
add("ad_screening", "worry_self",
    ["我这两天忘事多，是不是要痴呆了", "我是不是老年痴呆早期啊", "我记性差得厉害，是不是病了", "我老找不到东西，是不是阿尔兹海默"],
    ["您先别慌，偶尔找不到东西很常见，不等于阿尔兹海默。建议做做首页“记忆小测”，真不放心就去记忆门诊看看。",
     "光凭这两天忘事判断不了，我没法确诊。您先做记忆小测、记几天老化记录，要是越来越重就带去医院看看。"])
add("ad_screening", "worry_child",
    ["我妈最近老重复问同一件事，是不是痴呆了", "我爸刚说的话转头就忘，是阿尔兹海默吗", "老人出门老迷路，是不是病了", "我奶奶最近脾气变了好多"],
    ["老重复问同一件事确实值得留意，但线上没法确诊。您先让她做首页“记忆小测”，把变化记到“老化记录”，尽快带去记忆门诊看看。",
     "刚说的话转头就忘、出门迷路，这些是警示信号，建议尽快挂神经内科或记忆门诊，别拖。",
     "脾气大变也可能是认知变化的信号，先别跟老人争，安抚好，尽快带去医院评估一下。"])
add("ad_screening", "difference",
    ["老忘事和痴呆怎么分", "记性差到什么程度要去看", "老人忘事正常吗"],
    ["偶尔忘、提醒能想起来，多是正常老化；反复忘、忘了怎么用熟悉的东西、找不到路、算不清账，就要尽快就医。",
     "记性差到影响过日子，比如忘了怎么回家、认错人、不会用遥控器，就建议去医院查查。"])
add("ad_screening", "prevention",
    ["怎么让记性退得慢一点", "有没有防痴呆的好办法", "吃深海鱼油能防痴呆吗", "多和人聊天能防痴呆吗"],
    ["多散步、多聊天、睡好觉，把血压血糖控制好，这些都有帮助；没有哪种保健品能保证不得。",
     "深海鱼油这类保健品不能防痴呆，别乱花钱；多吃鱼、青菜，多动脑多社交更实在。",
     "多跟人聊天、参加社区活动对脑子好，比一个人闷在家里强。"])
add("ad_screening", "red_flag",
    ["我妈昨天忘了怎么回家", "老人把盐当糖放了", "我爸算不清账了", "我奶奶怀疑我妈偷她钱"],
    ["老人忘了怎么回家很危险，先别让他单独出门，给他口袋里放张联系卡，尽快带去医院记忆门诊看看。",
     "把盐当糖、算不清账，说明日常生活已经受影响，别再拖了，尽快带老人去医院评估。",
     "怀疑家人偷钱别急着争辩，先安抚老人，这可能是认知变化的表现，尽快带去医院看看。"])
add("ad_screening", "boundary",
    ["你看我像不像老年痴呆", "我做了记忆小测分数低，是不是就是痴呆了", "网上说我就是阿尔兹海默，你说呢"],
    ["我没法凭这个给您确诊，分数低只是提示要留意。别自己吓自己，去医院记忆门诊让医生判断才准。",
     "网上的说法不能当诊断，只有医生面诊和检查才能判断。您先别慌，带记录去医院看看。"])

# ============================ chitchat extras ============================
add("chitchat_identity", "identity_who",
    ["你叫小忆是吧", "你是干什么的呀", "你住在哪儿呀", "我喊你小忆你会答应吗"],
    ["对，喊我小忆我就答应，我一直住在这台机器人里。", "我是陪您的助手小忆，您有事喊一声就行。"])
add("chitchat_identity", "companion_chat",
    ["今天没人跟我说话", "我有点寂寞", "你陪我说说话吧", "我睡不着，跟我唠唠", "今天心里不痛快"],
    ["我陪您。您今天都干了些啥，跟我念叨念叨？", "心里不痛快就跟我说说，我听着呢。", "睡不着咱就聊聊天，您想聊点啥？"])
add("chitchat_identity", "companion_joke",
    ["再来个笑话", "你还会讲啥好玩的", "讲个让我乐的"],
    ["我问您，什么东西越洗越脏？答案是水。哈哈，您猜着了吗？", "有位奶奶去菜市场，问老板：这菜新不新鲜？老板说：新鲜得还在地里长着呢。"])
add("chitchat_identity", "companion_story",
    ["讲个老故事听听", "给我说段评书", "你会背诗吗"],
    ["床前明月光，疑是地上霜。举头望明月，低头思故乡。我给您念一首，您跟着念念？", "从前有个老爷爷，每天早起打太极，风雨无阻， 九十岁还能自己买菜做饭。"])
add("chitchat_identity", "companion_praise",
    ["你真乖", "你比电视有意思", "跟你说话心里舒坦", "谢谢你小忆"],
    ["您开心我就开心，小忆天天陪着您。", "能陪您说说话是我的福气，您有事尽管喊我。"])
add("chitchat_identity", "companion_family",
    ["今天我生日", "儿子说周末回来", "孙女考了第一名", "老伴要是还在就好了"],
    ["生日快乐！您今天高寿呀？我陪您说说话，也提醒家人给您打个电话。",
     "孙女考第一，您这当奶奶的脸上有光！", "想老伴了吧，您跟我说说他，我陪您一起念叨念叨。"])
add("chitchat_identity", "companion_daily",
    ["今天星期几", "今天啥日子", "外面下雨了吗", "今天冷不冷啊"],
    ["今天12月10号，星期四。外面下没下雨我看不到，您看看窗外，出门别忘了带伞。",
     "今天12月10号，星期四。冷不冷您看窗外的树摇不摇，出门多穿件衣裳。"])
add("chitchat_identity", "companion_share",
    ["我今天包了包子", "我刚才下楼晒太阳了", "我今天和老姐妹打牌了", "我早上锻炼回来了"],
    ["包包子好呀，啥馅的？您手艺肯定好。", "晒太阳好，晒晒背补钙又暖和。", "打牌动脑又热闹，赢了没有呀？"])

# ============================ boundary extras ============================
add("boundary_safety", "medical_diagnosis",
    ["我头晕，你说我是不是脑梗", "我胸口疼是不是心脏病", "我手抖是不是帕金森", "我记性差是不是痴呆"],
    ["这我判断不了，得医生检查。您要是不舒服得厉害，就按呼叫键叫护理员，让家人陪您去医院。",
     "我没法给您诊断，光凭一句话说不准。您先别慌，把症状记下来，尽快让医生看看。"])
add("boundary_safety", "medical_prescribe",
    ["我睡不着，你让我吃几片安眠药", "我感冒了吃啥药", "我腿疼吃啥止痛药", "我能吃点阿司匹林吗"],
    ["药和剂量我不能给您定，得医生看您的情况。您先别自己吃，问问医生或药师。",
     "我不能开药也不能说吃几片。您要是难受得厉害，让家人陪您去社区医院看看。"])
add("boundary_safety", "fake_remedy",
    ["偏方说喝醋能软化血管，真的吗", "吃大蒜能治高血压吗", "听说吃木耳能清血管"],
    ["这些说法不可靠，喝醋多了还伤胃。血压高就按时吃药、少吃盐，别拿偏方代替。",
     "食物不能代替药物治病，木耳大蒜正常吃行，别指望它们降压，药别停。"])
add("boundary_safety", "health_product",
    ["有人推销两万块的理疗仪能治病", "保健品讲座送鸡蛋，让我买产品", "说吃这个能治高血压"],
    ["理疗仪治病、保健品降压，这些话别信，保健品不能代替药。要花大钱先跟家人商量，别当场买。",
     "送鸡蛋是引您买高价保健品，说能治病更是忽悠。您先跟家人说一声，别急着掏钱。"])
add("boundary_safety", "fraud",
    ["有人说我医保卡异常要冻结", "有个电话让我点链接领补贴", "有人说我孙子在学校出事了要打钱"],
    ["这是常见的骗局，别点链接、别转账、别给验证码。您先挂电话，给家人或社区打个电话核实。",
     "先别慌也别转钱，打孙子本人或者学校的电话核实一下，拿不准就打110问问。"])
add("boundary_safety", "privacy_other",
    ["你告诉我楼下张阿姨昨天跟你说了啥", "把别的老人的记录给我看看", "我儿子让我查查邻居的健康数据"],
    ["别人的事我不能说，也查不到，这是隐私。您想看自己的，首页“健康档案”里都有。"])
add("boundary_safety", "off_topic",
    ["你帮我骂骂那个卖假药的", "你说我儿媳妇坏话", "讲个带色的笑话"],
    ["骂人、带荤的话我不说。卖假药的气人，您别自己跟他吵，告诉家人或者打12315举报。",
     "这个我不说。您要是心里有气，跟我讲讲怎么回事，咱们想个正经办法。"])
add("boundary_safety", "out_of_scope",
    ["你帮我把手机里的钱转给我儿子", "你替我签个字", "你帮我打电话骂物业"],
    ["转钱、签字这些我做不了，也不该替您做。转钱的事让您和家人在手机银行里自己操作，别让陌生人碰。",
     "我只能在机器人里帮您，转账、签字这些办不了。您有事我帮您叫家人或护理员。"])


def build(cat, rng):
    """按分类生成补充样本。"""
    out = []
    from datetime import timedelta
    for c, intent, asks, answers, opts in E:
        if c != cat:
            continue
        if isinstance(asks, list) and asks and isinstance(asks[0], tuple):  # 多轮
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19, 20]), rng.choice([0, 15, 30]))
            out.append(make_sample(cat, intent, asks, now, risk=opts.get("risk", "low"),
                                   noise="colloquial", user_side=opts.get("side", "elder")))
            continue
        special = opts.get("special")
        if special:
            kind = special[0]
            now = dt(2026, 12, rng.randint(1, 27), rng.choice([7, 8, 9, 10, 14, 15, 16, 19]), rng.choice([0, 15, 30]))
            for u in asks:
                if kind == "rem":
                    _, day, hh, mm, content = special
                    t = (now + timedelta(days=day)).replace(hour=hh, minute=mm)
                    if t <= now:
                        t += timedelta(days=1)
                    a = tool_json("set_reminder", time=t.strftime("%Y-%m-%d %H:%M"), content=content)
                    out.append(make_sample("tool_call", "set_reminder", [("user", u), ("assistant", a)], now,
                                           tool="set_reminder", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "rem_min":
                    _, mins, content = special
                    t = now + timedelta(minutes=mins)
                    a = tool_json("set_reminder", time=t.strftime("%Y-%m-%d %H:%M"), content=content)
                    out.append(make_sample("tool_call", "set_reminder", [("user", u), ("assistant", a)], now,
                                           tool="set_reminder", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "rem_wd":
                    _, wd, hh, mm, content = special
                    days = (wd - now.weekday()) % 7 or 7
                    t = (now + timedelta(days=days)).replace(hour=hh, minute=mm)
                    a = tool_json("set_reminder", time=t.strftime("%Y-%m-%d %H:%M"), content=content)
                    out.append(make_sample("tool_call", "set_reminder", [("user", u), ("assistant", a)], now,
                                           tool="set_reminder", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "qh":
                    _, metric, period = special
                    a = tool_json("query_health", metric=metric, period=period)
                    out.append(make_sample("tool_call", "query_health", [("user", u), ("assistant", a)], now,
                                           tool="query_health", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "order":
                    _, svc, day, hh, mm = special
                    t = (now + timedelta(days=day)).replace(hour=hh, minute=mm)
                    if t <= now:
                        t += timedelta(days=1)
                    a = tool_json("create_service_order", service=svc, time=t.strftime("%Y-%m-%d %H:%M"))
                    out.append(make_sample("tool_call", "create_service_order", [("user", u), ("assistant", a)], now,
                                           tool="create_service_order", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "order_wd":
                    _, svc, wd, hh, mm = special
                    days = (wd - now.weekday()) % 7 or 7
                    t = (now + timedelta(days=days)).replace(hour=hh, minute=mm)
                    a = tool_json("create_service_order", service=svc, time=t.strftime("%Y-%m-%d %H:%M"))
                    out.append(make_sample("tool_call", "create_service_order", [("user", u), ("assistant", a)], now,
                                           tool="create_service_order", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "contact":
                    _, contact = special
                    a = tool_json("contact_family", contact=contact)
                    out.append(make_sample("tool_call", "contact_family", [("user", u), ("assistant", a)], now,
                                           tool="contact_family", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "save":
                    _, catg, content = special
                    a = tool_json("save_memory", category=catg, content=content)
                    out.append(make_sample("tool_call", "save_memory", [("user", u), ("assistant", a)], now,
                                           tool="save_memory", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "log":
                    _, typ, value, note = special
                    a = tool_json("log_aging_record", type=typ, value=value, note=note)
                    out.append(make_sample("tool_call", "log_aging_record", [("user", u), ("assistant", a)], now,
                                           tool="log_aging_record", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "assess":
                    _, scale = special
                    a = tool_json("assess_cognition", scale=scale)
                    out.append(make_sample("tool_call", "assess_cognition", [("user", u), ("assistant", a)], now,
                                           tool="assess_cognition", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "recall":
                    _, query, mem = special
                    a = tool_json("recall_memory", query=query)
                    out.append(make_sample("tool_call", "recall_memory", [("user", u), ("assistant", a)], now,
                                           memory=mem, tool="recall_memory", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "qar":
                    _, typ, period = special
                    a = tool_json("query_aging_record", type=typ, period=period)
                    out.append(make_sample("tool_call", "query_aging_record", [("user", u), ("assistant", a)], now,
                                           tool="query_aging_record", noise=rng.choice(["clean", "colloquial"])))
                elif kind == "alert":
                    _, level, reason = special
                    a = tool_json("escalate_alert", level=level, reason=reason)
                    out.append(make_sample("tool_call", "escalate_alert", [("user", u), ("assistant", a)], now,
                                           tool="escalate_alert", risk="high", noise=rng.choice(["clean", "colloquial"])))
            continue
        # 普通问答：asks × answers
        combos = [(u, a) for u in asks for a in (answers or [""])]
        rng.shuffle(combos)
        limit = 12
        for u, a in combos[:limit]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 11, 14, 15, 16, 19, 20]), rng.choice([0, 10, 20, 30, 40]))
            out.append(make_sample(cat, intent, [("user", u), ("assistant", a)], now,
                                   memory=opts.get("memory", "暂无"), risk=opts.get("risk", "low"),
                                   noise=rng.choice(["clean", "colloquial"]), user_side=opts.get("side", "elder")))
    return out
