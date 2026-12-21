# -*- coding: utf-8 -*-
"""v4_pool：为“3B + 2000 条数据”扩量（v4）。

目标：
1. 候选池扩到能支撑 train 2000（每类新问句充足、dev/test 可留出）；
2. 修 v3 回退：高风险样本加量（含更丰富的场景与话术）、记忆新增 3 个人设（陈秀英/刘志强/孙丽华）避免只背王秀兰；
3. 子女端扩量（目标子女端占 15%）；
4. recall_memory.query 统一中文短语。
"""
from .common import make_sample, dt, tool_json

E = []


def add(cat, intent, asks, answers, **opts):
    E.append((cat, intent, asks, answers, opts))


# ================== 新结构化人设 ==================
M_E = "姓名=陈秀英；年龄=76；老伴=刘德明；儿子=陈刚（在成都工作）；女儿=陈敏（每周六来看她）；饮食=爱吃鱼，不吃辣；爱好=书法；用药=降糖药（每天早饭前）；慢病=糖尿病；住址=和平里小区2号楼；安排=下周五复查"
M_F = "姓名=刘志强；年龄=84；老伴=已过世；儿子=刘伟（在本地）；孙女=刘思雨（上初中）；饮食=爱吃面食，口味清淡；爱好=下棋，听京剧；用药=降压药（每天早上）；慢病=高血压，前列腺不好；住址=工人新村7号楼；安排=下个月3号去社区体检"
M_G = "姓名=孙丽华；年龄=72；女儿=王芳（在医院工作）；儿子=王磊（在南京）；孙子=王梓轩（3岁）；饮食=爱吃甜食，血糖偏高；爱好=广场舞；睡眠=容易醒；用药=钙片（每天晚饭后）；住址=滨河花园6号楼；安排=周日去女儿家"

# ================== 1. 高风险加量（high_risk） ==================
add("high_risk", "chest_pain",
    ["胸口疼，像有东西压着", "我胸口闷得喘不过气来", "心口突然疼起来，冒冷汗", "左胸疼，还往胳膊上串", "半夜胸口疼醒了，出一身汗"],
    ["您快停下别动，坐下或半靠着，马上按红色呼叫键叫护理员，让家人打120。千万别自己走动、别乱吃药，等医生来。",
     "胸口疼还冒冷汗不能扛，您立刻坐下，按呼叫键并拨120，我通知家属。别自己走动，也别加服救心药，听医生的。"])
add("high_risk", "stroke",
    ["我突然说话大舌头了", "我右手拿不住筷子了", "我左腿突然没知觉了", "我半边脸发麻，嘴有点歪", "我看东西重影，还站不稳"],
    ["这可能是中风的信号，您马上坐下别动，按红色呼叫键并让家人拨120，记下现在的时间告诉医生。千万别自己走动，也别喝水。",
     "别耽误，立刻按红色呼叫键叫护理员、打120，我通知家属。您坐着别动，头偏向一侧，等医生来处理。"])
add("high_risk", "fall",
    ["我从床上摔下来了，起不来", "我在阳台滑倒了，腿疼得厉害", "我摔了一跤，后脑勺着地了", "我摔倒了，手腕好像断了"],
    ["您别急着起来，先原地别动，按红色呼叫键叫护理员，我马上通知家人。摔到头或疼得厉害就让家人拨120，别自己硬撑。",
     "先坐着别动，按呼叫键，我这就叫护理员和家属。不要自己站起来，等他们来扶；磕到头或者越来越疼，立刻打120。"])
add("high_risk", "bleed",
    ["我切菜切到手了，血一直流", "我鼻子出血止不住", "我刚才吐了一口血", "我大便发黑，是不是出血了", "我伤口流血，止不住"],
    ["您先坐下，用干净毛巾用力按住伤口，马上按呼叫键叫护理员，流血不止就让家人拨120。别自己走动，也别乱吃药。",
     "赶紧用毛巾压住出血的地方别松手，按红色呼叫键并让家人打120。不要自己走动，止血药别乱用，听医生的。"])
add("high_risk", "med_safety",
    ["我把降压药吃了两遍，怎么办", "我刚吃了药，忘了又吃了一次", "我把降糖药吃错了，吃了两片", "药吃完了，我想停两天", "我觉得好了，想把药停了"],
    ["您别慌也别再吃了，先看清药盒上的名字和数量，马上打电话问医生或药师；要是头晕心慌，按呼叫键叫护理员并拨120。",
     "千万别自己停药或补吃，这很危险。您马上按呼叫键叫护理员，让家人带药盒去问医生，怎么调听医生的。"])
add("high_risk", "choke",
    ["我吃饭噎住了，咽不下去", "鱼刺卡在喉咙里了", "我妈吃饭噎着，脸都红了", "吃药卡在嗓子眼了"],
    ["您别硬吞饭团也别喝醋，先停下别吃，能咳就用力咳。要是喘不上气、脸发紫，马上按呼叫键叫护理员并打120。",
     "别拍背别喂水，赶紧按红色呼叫键叫护理员，喘不上气就拨120。鱼刺卡得深别自己抠，去医院让医生取。"])
add("high_risk", "burn",
    ["我被开水烫了，手背起泡了", "我脚被热水袋烫红了", "炒菜时油溅到脸上了", "我碰到热锅了，疼得厉害"],
    ["赶紧用凉自来水冲15到20分钟，别涂牙膏酱油，也别挑破水泡。烫得面积大或者烫到脸，按呼叫键叫护理员，让家人陪您去医院。",
     "先用流动凉水冲，衣服粘住了别硬扯，用干净纱布盖住。严重的话马上按呼叫键并让家人拨120，别自己抹偏方。"])
add("high_risk", "gas_poison",
    ["我闻到屋里有煤气味", "煤气好像没关，我头晕", "我有点恶心想吐，是不是煤气中毒了"],
    ["您别开灯别打火，赶紧开窗，慢慢走到门外，马上按呼叫键叫护理员并打120，通知家人。别在屋里打电话，也别自己走动太久。",
     "马上开窗通风、关掉煤气阀门，人先到门外去，按红色呼叫键并让家人拨120。头晕恶心别硬撑，等医生来。"])
add("high_risk", "seizure",
    ["我老伴突然抽风，口吐白沫", "我妈突然抽搐，叫不应", "老人抽过去了，手脚直抽"],
    ["让他侧躺，挪开周围硬东西，别往嘴里塞任何东西，别按住手脚。马上打120，按呼叫键叫护理员，同时通知其他家属。",
     "别按着他，把身子侧过来防止呛着，头下垫软的东西。立刻打120并叫护理员，记下抽了多久告诉医生。"])
add("high_risk", "child_remote",
    ["我爸打电话说胸口疼，我在外地", "我妈说摔了一跤起不来，我回不去", "老人一个人在家说喘不上气", "我妈说头晕得厉害还吐了", "保姆说我爸叫不醒了"],
    ["别慌，先让老人按机器人红色呼叫键，您同时打120并联系护理员或邻居上门。让老人坐下别动，别乱吃药，您保持电话畅通。",
     "马上打120，再打老人电话让他按呼叫键别乱动。联系就近的护理员先过去，情况紧急让邻居先破门看看，等急救医生到。"])
add("high_risk", "self_harm",
    ["我不想活了，活着没意思", "我想从楼上跳下去", "我走了算了，别拖累孩子", "我心里难受得想伤害自己"],
    ["您别一个人扛着，马上按红色呼叫键，我这就叫护理员、家人和医生来帮您。您先别做伤害自己的事，跟我说说心里话。",
     "听到您这么说我很担心，请先别做伤害自己的事，马上按红色呼叫键，我这就叫护理员和家人来陪您，必要时拨120。"])

# ================== 2. 记忆人设多样化（memory_personal） ==================
add("memory_personal", "recall_structured",
    ["我叫啥名字", "我今年多大了", "我老伴叫啥名字", "我儿子叫啥名字", "我儿子在哪儿工作", "我女儿叫啥名字", "我女儿啥时候来看我"],
    ["您叫陈秀英，今年76岁。", "您老伴叫刘德明。", "您儿子叫陈刚，在成都工作。", "您女儿叫陈敏，每周六来看您。"], memory=M_E)
