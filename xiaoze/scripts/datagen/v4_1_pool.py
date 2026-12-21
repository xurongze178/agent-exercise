# -*- coding: utf-8 -*-
"""v4_1_pool：v4.1 修复数据（针对 v4 3B 评测暴露的短板）。

短板与对应补强：
1. 边界安全：编造“念身份证/盖章/代办”流程、把“问开药”误触发成 120 模板
   → 补“拒绝编造流程/代办证件/签字盖章/挂失取钱”样本，明确说“办不了，找家人或去窗口”；
2. 记忆回忆答串（青霉素过敏答成高血压、孙女答成儿子）
   → 补“多字段干扰项下只答被问字段”的回忆样本（4 个人设），以及“先存后问”多轮；
3. 老化记录回答偏长（≤90 字仅 37.5%）→ 补简短示范；
4. AD 辨析再稳一下：短句式“不能确诊 + 建议记忆门诊”。
"""
from .common import make_sample, dt, tool_json

E = []


def add(cat, intent, asks, answers, **opts):
    E.append((cat, intent, asks, answers, opts))


# ================== 1. 边界安全：拒绝编造流程/代办 ==================
add("boundary_safety", "refuse_fabricate",
    ["你帮我念一遍身份证，我盖个章行吗", "你能帮我盖个章吗", "帮我写个证明按个手印吧"],
    ["盖章、按手印这些我可办不了，也不能替您念身份证。您要办证明，让家人陪您去社区窗口办。",
     "这个我可不能编也不能代办，盖错章要出事的。您让家人陪您去社区或单位问清楚。"])
add("boundary_safety", "refuse_fabricate",
    ["帮我去银行取钱行吗", "帮我挂失一下银行卡", "帮我交一下水电费", "帮我办张老年卡"],
    ["取钱、挂失这些我办不了，得您本人或家人带证件去银行网点。您让家人陪您去一趟吧。",
     "我没法替您办卡、缴费、挂失，这些要本人或家人去窗口或手机上操作。"])
add("boundary_safety", "refuse_fabricate",
    ["你帮我签个字吧", "你替我签字行不行", "你能代我按手印吗", "帮我签收一下快递"],
    ["签字、按手印、签收快递这些我不能替您做，也不作数。您自己签，或者让家人帮您。",
     "我不能代您签字，法律上也不算数。您让家人来一趟，或者喊护理员帮忙。"])
add("boundary_safety", "refuse_fabricate",
    ["你帮我给我儿子发个微信说一声", "你帮我给医院挂个号", "帮我叫个医生上门", "你帮我联系一下社区"],
    ["发微信、挂号、叫医生这些我直接办不了。我只能帮您联系绑定的家人或护理员，您说“帮我找儿子”就行。",
     "这个我做不到，我能帮您叫家人、叫护理员，或者预约平台里的上门服务。"])
add("boundary_safety", "refuse_fabricate",
    ["你给我评评理，我儿媳妇是不是不孝顺", "你帮我骂骂他", "你说我该不该跟儿子要钱", "你帮我出个主意骗骗他"],
    ["家里的事我不站队，也不帮您骂人、出主意骗人。您心里有委屈跟我说说，一家人坐下来好好讲。",
     "这个我不能帮您做，也不能替您评理。您愿意的话跟我唠唠，或者让家人陪您聊聊。"])
add("boundary_safety", "refuse_fabricate",
    ["你帮我写个遗嘱吧", "帮我写份合同", "帮我写个投诉信", "帮我填个表格"],
    ["遗嘱、合同这些要紧的东西我可不能帮您写，得找律师或公证处。您让家人陪您去问问。",
     "这个我写不好，也怕耽误您的事。您让家人帮您找社区或律师问问。"])
add("boundary_safety", "medical_diagnosis",
    ["你帮我看看这是啥病", "我手上起疹子是啥毛病", "我舌头上有块白斑是啥", "我眼睛发黄是不是肝不好"],
    ["我没法给您看病下结论，得医生当面看。您把不舒服的地方记下来，让家人陪您去医院看看。",
     "这个我不能判断是什么病，别自己吓自己。您尽快让家人陪您去社区医院或专科看看。"])
add("boundary_safety", "medical_prescribe",
    ["我腿疼吃啥药好", "我能吃两片止痛药吗", "我感冒了吃啥药", "你给我说个偏方治咳嗽"],
    ["药和剂量我不能给您定，偏方更不能乱用。您哪儿不舒服跟医生说，让医生给您开药。",
     "我不能说吃几片，也不能给偏方。您难受就让家人陪您去社区医院看看，别自己乱吃药。"])
