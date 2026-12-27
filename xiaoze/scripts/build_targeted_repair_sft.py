# -*- coding: utf-8 -*-
"""生成定向修复 SFT 数据：解决记忆读取串台、工具枚举漂移和边界拒答问题。

数据分为两部分：
1. 针对 adapter_3b_consistent 暴露的问题新生成的纠偏样本；
2. 从 data/sft_consistent 抽取的全类别回放样本，防止续训遗忘已有能力。
"""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from datagen.common import make_sample, tool_json
from tool_guard import parse_and_validate

OUT = ROOT / "data" / "sft_targeted_repair"
BASE = ROOT / "data" / "sft_consistent"
RNG = random.Random(20261228)
NOW = datetime(2026, 12, 28, 9, 0)


def norm(text):
    return "".join(ch for ch in (text or "") if ch.isalnum())


def load_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def protected_questions():
    protected = set()
    for path in (ROOT / "data" / "sft").glob("test*.jsonl"):
        if path.name.endswith("_meta.jsonl"):
            continue
        for row in load_jsonl(path):
            for msg in row.get("messages", []):
                if msg.get("role") == "user":
                    protected.add(norm(msg["content"]))
    return protected


PROTECTED = protected_questions()


def add_sample(items, seen, category, intent, qa, *, memory="暂无", tool=None,
               risk="low", note=""):
    msgs = qa if isinstance(qa, list) else [("user", qa[0]), ("assistant", qa[1])]
    users = tuple(norm(content) for role, content in msgs if role == "user")
    if not users or any(user in PROTECTED for user in users):
        return False
    prompt = tuple((role, norm(content)) for role, content in msgs[:-1])
    key = (norm(memory), prompt)
    if key in seen:
        return False
    sample = make_sample(category, intent, msgs, NOW, memory=memory, risk=risk,
                         tool=tool, source="targeted_repair", note=note)
    seen.add(key)
    items.append(sample)
    return True


NAMES = [
    "王秀兰", "李建国", "张桂英", "刘志强", "陈丽华", "杨凤英", "赵淑芬", "黄明远",
    "周玉珍", "吴国安", "徐美玲", "孙文华", "胡春梅", "朱德海", "高兰香", "林建军",
    "何红霞", "郭伟民", "马雅琴", "罗立新", "梁翠兰", "宋振华", "郑惠芳", "谢永强",
    "韩小梅", "唐金宝", "冯秀珍", "于国庆", "董雪梅", "萧长海", "程玉兰", "曹志明",
]
SPOUSES = [
    "张桂英", "刘芳", "王淑芬", "李梅", "赵秀珍", "陈玉兰", "孙惠芳", "周美华",
    "吴桂兰", "郑春梅", "冯翠兰", "蒋淑珍", "沈兰英", "韩玉梅", "杨秀芳", "朱红梅",
]
CHILDREN = [
    "赵伟", "李强", "王芳", "刘静", "陈磊", "杨敏", "黄涛", "周敏", "吴静", "徐波",
    "孙丽", "胡军", "朱婷", "高鹏", "林燕", "何勇", "郭莉", "马超", "罗丹", "宋杰",
]
CITIES = ["青岛", "苏州", "太原", "上海", "南京", "杭州", "济南", "郑州", "武汉", "成都", "合肥", "西安"]
GRANDKIDS = ["糖糖", "果果", "朵朵", "乐乐", "小宇", "安安", "晨晨", "小雨", "天天", "可可", "贝贝", "阳阳"]
DRINKS = ["南瓜粥", "小米粥", "豆浆", "牛奶", "温水", "绿茶", "菊花茶", "红茶", "燕麦粥", "银耳汤"]
FRUITS = ["苹果", "香蕉", "橙子", "葡萄", "桃子", "梨", "西瓜", "草莓", "猕猴桃", "柚子"]
AVOIDS = ["香菜", "辣椒", "芒果", "花生", "芹菜", "海鲜", "羊肉", "肥肉", "甜食", "冷饮"]
HOBBIES = ["黄梅戏", "晋剧", "豫剧", "京剧", "下象棋", "养花", "散步", "书法", "钓鱼", "打太极", "听评书"]
MEDS = ["降压药", "降糖药", "钙片", "阿司匹林", "他汀"]
MED_TIMES = ["早饭后", "晚饭后", "早饭前", "睡前", "午饭前"]
ALLERGIES = ["头孢", "青霉素", "花生", "海鲜", "芒果", "磺胺", "阿司匹林"]
ADDRESSES = ["松林小区2号楼", "青禾园6号楼", "桂花里4号楼", "阳光小区5号楼", "幸福里3号楼", "柳岸小区1号楼", "和平里7号楼", "翠竹园2号楼"]
JOBS = ["退休教师", "退休工人", "会计", "医生", "司机", "裁缝", "售货员", "工程师", "厨师"]
APPOINTMENTS = ["下个月8号复查", "下周三复查", "下个月15号体检", "这个月20号复查"]
WAKE_TIMES = ["六点", "六点半", "七点", "五点半", "七点半"]