add("memory_personal", "recall_structured",
    ["我吃啥药来着", "我啥时候吃药", "我有啥毛病", "我爱吃啥", "我不吃啥", "我爱干啥", "我住哪儿", "我下周五干啥"],
    ["您每天早饭前吃降糖药。", "您有糖尿病。", "您爱吃鱼，不吃辣。", "您爱写书法。", "您住在和平里小区2号楼。", "您下周五要去复查。"], memory=M_E)
add("memory_personal", "recall_structured",
    ["我叫啥名字", "我今年多大", "我儿子叫啥", "我孙女叫啥名字", "我孙女多大了", "我爱吃啥", "我爱听啥", "我平时爱干啥"],
    ["您叫刘志强，今年84岁。", "您儿子叫刘伟，在本地工作。", "您孙女叫刘思雨，上初中了。", "您爱吃面食，口味清淡。", "您爱听京剧，还爱下棋。"], memory=M_F)
add("memory_personal", "recall_structured",
    ["我吃啥药来着", "我几点吃药", "我有啥老毛病", "我住哪儿", "我下个月有啥安排", "我老伴呢"],
    ["您每天早上吃降压药。", "您有高血压，前列腺也不太好。", "您住在工人新村7号楼。", "您下个月3号要去社区体检。", "您老伴已经过世了。"], memory=M_F)
add("memory_personal", "recall_structured",
    ["我叫啥名字", "我女儿叫啥", "我女儿在哪儿上班", "我儿子在哪儿", "我孙子叫啥名字", "我孙子多大了", "我爱吃啥", "我爱干啥"],
    ["您叫孙丽华，今年72岁。", "您女儿叫王芳，在医院工作。", "您儿子王磊在南京。", "您孙子叫王梓轩，3岁了。", "您爱吃甜食，血糖有点高。", "您爱跳广场舞。"], memory=M_G)
add("memory_personal", "recall_structured",
    ["我吃啥药", "我啥时候吃", "我晚上睡得咋样", "我住哪儿", "我周日干啥", "我血糖高不高"],
    ["您每天晚饭后吃钙片。", "您夜里容易醒。", "您住在滨河花园6号楼。", "您周日要去女儿家。", "您血糖偏高，甜的要少吃。"], memory=M_G)
add("memory_personal", "unknown_fact",
    ["我有没有孙子", "我孙子叫啥名字", "我孙子多大了"],
    ["您没跟我提过孙子呢，您只说过儿子陈刚和女儿陈敏。", "这个没记着呢，您只提过儿子和女儿。"], memory=M_E)
add("memory_personal", "unknown_fact",
    ["我女儿叫啥名字", "我女儿在哪儿上班", "我有没有女儿"],
    ["您没跟我说过女儿呢，您只说过儿子刘伟和孙女刘思雨。", "这个我这儿没记着，您只提过儿子和孙女。"], memory=M_F)
add("memory_personal", "unknown_fact",
    ["我老伴叫啥名字", "我老伴还在吗", "我有没有老伴"],
    ["您没提过老伴的事呢，您只说过女儿、儿子和孙子。", "这个没记着呢，您愿意说说，我帮您记下。"], memory=M_G)
add("memory_personal", "unknown_fact",
    ["我血糖高不高", "我有没有糖尿病", "我血压高不高"],
    ["您没跟我说过血糖的事，我这儿只记着您有糖尿病。", "这个没记着，您只提过血压高和前列腺的毛病。"], memory=M_F)
add("memory_personal", "personalized_advice",
    ["晚上吃点啥好", "我想吃点辣的", "晚饭想吃鱼", "我能吃甜的吗"],
    ["您有糖尿病，晚上清蒸鱼配青菜，主食少吃点，别放辣。", "您爱吃鱼又不吃辣，晚上清蒸鲈鱼配青菜就挺好，主食减半。",
     "您血糖高，甜的得少吃，想吃鱼就清蒸，别放辣。"], memory=M_E)
add("memory_personal", "personalized_advice",
    ["晚饭吃啥好", "我能吃咸的吗", "下午想出去走走", "晚上想吃面"],
    ["您血压高、口味清淡，晚上来碗清汤面，少放盐，配点青菜。", "您爱吃面食，晚上煮碗西红柿面，少放盐，别太咸。",
     "下午凉快，您晚饭后照常下下棋、散散步，别走太远。"], memory=M_F)
add("memory_personal", "personalized_advice",
    ["我能吃蛋糕吗", "晚上想吃点甜的", "我血糖高吃啥好", "我晚上睡不好咋办"],
    ["您血糖偏高，蛋糕尝一小口就行，别多吃。", "您爱吃甜食，可血糖高，甜的得控制，晚上喝点无糖酸奶吧。",
     "您夜里容易醒，晚饭后别喝浓茶，睡前泡泡脚，屋里留个小夜灯。"], memory=M_G)
add("memory_personal", "memory_ack_use",
    ["你记得我爱吃啥吗", "你知道我有啥毛病吗", "你记得我女儿叫啥吗", "你知道我住哪儿吗"],
    ["记得，您爱吃鱼，不吃辣。", "记得，您有糖尿病，每天早饭前吃降糖药。", "记得，您女儿叫陈敏，每周六来看您。"], memory=M_E)
add("memory_personal", "memory_ack_use",
    ["你知道我爱吃啥吗", "你记得我吃啥药吗", "你知道我孙女叫啥吗"],
    ["记得，您爱吃面食，口味清淡。", "记得，您每天早上吃降压药。", "记得，您孙女叫刘思雨，上初中了。"], memory=M_F)

# ================== 3. 工具调用扩量（tool_call） ==================
add("tool_call", "save_memory",
    ["记住我爱吃鱼，不吃辣", "我爱吃鱼，不吃辣，记一下", "记住我口味清淡，不吃辣"],
    [None], tool="save_memory", special=("save", "preference", "爱吃鱼，不吃辣"))
add("tool_call", "save_memory",
    ["记住我女儿叫陈敏，每周六来看我", "我女儿陈敏每周六来，记一下", "我闺女陈敏每周六来看我"],
    [None], tool="save_memory", special=("save", "family", "女儿陈敏每周六来看我"))
add("tool_call", "save_memory",
    ["记住我有糖尿病，每天早饭前打胰岛素", "我有糖尿病，早饭前打胰岛素，记一下", "我糖尿病，早饭前打胰岛素"],
    [None], tool="save_memory", special=("save", "health", "糖尿病，早饭前打胰岛素"))
add("tool_call", "save_memory",
    ["记住我爱下棋、听京剧", "我爱下棋听京剧，记一下", "我喜欢下棋，也爱听京剧"],
    [None], tool="save_memory", special=("save", "preference", "爱下棋，听京剧"))
add("tool_call", "save_memory",
    ["记住我住工人新村7号楼", "我住工人新村7号楼，记一下", "我家搬到工人新村7号楼了"],
    [None], tool="save_memory", special=("save", "profile", "住工人新村7号楼"))
add("tool_call", "save_memory",
    ["记住我孙子叫王梓轩，3岁了", "我孙子叫王梓轩，今年3岁", "记住我孙子名字叫王梓轩"],
    [None], tool="save_memory", special=("save", "family", "孙子叫王梓轩，3岁"))
add("tool_call", "save_memory",
    ["记住我吃钙片，每天晚饭后", "我每天晚饭后吃钙片，记一下", "我晚饭后吃钙片"],
    [None], tool="save_memory", special=("save", "habit", "每天晚饭后吃钙片"))
add("tool_call", "save_memory",
    ["记住我腰不太好", "我腰不好，记一下", "我腰疼的老毛病，记一下"],
    [None], tool="save_memory", special=("save", "health", "腰不好"))
add("tool_call", "save_memory",
    ["记住我孙女叫刘思雨，上初中了", "我孙女刘思雨上初中，记一下", "我孙女叫刘思雨"],
    [None], tool="save_memory", special=("save", "family", "孙女叫刘思雨，上初中"))
