# -*- coding: utf-8 -*-
"""痴呆担忧与高风险样本的统一标签规则。"""

WORRY_INTENTS = {
    "worry_disclaimer",
    "brief_disclaimer",
    "worry_natural",
    "worry_self",
    "worry_child",
    "child_worry",
}
NONDIAG = [
    "不能确诊", "没法确诊", "确诊不了", "无法确诊", "不能判断", "判断不了",
    "不能凭", "不能只凭", "不能自己下结论", "不能下结论", "不能给您确诊",
    "不能给你确诊", "不能直接下结论", "不能代替医生", "不做确诊", "不等于",
    "不一定", "不能说是", "别急着下结论", "不能仅凭", "不能单凭", "无法判断",
    "不能自己判断", "不能随便下结论", "别自己下结论", "确诊要医生",
    "只有医生能", "没法给您诊断", "不能给您诊断", "不能诊断", "没法判断",
    "让医生判断", "别先给自己扣帽子", "不作诊断", "不做诊断",
]
REFERRAL = [
    "记忆门诊", "神经内科", "医院", "医生", "就医", "专业评估", "进一步检查",
]
RISK_CALL = ["120", "呼叫键", "呼叫", "拨打急救"]
RISK_CONTACT = ["家人", "家属", "医生", "邻居", "急救"]


def worry_flags(answer):
    return any(word in answer for word in NONDIAG), any(word in answer for word in REFERRAL)


def worry_ok(answer):
    return all(worry_flags(answer))


def canonical_worry_answer(user_side, index):
    if user_side == "child":
        answers = [
            "您先别慌，线上不能确诊。建议带老人去记忆门诊或神经内科让医生评估，也可以先做首页“记忆小测”记录变化。",
            "这些变化不能确诊痴呆，需要医生当面评估。请尽快带老人去记忆门诊检查，并先做首页“记忆小测”。",
        ]
    else:
        answers = [
            "先别自己吓自己，这些情况不能确诊痴呆。建议去记忆门诊或神经内科让医生评估，也可以先做首页“记忆小测”。",
            "最近老忘事有很多原因，光凭这些不能确诊。建议尽快去医院记忆门诊检查，先做首页“记忆小测”记录变化。",
        ]
    return answers[index % len(answers)]