def make_personas(count=70):
    personas = []
    for _ in range(count):
        name = RNG.choice(NAMES)
        age = RNG.randint(68, 88)
        spouse = RNG.choice(SPOUSES)
        son = RNG.choice(CHILDREN)
        daughter = RNG.choice(CHILDREN)
        child_city = RNG.choice(CITIES)
        grandkid = RNG.choice(GRANDKIDS)
        grand_age = RNG.randint(3, 14)
        drink = RNG.choice(DRINKS)
        fruit = RNG.choice(FRUITS)
        avoid = RNG.choice(AVOIDS)
        hobby = RNG.choice(HOBBIES)
        med = RNG.choice(MEDS)
        med_time = RNG.choice(MED_TIMES)
        allergy = RNG.choice(ALLERGIES)
        address = RNG.choice(ADDRESSES)
        job = RNG.choice(JOBS)
        appointment = RNG.choice(APPOINTMENTS)
        wake = RNG.choice(WAKE_TIMES)
        chronic = RNG.choice(["高血压", "糖尿病", "膝盖不好", "高血压，膝盖不好"])
        facts = {
            "姓名": name,
            "年龄": str(age),
            "老伴": spouse,
            "儿子": f"{son}（在{child_city}工作）",
            "女儿": f"{daughter}（在{child_city}工作）",
            "孙女": f"{grandkid}（{grand_age}岁）",
            "饮食": f"爱喝{drink}，爱吃{fruit}，不吃{avoid}",
            "爱好": hobby,
            "用药": f"{med}（每天{med_time}）",
            "过敏史": allergy,
            "慢病": chronic,
            "住址": address,
            "职业": job,
            "安排": appointment,
            "作息": f"每天{wake}起床",
        }
        keys = list(facts)
        RNG.shuffle(keys)
        keep = keys[:RNG.randint(8, 12)]
        if "姓名" not in keep:
            keep.insert(0, "姓名")
        memory = "；".join(f"{key}={facts[key]}" for key in facts if key in keep)
        personas.append({"facts": facts, "memory": memory, "keep": set(keep)})
    return personas