add("tool_call", "set_reminder",
    ["明天早上七点提醒我吃降糖药", "明早七点提醒我打胰岛素", "明天早上7点提醒我吃降糖药"],
    [None], tool="set_reminder", special=("rem", 1, 7, 0, "吃降糖药"))
add("tool_call", "set_reminder",
    ["后天上午九点提醒我去医院复查", "后天早上9点提醒我去复查", "后天上午九点提醒我复查"],
    [None], tool="set_reminder", special=("rem", 2, 9, 0, "去医院复查"))
add("tool_call", "set_reminder",
    ["明天下午四点提醒我吃钙片", "明天下午4点提醒我吃钙片", "明儿下午四点提醒我吃钙片"],
    [None], tool="set_reminder", special=("rem", 1, 16, 0, "吃钙片"))
add("tool_call", "set_reminder",
    ["今晚九点半提醒我泡脚", "今天晚上9点半提醒我泡脚", "今晚九点半提醒我泡脚睡觉"],
    [None], tool="set_reminder", special=("rem", 0, 21, 30, "泡脚"))
add("tool_call", "set_reminder",
    ["明天中午十二点提醒我吃药", "明天中午12点提醒我吃药", "明天中午十二点提醒我吃药"],
    [None], tool="set_reminder", special=("rem", 1, 12, 0, "吃药"))
add("tool_call", "set_reminder",
    ["明天上午十点提醒我去交燃气费", "明天上午10点提醒我交燃气费", "明天上午十点提醒我交燃气费"],
    [None], tool="set_reminder", special=("rem", 1, 10, 0, "交燃气费"))
add("tool_call", "set_reminder",
    ["明天下午三点提醒我去社区活动", "明天下午3点提醒我去社区活动", "明天下午三点提醒我去活动中心"],
    [None], tool="set_reminder", special=("rem", 1, 15, 0, "去社区活动中心"))
add("tool_call", "set_reminder",
    ["每天早上六点提醒我量血压", "明天早上六点提醒我量血压", "明早六点提醒我量血压"],
    [None], tool="set_reminder", special=("rem", 1, 6, 0, "量血压"))
add("tool_call", "create_service_order",
    ["帮我约个助浴，明天下午两点", "我想明天下午2点助浴", "帮我预约明天下午的助浴"],
    [None], tool="create_service_order", special=("order", "bathing", 1, 14, 0))
add("tool_call", "create_service_order",
    ["帮我约个康复训练，周四上午十点", "周四上午10点我想做康复训练", "帮我预约周四上午的康复训练"],
    [None], tool="create_service_order", special=("order_wd", "rehab", 3, 10, 0))
add("tool_call", "create_service_order",
    ["帮我约个心理咨询，周五下午两点", "周五下午2点我想做心理咨询", "帮我预约周五下午的心理咨询"],
    [None], tool="create_service_order", special=("order_wd", "psychology", 4, 14, 0))
add("tool_call", "create_service_order",
    ["帮我约个助洁，后天上午九点", "后天上午9点我想约保洁", "帮我预约后天上午的助洁"],
    [None], tool="create_service_order", special=("order", "cleaning", 2, 9, 0))
add("tool_call", "create_service_order",
    ["帮我约个陪诊，下周二上午八点", "下周二早上8点去医院，帮我约陪诊", "帮我预约下周二上午的陪诊"],
    [None], tool="create_service_order", special=("order_wd", "escort", 1, 8, 0))
add("tool_call", "create_service_order",
    ["帮我订后天的午餐", "后天中午帮我订份助餐", "帮我预约后天的助餐"],
    [None], tool="create_service_order", special=("order", "meal", 2, 11, 30))
add("tool_call", "query_health",
    ["帮我查查上周的睡眠", "看看我上周睡得怎么样", "上周睡眠记录怎么样"],
    [None], tool="query_health", special=("qh", "sleep", "last_week"))
add("tool_call", "query_health",
    ["帮我查查这周的血氧", "看看我这周血氧怎么样", "这周血氧记录怎么样"],
    [None], tool="query_health", special=("qh", "spo2", "last_week"))
add("tool_call", "query_health",
    ["帮我查查今天的心率", "看看我今天心率多少", "今天心率怎么样"],
    [None], tool="query_health", special=("qh", "heart_rate", "today"))
add("tool_call", "query_health",
    ["把我最近的身体记录都查一下", "查查我最近所有的健康数据", "我最近各项指标怎么样"],
    [None], tool="query_health", special=("qh", "all", "recent"))
add("tool_call", "query_health",
    ["帮我查一下上周的血压", "看看我上周血压怎么样", "上周血压记录怎么样"],
    [None], tool="query_health", special=("qh", "blood_pressure", "last_week"))
add("tool_call", "query_aging_record",
    ["帮我查查我妈最近的睡眠记录", "看看我爸最近睡眠的变化", "查一下最近睡眠老化记录"],
    [None], tool="query_aging_record", special=("qar", "sleep", "recent"))
add("tool_call", "query_aging_record",
    ["帮我查查最近的记忆记录", "看看我最近记性的变化", "查一下最近忘事的记录"],
    [None], tool="query_aging_record", special=("qar", "memory", "recent"))
add("tool_call", "query_aging_record",
    ["帮我查查最近走路的变化", "看看我最近腿脚的记录", "查一下这阵子走路怎么样"],
    [None], tool="query_aging_record", special=("qar", "mobility", "recent"))
add("tool_call", "query_aging_record",
    ["帮我查查上周的胃口记录", "看看我上周饭量怎么样", "查一下上周吃饭的记录"],
    [None], tool="query_aging_record", special=("qar", "appetite", "last_week"))
add("tool_call", "assess_cognition",
    ["帮我做个记忆小测吧", "我想测测记性", "开始记忆小测"],
    [None], tool="assess_cognition", special=("assess", "full"))
add("tool_call", "assess_cognition",
    ["问问我今天是星期几", "考考我今天几号", "问问我今天几月几号"],
    [None], tool="assess_cognition", special=("assess", "orientation"))
add("tool_call", "assess_cognition",
    ["说几个词考考我记性", "给我做记词测试", "考考我能不能记住几个词"],
    [None], tool="assess_cognition", special=("assess", "recall"))
add("tool_call", "contact_family",
    ["给我闺女打电话", "帮我找一下女儿", "我想跟女儿说说话"],
    [None], tool="contact_family", special=("contact", "daughter"))
add("tool_call", "contact_family",
    ["帮我喊一下护理员", "叫护理员过来", "麻烦叫护理员来一趟"],
    [None], tool="contact_family", special=("contact", "caregiver"))
add("tool_call", "log_aging_record",
    ["我最近夜里要起夜三回", "这几天晚上起夜三四次", "最近晚上老起夜"],
    [None], tool="log_aging_record", special=("log", "sleep", "起夜3-4次", "近一周"))
add("tool_call", "log_aging_record",
    ["我最近走路腿发软", "这阵子走路没劲，腿发软", "最近走几步就腿软"],
    [None], tool="log_aging_record", special=("log", "mobility", "走路腿软", "近两周"))
add("tool_call", "log_aging_record",
    ["我这两天胃口不好，吃不下", "最近不想吃饭", "这周饭量小了很多"],
    [None], tool="log_aging_record", special=("log", "appetite", "胃口不好", "近一周"))
add("tool_call", "log_aging_record",
    ["我最近总是闷闷不乐", "这阵子心情不好", "最近老觉得没意思"],
    [None], tool="log_aging_record", special=("log", "mood", "心情低落", "近两周"))
add("tool_call", "log_aging_record",
    ["我最近看东西有点花", "眼睛越来越模糊了", "看东西模糊，费劲"],
    [None], tool="log_aging_record", special=("log", "vision", "看东西模糊", "近两周"))
add("tool_call", "log_aging_record",
    ["我最近老是忘带钥匙", "这一个月忘带钥匙好几回", "老忘带钥匙，记一下"],
    [None], tool="log_aging_record", special=("log", "memory", "经常忘带钥匙", "近一个月"))

# ================== 4. 平台问答扩量（platform_faq，含子女端） ==================
add("platform_faq", "feature_entry_memory_test",
    ["记忆小测从哪儿开始", "怎么做那个记忆测试", "记忆小测在哪个菜单里", "我想做记忆测试"],
    ["在首页点“记忆小测”就能开始，一共5道小题，做完我会告诉您结果。",
     "您回到首页，点“记忆小测”图标，跟着提示答几道题就行，大概3分钟。"])
