# -*- coding: utf-8 -*-
"""记忆检索（v4.1）：按用户问题从结构化记忆里精确取出相关字段，作为提示注入 system。

背景：v4(3B) 仍会把“青霉素过敏”答成“高血压”、把“孙女”答成“儿子”——原因是模型要在
一整段记忆块里自己找字段。工程上更稳的做法是“检索 + 生成分离”：程序按关键词精确取出
命中的 键=值，模型只负责把它说成老人听得懂的话。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from datagen.memfmt import parse_memory

# 问题关键词 → 记忆键
KEY_HINTS = [
    (["儿子"], ["儿子"]),
    (["女儿", "闺女"], ["女儿"]),
    (["孙女"], ["孙女"]),
    (["孙子"], ["孙子", "小孙子"]),
    (["老伴", "老头儿", "老伴儿", "老婆", "妻子", "媳妇", "老公", "丈夫"], ["老伴"]),
    (["妈妈", "母亲"], ["妈妈", "母亲"]),
    (["爸爸", "父亲"], ["爸爸", "父亲"]),
    (["过敏"], ["过敏史"]),
    (["吃药", "用药", "啥药", "什么药", "药来着", "几点吃"], ["用药", "过敏史"]),
    (["血压", "血糖", "糖尿病", "高血压", "老毛病", "慢病", "毛病"], ["慢病"]),
    (["爱吃", "饮食", "忌口", "不吃啥", "吃啥", "口味", "能不能吃", "吃点啥"], ["饮食"]),
    (["爱好", "爱听", "爱看", "爱干", "喜欢", "戏"], ["爱好"]),
    (["住哪", "住址", "搬家", "小区", "号楼", "家住"], ["住址"]),
    (["起床", "几点起"], ["起床"]),
    (["复查", "体检", "安排", "下周", "几号去", "啥事"], ["安排"]),
    (["睡眠", "起夜", "睡得"], ["睡眠"]),
    (["听力", "耳朵", "耳背"], ["听力"]),
    (["习惯", "散步"], ["习惯"]),
    (["职业", "退休前", "干啥工作", "以前是"], ["职业"]),
    (["多大", "年龄", "岁"], ["年龄"]),
    (["我叫", "我是谁", "我是", "姓名", "名字", "叫什么"], ["姓名", "备注"]),
]

CLAIM_TERMS = {
    "妈妈": ["妈妈", "母亲"], "母亲": ["妈妈", "母亲"],
    "爸爸": ["爸爸", "父亲"], "父亲": ["爸爸", "父亲"],
    "老伴": ["老伴", "老婆", "妻子", "媳妇", "老公", "丈夫"], "儿子": ["儿子"], "女儿": ["女儿", "闺女"],
    "孙子": ["孙子", "小孙子"], "孙女": ["孙女"],
    "姓名": ["姓名", "名字"], "年龄": ["年龄"], "住址": ["住址"],
    "过敏史": ["过敏"], "用药": ["用药", "吃药"], "慢病": ["慢病", "高血压", "糖尿病"],
    "饮食": ["饮食", "爱吃", "不吃"], "爱好": ["爱好", "喜欢"],
}


def unsupported_claim_terms(reply, memory_text):
    """找出回答里声称“说过/提过/记得”但当前记忆没有依据的名词。"""
    facts = parse_memory(memory_text)
    fact_text = "；".join(f"{key}={value}" for key, value in facts.items())
    unsupported = []
    for key, aliases in CLAIM_TERMS.items():
        if key not in facts and any(term in fact_text for term in aliases):
            continue
        if any(term in reply for term in aliases):
            if key not in facts or not any(term in fact_text for term in aliases):
                unsupported.append(key)
    return unsupported


def retrieve(memory_text, query):
    """返回命中的 {键: 值}；记忆为空/无命中返回 {}。"""
    d = parse_memory(memory_text)
    if not d:
        return {}
    hit = {}
    q = query or ""
    for words, keys in KEY_HINTS:
        if any(w in q for w in words):
            for k in keys:
                if k in d:
                    hit[k] = d[k]
    # 消歧：问“过敏”时不要带出“用药”；问“孙女多大”时不要带出本人“年龄”
    if "过敏" in q and "吃药" not in q and "用药" not in q:
        hit.pop("用药", None)
    if "多大" in q and any(w in q for w in ["孙女", "孙子", "儿子", "女儿"]):
        hit.pop("年龄", None)
    relation_terms = ["儿子", "女儿", "闺女", "孙子", "孙女", "老伴", "老婆", "妻子", "媳妇", "老公", "丈夫",
                      "妈妈", "母亲", "爸爸", "父亲"]
    has_relation = any(term in q for term in relation_terms)
    direct_name = (not has_relation and any(
        w in q for w in ["我叫什么", "我叫啥", "我是谁", "我的名字", "姓名", "叫什么名字"]))
    if direct_name:
        for key in ("姓名", "备注"):
            if key in d:
                return {key: d[key]}
    relation_keys = ["老伴", "妈妈", "母亲", "爸爸", "父亲", "儿子", "女儿", "孙子", "孙女", "姓名", "年龄"]
    priority_relation = ["老伴", "妈妈", "母亲", "爸爸", "父亲", "儿子", "女儿", "孙子", "孙女"]
    if has_relation:
        for key in priority_relation:
            if key in hit:
                return {key: hit[key]}
    hit = {key: value for key, value in hit.items() if key in relation_keys}
    return hit


def hint_text(hit):
    """把命中字段拼成注入 system 的一行提示。"""
    if not hit:
        return ""
    body = "；".join(f"{k}={v}" for k, v in hit.items())
    return "\n【相关记忆】" + body + "（回答时只依据这条，没有就说没记着，不要编）"


if __name__ == "__main__":
    mem = "姓名=王秀兰；年龄=78；儿子=李强（在太原工作）；孙女=朵朵（6岁）；过敏史=青霉素；慢病=高血压；用药=降压药（每天早饭后）"
    for q in ["我啥药过敏", "我儿子叫啥来着", "我孙女多大了", "我血压高不高", "今天天气怎么样"]:
        print(q, "->", retrieve(mem, q))