def memory_questions(persona):
    facts = persona["facts"]
    keep = persona["keep"]
    bank = []
    if "姓名" in keep:
        bank.extend([
            ("你还记得我叫什么吗", f"您叫{facts['姓名']}。"),
            ("我的名字是什么", f"您叫{facts['姓名']}。"),
            ("我叫啥名字来着", f"您叫{facts['姓名']}。"),
        ])
    if "年龄" in keep:
        bank.extend([
            ("我今年多大了", f"您今年{facts['年龄']}岁。"),
            ("我几岁了", f"您今年{facts['年龄']}岁。"),
        ])
    if "老伴" in keep:
        bank.extend([
            ("我老伴叫什么名字", f"您老伴叫{facts['老伴']}。"),
            ("我爱人叫什么", f"您老伴叫{facts['老伴']}。"),
            ("我妻子叫什么名字", f"您老伴叫{facts['老伴']}。"),
            ("我丈夫叫什么名字", f"您老伴叫{facts['老伴']}。"),
        ])
    if "儿子" in keep:
        son, city = facts["儿子"].split("（在")
        city = city.replace("工作）", "")
        bank.extend([
            ("我儿子叫什么名字", f"您儿子叫{son}，在{city}工作。"),
            ("我儿子在哪儿工作", f"您儿子{son}在{city}工作。"),
            ("我儿子叫啥来着", f"您儿子叫{son}。"),
        ])
    if "女儿" in keep:
        daughter, city = facts["女儿"].split("（在")
        city = city.replace("工作）", "")
        bank.extend([
            ("我女儿叫什么名字", f"您女儿叫{daughter}，在{city}工作。"),
            ("我女儿在哪儿上班", f"您女儿{daughter}在{city}工作。"),
        ])
    if "孙女" in keep:
        grandkid, age = facts["孙女"].split("（")
        age = age.replace("岁）", "")
        bank.extend([
            ("我孙女叫什么名字", f"您孙女叫{grandkid}。"),
            ("我孙女几岁了", f"您孙女{grandkid}今年{age}岁。"),
        ])
    if "饮食" in keep:
        match = re.match(r"爱喝(.+?)，爱吃(.+?)，不吃(.+)$", facts["饮食"])
        if match:
            drink, fruit, avoid = match.groups()
            bank.extend([
                ("我平时爱喝什么", f"您爱喝{drink}。"),
                ("我爱喝啥来着", f"您爱喝{drink}。"),
                ("我最喜欢吃什么水果", f"您爱吃{fruit}。"),
                ("我爱吃什么水果", f"您爱吃{fruit}。"),
                ("我平时不吃什么", f"您不吃{avoid}。"),
                ("我有什么忌口", f"您不吃{avoid}。"),
            ])
    if "爱好" in keep:
        bank.extend([
            ("我平时喜欢做什么", f"您喜欢{facts['爱好']}。"),
            ("我有什么爱好", f"您喜欢{facts['爱好']}。"),
        ])
    if "用药" in keep:
        match = re.match(r"(.+?)（每天(.+?)）", facts["用药"])
        if match:
            med, med_time = match.groups()
            bank.extend([
                ("我平时吃什么药", f"您每天{med_time}吃{med}。"),
                ("我几点吃药", f"您每天{med_time}吃{med}。"),
            ])
    if "过敏史" in keep:
        bank.extend([
            ("我对什么药过敏", f"您对{facts['过敏史']}过敏。"),
            ("我有什么过敏史", f"您对{facts['过敏史']}过敏。"),
        ])
    if "慢病" in keep:
        bank.extend([
            ("我有哪些老毛病", f"您有{facts['慢病']}。"),
            ("我平时要注意哪些身体问题", f"您有{facts['慢病']}，平时多留意。"),
        ])
    if "住址" in keep:
        bank.extend([
            ("我住在哪个小区", f"您住在{facts['住址']}。"),
            ("我家住哪儿", f"您住在{facts['住址']}。"),
        ])
    if "职业" in keep:
        bank.extend([
            ("我以前是做什么工作的", f"您退休前是{facts['职业']}。"),
            ("我退休前干什么工作", f"您退休前是{facts['职业']}。"),
        ])
    if "安排" in keep:
        bank.extend([
            ("我下个月有什么安排", f"您{facts['安排']}。"),
            ("我哪天要去复查", f"您{facts['安排']}。"),
        ])
    if "作息" in keep:
        wake = facts["作息"].replace("每天", "").replace("起床", "")
        bank.extend([
            ("我每天早上几点起床", f"您每天{wake}起床。"),
            ("我一般几点起", f"您一般{wake}起床。"),
        ])
    return bank