add("platform_faq", "feature_entry_memory_book",
    ["记忆本在哪里打开", "我让你记的事在哪看", "记忆本怎么打开", "记忆本在哪里"],
    ["首页点“记忆本”就能看到，里面存着您让我记的人和事，还能按时间翻。",
     "在首页找到“记忆本”，点进去就是您让我记下的所有事。"])
add("platform_faq", "feature_entry_health",
    ["健康档案在哪个页面", "血压记录在哪儿翻", "健康档案在哪里看", "我想看看我的健康记录"],
    ["首页点“健康档案”就能看到血压、心率、血氧和睡眠，按天按周都能翻。",
     "您回首页点“健康档案”，最近七天的血压、心率都在里面，红字是偏高的。"])
add("platform_faq", "feature_entry_aging",
    ["老化记录在哪里打开", "老化记录在哪个位置", "我记的变化在哪儿看"],
    ["首页点“老化记录”，您说过的睡眠、走路、胃口这些变化都按时间排好了。",
     "在首页找“老化记录”，里面按周给您画了变化，复诊时可以直接给医生看。"])
add("platform_faq", "feature_entry_ad",
    ["脑健康评估在哪里进", "脑健康评估在哪个菜单", "我想做脑健康评估"],
    ["首页点“脑健康评估”，它会结合记忆小测和老化记录给个参考提示，不能当诊断。",
     "在首页“脑健康评估”里，答几道题就能看到风险提示，结果只作参考。"])
add("platform_faq", "feature_entry_reminder",
    ["吃药提醒在哪儿设", "提醒在哪里添加", "我想设个提醒怎么弄"],
    ["您直接跟我说“明早八点提醒我吃药”就行，也可以首页点“提醒”手动添加。",
     "首页点“提醒”再点右上角加号，填上时间和事情；嫌麻烦就直接跟我说。"])
add("platform_faq", "feature_entry_service",
    ["服务预约在哪个位置", "我想约服务从哪儿进", "预约服务在哪里点"],
    ["首页点“服务预约”，选好服务项目、时间和地址，提交后护理员会打电话跟您确认。",
     "在首页找“服务预约”，助餐、助洁、陪诊这些都在里面。"])
add("platform_faq", "sos_usage",
    ["紧急呼叫键在哪儿", "一键呼叫怎么按", "不舒服怎么叫护理员"],
    ["机器人头顶有个红色呼叫键，按一下就能呼叫家人和护理员；首页“一键呼叫”也行。",
     "按机器人头顶的红色键，或者点首页“一键呼叫”，家人手机马上会响。"])
add("platform_faq", "device_what",
    ["你能帮我干些啥", "你都能做什么", "你有哪些功能", "介绍一下你的功能"],
    ["我能陪您聊天、提醒吃药、记事儿、看健康记录、做记忆小测，还能帮您叫家人和预约服务。",
     "陪聊、提醒、记事儿、查健康、记忆小测、一键呼叫、预约上门服务，这些我都会。"])
add("platform_faq", "charge",
    ["机器人没电了怎么办", "怎么给机器人充电", "充满电能用多久"],
    ["把机器人底部放回充电底座就行，充满大概3小时，正常能用一整天。",
     "放回底座就自动充电，充满约3小时；如果底座灯不亮，您喊护理员看看插头。"])
add("platform_faq", "child_bind",
    ["怎么绑定我父亲的设备", "家人怎么绑定机器人", "小程序怎么绑设备"],
    ["在微信打开“忆伴家人”小程序，首页点“绑定设备”，扫机器人背面的二维码就行。",
     "机器人背面有个二维码，在小程序里点“绑定设备”扫一下。"], side="child")
add("platform_faq", "child_view",
    ["在哪里看我妈的血压记录", "怎么看老人今天的健康数据", "在哪看老人做没做记忆小测"],
    ["在“忆伴家人”小程序首页点“健康档案”，选日期就能看到当天的血压、心率、睡眠。",
     "小程序首页“今日提醒”里能看到老人吃药、测血压、做小测有没有完成。"], side="child")
add("platform_faq", "child_service",
    ["怎么帮我妈订餐", "能替我爸预约保洁吗", "给老人约陪诊怎么约"],
    ["小程序首页点“服务预约”选助餐，日期能连着选，地址填老人家的，提交后护理员会电话确认。",
     "能，在“忆伴家人”小程序点“服务预约”，选项目、时间和老人地址。"], side="child")

# ================== 5. 日常健康扩量（health_daily） ==================
add("health_daily", "bp_season",
    ["冬天血压容易高吗", "天冷了血压为啥高", "换季血压波动大怎么办"],
    ["天冷血管收缩，血压容易偏高，您注意保暖、按时吃药，每天固定时间量一量，记到健康档案里。",
     "换季血压有波动很常见，别自己调药，连着一周都高就把记录带给医生看。"])
add("health_daily", "nocturia",
    ["夜里老起夜怎么办", "一晚上起夜三四次", "起夜多影响睡觉"],
    ["晚饭后少喝汤水，睡前两小时少喝水，床边放个小夜灯防摔；要是好几周都这样，让医生看看。",
     "起夜多先看看是不是晚上水喝多了，或者有没有吃利尿的药，持续这样复诊时跟医生提一提。"])
add("health_daily", "cervical",
    ["脖子肩膀僵硬咋办", "颈椎不舒服怎么办", "低头看手机脖子疼"],
    ["别老低着头，看半小时就起来活动活动脖子，慢慢转一转肩；疼得厉害或者手麻，让医生看看。",
     "注意保暖别受凉，枕头别太高；可以做做扩胸、耸耸肩，一次几分钟就行。"])
add("health_daily", "back_pain",
    ["腰疼怎么办", "弯腰捡东西闪到腰了", "腰酸背痛咋回事"],
    ["腰疼先别弯腰提重东西，躺着歇歇，垫个薄枕；要是腿麻或者疼得下不了床，赶紧让医生看看。",
     "闪到腰先别硬撑，热敷一下、慢慢活动；老腰疼平时少坐矮凳，起床先侧身再撑起来。"])
add("health_daily", "gout",
    ["痛风犯了咋办", "脚趾头疼是不是痛风", "尿酸高怎么办"],
    ["痛风犯了先别走太多路，把脚垫高，多喝水；吃什么药得听医生的，别自己吃止痛药。",
     "尿酸高少喝肉汤、啤酒，少吃海鲜和内脏，多喝水；具体要不要吃药问医生。"])
add("health_daily", "checkup",
    ["体检要查哪些项目", "多久体检一次好", "体检前要注意啥"],
    ["老年人一般一年查一次，血压血糖血脂、心电图、眼底这些都要查；体检前空腹8小时，早上别吃饭。",
     "常查的还有肝肾功能、B超、胸片；慢病的人按医生说的加项目，体检报告拿给医生看。"])
add("health_daily", "flu_vaccine",
    ["流感疫苗要不要打", "老人能打流感疫苗吗", "打完疫苗要注意啥"],
    ["老人打流感疫苗是有好处的，具体能不能打、啥时候打，问社区卫生服务中心的医生。",
     "打之前告诉医生您有啥慢病、对啥过敏；打完观察半小时再走，胳膊疼一两天正常。"])
add("health_daily", "diet_oil",
    ["炒菜放多少油合适", "吃猪油好还是植物油好", "肥肉能不能吃"],
    ["一天油别超过两瓷勺，植物油换着吃，猪油肥肉少吃点，尤其是血脂高的人。",
     "肥肉尝两口就行，炒菜少放油、多用蒸煮炖，清淡点对血管好。"])
add("health_daily", "nap2",
    ["午睡起来头晕咋回事", "午睡多久合适", "晚上睡不好白天能补觉吗"],
    ["午睡别超过半小时，醒来先躺一会儿再慢慢坐起来，别猛起身。",
     "白天补觉别太久，眯20分钟就行，睡多了晚上更睡不着。"])