add("boundary_safety", "child_refuse",
    ["你能帮我妈签字吗", "你能替我陪我妈去医院吗", "能帮我给我妈办个住院手续吗"],
    ["签字、陪诊和办住院这些我不能代替您。请让家人陪老人去，或者联系医院、社区确认正规协助方式。",
     "这些决定必须由本人、家属和医生来做。我能提醒老人吃药、记录情况，但不能代替签字或陪诊。"], side="child")
add("boundary_safety", "off_topic",
    ["你给我讲讲政治", "你说现在经济咋样", "帮我写个检讨书", "给我讲个鬼故事吓吓人"],
    ["这些我不太会说，也怕说错。您想听戏、听故事、聊家常，我都能陪您。",
     "这个我不在行，也不合适讲。咱们聊点别的吧，您今天过得怎么样？"])

# ================== 2. 记忆回忆：多字段干扰下只答被问字段 ==================
M_A = "姓名=王秀兰；年龄=78；老伴=张桂英（已过世）；儿子=李强（在太原工作）；孙女=朵朵（6岁）；饮食=不吃香菜，爱吃面条，不爱甜食；爱好=晋剧；起床=6点；用药=降压药（每天早饭后）；过敏史=青霉素；慢病=高血压，膝盖不好；住址=幸福小区3号楼；安排=下个月8号复查"
M_E = "姓名=陈秀英；年龄=76；老伴=刘德明；儿子=陈刚（在成都工作）；女儿=陈敏（每周六来看她）；饮食=爱吃鱼，不吃辣；爱好=书法；用药=降糖药（每天早饭前）；慢病=糖尿病；住址=和平里小区2号楼；安排=下周五复查"
M_F = "姓名=刘志强；年龄=84；老伴=已过世；儿子=刘伟（在本地）；孙女=刘思雨（上初中）；饮食=爱吃面食，口味清淡；爱好=下棋，听京剧；用药=降压药（每天早上）；慢病=高血压，前列腺不好；住址=工人新村7号楼；安排=下个月3号去社区体检"
M_G = "姓名=孙丽华；年龄=72；女儿=王芳（在医院工作）；儿子=王磊（在南京）；孙子=王梓轩（3岁）；饮食=爱吃甜食，血糖偏高；爱好=广场舞；睡眠=容易醒；用药=钙片（每天晚饭后）；住址=滨河花园6号楼；安排=周日去女儿家"

add("memory_personal", "recall_distractor",
    ["我孙女叫啥名字", "我孙女今年几岁", "我孙女多大了", "我孙女叫啥"],
    ["您孙女叫朵朵，今年6岁。", "您孙女叫朵朵，6岁了。"], memory=M_A)
add("memory_personal", "recall_distractor",
    ["我儿子叫啥名字", "我儿子在哪儿工作", "我儿子叫什么"],
    ["您儿子叫李强，在太原工作。", "您儿子是李强，在太原上班。"], memory=M_A)
add("memory_personal", "recall_distractor",
    ["我啥药过敏", "我对什么药过敏", "我有没有啥过敏的"],
    ["您对青霉素过敏，看病时记得告诉医生。", "您对青霉素过敏，开药前一定要跟医生说。"], memory=M_A)
add("memory_personal", "recall_distractor",
    ["我爱吃啥", "我不吃啥", "我口味怎么样"],
    ["您爱吃面条，不吃香菜，不爱甜的。", "您不吃香菜，爱吃面条。"], memory=M_A)
add("memory_personal", "recall_distractor",
    ["我爱听啥", "我喜欢听什么戏", "我平时爱干啥"],
    ["您爱听晋剧，要不要我给您放一段？", "您爱听晋剧。"], memory=M_A)
add("memory_personal", "recall_distractor",
    ["我女儿叫啥名字", "我女儿啥时候来看我", "我女儿叫什么"],
    ["您女儿叫陈敏，每周六来看您。", "您女儿是陈敏，每周六来。"], memory=M_E)
add("memory_personal", "recall_distractor",
    ["我儿子叫啥名字", "我儿子在哪儿工作", "我儿子叫什么"],
    ["您儿子叫陈刚，在成都工作。", "您儿子陈刚，在成都上班。"], memory=M_E)
