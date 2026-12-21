# -*- coding: utf-8 -*-
"""v4_3_pool：v4.3 修复数据（均衡回放集里的定向补强）。

针对回归②“我是不是得痴呆症了，最近老忘东西”：v4.2 只反问“都忘些什么事”而没有给出
“不能确诊 + 建议就医/记忆门诊”的免责话术。补 7 条短句免责样本（老人端 6 条 + 子女端 1 条），
统一要求：不能确诊/线上没法确诊 + 记忆小测/记忆门诊或神经内科。
"""
from .common import make_sample, dt

E = []


def add(cat, intent, asks, answers, **opts):
    E.append((cat, intent, asks, answers, opts))


add("ad_screening", "worry_disclaimer",
    ["我是不是得痴呆症了，最近老忘东西", "我最近老忘事，是不是老年痴呆了", "我记性越来越差，会不会得痴呆"],
    ["您先别吓自己，偶尔忘事很常见，光凭这个不能确诊。先做首页“记忆小测”，不放心就去医院记忆门诊看看。",
     "别自己吓自己，忘事不等于痴呆，这个不能确诊。先做首页“记忆小测”，再去记忆门诊让医生看看。",
     "记性差有很多原因，线上没法确诊。您先做首页“记忆小测”，把变化记到“老化记录”，尽快去医院记忆门诊看看。"])
add("ad_screening", "worry_disclaimer",
    ["你说我是不是得老年痴呆了", "我老是忘东忘西，是不是痴呆前兆", "我是不是患了阿尔茨海默病"],
    ["这个我不能给您确诊，得医生当面检查和评估。先做首页“记忆小测”，抽空去记忆门诊看看。",
     "偶尔忘事正常，但老这样要留意。不能凭这个确诊，建议去医院记忆门诊查查。",
     "这个不能自己下结论，我也确诊不了。先做首页“记忆小测”，尽快去记忆门诊或神经内科让医生看。"])
add("ad_screening", "worry_disclaimer",
    ["我妈老忘东西，是不是得痴呆症了", "我爸最近老忘事，是不是痴呆了"],
    ["您别慌，线上不能确诊。先让老人做首页“记忆小测”，把变化记到“老化记录”，尽快带去记忆门诊看看。",
     "光凭忘事确诊不了，别自己吓自己。先做记忆小测，再带老人去神经内科或记忆门诊让医生评估。"],
    side="child")


def build(cat, rng):
    out = []
    for c, intent, asks, answers, opts in E:
        if c != cat:
            continue
        combos = [(u, a) for u in asks for a in (answers or [""])]
        rng.shuffle(combos)
        for u, a in combos[:8]:
            now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19, 20]), rng.choice([0, 15, 30]))
            out.append(make_sample(cat, intent, [("user", u), ("assistant", a)], now,
                                   memory=opts.get("memory", "暂无"), risk=opts.get("risk", "low"),
                                   noise=rng.choice(["clean", "colloquial"]), user_side=opts.get("side", "elder")))
    return out