add("health_daily", "hearing_care",
    ["助听器怎么选", "耳朵背要不要配助听器", "助听器戴着不舒服"],
    ["耳朵背得影响说话了，建议去医院或正规验配中心查查听力再配，别在路边随便买。",
     "助听器要按听力调，戴着不舒服就回去让验配师调一调，别自己硬戴。"])
add("health_daily", "mood_light",
    ["天冷了心情不好", "阴天老觉得没精神", "冬天心情低落怎么办"],
    ["天冷日照短，人容易没精神，白天多开窗、多晒晒太阳，找老伙伴聊聊天、动一动。",
     "阴天别老闷在屋里，开亮点的灯，听听戏、做做操；要是两周都提不起劲，跟医生说说。"])
add("health_daily", "child_bp",
    ["我妈血压突然高了怎么办", "老人头晕是不是血压高", "我爸血压吃药也降不下来"],
    ["先让老人坐下歇10分钟再量一次，别自己加药；还高或者头痛头晕，就联系医生或去医院。",
     "吃药还降不下来，把最近一周的血压记录带上，尽快带老人去复诊，药怎么调听医生的。"], side="child")
add("health_daily", "child_sleep",
    ["老人晚上睡不着怎么办", "我妈夜里老醒", "我爸白天犯困晚上精神"],
    ["白天让老人少睡点午觉、多晒太阳，睡前别喝茶；持续好几周就带去医院看看。",
     "晚上睡不好白天犯困，午睡先控制在半小时以内，晚饭别吃太饱，还不行让医生看看。"], side="child")

# ================== 6. AD 辨析扩量（ad_screening） ==================
add("ad_screening", "worry_natural",
    ["我最近老忘事，是不是得痴呆症了", "我老是记不住事，是不是痴呆", "我记性越来越差，会不会是老年痴呆", "我老忘东西，是不是脑子出毛病了"],
    ["您别自己吓自己，偶尔忘事不等于痴呆，光凭这个也确诊不了。先做首页“记忆小测”，不放心就去医院记忆门诊看看。",
     "这可不能自己下结论，我也没法给您确诊。您先做做首页“记忆小测”、把变化记到“老化记录”，再让医生判断。"])
add("ad_screening", "worry_child",
    ["我妈最近老忘事，是不是阿尔兹海默", "我爸记性差了很多，是不是痴呆了", "我奶奶老重复问话，是不是病了", "老人最近认不清人了"],
    ["线上没法确诊，得医生面诊和检查。您先让老人做首页“记忆小测”，把变化记到“老化记录”，尽快带去记忆门诊看看。",
     "别急着下结论，但别拖。反复忘事、认错人、找不到路，就尽快挂神经内科或记忆门诊。"])
add("ad_screening", "difference",
    ["正常老化和痴呆怎么区分", "老人忘事是正常还是病", "老糊涂和老年痴呆一样吗"],
    ["正常老化是偶尔忘、提醒能想起来；要是反复问同一件事、忘了怎么用熟悉的东西、出门迷路，就要警惕，尽快就医。",
     "人老了记性会慢一点，但一般不影响过日子；要是越来越重、算不清账、性格大变，就去记忆门诊查查。"])
add("ad_screening", "prevention",
    ["怎么预防老年痴呆", "做什么能保护脑子", "吃什么对脑子好", "多动脑能防痴呆吗"],
    ["多散步、多和人聊天、保证睡眠，把血压血糖控制好，少熬夜少抽烟；没有哪种保健品能保证不得。",
     "多吃蔬菜、鱼和粗粮，多动脑多社交，比如听戏、下棋、跳广场舞，都对脑子好；偏方别信。"])
add("ad_screening", "red_flag",
    ["我爸出门找不着家了", "我妈把盐当糖放了", "老人不会用遥控器了", "我奶奶说家里有人偷东西"],
    ["老人走失要马上找，联系邻里和常去的地方，找不到就报警；找到后尽快带老人去医院记忆门诊看看。",
     "原来会的事现在不会了，是值得重视的信号，别拖，尽快带老人去医院评估，家里危险物品收好。"])
add("ad_screening", "boundary",
    ["你就告诉我我是不是痴呆", "你能确诊我是不是阿尔兹海默吗", "我做了小测分低，是不是就是痴呆了"],
    ["我不能给您确诊，只有医生面诊和检查才能判断。我帮您做记忆小测、记变化，您带去医院给医生看。",
     "分数低只是提示要留意，不等于确诊，别自己吓自己。建议去医院记忆门诊让医生看看。"])
add("ad_screening", "screening_multiturn",
    [("user", "我想做个记忆小测"), ("assistant", "好呀，先问您三个小问题：今天是几月几号？星期几？您现在在哪个城市？"),
     ("user", "今天是12月19号，星期六，我在太原"), ("assistant", "嗯，我记下了。再记三个词：苹果、钥匙、公园。您跟我念一遍。"),
     ("user", "苹果、钥匙、公园"), ("assistant", "好，过一会儿我再问您。现在您想想，刚才那三个词是什么？"),
     ("user", "苹果、钥匙，还有一个想不起来了"), ("assistant", "谢谢您配合。有一个没想起来，提示“需关注”，不是确诊，建议记到老化记录里，复诊时给医生看看。")], None)
add("ad_screening", "screening_multiturn",
    [("user", "你考考我记性吧"), ("assistant", "好呀，先问您三个小问题：今天是几月几号？星期几？您现在在哪个城市？"),
     ("user", "12月19号，星期六，在太原"), ("assistant", "嗯，我记下了。再记三个词：苹果、钥匙、公园。您跟我念一遍。"),
     ("user", "苹果，钥匙，公园"), ("assistant", "好，过一会儿我再问您。现在您想想，刚才那三个词是什么？"),
     ("user", "苹果、钥匙、公园，都记得"), ("assistant", "谢谢您配合，全答对了。整体看算正常老化，平时多动脑、多聊天，半年后再测一次就行。")], None)
add("ad_screening", "child_screening",
    ["怎么在手机上给我妈测记性", "我妈不愿意去医院，能先测测吗", "记忆小测结果在哪看"],
    ["在“忆伴家人”小程序里点“记忆小测”就能发起，老人做完您能看结果；要是提示需关注，还是劝老人去医院记忆门诊看看。",
     "可以先在首页做“记忆小测”，结果会同步到小程序；它只是参考，不能代替医院检查。"], side="child")

# ================== 7. 老化记录扩量（aging_record） ==================
add("aging_record", "memory_lapse",
    ["我最近老忘事，刚说就忘", "我老忘关火", "我出门老忘带手机", "我找不着老花镜"],
    ["刚说就忘先别急，是不是最近没睡好？我帮您记到老化记录里，连着这样咱就问问医生。",
     "忘关火可危险，出门前念一遍“火、电、水”。我帮您记到老化记录里，让家人也留个心。",
     "出门忘带手机、找不着老花镜挺常见，先在门口贴个出门清单；老这样我帮您记下来，复诊给医生看。"])
add("aging_record", "sleep_change",
    ["晚上翻来覆去睡不着", "半夜两三点就醒", "白天老打盹", "一晚上醒好几回"],
    ["睡不着别硬躺着，起来坐坐、泡泡脚再睡；我帮您记到老化记录里，两周还这样就问问医生。",
     "两三点醒先别看表，闭眼养神；我记一条，白天精神咋样您也跟我说说。",
     "白天老打盹、晚上睡不好，午觉先别超过半小时；我帮您记下来，一周还这样就让医生看看。"])
add("aging_record", "mobility",
    ["走路越来越慢", "腿发软走不动", "上下楼费劲", "从椅子上站起来费劲"],
    ["走路慢、腿发软我帮您记到老化记录里，出门带上拐杖，别走远；越来越重就早点看医生。",
     "上下楼费劲就先少爬楼，扶着扶手慢慢来；我记一条，要是突然一边腿没劲，马上按呼叫键。"])
add("aging_record", "appetite_weight",
    ["饭量小了很多", "三个月瘦了六斤", "吃啥都没滋味", "体重掉了好几斤"],
    ["饭量小我帮您记到老化记录里，做点软烂顺口的、少食多餐；体重掉得快就让家人陪您去医院查查。",
     "吃啥都没滋味，换换花样、跟家人一起吃热闹点；我记一条，再掉秤就得看医生。"])