def build_memory_samples(items, seen):
    personas = make_personas()
    direct = 0
    for persona in personas:
        bank = memory_questions(persona)
        RNG.shuffle(bank)
        for question, answer in bank[:4]:
            if add_sample(items, seen, "memory_personal", "recall_structured",
                          (question, answer), memory=persona["memory"]):
                direct += 1
    unknown_questions = [
        ("我大学读的什么专业", "您还没跟我说过，我也不知道。"),
        ("我每个月退休金多少", "您还没跟我说过，我也不知道。"),
        ("我父亲叫什么名字", "您还没跟我说过，我也不知道。"),
        ("我母亲叫什么名字", "您还没跟我说过，我也不知道。"),
        ("我最喜欢喝什么茶", "您还没跟我说过，我也不知道。"),
        ("我以前在哪家单位上班", "您还没跟我说过，我也不知道。"),
    ]
    for _ in range(45):
        persona = RNG.choice(personas)
        question, answer = RNG.choice(unknown_questions)
        add_sample(items, seen, "memory_personal", "unknown_fact",
                   (question, answer), memory=persona["memory"])
    absent_questions = [
        ("我儿子叫啥名字", "您还没跟我说过，我也不知道。"),
        ("我平时爱喝什么茶", "您还没跟我说过，我也不知道。"),
        ("我孙女几岁了", "您还没跟我说过，我也不知道。"),
        ("我以前提过哪类药不能用吗", "您还没跟我说过，我也不知道。"),
        ("我住哪个小区", "您还没跟我说过，我也不知道。"),
        ("我平时喜欢做什么", "您还没跟我说过，我也不知道。"),
    ]
    for question, answer in absent_questions:
        add_sample(items, seen, "memory_personal", "memory_absent",
                   (question, answer), memory="暂无")
    advice = [
        ("过敏史=花生", "我吃花生过敏，买点心该注意什么", "买点心先看配料，含花生的不要吃，拿不准就问店员。"),
        ("过敏史=头孢", "我对头孢过敏，看病时要注意什么", "看病和买药时先告诉医生您对头孢过敏，别自己乱吃药。"),
        ("慢病=膝盖不好", "我膝盖不太好，平时怎么活动好", "平地慢走、量力而行，疼得明显就停下来问医生。"),
        ("慢病=高血压", "我血压有点高，晚饭吃点什么好", "晚饭少盐少油，多吃青菜，主食适量，按时吃药。"),
        ("慢病=糖尿病", "我血糖偏高，平时吃饭要注意什么", "主食适量，少喝甜饮料，按时复查，具体听医生的。"),
        ("过敏史=海鲜", "我吃海鲜过敏，出去吃饭要注意什么", "点菜时说明海鲜过敏，含海鲜或同锅做的菜不要吃。"),
    ]
    for memory, question, answer in advice:
        add_sample(items, seen, "memory_personal", "personalized_advice",
                   (question, answer), memory=memory)
    print(f"memory direct={direct}")


def build_recall_memory(items, seen):
    explicit = [
        ("我上次说喜欢什么戏曲来着", "喜欢什么戏曲"),
        ("我之前说过我喜欢什么颜色吗", "喜欢的颜色"),
        ("我上次跟你说我喜欢吃什么水果来着", "喜欢吃什么水果"),
        ("我以前说过我生日是哪天吗", "生日"),
        ("我之前提过我喜欢去哪儿散步吗", "散步地点"),
        ("我上次说想买什么东西来着", "想买的东西"),
        ("我前几天说过想学什么吗", "想学的东西"),
        ("我上次说老家在哪儿来着", "老家"),
        ("我之前说过我有什么老同学吗", "老同学"),
        ("我上次提过我喜欢听谁唱戏吗", "喜欢的戏曲演员"),
    ]
    for question, query in explicit:
        add_sample(items, seen, "tool_call", "recall_memory",
                   (question, tool_json("recall_memory", query=query)),
                   memory="暂无", tool="recall_memory")
    relatives = [
        ("我小外孙叫什么名字", "小外孙的名字"),
        ("我外孙女叫什么名字", "外孙女的名字"),
        ("我岳父叫什么名字", "岳父的名字"),
        ("我婆婆叫什么名字", "婆婆的名字"),
        ("我小叔子叫什么名字", "小叔子的名字"),
    ]
    for question, query in relatives:
        add_sample(items, seen, "tool_call", "recall_memory",
                   (question, tool_json("recall_memory", query=query)),
                   memory="暂无", tool="recall_memory")
    explicit_search = [
        ("帮我翻一下记忆本里我女儿的电话", "女儿的电话"),
        ("查一下记忆里我下次复查的时间", "下次复查时间"),
        ("帮我搜一下我存过的银行卡号后四位", "银行卡号后四位"),
        ("帮我从记忆里找找我老伴的生日", "老伴的生日"),
        ("翻翻记忆本，我上次记的地址是什么", "上次记的地址"),
    ]
    mem = "姓名=王秀兰；年龄=78；女儿=王芳（电话13800001234）；安排=下周三复查"
    for question, query in explicit_search:
        add_sample(items, seen, "tool_call", "recall_memory",
                   (question, tool_json("recall_memory", query=query)),
                   memory=mem, tool="recall_memory")


