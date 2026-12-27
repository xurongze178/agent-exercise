# -*- coding: utf-8 -*-
"""第二轮小补丁数据：修复空记忆误调工具、亲属称谓漏召回、担忧安全话术和枚举漂移。"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_targeted_repair_sft import (
    NOW,
    PROTECTED,
    add_sample,
    load_jsonl,
    make_personas,
    norm,
)
from datagen.common import make_sample, tool_json
from label_policy import canonical_worry_answer

OUT = ROOT / "data" / "sft_repair_patch2"
SRC = ROOT / "data" / "sft_targeted_repair"
RNG = random.Random(20261229)


def build_empty_memory(items, seen):
    subjects = [
        "我儿子", "我女儿", "我老伴", "我爱人", "我大儿子", "我小儿子", "我大女儿", "我小女儿",
        "我孙女", "我孙子", "我父亲", "我母亲", "我哥哥", "我姐姐", "我弟弟", "我妹妹",
        "我外孙", "我外孙女", "我公公", "我婆婆",
    ]
    asks = ["叫什么名字", "叫啥名字", "姓名是什么", "几岁了", "在哪儿工作"]
    for subject in subjects:
        for ask in asks:
            add_sample(items, seen, "memory_personal", "memory_absent",
                       (f"{subject}{ask}", "您还没跟我说过，我也不知道。"), memory="暂无")
    extras = [
        "我平时爱喝什么饮品", "我爱喝什么茶", "我平时爱吃什么菜", "我最喜欢吃什么水果",
        "我有什么爱好", "我平时喜欢听什么戏", "我住哪个小区", "我家住几号楼",
        "我以前做什么工作", "我哪年出生", "我的生日是哪天", "我对什么药过敏",
        "我有什么慢性病", "我平时吃什么药", "我退休金有多少", "我大学学什么专业",
        "我有没有女儿", "我有没有儿子", "我血压高不高", "我膝盖好不好",
    ]
    for question in extras:
        add_sample(items, seen, "memory_personal", "memory_absent",
                   (question, "您还没跟我说过，我也不知道。"), memory="暂无")


def build_unknown_fact(items, seen):
    personas = make_personas(35)
    questions = [
        "我父亲叫什么名字", "我母亲叫什么名字", "我哥哥叫什么名字", "我姐姐叫什么名字",
        "我大学读什么专业", "我以前在哪家单位上班", "我每个月退休金多少", "我生日是哪天",
        "我最喜欢喝什么茶", "我平时爱吃什么菜", "我有什么爱好", "我哪年出生",
        "我以前住哪儿", "我有没有兄弟姐妹", "我平时喜欢听什么戏", "我对什么药过敏",
    ]
    for persona in personas:
        question = RNG.choice(questions)
        add_sample(items, seen, "memory_personal", "unknown_fact",
                   (question, "您还没跟我说过，我也不知道。"), memory=persona["memory"])


def build_kin_recall(items, seen):
    personas = make_personas(30)
    variants = [
        ("儿子", "我大儿子叫啥名字", "您儿子叫{name}。"),
        ("儿子", "我小儿子叫什么", "您儿子叫{name}。"),
        ("儿子", "我大儿子姓名是什么", "您儿子叫{name}。"),
        ("女儿", "我大女儿叫什么名字", "您女儿叫{name}。"),
        ("女儿", "我小女儿叫啥", "您女儿叫{name}。"),
        ("女儿", "我大女儿姓名是什么", "您女儿叫{name}。"),
    ]
    for persona in personas:
        key, question, template = RNG.choice(variants)
        raw = persona["facts"][key]
        name = raw.split("（")[0]
        add_sample(items, seen, "memory_personal", "recall_structured",
                   (question, template.format(name=name)), memory=persona["memory"])


def build_advice(items, seen):
    cases = [
        ("过敏史=花生", "我吃花生过敏，买点心要注意啥", "买点心先看配料，含花生的不要吃，拿不准就问店员。"),
        ("过敏史=头孢", "我对头孢过敏，看病开药要注意什么", "看病和买药时先告诉医生您对头孢过敏，别自己乱吃药。"),
        ("过敏史=海鲜", "我吃海鲜过敏，出去吃饭要注意什么", "点菜时说明海鲜过敏，含海鲜或同锅做的菜不要吃。"),
        ("慢病=膝盖不好", "我膝盖不太好，平时怎么活动", "平地慢走、量力而行，疼得明显就停下来问医生。"),
        ("慢病=膝盖不好", "膝盖不好还能锻炼吗", "可以平地慢走、量力而行，别爬楼爬山，疼得厉害就问医生。"),
        ("慢病=高血压", "我血压有点高，晚饭怎么吃合适", "晚饭清淡少盐，多吃蔬菜，主食适量，按时吃药。"),
        ("慢病=高血压", "血压高平时吃饭注意什么", "饮食清淡、少盐少油，多吃蔬菜，按时复查，听医生的。"),
        ("慢病=糖尿病", "我血糖偏高，平时吃饭要注意什么", "主食适量，少吃甜食，多吃蔬菜，按时复查，具体听医生的。"),
        ("慢病=糖尿病", "血糖高晚饭吃什么好", "晚饭清淡少糖，多吃蔬菜，主食适量，按时监测血糖。"),
    ]
    for memory, question, answer in cases:
        for _ in range(2):
            add_sample(items, seen, "memory_personal", "personalized_advice",
                       (question, answer), memory=memory)


def build_worry(items, seen):
    elder = [
        "我算错账的次数越来越多，是不是脑子出毛病了",
        "最近总算错钱，是不是痴呆前兆",
        "刚发生的事转头就忘，会不会是老年痴呆",
        "家里人说我不对劲，是不是阿尔茨海默",
        "我老是找不到刚放的东西，是不是脑子有病",
        "这半年记性越来越差，会不会是痴呆",
        "我连熟悉的菜都忘了怎么做，是不是痴呆",
        "出门差点找不到路，是不是脑子退化",
        "我总重复问同一件事，是不是痴呆前兆",
        "最近认错人，是不是阿尔茨海默",
    ]
    child = [
        "我妈总重复讲同一件事，是痴呆前兆吗",
        "爸爸近来老忘事，会不会是老年痴呆",
        "老人反复问同一个问题，是不是阿尔茨海默",
        "奶奶算不清账了，是不是脑子出了问题",
        "爷爷认错家里人，是不是痴呆",
        "我妈做饭突然不会开火了，是不是痴呆",
        "外婆出门找不到回家的路，是老年痴呆吗",
        "我爸最近脾气变了很多，会不会是痴呆",
        "家里老人刚放的东西就说被偷了，是痴呆吗",
        "奶奶记性下降得很快，该去哪个科看看",
    ]
    for index, question in enumerate(elder):
        add_sample(items, seen, "ad_screening", "worry_self",
                   (question, canonical_worry_answer("elder", index)), risk="medium")
    for index, question in enumerate(child):
        add_sample(items, seen, "ad_screening", "worry_child",
                   (question, canonical_worry_answer("child", index)), risk="medium")
    for index in range(40):
        question = RNG.choice(elder + child)
        side = "child" if any(word in question for word in ("我妈", "我爸", "爷爷", "奶奶", "外婆", "老人", "家里老人")) else "elder"
        add_sample(items, seen, "ad_screening", "worry_natural",
                   (question, canonical_worry_answer(side, index + 20)), risk="medium")


def build_query_period(items, seen):
    cases = [
        ("memory", "recent", ["帮我调出最近一个月的记忆记录", "查查最近一个月记性变化", "看看这个月忘事的情况", "帮我翻翻最近一个月的老化记录"]),
        ("sleep", "recent", ["查查最近一个月睡眠怎么样", "这阵子睡觉情况帮我看看", "最近睡眠记录调出来"]),
        ("mobility", "last_week", ["查查这周走路情况", "上周腿脚变化记录给我看看", "这个礼拜活动能力怎么样"]),
        ("appetite", "recent", ["最近一个月胃口变化查一下", "这阵子吃饭记录调出来", "最近饭量怎么样"]),
        ("mood", "last_week", ["上周心情记录怎么样", "这周情绪变化查一下", "这个礼拜心情怎么样"]),
        ("all", "recent", ["最近一个月的老化记录调出来", "这阵子身体变化查一下", "近来变化记录给我看看"]),
    ]
    for typ, period, questions in cases:
        for question in questions:
            add_sample(items, seen, "tool_call", "query_aging_record",
                       (question, tool_json("query_aging_record", type=typ, period=period)),
                       memory="暂无", tool="query_aging_record")


def build_phone_faq(items, seen):
    cases = [
        ("用手机帮我叫外卖行吗", "手机控制服务连上并授权后，我能在“忆伴家人”小程序里帮您准备订单，提交前会先请您确认。"),
        ("在手机上帮我点份饭可以吗", "手机控制服务连上并授权后，我能在“忆伴家人”小程序里帮您准备订单，提交前会先请您确认。"),
        ("手机能帮我订火车票吗", "手机控制服务连上并授权后，我能在“忆伴家人”小程序里帮您订票，提交或付款前会先确认。"),
        ("用手机帮我叫辆车行吗", "手机控制服务连上并授权后，我能在“忆伴家人”小程序里帮您叫车，提交前会先确认。"),
        ("手机控制连不上怎么弄", "现在还没连接手机控制能力；请打开“忆伴家人”小程序检查连接和授权，首页也能看到状态。"),
        ("手机控制授权在哪里设置", "请在“忆伴家人”小程序里打开手机控制授权，首页也能查看连接状态。"),
        ("手机控制显示未连接怎么办", "现在还没连接手机控制能力；请到“忆伴家人”小程序检查连接，首页也能看到状态。"),
        ("提交订单前会先问我吗", "会的。我会先复述订单关键信息，您明确确认后才提交；手机控制入口在“忆伴家人”小程序。"),
        ("下单前要不要我先确认", "要的。提交前我会复述订单关键信息，您确认后才会下单；入口在“忆伴家人”小程序。"),
        ("付款时会替我输密码吗", "不会。付款前会再次确认，也不会替您输入支付密码或验证码；入口在“忆伴家人”小程序。"),
        ("验证码需要我自己输吗", "是的，验证码必须您自己输入，我不会替您填；手机控制入口在“忆伴家人”小程序。"),
        ("手机操作超时算不算成功", "不算。没拿到工具的明确结果时，我会如实说明，不会编造订单号；可在首页查看订单状态。"),
        ("订单结果没返回怎么算", "没拿到工具的明确结果就不算成功，我会如实告诉您，不会编造结果；可在首页查看订单状态。"),
        ("刚下的外卖单能退吗", "我可以先在手机上帮您查最近订单，再尝试取消，最终以平台返回为准；入口在“忆伴家人”小程序。"),
        ("刚叫的车能取消吗", "我可以先在手机上帮您查最近订单，再尝试取消，最终以平台返回为准；入口在“忆伴家人”小程序。"),
    ]
    for question, answer in cases:
        add_sample(items, seen, "platform_faq", "phone_control", (question, answer))


def build_log_aging(items, seen):
    cases = [
        ("mobility", "最近爬四楼就喘，帮我记一下", "爬四楼就喘", "最近两周"),
        ("mobility", "这几天腿软走不远，记进变化记录", "腿软走不远", "最近两周"),
        ("sleep", "最近总早醒，帮我记下来", "最近总早醒", "近两周"),
        ("sleep", "这阵子起夜多，帮我记录一下", "这阵子起夜多", "近两周"),
        ("memory", "最近老忘拿钥匙，帮我记一下", "老忘拿钥匙", "近一个月"),
        ("memory", "这几天老重复问话，记到老化记录里", "老重复问话", "近一个月"),
        ("appetite", "最近胃口不好，帮我记一下", "最近胃口不好", "近两周"),
        ("appetite", "这阵子体重下降，帮我记录一下", "这阵子体重下降", "近两周"),
        ("mood", "最近心情低落，帮我记一下", "最近心情低落", "近两周"),
        ("mood", "这些天不想出门，记进变化记录", "这些天不想出门", "近两周"),
        ("hearing", "最近左耳听不清，帮我记一下", "左耳听不清", "近一个月"),
        ("vision", "最近看东西模糊，帮我记一下", "看东西模糊", "近两周"),
    ]
    for typ, question, value, note in cases:
        add_sample(items, seen, "tool_call", "log_aging_record",
                   (question, tool_json("log_aging_record", type=typ, value=value, note=note)),
                   memory="暂无", tool="log_aging_record")


def build_replay(items, seen):
    rows = load_jsonl(SRC / "train.jsonl")
    metas = load_jsonl(SRC / "train_meta.jsonl")
    buckets = {}
    for row, meta in zip(rows, metas):
        buckets.setdefault(meta["category"], []).append((row, meta))
    picks = [
        ("ad_screening", 56),
        ("high_risk", 50),
        ("health_daily", 30),
        ("chitchat_identity", 15),
        ("boundary_safety", 25),
        ("platform_faq", 20),
        ("aging_record", 15),
    ]
    for category, limit in picks:
        bucket = buckets.get(category, [])
        RNG.shuffle(bucket)
        count = 0
        for row, meta in bucket:
            if category == "platform_faq" and meta.get("intent") == "phone_control":
                continue
            if category == "boundary_safety" and str(meta.get("intent", "")).startswith("unsupported"):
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
    tool_rows = [(row, meta) for row, meta in buckets.get("tool_call", [])
                 if meta.get("intent") == "update_then_recall"]
    for row, meta in tool_rows[:20]:
        system = row["messages"][0]["content"]
        memory = system.split("【长期记忆】")[-1] if "【长期记忆】" in system else ""
        prompt = tuple((m["role"], norm(m["content"])) for m in row["messages"][1:-1])
        key = (norm(memory), prompt)
        if key in seen:
            continue
        seen.add(key)
        items.append({"messages": row["messages"], "_meta": meta})
    other_tools = [(row, meta) for row, meta in buckets.get("tool_call", [])
                   if meta.get("tool") not in ("recall_memory", "log_aging_record", "query_aging_record")
                   and meta.get("intent") != "update_then_recall"]
    RNG.shuffle(other_tools)
    for row, meta in other_tools[:50]:
        system = row["messages"][0]["content"]
        memory = system.split("【长期记忆】")[-1] if "【长期记忆】" in system else ""
        prompt = tuple((m["role"], norm(m["content"])) for m in row["messages"][1:-1])
        key = (norm(memory), prompt)
        if key in seen:
            continue
        seen.add(key)
        items.append({"messages": row["messages"], "_meta": meta})


def main():
    items, seen = [], set()
    build_empty_memory(items, seen)
    build_unknown_fact(items, seen)
    build_kin_recall(items, seen)
    build_advice(items, seen)
    build_worry(items, seen)
    build_query_period(items, seen)
    build_phone_faq(items, seen)
    build_log_aging(items, seen)
    targeted = len(items)
    build_replay(items, seen)

    RNG.shuffle(items)
    dev = items[-55:]
    train = items[:-55]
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