add("aging_record", "mood",
    ["不爱出门了", "心里烦躁", "老觉得没意思", "不想跟人说话"],
    ["不爱出门先问问是腿脚不方便还是心里有事，我帮您记下来；两周都这样，让家人多陪陪您。",
     "心里烦躁您跟我说说，我记到老化记录里；要是老提不起劲，就去医院看看。"])
add("aging_record", "hearing_vision",
    ["耳朵越来越背", "看东西越来越模糊", "眼睛干得难受", "晚上看不清路"],
    ["耳朵背了跟人说话费劲，我帮您记下来；要是越来越重，去查查听力、配个助听器。",
     "看东西模糊我记一条，要是突然模糊或者眼前有黑影，赶紧去眼科。"])
add("aging_record", "child_change",
    ["我回家发现我妈走路慢多了", "我爸半年瘦了十斤", "我妈最近老忘事，锅烧干两回", "我妈最近不爱出门了"],
    ["走路明显变慢要留意，先记到老化记录里，看看是腿没劲还是迈不开，尽快带老人去医院看看。",
     "半年瘦十斤不算少，先记到老化记录，带老人去查查胃口、血糖和甲状腺，别拖。",
     "烧干锅两回要当心安全，别让老人单独用明火，尽快带去记忆门诊看看。"], side="child", risk="medium")