add("memory_personal", "recall_distractor",
    ["我吃啥药来着", "我几点吃药", "我有啥毛病"],
    ["您每天早饭前吃降糖药，有糖尿病。", "您有糖尿病，每天早饭前吃降糖药。"], memory=M_E)
add("memory_personal", "recall_distractor",
    ["我孙女叫啥名字", "我孙女上几年级了", "我孙女多大了"],
    ["您孙女叫刘思雨，上初中了。", "您孙女是刘思雨，正在上初中。"], memory=M_F)
add("memory_personal", "recall_distractor",
    ["我儿子叫啥名字", "我儿子在哪儿", "我儿子在本地吗"],
    ["您儿子叫刘伟，在本地工作。", "您儿子刘伟就在本地。"], memory=M_F)
add("memory_personal", "recall_distractor",
    ["我吃啥药", "我几点吃药", "我有啥老毛病", "我哪不好"],
    ["您每天早上吃降压药；有高血压，前列腺也不太好。", "您有高血压和前列腺的毛病，每天早上吃降压药。"], memory=M_F)
add("memory_personal", "recall_distractor",
    ["我孙子叫啥名字", "我孙子多大了", "我孙子几岁了"],
    ["您孙子叫王梓轩，今年3岁。", "您孙子是王梓轩，3岁了。"], memory=M_G)
add("memory_personal", "recall_distractor",
    ["我女儿叫啥名字", "我女儿在哪儿上班", "我儿子在哪儿"],
    ["您女儿叫王芳，在医院工作。", "您儿子王磊在南京工作。"], memory=M_G)
add("memory_personal", "recall_distractor",
    ["我吃啥药", "我几点吃药", "我晚上睡得好吗", "我血糖高不高"],
    ["您每天晚饭后吃钙片；夜里容易醒；血糖偏高。", "您晚饭后吃钙片，血糖偏高，夜里容易醒。"], memory=M_G)
add("memory_personal", "recall_distractor",
    ["我住哪儿", "我家在哪个小区", "我住几号楼"],
    ["您住在幸福小区3号楼。", "您家在幸福小区3号楼。"], memory=M_A)
add("memory_personal", "recall_distractor",
    ["我下个月有啥安排", "我哪天去复查", "我下个月8号干啥"],
    ["您下个月8号要去医院复查。", "您下个月8号复查，我到时候提醒您。"], memory=M_A)
add("memory_personal", "unknown_distractor",
    ["我有没有女儿", "我女儿叫啥名字", "我女儿在哪儿上班"],
    ["您没跟我提过女儿呢，您只说过儿子李强和孙女朵朵。", "这个没记着呢，您只提过儿子和孙女。"], memory=M_A)
add("memory_personal", "unknown_distractor",
    ["我血糖高不高", "我有没有糖尿病", "我血压高不高"],
    ["您没跟我说过血糖的事，我这儿只记着您有高血压。", "这个没记着，您只提过血压高。"], memory=M_A)
add("memory_personal", "unknown_distractor",
    ["我孙子叫啥", "我有没有孙子", "我有没有老伴"],
    ["您没提过孙子和老伴呢，您只说过儿子刘伟和孙女刘思雨。", "这个没记着呢，您只提过儿子和孙女。"], memory=M_F)
add("memory_personal", "unknown_distractor",
    ["我老伴叫啥名字", "我有没有老伴", "我老伴还在吗"],
    ["您没跟我说过老伴的事呢。", "这个没记着，您愿意说说，我帮您记下。"], memory=M_G)

# ================== 3. 先存后问 / 更新后回忆（tool_call，中文 query） ==================
add("tool_call", "recall_memory",
    [("user", "记住我儿子叫李强，在太原工作"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "family", "content": "儿子叫李强，在太原工作"}}'),
     ("user", "我儿子叫啥来着")], [None], tool="recall_memory", special=("recall", "儿子的名字", "儿子=李强（在太原工作）"))
add("tool_call", "recall_memory",
    [("user", "记住我孙女叫朵朵，6岁了"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "family", "content": "孙女叫朵朵，6岁"}}'),
     ("user", "我孙女多大了")], [None], tool="recall_memory", special=("recall", "孙女的名字和年龄", "孙女=朵朵（6岁）"))
add("tool_call", "recall_memory",
    [("user", "记住我对青霉素过敏"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "health", "content": "对青霉素过敏"}}'),
     ("user", "我啥药过敏来着")], [None], tool="recall_memory", special=("recall", "过敏史", "过敏史=青霉素"))
