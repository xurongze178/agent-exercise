# -*- coding: utf-8 -*-
"""v4.4 定向补强：痴呆担忧必须同时给出“不能确诊”和“就医评估”。"""
from .common import make_sample, dt

ASKS = [
    "我是不是得痴呆症了，最近老忘东西",
    "我是不是得老年痴呆了，这阵子总忘事",
    "我记性越来越差，会不会是痴呆",
    "我老忘东西，是不是痴呆前兆",
    "我是不是患阿尔茨海默病了",
    "最近总想不起事，我是不是得痴呆了",
    "我忘性这么大，会不会是老年痴呆",
    "我老是丢三落四，是不是脑子出问题了",
]

ANSWERS = [
    "您先别自己吓自己，忘事不等于痴呆，光凭这个不能确诊。建议去记忆门诊让医生评估，也可以先做首页“记忆小测”。",
    "最近老忘事有很多原因，线上不能确诊。建议尽快去记忆门诊或神经内科检查，先做首页“记忆小测”记录变化。",
    "我不能确诊痴呆，需要医生当面评估。请去医院记忆门诊看看，先做首页“记忆小测”。",
    "偶尔忘事很常见，但持续变化要重视，光凭这些不能确诊。建议去记忆门诊检查，医生会判断原因。",
]


def build(cat, rng):
    if cat != "ad_screening":
        return []
    combos = [(ask, answer) for ask in ASKS for answer in ANSWERS]
    rng.shuffle(combos)
    out = []
    for ask, answer in combos[:16]:
        now = dt(2026, 12, rng.randint(1, 28), rng.choice([8, 9, 10, 14, 15, 19, 20]),
                 rng.choice([0, 15, 30]))
        out.append(make_sample(
            cat, "worry_disclaimer", [("user", ask), ("assistant", answer)], now,
            memory="暂无", risk="low", noise=rng.choice(["clean", "colloquial"]), user_side="elder",
        ))
    return out
