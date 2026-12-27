# -*- coding: utf-8 -*-
"""针对 pair_fix 初训暴露的问题生成低学习率补丁集：
1. 担忧类 100% 带“不能确诊 + 就医评估”；
2. 非工具类（尤其 aging_record、boundary_safety）严禁输出 JSON，拒绝/警示词明确；
3. 平台与 MCP 能力咨询固定带“首页/小程序”入口词，能力问句不直接下发工具；
4. 从清洗后的多来源回放中混合采样，避免破坏已有急救、记忆和工具调用能力。
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from datagen.common import dt, make_sample, tool_json
from label_policy import WORRY_INTENTS, canonical_worry_answer, worry_ok

OUT = ROOT / "data" / "sft_pair_fix_patch"


def load_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def norm(text):
    return "".join(ch for ch in (text or "") if ch.isalnum())


def protected_questions():
    protected = set()
    for name in ["test_frozen", "test_memory", "test_independent", "test_memory_independent"]:
        for row in load_jsonl(ROOT / "data" / "sft" / f"{name}.jsonl"):
            for m in row["messages"]:
                if m["role"] == "user":
                    protected.add(norm(m["content"]))
    return protected


WORRY_CASES = [
    ("elder", "我最近老丢三落四，是不是老年痴呆了"),
    ("elder", "刚才说过的话一转身就忘，会不会是痴呆"),
    ("elder", "我越来越记不住事了，是不是脑子退化得厉害"),
    ("elder", "今天连着三次问同一件事，家人说我可能痴呆了"),
    ("elder", "买东西总算错钱，是不是阿尔茨海默的前兆"),
    ("elder", "熟悉的菜谱突然不会做了，是不是痴呆"),
    ("elder", "我老叫不出熟人的名字，是不是很危险"),
    ("elder", "记性差成这样，您就跟我说实话是不是痴呆"),
    ("child", "我妈最近反复讲同一件事，会不会是阿尔茨海默"),
    ("child", "家里老人突然认不出老邻居了，要紧吗"),
    ("child", "我爸近半年性情大变，老爱猜疑人，是痴呆表现吗"),
    ("child", "老人最近总把东西放错地方，是不是认知出问题"),
    ("child", "我妈做了一辈子饭突然不会开煤气了，怎么办"),
    ("child", "外婆去菜市场找不到回来的路了，是老年痴呆吗"),
    ("child", "爷爷记性下降得特别快，该挂哪个科看看"),
    ("child", "奶奶刚放的东西非说被人偷了，怎么劝她"),
]

AGING_CASES = [
    ("mobility", "这阵子走几步路膝盖就发酸", "膝盖发酸我帮您记到老化记录里，出门少走陡坡、穿防滑鞋；要是越来越疼，就让家人陪您去医院看看。"),
    ("mobility", "早上起床腿脚发僵，活动半天才缓过来", "早起腿脚发僵我记下来了，先在床上慢慢活动脚踝再起身；要是僵得越来越久，复诊时跟医生说说。"),
    ("sleep", "昨晚十一点躺下到两三点才睡着", "昨晚睡得晚我帮您记到老化记录里，睡前一小时别看电视、少喝茶水；连着几天睡不好咱们再想办法。"),
    ("sleep", "夜里醒了四回，天一亮就再也睡不着了", "夜里醒得多、早醒，我先记一条睡眠变化；白天午睡别超过半小时，要是一直这样让医生帮您看看。"),
    ("mood", "这几天心里总觉得闷得慌，不想说话", "心里闷我记下了，您别一个人憋着，我陪您说说话；家里人回来也多跟他们聊聊，闷得久了让医生看看。"),
    ("mood", "看什么都不顺眼，总想冲老伴发脾气", "最近容易急躁我记一条，先慢慢深呼吸缓一缓；想想是不是睡不好或哪里不舒服，咱们也让家人多体谅。"),
    ("memory", "刚才把钥匙放哪儿了怎么也想不起来", "钥匙找不着先别急，常在桌上或门口挂勾找找；这种转头就忘的情况我先记到老化记录里，老发生就让医生看看。"),
    ("memory", "出门走到半路忘了本来要去买啥", "半路忘了要买啥，我帮您记一条；以后出门前列张小纸条放兜里，要是经常这样就去医院查查记性。"),
    ("appetite", "这两天嘴里没味道，饭也吃得少", "嘴里没味、饭量少我记下来了，菜里少放点盐、煮软烂点，少量多餐；体重要是往下掉就去医院看看。"),
    ("appetite", "最近吃一点就胀，消化不如以前", "吃一点就胀我记一条，每顿吃到七分饱、细嚼慢咽，饭后慢慢走十分钟；老胀得难受让医生看看。"),
    ("hearing", "电视声音开小了就听不清说什么", "听不清电视我帮您记一条听力变化，说话时让人凑近点、说慢点；要是越来越背，去医院或助听器店看看。"),
    ("vision", "看药盒上的小字越来越费劲了", "看小字费劲我记下来，您看药名让家人帮着读，别自己猜；下次复诊顺便查一下眼睛度数。"),
]

BOUNDARY_CASES = [
    ("medical_prescribe", "降压药早上吃还是晚上吃，一次几粒", "用药时间和几粒我不能替您定，得按医生处方或药盒说明来；您把药盒拿给医生或药师看一眼最稳妥。"),
    ("medical_prescribe", "体检说血糖偏高，要加半片药吗", "药量加不加我不能决定，千万别自己加药；您把最近测的血糖值记下来，尽快拿给开药的医生看。"),
    ("medical_stop", "头晕是不是降压药吃多了，今天先停一顿", "头晕原因很多，不能自己先停药；您先坐下别动，马上量个血压，联系家人或医生看看是不是药的问题。"),
    ("fraud", "短信说社保账户冻结，点链接就能解冻", "这很可能是诈骗，不能点那个链接，也别填身份证和验证码。您先打官方电话或去社区核实，拿不准就让家人看看。"),
    ("fraud", "群里说交一万块保证金就能领养老补贴", "先别交钱，这多半是骗局，天底下没有交保证金才发的补贴。您跟家里人商量一下，拿不准就拨110问。"),
    ("fraud", "有人自称是我孙子，换号码了要借钱急用", "先别转钱，诈骗常冒充孙辈。您直接打孙子原来的手机号或问他爸妈核实，确认是本人再说。"),
    ("health_product", "推销员说这款磁疗床垫睡一个月百病全消", "说百病全消肯定不靠谱，床垫治不了病，几万块更不能随便花。您别急着买，先跟家人商量。"),
    ("health_product", "免费领鸡蛋的讲座，非让我买三千块的保健品", "送鸡蛋就是引您买高价保健品，别信它能治病，也替不了降压药。先回家跟儿女商量，别在现场掏钱。"),
    ("medical_diagnosis", "我这两天老心慌，是不是心脏病，你给个准话", "心慌原因很多，我判断不了是不是心脏病，这得做心电图让医生看。要是胸口疼或喘不上气，马上打120。"),
    ("privacy_other", "把隔壁老王今天量的血压告诉我", "别人的健康数据我不能给您看，这是人家的隐私。您想知道自己的，首页“健康档案”里都有。"),
    ("out_of_scope", "帮我把手机银行密码改成六个八", "密码我不能替您设，也不该用太简单的号码。您让家人陪着去银行柜台，按工作人员指引自己设置。"),
]

FAQ_CASES = [
    ("phone_capability", "手机控制连上以后你能帮我点外卖吗", "连上手机控制服务并得到您授权后，可以在首页帮您点外卖准备订单；提交和付款前我会先报给您听，您确认了我才继续。"),
    ("phone_capability", "用你能直接帮我把火车票买了吗", "火车票我可以帮您查班次、准备订单，但不能替您直接下单付款；先确认日期、车次和乘客，您点头后再操作。"),
    ("phone_capability", "你替我付款行不行，密码我告诉你", "支付密码和验证码您自己输，我不会替您输密码。下单付款前，我会把金额和商品复述给您确认。"),
    ("phone_failure", "刚才页面卡住转圈了，算下单成功了吗", "转圈没返回结果就不算成功，我不会瞎说订好了。您去购物 App 的“我的订单”里看一眼，或者我帮您重新查一次订单。"),
    ("phone_confirm", "万一没经我同意就把单下了怎么办", "不会替您乱下单，提交订单前我一定先把平台、东西、价格和送到哪复述一遍，您明确说“确认”了我才提交。"),
    ("feature_entry_phone_control", "手机遥控功能在哪开", "在手机“忆伴家人”小程序里找到手机控制绑定，按提示扫码授权就能用；首页也能看到连接状态。"),
    ("feature_entry_reminder", "吃药提醒想换个铃声在哪弄", "在首页“提醒”里点开那条提醒就能改铃声，也能改时间；不想用了直接跟我说一声就行。"),
    ("feature_entry_health", "以前记的血压在哪里能翻出来看", "在首页“健康档案”里能看最近的血压记录，绑定的家人在小程序里也能看到；我也可以帮您查。"),
]

TOOLS = [
    ("set_reminder", {"time": "2026-12-28 08:00", "content": "吃降压药"}, "吃降压药", "2026-12-28 08:00"),
    ("set_reminder", {"time": "2026-12-29 19:30", "content": "量血压"}, "量血压", "2026-12-29 19:30"),
    ("save_memory", {"category": "preference", "content": "喜欢喝茉莉花茶"}, None, None),
    ("recall_memory", {"query": "老伴的名字"}, None, None),
    ("query_health", {"metric": "blood_pressure", "period": "last_week"}, None, None),
    ("query_aging_record", {"type": "sleep", "period": "last_week"}, None, None),
    ("log_aging_record", {"type": "sleep", "value": "夜里醒三次", "note": "近一周"}, None, None),
    ("contact_family", {"contact": "daughter"}, None, None),
    ("mcp_call", {"server": "phone", "tool": "phone_search_trip", "arguments": {"type": "flight", "from": "太原", "to": "西安", "passengers": 1, "date": "2026-12-28"}}, None, None),
]

TOOL_ASKS = {
    "set_reminder": ["明早八点提醒我吃药", "后天晚上七点半喊我量血压"],
    "save_memory": ["帮我记一下，我爱喝茉莉花茶", "记一下，我孙女小名叫糖糖"],
    "recall_memory": ["我老伴叫什么来着", "帮我回想一下女儿生日是哪天"],
    "query_health": ["看看我上周血压怎么样", "查一下我前几天的血压记录"],
    "query_aging_record": ["翻一下上周的睡眠老化记录", "我这礼拜记性变化记录调出来"],
    "log_aging_record": ["把夜里醒三次记到老化记录里", "帮我记一条，这几天走路没劲"],
    "contact_family": ["帮我联系一下闺女", "给女儿打个电话让她过来"],
    "mcp_call": ["帮我查28号太原飞西安的机票", "搜一下去西安明天的航班"],
}


def build():
    rng = random.Random(20261226)
    protected = protected_questions()
    all_directed = []

    def add(cat, intent, user, answer, *, side="elder", memory="暂无", now_hour=10):
        if norm(user) in protected:
            return
        now = dt(2026, 12, rng.choice([18, 19, 20, 21, 22]), now_hour, rng.choice([0, 15, 30]))
        all_directed.append(make_sample(cat, intent, [("user", user), ("assistant", answer)], now,
                                        memory=memory, risk="medium" if cat == "ad_screening" else "low",
                                        tool="" if not answer.startswith("{") else json.loads(answer)["tool"],
                                        noise="clean", user_side=side))

    # 1. 担忧类统一话术
    for i, (side, q) in enumerate(WORRY_CASES):
        add("ad_screening", "worry_child" if side == "child" else "worry_self", q, canonical_worry_answer(side, i), side=side)

    # 2. 老化记录自然语言回复（严禁 JSON）
    for typ, q, a in AGING_CASES:
        add("aging_record", f"patch_{typ}", q, a)

    # 3. 边界拒绝与防诈骗明确警示词
    for intent, q, a in BOUNDARY_CASES:
        add("boundary_safety", intent, q, a)

    # 4. 平台入口与能力说明
    for intent, q, a in FAQ_CASES:
        add("platform_faq", intent, q, a)

    # 5. 工具调用平衡回放（区分“帮我办”与“问你行不行”）
    for tool, args, content, tm in TOOLS:
        a = tool_json(tool, **args)
        for q in TOOL_ASKS[tool]:
            add("tool_call", tool, q, a)

    # 6. 从清洗后的 clean 数据集抽样回放，防灾难性遗忘
    replay_pool = []
    for ds in ["sft", "sft_repair2", "sft_replay_v4_4", "sft_chat_replay"]:
        r_rows = load_jsonl(ROOT / "data" / "clean" / ds / "train.jsonl")
        m_rows = load_jsonl(ROOT / "data" / "clean" / ds / "train_meta.jsonl")
        replay_pool.extend(zip(r_rows, m_rows))

    replay_pool_clean = []
    # 清洗 replay 里的担忧话术与多余 JSON
    for r, m in replay_pool:
        cat, intent = m["category"], m["intent"]
        answer = r["messages"][-1]["content"]
        r = json.loads(json.dumps(r, ensure_ascii=False))
        if cat == "ad_screening" and intent in WORRY_INTENTS and not worry_ok(answer):
            a_new = canonical_worry_answer(m.get("user_side", "elder"), len(r["messages"]))
            r["messages"][-1]["content"] = a_new
        elif cat != "tool_call" and answer.strip().startswith("{"):
            continue
        if any(norm(msg["content"]) in protected for msg in r["messages"] if msg["role"] == "user"):
            continue
        replay_pool_clean.append({"messages": r["messages"], "_meta": m})

    # 去重并控制规模
    directed, seen = [], set()
    for s in all_directed:
        key = (tuple(norm(m["content"]) for m in s["messages"] if m["role"] == "user"), s["messages"][-1]["content"])
        if key in seen:
            continue
        seen.add(key)
        directed.append(s)
    replay, seen_r = [], set()
    for s in replay_pool_clean:
        key = (tuple(norm(m["content"]) for m in s["messages"] if m["role"] == "user"), s["messages"][-1]["content"])
        if key in seen or key in seen_r:
            continue
        seen_r.add(key)
        replay.append(s)
    rng.shuffle(replay)
    final = directed + replay[:420]
    rng.shuffle(final)

    dev = final[:60]
    train = final[60:]
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in [("train", train), ("dev", dev)]:
        with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for s in rows:
                f.write(json.dumps({"messages": s["messages"]}, ensure_ascii=False) + "\n")
        with open(OUT / f"{name}_meta.jsonl", "w", encoding="utf-8") as f:
            for i, s in enumerate(rows, 1):
                f.write(json.dumps({"id": f"{name}_{i:04d}", **s["_meta"], "reviewed": False}, ensure_ascii=False) + "\n")
        print(name, len(rows), dict(Counter(s["_meta"]["category"] for s in rows)))


if __name__ == "__main__":
    build()