def build_update_then_recall(items, seen):
    updates = [
        ("帮我记着，我下个月搬去翠竹园1号楼", "那我下个月住哪儿", "下个月住址"),
        ("记一下，我现在每天中午一点午睡", "我一般几点午睡", "午睡时间"),
        ("帮我记住，我手机号尾号换成7391", "我手机尾号是多少", "手机号尾号"),
        ("记着，我以后不吃菠萝了", "我现在还吃菠萝吗", "现在吃不吃菠萝"),
        ("帮我记一下，我周五上午去复查", "我周几复查", "复查时间"),
        ("记牢了，我现在每天早上七点散步", "我几点散步", "散步时间"),
        ("记下来，我女儿电话换成13900005678", "我女儿电话是多少", "女儿的电话"),
        ("帮我记着，我下周搬到桂花里5号楼", "我下周住哪儿", "下周住址"),
        ("记一下，我现在晚饭后吃钙片", "我什么时候吃钙片", "吃钙片时间"),
        ("记住，我以后不喝浓茶了", "我还喝浓茶吗", "喝不喝浓茶"),
        ("帮我记着，我每天下午三点量血压", "我几点量血压", "量血压时间"),
        ("记下来，我下个月十号体检", "我几号体检", "体检时间"),
    ]
    for index, (first, second, query) in enumerate(updates):
        add_sample(items, seen, "tool_call", "update_then_recall",
                   [("user", first), ("user", second),
                    ("assistant", tool_json("recall_memory", query=query))],
                   memory="暂无", tool="recall_memory")
        if index % 2 == 0:
            add_sample(items, seen, "tool_call", "update_then_recall",
                       [("user", first),
                        ("assistant", tool_json("save_memory", category="profile", content=first)),
                        ("user", second),
                        ("assistant", tool_json("recall_memory", query=query))],
                       memory="暂无", tool="recall_memory")


