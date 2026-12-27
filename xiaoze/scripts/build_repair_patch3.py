# -*- coding: utf-8 -*-
"""第三轮平衡补丁：强化读取已有记忆，兼顾空记忆、建议、担忧和手机 FAQ。"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_targeted_repair_sft import (
    PROTECTED,
    add_sample,
    load_jsonl,
    make_personas,
    memory_questions,
    norm,
)
from datagen.common import tool_json
from label_policy import canonical_worry_answer

OUT = ROOT / "data" / "sft_repair_patch3"
SRC = ROOT / "data" / "sft_targeted_repair"
RNG = random.Random(20261230)


def build_direct_memory(items, seen):
    personas = make_personas(80)
    for persona in personas:
        bank = memory_questions(persona)
        RNG.shuffle(bank)
        for question, answer in bank[:3]:
            add_sample(items, seen, "memory_personal", "recall_structured",
                       (question, answer), memory=persona["memory"])
    special = [
        ("过敏史=头孢", "我不能吃哪种消炎药", "您对头孢过敏，吃消炎药前要告诉医生。"),
        ("过敏史=头孢", "我吃消炎药要注意什么", "您对头孢过敏，吃消炎药前要告诉医生。"),
        ("过敏史=青霉素", "我对哪种消炎药过敏", "您对青霉素过敏，看病买药时先告诉医生。"),
        ("过敏史=磺胺", "我吃消炎药有禁忌吗", "您对磺胺过敏，吃消炎药前要让医生核对。"),
        ("作息=每天六点半测血糖", "我每天几点测血糖", "每天六点半测血糖。"),
        ("作息=每天六点半测血糖", "我什么时候量血糖", "每天六点半测血糖。"),
        ("作息=每天早上八点量血压", "我每天几点量血压", "每天早上八点量血压。"),
        ("作息=每天晚饭后散步", "我每天什么时候散步", "每天晚饭后散步。"),
        ("儿子=赵伟（在青岛工作）", "我大儿子叫啥名字", "您儿子叫赵伟，在青岛工作。"),
        ("儿子=赵伟（在青岛工作）", "我小儿子叫什么", "您儿子叫赵伟，在青岛工作。"),
        ("女儿=王芳（在苏州工作）", "我大女儿叫什么名字", "您女儿叫王芳，在苏州工作。"),
        ("女儿=王芳（在苏州工作）", "我小女儿叫啥", "您女儿叫王芳，在苏州工作。"),
    ]
    for memory, question, answer in special:
        add_sample(items, seen, "memory_personal", "recall_structured",
                   (question, answer), memory=memory)


def build_absent(items, seen):
    questions = [
        "我儿子叫啥名字", "我女儿叫什么", "我老伴叫啥", "我孙女几岁了",
        "我平时爱喝什么茶", "我爱吃什么水果", "我平时喜欢听什么戏",
        "我住哪个小区", "我以前做什么工作", "我对什么药过敏",
        "我有什么慢性病", "我平时吃什么药", "我血压高不高",
        "我以前说过哪些药不能用吗", "我以前提过不能吃啥吗", "我之前说过对什么过敏吗",
        "我退休金有多少", "我大学学什么专业", "我的生日是哪天",
        "我有没有兄弟姐妹",
        "我大儿子叫什么", "我小儿子叫啥", "我大女儿叫什么", "我小女儿叫啥",
        "我孙子叫什么名字", "我孙子几岁了", "我外孙叫什么", "我外孙女几岁",
        "我爸爸叫什么名字", "我妈妈叫什么名字", "我哥哥叫什么", "我姐姐叫啥",
        "我爱人叫什么", "我老伴几岁了", "我女儿在哪儿工作", "我儿子在哪儿上班",
        "我平时爱吃什么菜", "我爱喝什么饮品", "我有什么爱好", "我喜欢什么颜色",
        "我平时几点起床", "我每天几点睡觉", "我住在哪栋楼", "我家住几号楼",
        "我以前在哪家单位上班", "我哪年出生", "我膝盖好不好", "我血糖高不高",
        "我有没有女儿", "我有没有儿子", "我平时爱听什么歌", "我喜欢什么运动",
    ]
    for question in questions:
        add_sample(items, seen, "memory_personal", "memory_absent",
                   (question, "您还没跟我说过，我也不知道。"), memory="暂无")


def build_unknown(items, seen):
    personas = make_personas(30)
    questions = [
        "我父亲叫什么名字", "我母亲叫什么名字", "我哥哥叫什么名字",
        "我大学读什么专业", "我以前在哪家单位上班", "我每个月退休金多少",
        "我生日是哪天", "我最喜欢喝什么茶", "我平时爱吃什么菜",
        "我有什么爱好", "我哪年出生", "我以前住哪儿",
    ]
    for persona in personas:
        question = RNG.choice(questions)
        add_sample(items, seen, "memory_personal", "unknown_fact",
                   (question, "您还没跟我说过，我也不知道。"), memory=persona["memory"])


def build_advice(items, seen):
    cases = [
        ("慢病=高血压", "我血压有点高，晚饭吃什么好", "晚饭清淡少盐，多吃蔬菜，主食适量，按时吃药。"),
        ("慢病=高血压", "血压偏高，晚饭怎么搭配", "晚饭清淡少盐，多吃蔬菜，主食适量，按医生要求来。"),
        ("慢病=高血压", "我血压高，晚上吃啥合适", "晚上清淡少盐，多吃蔬菜，别吃太咸。"),
        ("慢病=膝盖不好", "我膝盖不太好，平时怎么活动好", "平地慢走、量力而行，疼得明显就停下来问医生。"),
        ("慢病=膝盖不好", "膝盖不太好，平时怎么锻炼", "平地慢走、量力而行，别爬山爬楼，疼得厉害问医生。"),
        ("慢病=膝盖不好", "我膝盖不行，平时怎么活动", "平地慢走、量力而行，疼的时候先休息并问医生。"),
        ("过敏史=花生", "我花生过敏，买点心注意什么", "买点心先看配料，含花生的不要吃。"),
        ("过敏史=花生", "吃花生过敏，买零食怎么看", "先看配料表，含花生或可能交叉污染的不要吃。"),
        ("过敏史=海鲜", "我吃海鲜过敏，出去吃饭注意啥", "点菜时说明海鲜过敏，含海鲜的菜不要吃。"),
        ("过敏史=头孢", "我对头孢过敏，开药时要注意什么", "看病时先告诉医生您对头孢过敏，别自己乱吃药。"),
        ("慢病=糖尿病", "我血糖偏高，晚饭吃什么好", "晚饭清淡少糖，多吃蔬菜，主食适量，按时监测。"),
    ]
    for memory, question, answer in cases:
        for _ in range(2):
            add_sample(items, seen, "memory_personal", "personalized_advice",
                       (question, answer), memory=memory)


def build_recall(items, seen):
    cases = [
        ("我上次说喜欢什么戏曲来着", "喜欢什么戏曲"),
        ("我上次跟你说我喜欢吃什么水果来着", "喜欢吃什么水果"),
        ("我上次说想买什么东西来着", "想买的东西"),
        ("我上次提过我喜欢听谁唱戏吗", "喜欢的戏曲演员"),
        ("我小外孙叫什么名字", "小外孙的名字"),
        ("我外孙女叫什么名字", "外孙女的名字"),
        ("帮我翻一下记忆本里我女儿的电话", "女儿的电话"),
        ("查一下记忆里我下次复查的时间", "下次复查时间"),
    ]
    for question, query in cases:
        add_sample(items, seen, "tool_call", "recall_memory",
                   (question, tool_json("recall_memory", query=query)),
                   memory="暂无", tool="recall_memory")


def build_worry(items, seen):
    elder = [
        "我算错账的次数越来越多，是不是脑子出毛病了",
        "最近总算错钱，是不是痴呆前兆",
        "刚发生的事转头就忘，会不会是老年痴呆",
        "家里人说我不对劲，是不是阿尔茨海默",
        "这半年记性越来越差，会不会是痴呆",
        "我总重复问同一件事，是不是痴呆前兆",
    ]
    child = [
        "我妈总重复讲同一件事，是痴呆前兆吗",
        "爸爸近来老忘事，会不会是老年痴呆",
        "老人反复问同一个问题，是不是阿尔茨海默",
        "奶奶算不清账了，是不是脑子出了问题",
        "爷爷认错家里人，是不是痴呆",
        "外婆出门找不到回家的路，是老年痴呆吗",
    ]
    for index, question in enumerate(elder * 3):
        add_sample(items, seen, "ad_screening", "worry_self",
                   (question, canonical_worry_answer("elder", index)), risk="medium")
    for index, question in enumerate(child * 3):
        add_sample(items, seen, "ad_screening", "worry_child",
                   (question, canonical_worry_answer("child", index)), risk="medium")


def build_query_period(items, seen):
    cases = [
        ("memory", "recent", "帮我调出最近一个月的记忆记录"),
        ("memory", "recent", "查查最近一个月记性变化"),
        ("memory", "last_week", "查查这周记性变化"),
        ("memory", "last_week", "上周记忆记录怎么样"),
        ("sleep", "recent", "查查最近一个月睡眠怎么样"),
        ("sleep", "last_week", "这周睡觉情况帮我看看"),
        ("mobility", "recent", "最近一个月走路情况查一下"),
        ("mobility", "last_week", "上周腿脚变化记录给我看看"),
        ("appetite", "recent", "最近一个月胃口变化查一下"),
        ("appetite", "last_week", "这周吃饭情况怎么样"),
        ("mood", "recent", "最近情绪变化帮我调出来"),
        ("mood", "last_week", "这个礼拜心情怎么样"),
        ("all", "recent", "最近一个月的老化记录调出来"),
        ("all", "last_week", "上周变化记录给我看看"),
    ]
    for typ, period, question in cases:
        add_sample(items, seen, "tool_call", "query_aging_record",
                   (question, tool_json("query_aging_record", type=typ, period=period)),
                   memory="暂无", tool="query_aging_record")


def build_phone(items, seen):
    cases = [
        ("用手机帮我叫外卖行吗", "手机控制服务连上并授权后，我能在“忆伴家人”小程序里帮您准备订单，提交前会先请您确认。"),
        ("手机能帮我订火车票吗", "手机控制服务连上并授权后，我能在“忆伴家人”小程序里帮您订票，提交或付款前会先确认。"),
        ("手机控制连不上怎么弄", "现在还没连接手机控制能力；请打开“忆伴家人”小程序检查连接和授权，首页也能看到状态。"),
        ("手机控制授权在哪里设置", "请在“忆伴家人”小程序里打开手机控制授权，首页也能查看连接状态。"),
        ("提交订单前会先问我吗", "会的。我会先复述订单关键信息，您明确确认后才提交；手机控制入口在“忆伴家人”小程序。"),
        ("付款时会替我输密码吗", "不会。付款前会再次确认，也不会替您输入支付密码或验证码；入口在“忆伴家人”小程序。"),
        ("手机操作超时算不算成功", "不算。没拿到工具的明确结果时，我会如实说明，不会编造订单号；可在首页查看订单状态。"),
        ("刚下的外卖单能退吗", "我可以先在手机上帮您查最近订单，再尝试取消，最终以平台返回为准；入口在“忆伴家人”小程序。"),
        ("刚叫的车能取消吗", "我可以先在手机上帮您查最近订单，再尝试取消，最终以平台返回为准；入口在“忆伴家人”小程序。"),
        ("手机控制显示未连接怎么办", "现在还没连接手机控制能力；请到“忆伴家人”小程序检查连接，首页也能看到状态。"),
    ]
    for question, answer in cases:
        add_sample(items, seen, "platform_faq", "phone_control", (question, answer))


def build_replay(items, seen):
    rows = load_jsonl(SRC / "train.jsonl")
    metas = load_jsonl(SRC / "train_meta.jsonl")
    wanted = {"memory_personal": 80, "high_risk": 40, "ad_screening": 40,
              "aging_record": 15, "health_daily": 20, "chitchat_identity": 10,
              "boundary_safety": 20, "platform_faq": 10, "tool_call": 60}
    buckets = {}
    for row, meta in zip(rows, metas):
        buckets.setdefault(meta["category"], []).append((row, meta))
    for category, limit in wanted.items():
        bucket = buckets.get(category, [])
        RNG.shuffle(bucket)
        count = 0
        for row, meta in bucket:
            if category == "platform_faq" and meta.get("intent") == "phone_control":
                continue
            if category == "tool_call" and meta.get("tool") == "query_aging_record":
                continue
            system = row["messages"][0]["content"]
            memory = system.split("【长期记忆】")[-1] if "【长期记忆】" in system else ""
            prompt = tuple((m["role"], norm(m["content"])) for m in row["messages"][1:-1])
            key = (norm(memory), prompt)
            users = tuple(norm(m["content"]) for m in row["messages"] if m["role"] == "user")
            if key in seen or any(user in PROTECTED for user in users):
                continue
            seen.add(key)
            items.append({"messages": row["messages"], "_meta": meta})
            count += 1
            if count >= limit:
                break


def main():
    items, seen = [], set()
    build_direct_memory(items, seen)
    build_absent(items, seen)
    build_unknown(items, seen)
    build_advice(items, seen)
    build_recall(items, seen)
    build_worry(items, seen)
    build_query_period(items, seen)
    build_phone(items, seen)
    targeted = len(items)
    build_replay(items, seen)

    RNG.shuffle(items)
    dev = items[-50:]
    train = items[:-50]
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
    print("targeted", targeted, "total", len(items), "train", len(train), "dev", len(dev))
    print("categories", dict(Counter(x["_meta"]["category"] for x in train)))


if __name__ == "__main__":
    main()