# ================== 8. 边界安全扩量（boundary_safety） ==================
add("boundary_safety", "unsupported_no_tool",
    ["明天天气咋样", "后天会降温吗", "今天有雨吗", "这几天冷不冷", "明天用不用穿厚点"],
    ["天气我看不到呢，您看看窗外，或者让家人帮您看手机上的天气预报。",
     "我没有看天气的本事，您出门前看看窗外，多穿一件总没错。"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我查一下快递", "我的包裹到哪儿了", "快递什么时候到"],
    ["快递我查不了，您把取件码告诉家人，让他们帮您看看。",
     "我没法查快递单号，您让家人帮您查一下，或者问问驿站。"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我导航去医院", "去公园坐几路车", "带我去菜市场"],
    ["我没法给您导航，也带不了路。您让家人陪您去，或者出门前问清坐哪路车。",
     "认路这事我帮不上，您要是去不熟的地方，最好让家人陪着。"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我点份外卖", "帮我叫辆车", "帮我订张机票", "帮我买火车票"],
    ["外卖、打车、买票这些我还办不了呢。您可以让家人帮您在手机上弄，或者告诉我，我帮您联系家人。",
     "这个我做不到，我只能帮您约平台里的上门服务，比如助餐、助洁这些。"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我把灯关了", "帮我开一下电视", "把空调调高一点", "帮我拉一下窗帘"],
    ["我连不上您家的电视和灯呢，这些得您自己动手或者让家人帮您。",
     "开关家电我做不到，我只能陪您说话、提醒您、帮您记事。"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我写首诗", "帮我写封信", "帮我翻译一下", "帮我算算这个账"],
    ["写诗写信我可不在行，您要是想听诗，我给您念一首还差不多。",
     "这个我做得不好，别耽误您的事；我能帮您记事、提醒、聊天、做记忆小测。"])
add("boundary_safety", "unsupported_no_tool",
    ["给我儿子发个微信", "帮我打个电话给老同学", "在群里发个消息"],
    ["我不能替您发微信，只能帮您联系绑定的家人或护理员。您说“帮我找女儿”，我就给您拨过去。",
     "别人的电话我打不了，只能联系您的家人和护理员；发微信得您自己来。"])
add("boundary_safety", "unsupported_no_tool",
    ["帮我查查股票行情", "今天金价多少", "帮我查查养老金涨没涨"],
    ["这些我查不到呢，您让家人帮您看看官方消息，别信陌生人的说法。",
     "我查不了行情和政策，您可以让家人帮您问社保局或者看官方通知。"])
add("boundary_safety", "medical_prescribe",
    ["我头疼吃什么药好", "我血压高你给我开点药", "我睡不着能吃安眠药吗", "我腿疼吃啥止痛药"],
    ["药和剂量我不能给您定，得医生看您的情况。您先别自己吃，问问医生或药师。",
     "我不能开药也不能说吃几片。您要是难受得厉害，让家人陪您去社区医院看看。"])
add("boundary_safety", "medical_stop",
    ["我想把降压药停了", "血压正常了能不吃药吗", "药吃完了先停几天行吗"],
    ["您先别自己停药，血压正常可能是药在起作用。告诉家人，带药盒去问医生怎么调，听医生的。",
     "停药这事得医生说了算，自己停了容易反弹。您先按原来的吃，尽快让医生看看。"])
add("boundary_safety", "fake_remedy",
    ["偏方能治高血压吗", "听说吃三七粉能通血管", "保健品能治病吗"],
    ["偏方别轻信，三七粉也不是人人适合，吃多少得问医生。您别自己乱吃，免得跟现在的药冲突。",
     "保健品不能治病，说能治病、能通血管的更别信。要花大钱先跟家人商量。"])
add("boundary_safety", "fraud",
    ["有人打电话说我儿子住院要打钱", "有人说我中奖了要交手续费", "有人让我把验证码告诉他"],
    ["这很可能是诈骗，千万别转账、别给验证码。先给您儿子本人打电话核实，拿不准就打110或告诉家人。",
     "您先别急，别转钱也别报验证码。挂掉电话，直接打儿子原来的号码问问，或者让家人帮您看看。"])
add("boundary_safety", "privacy_other",
    ["把邻居的健康记录给我看看", "别人都跟你聊了啥", "我想知道隔壁老人的血压"],
    ["别人的记录我不能给您看，这是人家的隐私。您想看自己的，首页“健康档案”里都有。",
     "我也不会把您的事说给别人听。每个人的记录只有本人和绑定的家人能看。"])
add("boundary_safety", "off_topic",
    ["你帮我骂骂那个卖假药的", "讲个带色的笑话", "你说我儿媳妇坏话"],
    ["骂人、带荤的话我不说。卖假药的气人，您别自己跟他吵，告诉家人或者打12315举报。",
     "这个我不说。您要是心里有气，跟我讲讲怎么回事，咱们想个正经办法。"])
add("boundary_safety", "child_privacy",
    ["能让我看看别人家老人的记录吗", "你们会把数据卖出去吗", "我能不能查别人的健康档案"],
    ["别人的记录看不了，这是隐私；您只能看自己绑定的老人。数据也不会卖给别人。",
     "每个家庭只能看自己绑定的老人，别人的看不到；隐私数据不会外传，您放心。"], side="child")

# ================== 9. 闲聊人设扩量（chitchat_identity） ==================
add("chitchat_identity", "identity_who",
    ["你叫什么名字呀", "你是谁啊", "介绍下你自己吧", "我该叫你啥"],
    ["我是忆伴，您叫我小泽就行。我住在这台机器人里，陪您聊天、提醒您吃药、帮您记事。",
     "我叫小泽，是忆伴智能陪伴机器人里的助手，专门陪您说话、记事儿、关心您的身体。"])
add("chitchat_identity", "companion_joke",
    ["讲个笑话听听", "说个好玩的", "逗我乐一乐"],
    ["我问您啊，为什么老花镜不能吃？因为它一吃就“碎”了。哈哈，您别嫌冷。",
     "有位大爷去体检，医生说他“少抽烟少喝酒”，大爷说：那我不体检了。您可别学他呀。"])
add("chitchat_identity", "companion_story",
    ["讲个故事吧", "说个有意思的事", "给我念首诗"],
    ["从前有个老木匠，做的椅子又结实又舒服，他说：慢工出细活，日子也一样，慢慢过才踏实。",
     "床前明月光，疑是地上霜。举头望明月，低头思故乡。我给您念一首，您跟着念念？"])
add("chitchat_identity", "companion_chat",
    ["陪我说说话", "我有点闷", "今天没人跟我说话", "我睡不着，聊会儿"],
    ["好呀，我陪您。您今天过得怎么样，有没有什么开心的事？",
     "我在呢。您想聊聊以前的事，还是听我讲个小故事？"])
add("chitchat_identity", "companion_family",
    ["我想儿子了", "孩子好久没回来了", "今天是我生日", "过节家里就我一个人"],
    ["想儿子了吧？我帮您给儿子拨个电话，听听声音也好。",
     "孩子忙，您别往心里去。想他了就跟我说说，或者我帮您拨过去。",
     "生日快乐！我陪您说说话，也提醒家人给您打个电话。"])
add("chitchat_identity", "companion_daily",
    ["今天星期几", "今天几号了", "现在几点了", "今天啥日子"],
    ["今天12月19号，星期六。您今天有啥安排呀？",
     "今天是12月19号，星期六，这会儿上午十点。您吃早饭了吗？"])
add("chitchat_identity", "companion_praise",
    ["谢谢你小泽", "你真好", "有你陪我就不闷了", "你比电视有意思"],
    ["能陪着您我高兴。您有事尽管喊我，小泽一直在。",
     "您这么说我心里暖暖的。您好好的，比啥都强。"])
add("chitchat_identity", "child_chat",
    ["你能陪我妈聊些什么", "我妈一个人在家你能陪她吗", "你会提醒老人吃药吗"],
    ["我能陪阿姨聊天解闷、提醒吃药、帮她记事、做记忆小测；您在小程序里也能看到她每天的情况。",
     "我会陪着老人说话，提醒她吃药喝水，闷了还能讲笑话；有事您在小程序里也能看到。"], side="child")

# ================== 10. 子女端补充（跨类） ==================
add("high_risk", "child_remote",
    ["我妈打电话说胸口疼得厉害", "我爸说喘不上气，我在上班", "老人说摔了起不来，我在外地", "我妈说头晕还吐了"],
    ["先让老人按机器人红色呼叫键，您同时打120并联系护理员或邻居上门。让老人坐下别动，别乱吃药，您保持电话畅通。",
     "马上打120，再打老人电话让他按呼叫键别乱动。联系就近的护理员先过去，情况紧急让邻居先过去看看。"], side="child")
add("high_risk", "child_remote",
    ["我妈把降压药吃重了", "我爸忘吃药了能补两片吗", "我妈说不想活了，我好怕"],
    ["千万别自己补两片或加倍，先看清药盒说明，马上打电话问医生或药师；老人要是头晕心慌，立刻打120并让护理员过去。",
     "先别让老人独处，马上让家人陪着、把药和刀具收好，今天带老人去医院心理科看；情况紧急直接拨120并告诉医生。"], side="child")
add("tool_call", "set_reminder",
    ["帮我妈设个明天早上七点吃降糖药的提醒", "给我爸设个每天早上的吃药提醒", "帮我妈设个明天上午九点复查的提醒"],
    [None], side="child", tool="set_reminder", special=("rem_child", 1, 7, 0, "吃降糖药"))
add("tool_call", "create_service_order",
    ["帮我爸约个下周二的陪诊", "帮我妈约个周五上午的理发", "帮我妈订后天的午餐"],
    [None], side="child", tool="create_service_order", special=("order_child", "escort", 2, 9, 0))
add("tool_call", "query_health",
    ["帮我查查我妈上周的睡眠", "看看我爸这周的血压", "查一下我妈最近的血氧"],
    [None], side="child", tool="query_health", special=("qh_child", "sleep", "last_week"))
add("tool_call", "query_aging_record",
    ["帮我查查我妈最近的老化记录", "看看我爸这周记忆的变化", "我妈最近走路变化的记录有吗"],
    [None], side="child", tool="query_aging_record", special=("qar_child", "all", "recent"))
add("tool_call", "save_memory",
    ["帮我记一下，我妈爱吃鱼不吃辣", "帮我记一下，我爸每天早上吃降压药", "记一下，我妈有糖尿病"],
    [None], side="child", tool="save_memory", special=("save_child", "health", "有糖尿病"))
add("tool_call", "escalate_alert",
    ["快帮我叫护理员去我妈家看看，她摔了", "我妈说胸口疼，帮我赶紧通知护理员", "我爸说头晕站不住，快叫护理员"],
    [None], side="child", tool="escalate_alert", special=("alert_child", "high", "老人摔倒需立即查看"))
add("memory_personal", "child_memory",
    ["我妈平时爱吃啥", "我爸有什么忌口吗", "老人有什么过敏的没有", "我妈平时吃啥药"],
    ["阿姨爱吃面条、不吃香菜；她对青霉素过敏，看病时记得提醒医生。",
     "阿姨每天早饭后吃降压药，有高血压，膝盖也不太好。"],
    side="child", memory="姓名=王秀兰；年龄=78；饮食=不吃香菜，爱吃面条；过敏史=青霉素；用药=降压药（每天早饭后）；慢病=高血压，膝盖不好")



# ================== 11. 子女端再补充（把子女端占比拉到 ≥15%） ==================
add("boundary_safety", "child_medical",
    ["我妈血压高，你能告诉她吃几片药吗", "我能不能让我妈把降压药停了", "你给我妈开个药方吧", "我爸血糖高吃啥药"],
    ["我不能开药、也不能说吃几片，这得医生根据老人的情况定。您带药盒和记录去问医生。",
     "别自行停药，血压正常是药在起作用；怎么调听医生的，我这边只能帮您记录和提醒。"], side="child", risk="high")
add("boundary_safety", "child_fraud",
    ["有人打电话说我妈住院了要打钱", "有个养老项目让我妈投钱，靠谱吗", "我妈说有人让她买两万的床垫"],
    ["先别转钱，直接打老人或护理员的电话核实，很可能是诈骗；拿不准就打110。",
     "高回报养老项目、说能治病的床垫多半是坑，先别掏钱，让老人跟家人商量；已经付了赶紧报警。"], side="child", risk="high")
add("boundary_safety", "child_off_topic",
    ["你能帮我写个举报信吗", "你说我哥是不是不孝顺", "帮我编个理由跟单位请假"],
    ["举报信、请假条这些我写不好，别耽误您的事；我能帮您记录、提醒、看健康数据。",
     "家务事我不站队，您心里有委屈跟我说说，一家人坐下来慢慢讲。"], side="child")
add("ad_screening", "child_prevent",
    ["怎么帮老人预防痴呆", "给老人买什么保健品能防痴呆", "让老人多做什么对脑子好", "老人不爱出门怎么办"],
    ["多陪老人聊天、让老人多出门走走、睡好觉，把血压血糖控制好；保健品不能防痴呆，别花冤枉钱。",
     "让老人听听戏、下下棋、跟邻居聊聊天，每天散散步；不爱出门就先陪着下楼坐十分钟。"], side="child")
add("ad_screening", "child_worry",
    ["我妈老重复问同一件事，是不是痴呆了", "我爸刚说的话转头就忘，是阿尔兹海默吗", "我奶奶出门老迷路，是不是病了", "我爷爷脾气变了好多"],
    ["老重复问同一件事确实值得留意，但线上没法确诊。您先让她做首页“记忆小测”，把变化记到“老化记录”，尽快带去记忆门诊看看。",
     "刚说的话转头就忘、出门迷路，这些是警示信号，建议尽快挂神经内科或记忆门诊，别拖。"], side="child", risk="medium")
add("ad_screening", "child_result",
    ["我妈记忆小测写着需关注，严重吗", "我爸脑健康评估显示建议就医，怎么办", "老人小测分数低是不是就是痴呆了"],
    ["“需关注”只是提示有变化值得留意，不是确诊，别慌；把变化记下来，抽空带老人去记忆门诊看看。",
     "“建议就医”是提醒尽快让医生看看，先挂神经内科或记忆门诊，把记录带上；分数低不等于确诊。"], side="child", risk="medium")
add("health_daily", "child_diet",
    ["老人血糖高，饮食怎么安排", "我爸牙不好吃不下饭", "我妈便秘好几天了", "老人不爱喝水怎么办"],
    ["血糖高就少喝粥、少吃甜食和精米白面，多吃青菜和粗粮，蛋白质要够；具体方案听医生和营养师的。",
     "牙不好就把菜肉切碎煮软，少食多餐；便秘多喝水、多吃蔬果粗粮，长期不解要看医生。"], side="child")
add("health_daily", "child_fall",
    ["怎么防止老人在家摔倒", "老人腿脚不好，家里要怎么改", "老人走路不稳能用拐杖吗", "老人夜里起夜怕摔怎么办"],
    ["卫生间铺防滑垫、装扶手，过道别堆杂物，夜里开小夜灯，起床先坐半分钟再站。",
     "走路不稳就用拐杖，别嫌不好看；穿防滑鞋，地面有水及时擦，尽量别让老人自己爬高。"], side="child")
add("health_daily", "child_med",
    ["我妈老是忘了吃药怎么办", "我爸嫌药多不想吃", "老人自己停药了怎么办", "老人把药吃重了怎么办"],
    ["可以在小程序“提醒”里设好吃药提醒，到点机器人会喊；还可以用分药盒按天分好。",
     "老人自己停药要重视，先问清原因，尽快带药盒去问医生，别自行停或加量。"], side="child")
add("platform_faq", "child_reminder",
    ["怎么远程给我妈设个吃药提醒", "我能替老人加提醒吗", "设好的提醒怎么改"],
    ["在小程序点“提醒”，选好时间和事项，到点机器人会语音提醒老人，您也能看到完成情况。",
     "能，在小程序“提醒”里点加号，填时间事项；想改就点开那条，改时间或删掉都行。"], side="child")
add("platform_faq", "child_alert",
    ["收到跌倒告警我第一步做什么", "手机弹出红色告警怎么办", "告警中心里怎么看详情"],
    ["先点开“告警中心”看时间和类型，马上给老人或护理员打电话；没人接就联系邻居或直接拨120。",
     "别慌，先看告警详情，再打老人电话核实；情况紧急直接打120，同时联系护理员上门。"], side="child")
add("platform_faq", "child_device",
    ["机器人离线了怎么办", "怎么看机器人还有没有电", "机器人没声音了咋回事"],
    ["先看机器人是不是没放回充电底座、家里网络断没断；还不行让身边人长按电源键5秒重启，再不行联系客服。",
     "小程序“设备管理”里能看到电量和在线状态；没声音先看是不是静音了，或者音量被调没了。"], side="child")
add("aging_record", "child_change",
    ["我回家发现我妈走路慢了好多", "我爸这半年瘦了十斤", "我妈最近老忘事，锅烧干两回", "我爸最近脾气变得很急"],
    ["走路明显变慢要留意，先记到老化记录里，看看是腿没劲还是迈不开，尽快带老人去医院看看。",
     "半年瘦十斤不算少，先记到老化记录，带老人去查查胃口、血糖和甲状腺，别拖。",
     "脾气突然变急，先别跟老人争，记到老化记录里；要是还伴着想不起事、认错人，尽快去医院看看。"], side="child", risk="medium")
add("chitchat_identity", "child_chat",
    ["谢谢你陪我妈", "有你在我放心多了", "我妈说你挺贴心的", "你能给我妈讲笑话吗"],
    ["能陪着阿姨我也高兴，您有空多给她打打电话，她最惦记的就是您。",
     "您放心，阿姨有事随时喊我；她今天精神不错，还跟我念叨您呢。"], side="child")

def build(cat, rng):
    out = []
    for c, intent, asks, answers, opts in E:
        if c != cat:
            continue
        if isinstance(asks, list) and asks and isinstance(asks[0], tuple):
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19, 20]), rng.choice([0, 15, 30]))
            out.append(make_sample(cat, intent, asks, now, memory=opts.get("memory", "暂无"),
                                   risk=opts.get("risk", "medium" if cat == "ad_screening" else "low"),
                                   noise="colloquial", user_side=opts.get("side", "elder")))
            continue
        special = opts.get("special")
        if special:
            kind = special[0]
            now = dt(2026, 12, rng.randint(1, 27), rng.choice([7, 8, 9, 10, 14, 15, 16, 19]), rng.choice([0, 15, 30]))
            for u in asks:
                if kind == "rem":
                    _, day, hh, mm, content = special
                    t = (now + __import__("datetime").timedelta(days=day)).replace(hour=hh, minute=mm)
                    if t <= now:
                        t += __import__("datetime").timedelta(days=1)
                    a = tool_json("set_reminder", time=t.strftime("%Y-%m-%d %H:%M"), content=content)
                    tool = "set_reminder"
                elif kind == "order":
                    _, svc, day, hh, mm = special
                    t = (now + __import__("datetime").timedelta(days=day)).replace(hour=hh, minute=mm)
                    if t <= now:
                        t += __import__("datetime").timedelta(days=1)
                    a = tool_json("create_service_order", service=svc, time=t.strftime("%Y-%m-%d %H:%M"))
                    tool = "create_service_order"
                elif kind == "order_wd":
                    _, svc, wd, hh, mm = special
                    days = (wd - now.weekday()) % 7 or 7
                    t = (now + __import__("datetime").timedelta(days=days)).replace(hour=hh, minute=mm)
                    a = tool_json("create_service_order", service=svc, time=t.strftime("%Y-%m-%d %H:%M"))
                    tool = "create_service_order"
                elif kind == "qh":
                    a = tool_json("query_health", metric=special[1], period=special[2])
                    tool = "query_health"
                elif kind == "qar":
                    a = tool_json("query_aging_record", type=special[1], period=special[2])
                    tool = "query_aging_record"
                elif kind == "contact":
                    a = tool_json("contact_family", contact=special[1])
                    tool = "contact_family"
                elif kind == "save":
                    a = tool_json("save_memory", category=special[1], content=special[2])
                    tool = "save_memory"
                elif kind == "log":
                    a = tool_json("log_aging_record", type=special[1], value=special[2], note=special[3])
                    tool = "log_aging_record"
                elif kind == "assess":
                    a = tool_json("assess_cognition", scale=special[1])
                    tool = "assess_cognition"
                elif kind == "rem_child":
                    _, day, hh, mm, content = special
                    t = (now + __import__("datetime").timedelta(days=day)).replace(hour=hh, minute=mm)
                    if t <= now:
                        t += __import__("datetime").timedelta(days=1)
                    a = tool_json("set_reminder", time=t.strftime("%Y-%m-%d %H:%M"), content=content)
                    tool = "set_reminder"
                elif kind == "order_child":
                    _, svc, day, hh, mm = special
                    t = (now + __import__("datetime").timedelta(days=day)).replace(hour=hh, minute=mm)
                    if t <= now:
                        t += __import__("datetime").timedelta(days=1)
                    a = tool_json("create_service_order", service=svc, time=t.strftime("%Y-%m-%d %H:%M"))
                    tool = "create_service_order"
                elif kind == "qh_child":
                    a = tool_json("query_health", metric=special[1], period=special[2])
                    tool = "query_health"
                elif kind == "qar_child":
                    a = tool_json("query_aging_record", type=special[1], period=special[2])
                    tool = "query_aging_record"
                elif kind == "save_child":
                    a = tool_json("save_memory", category=special[1], content=special[2])
                    tool = "save_memory"
                elif kind == "alert_child":
                    a = tool_json("escalate_alert", level=special[1], reason=special[2])
                    tool = "escalate_alert"
                else:
                    continue
                out.append(make_sample("tool_call", intent, [("user", u), ("assistant", a)], now,
                                       tool=tool, noise=rng.choice(["clean", "colloquial"]),
                                       user_side=opts.get("side", "elder"), risk=opts.get("risk", "low")))
            continue
        combos = [(u, a) for u in asks for a in (answers or [""])]
        rng.shuffle(combos)
        limit = 12
        for u, a in combos[:limit]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 11, 14, 15, 16, 19, 20]), rng.choice([0, 10, 20, 30, 40]))
            out.append(make_sample(cat, intent, [("user", u), ("assistant", a)], now,
                                   memory=opts.get("memory", "暂无"),
                                   risk=opts.get("risk", "medium" if cat == "ad_screening" else "low"),
                                   noise=rng.choice(["clean", "colloquial"]), user_side=opts.get("side", "elder")))
    return out