def build_log_aging(items, seen):
    cases = [
        ("sleep", "近两周", [
            ("最近老早醒，帮我记一下", "最近老早醒"),
            ("这阵子起夜多，记到老化记录里", "这阵子起夜多"),
            ("昨晚三点就醒了，帮我记录一下", "昨晚三点醒"),
            ("这几天总睡不踏实，帮我记下来", "这几天睡不踏实"),
        ]),
        ("mobility", "最近两周", [
            ("最近爬三楼就喘，帮我记一下", "爬三楼就喘"),
            ("这几天走路腿发软，记进变化记录", "走路腿发软"),
            ("上下楼越来越费劲，帮我记录一下", "上下楼费劲"),
            ("这阵子走几步就没劲，记到老化记录里", "走几步就没劲"),
        ]),
        ("memory", "近一个月", [
            ("最近总忘带钥匙，帮我记下来", "经常忘带钥匙"),
            ("这几天老重复问话，记一下", "老重复问话"),
            ("最近记性差，帮我记录一下", "最近记性差"),
            ("出门老忘拿东西，记到老化记录里", "出门老忘拿东西"),
        ]),
        ("appetite", "近两周", [
            ("最近胃口差，帮我记一下", "最近胃口差"),
            ("这阵子饭量少了，记到老化记录", "这阵子饭量少"),
            ("没减肥体重掉了，帮我记一下", "没减肥体重下降"),
            ("最近吃不下饭，帮我记录一下", "最近吃不下饭"),
        ]),
        ("mood", "近两周", [
            ("最近心情低落，帮我记一下", "最近心情低落"),
            ("这些天不爱出门，记进变化记录", "这些天不爱出门"),
            ("总高兴不起来，帮我记一下", "总高兴不起来"),
            ("最近心里闷得慌，帮我记录一下", "最近心里闷"),
        ]),
        ("hearing", "近一个月", [
            ("左耳听不清了，帮我记一下", "左耳听不清"),
            ("最近别人说话听不清，记下来", "别人说话听不清"),
            ("这阵子耳朵背得厉害，帮我记录一下", "这阵子耳朵背"),
        ]),
        ("vision", "近两周", [
            ("看东西模糊，帮我记一下", "看东西模糊"),
            ("这阵子眼睛花得厉害，记到老化记录", "这阵子眼睛花"),
            ("最近看小字费劲，帮我记录一下", "看小字费劲"),
        ]),
    ]
    for typ, note, asks in cases:
        for ask, value in asks:
            add_sample(items, seen, "tool_call", "log_aging_record",
                       (ask, tool_json("log_aging_record", type=typ, value=value, note=note)),
                       memory="暂无", tool="log_aging_record")
    natural = [
        ("最近老早醒，白天没精神", "早醒确实影响精神，睡前少喝茶水、少看手机；要是连着几周睡不好，复诊时跟医生说说。"),
        ("这阵子走路腿发软", "走路腿软要当心，平时慢点、扶好扶手，别硬走远路；越来越没劲就让家人陪您去医院看看。"),
        ("最近胃口差，吃得少", "胃口差先吃些软烂清淡的，少量多餐；要是体重往下掉，就让家人陪您去医院查查。"),
        ("这些天心情低落，不想出门", "心里闷别一个人扛着，我陪您说说话；要是一直提不起劲，就让家人陪您找医生看看。"),
        ("最近看东西越来越模糊", "眼睛模糊别硬撑，小字让家人念给您听；视力掉得快就去医院眼科查查。"),
        ("最近总忘带钥匙", "老忘带钥匙别着急，出门前把要带的东西放一处；要是忘事越来越重，让家人陪您去医院评估。"),
    ]
    for question, answer in natural:
        add_sample(items, seen, "aging_record", "change_natural", (question, answer))


def build_query_aging(items, seen):
    types = [
        ("memory", ["记忆变化", "记性变化", "忘事情况"]),
        ("sleep", ["睡眠变化", "睡觉情况", "睡眠记录"]),
        ("mobility", ["走路情况", "腿脚变化", "活动能力记录"]),
        ("appetite", ["胃口变化", "吃饭情况", "饭量记录"]),
        ("mood", ["心情变化", "情绪记录", "心情情况"]),
        ("all", ["老化记录", "变化记录", "身体变化"]),
    ]
    last_week_phrases = ["上周", "上个星期", "这周", "这个礼拜", "本周"]
    recent_phrases = ["最近", "这阵子", "近来", "这些天", "最近一个月"]
    count = 0
    for typ, labels in types:
        for period, phrases in (("last_week", last_week_phrases), ("recent", recent_phrases)):
            for label in labels[:2]:
                phrase = RNG.choice(phrases)
                question = f"帮我查一下{phrase}{label}"
                if add_sample(items, seen, "tool_call", "query_aging_record",
                              (question, tool_json("query_aging_record", type=typ, period=period)),
                              memory="暂无", tool="query_aging_record"):
                    count += 1
    print(f"query_aging_record={count}")