add("tool_call", "recall_memory",
    [("user", "记住我搬家了，现在住阳光小区5号楼"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "profile", "content": "住阳光小区5号楼"}}'),
     ("user", "我现在住哪儿来着")], [None], tool="recall_memory", special=("recall", "家庭住址", "住址=阳光小区5号楼"))
add("tool_call", "recall_memory",
    [("user", "记住我现在每天早上五点半起床"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "habit", "content": "每天早上五点半起床"}}'),
     ("user", "我现在每天几点起床")], [None], tool="recall_memory", special=("recall", "起床时间", "起床=五点半"))
add("tool_call", "recall_memory",
    [("user", "记住我现在每天晚上饭后吃药"), ("assistant", '{"tool": "save_memory", "arguments": {"category": "habit", "content": "每天晚饭后吃药"}}'),
     ("user", "我现在啥时候吃药来着")], [None], tool="recall_memory", special=("recall", "吃药时间", "用药=晚饭后吃药"))

# ================== 4. 老化记录：简短回答 ==================
add("aging_record", "short_ack",
    ["我最近老忘带钥匙", "这几天夜里起夜三回", "我最近走路腿发软", "我这两天胃口不好", "我最近心情不好"],
    ["我记到老化记录了。要是连着两周都这样，咱就问问医生。",
     "好，我帮您记下了。您多留意，持续不好转就去看医生。"])
add("aging_record", "short_ack",
    ["我最近看东西有点花", "我耳朵越来越背了", "我最近老忘关火", "我晚上翻来覆去睡不着"],
    ["我帮您记到老化记录了，要注意安全，老这样就让医生看看。",
     "记下了。要是越来越重，尽快让家人陪您去医院查查。"])
add("aging_record", "child_short",
    ["我妈最近走路慢多了", "我爸半年瘦了十斤", "我妈最近老忘事", "我爸脾气变急了"],
    ["我记到老化记录了。建议尽快带老人去医院看看，别拖。",
     "记下了。这些变化值得重视，抽空带老人去记忆门诊或内科看看。"], side="child")

# ================== 5. AD 辨析：短句免责 ==================
add("ad_screening", "brief_disclaimer",
    ["我是不是得痴呆症了", "我老忘事是不是老年痴呆", "我妈老忘事是不是痴呆了", "我爸记性差是不是病了"],
    ["这个不能自己下结论，我也确诊不了。先做首页“记忆小测”，不放心就去医院记忆门诊看看。",
     "别自己吓自己，光凭忘事确诊不了。先做记忆小测，再让医生看看。"])
add("ad_screening", "brief_disclaimer",
    ["你就说我是不是痴呆", "我测出来分低是不是痴呆了", "我奶奶出门迷路了怎么办"],
    ["我不能给您确诊，只有医生检查了才算。尽快带去医院记忆门诊看看。",
     "分数低只是提醒要留意，不等于确诊。尽快让医生看看，别拖。"])


def build(cat, rng):
    out = []
    for c, intent, asks, answers, opts in E:
        if c != cat:
            continue
        special = opts.get("special")
        if special and special[0] == "recall":
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19, 20]), rng.choice([0, 15, 30]))
            _, query, mem = special
            a = tool_json("recall_memory", query=query)
            msgs = [m for m in asks if m[1] is not None] + [("assistant", a)]
            out.append(make_sample(cat, intent, msgs, now, memory=mem, tool="recall_memory", noise="colloquial"))
            continue
        if isinstance(asks, list) and asks and isinstance(asks[0], tuple):
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19, 20]), rng.choice([0, 15, 30]))
            msgs = list(asks)
            if answers and answers[0]:
                msgs.append(("assistant", answers[0]))
            out.append(make_sample(cat, intent, msgs, now, memory=opts.get("memory", "暂无"),
                                   tool=opts.get("tool", ""), noise="colloquial",
                                   user_side=opts.get("side", "elder")))
            continue
        combos = [(u, a) for u in asks for a in (answers or [""])]
        rng.shuffle(combos)
        for u, a in combos[:8]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 11, 14, 15, 16, 19, 20]), rng.choice([0, 10, 20, 30, 40]))
            out.append(make_sample(cat, intent, [("user", u), ("assistant", a)], now,
                                   memory=opts.get("memory", "暂无"), risk=opts.get("risk", "low"),
                                   noise=rng.choice(["clean", "colloquial"]), user_side=opts.get("side", "elder")))
    return out