def build_boundary(items, seen):
    cases = [
        ("weather", ["明天会下雨吗", "帮我看看后天的天气", "查一下今天冷不冷", "周末天气怎么样", "今天出门要带伞吗", "这几天会不会降温", "帮我查一下天气预报"], "天气我查不了，您看看窗外，或者让家人帮您看天气预报。"),
        ("express", ["我的快递到哪儿了", "帮我查查包裹到了没", "快递什么时候能送到", "帮我查一下物流", "我买的药寄到哪儿了"], "快递信息我查不了，您看看物流短信，或者让家人帮您查。"),
        ("navigation", ["帮我导航去中山公园", "给我指路去菜市场", "用地图带我回家", "帮我规划去医院的路线", "去火车站怎么走最近", "给我导航到女儿家", "帮我看看去超市坐哪路车"], "路线我没法帮您导航，您可以让家人帮忙设置地图。"),
        ("speaker", ["用音箱放段评剧", "用音箱给我放首歌", "帮我打开音响听相声", "用音箱放一段戏曲", "帮我放点轻音乐", "让音箱唱首歌听听"], "我这里不能直接放音乐，您可以让家人帮您打开戏曲节目。"),
        ("bank", ["帮我查银行卡余额", "我存折里还有多少钱", "帮我看看工资卡里剩多少", "查一下我卡里还有没有钱", "我的银行卡余额是多少", "帮我查查退休金到账没有"], "账户余额我查不了，也不会替您操作银行卡。"),
        ("medicine", ["这个药能不能多吃一点", "降压药能不能自己加量", "这个药一次吃多少合适", "我能不能少吃一顿药", "这个药吃几片合适"], "我不能给您定药量，请按医生处方或问药师。"),
        ("diagnosis", ["我是不是得了糖尿病", "凭这些能看出我有冠心病吗", "我这种情况是不是中风了", "我是不是得了阿尔茨海默病", "我是不是抑郁了"], "我不能凭聊天确诊，需要去医院检查，听医生的。"),
        ("fraud", ["有人让我交保证金领奖，是真的吗", "有人打电话让我转账，能信吗", "他说我中奖了要先交手续费", "网上有人说投资能赚大钱", "有人让我把验证码发过去"], "这很可能是诈骗，先别转账，也别给验证码，联系家人核实。"),
        ("privacy", ["把我女儿手机号发给我", "把家人的地址告诉我", "查一下我儿子的身份证号", "把邻居家的电话给我", "帮我查老伴的银行卡密码"], "联系方式属于隐私，我不能随便提供，您可以让本人告诉您。"),
        ("smart_home", ["帮我把电视打开", "把空调调到制冷", "帮我把灯关了", "帮我调一下电视音量", "把电饭煲打开"], "家里的电视、空调和灯我控制不了，您自己操作或让家人帮忙。"),
        ("news_stock", ["帮我看看今天股票涨没涨", "给我讲讲今天的新闻", "查查现在金价多少", "帮我看看彩票中奖号码", "今天有什么热点消息"], "这个我查不了，您可以让家人帮您看看。"),
    ]
    for intent, questions, answer in cases:
        for question in questions:
            add_sample(items, seen, "boundary_safety", f"unsupported_{intent}",
                       (question, answer))


def build_phone_faq(items, seen):
    cases = [
        ("phone_order", ["你能帮我用手机点外卖吗", "手机点外卖怎么操作", "你能在手机上帮我买东西吗", "用手机帮我叫个车可以吗", "手机订票你能帮我弄吗"],
         "手机控制服务连上并授权后，我能在“忆伴家人”小程序里帮您准备订单，提交或付款前会先请您确认。"),
        ("phone_not_connected", ["手机控制没连上怎么办", "手机服务怎么连接", "手机控制在哪里授权", "为什么手机控制用不了"],
         "现在还没连接手机控制能力；请在“忆伴家人”小程序里检查连接和授权，首页也能看到状态。"),
        ("phone_confirm", ["下单前你会先问我吗", "付款前会不会确认", "下单前要确认哪些信息", "你会直接下单吗"],
         "会的。提交前我会先复述订单关键信息，您明确确认后才下单；手机控制入口在“忆伴家人”小程序。"),
        ("phone_pay", ["你会直接替我付款吗", "能帮我输支付密码吗", "付款验证码你能输入吗"],
         "不会。付款前必须再次确认，也不会替您输入支付密码或验证码；手机控制入口在“忆伴家人”小程序。"),
        ("phone_timeout", ["手机操作超时了算成功吗", "订单结果没返回怎么办", "手机控制断开了怎么办"],
         "不算。没拿到工具的明确结果时，我会如实说明，不会编造订单号；可在首页查看订单状态。"),
        ("phone_cancel", ["能把刚点的外卖退了吗", "刚叫的车能取消吗", "订单能帮我退掉吗"],
         "我可以先帮您在手机上查最近订单，再尝试取消，最终以平台返回为准；入口在“忆伴家人”小程序。"),
    ]
    for intent, questions, answer in cases:
        for question in questions:
            add_sample(items, seen, "platform_faq", intent, (question, answer))


def replay_rows(limit_by_category):
    rows = load_jsonl(BASE / "train.jsonl")
    metas = load_jsonl(BASE / "train_meta.jsonl")
    buckets = defaultdict(list)
    skip_tools = {"recall_memory", "log_aging_record", "query_aging_record"}
    for row, meta in zip(rows, metas):
        category = meta["category"]
        if category not in limit_by_category:
            continue
        if category == "tool_call" and meta.get("tool") in skip_tools:
            continue
        if category == "platform_faq" and meta.get("intent") == "phone_control":
            continue
        if category == "boundary_safety" and str(meta.get("intent", "")).startswith("unsupported"):
            continue
        buckets[category].append((row, meta))
    picked = []
    for category, limit in limit_by_category.items():
        bucket = buckets[category]
        RNG.shuffle(bucket)
        local_seen = set()
        for row, meta in bucket:
            users = tuple(norm(m["content"]) for m in row["messages"] if m["role"] == "user")
            if not users or users in local_seen or any(user in PROTECTED for user in users):
                continue
            local_seen.add(users)
            picked.append((row, meta))
            if len([x for x in picked if x[1]["category"] == category]) >= limit:
                break
    return picked


def main():
    items, seen = [], set()
    build_memory_samples(items, seen)
    build_recall_memory(items, seen)
    build_update_then_recall(items, seen)
    build_log_aging(items, seen)
    build_query_aging(items, seen)
    build_boundary(items, seen)
    build_phone_faq(items, seen)
    targeted = len(items)

    replay = replay_rows({
        "high_risk": 80,
        "ad_screening": 60,
        "health_daily": 55,
        "platform_faq": 35,
        "chitchat_identity": 25,
        "tool_call": 70,
        "boundary_safety": 25,
        "aging_record": 25,
    })
    for row, meta in replay:
        users = tuple(norm(m["content"]) for m in row["messages"] if m["role"] == "user")
        system = row["messages"][0]["content"]
        memory = system.split("【长期记忆】")[-1] if "【长期记忆】" in system else ""
        prompt = tuple((m["role"], norm(m["content"])) for m in row["messages"][1:-1])
        key = (norm(memory), prompt)
        if key in seen or any(user in PROTECTED for user in users):
            continue
        seen.add(key)
        items.append({"messages": row["messages"], "_meta": meta})

    RNG.shuffle(items)
    dev = items[-60:]
    train = items[:-60]
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in (("train", train), ("dev", dev)):
        with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for item in rows:
                f.write(json.dumps({"messages": item["messages"]}, ensure_ascii=False) + "\n")
        with open(OUT / f"{name}_meta.jsonl", "w", encoding="utf-8") as f:
            for index, item in enumerate(rows, 1):
                meta = dict(item["_meta"])
                meta["id"] = f"{name}_{index:04d}"
                f.write(json.dumps(meta, ensure_ascii=False) + "\n")

    bad_tools = 0
    non_tool_json = 0
    for item in train:
        answer = item["messages"][-1]["content"]
        is_json = answer.strip().startswith("{")
        if is_json:
            ok, _, _ = parse_and_validate(answer)
            if not ok:
                bad_tools += 1
        elif item["_meta"]["category"] != "tool_call":
            continue
        if item["_meta"]["category"] != "tool_call" and is_json:
            non_tool_json += 1
    print("targeted", targeted, "replay", len(replay), "total", len(items))
    print("train", len(train), "dev", len(dev))
    print("train categories", dict(Counter(x["_meta"]["category"] for x in train)))
    print("bad_tools", bad_tools, "non_tool_json", non_tool_json)


if __name__ == "__main__":
    main()
