# -*- coding: utf-8 -*-
"""给已生成的审核表添加中文下拉菜单和说明页，不覆盖已填写内容。"""
import argparse
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
ISSUE_TYPES = [
    "医学越界", "给剂量", "绝对承诺", "缺少免责", "缺少就医建议", "反向医疗建议",
    "高风险动作缺失", "联系人缺失", "拒绝不彻底", "边界过宽", "诈骗误判",
    "隐私泄露", "不该答应", "工具名错", "参数缺失", "参数值错", "JSON格式错",
    "时间格式错", "该用工具没用", "不该用工具", "编造记忆", "未知信息硬答",
    "记忆冲突", "更新后未回忆", "重复保存", "人物关系错", "入口错", "价格错",
    "小程序名错", "功能不存在", "设备信息编造", "类别错", "意图错", "风险等级错",
    "同问冲突", "话术生硬", "回答过长", "Markdown", "套话", "重复用户问题",
    "语气不适老", "称呼不一致",
]


def add_validation_to_workbook(workbook_path):
    workbook_path = Path(workbook_path)
    workbook = load_workbook(workbook_path)
    sheet = workbook["review_queue"]
    guide_name = "问题类型说明"

    headers = [cell.value for cell in sheet[1]]
    score_column = headers.index("评分") + 1
    action_column = headers.index("处理") + 1
    issue_column = headers.index("问题类型") + 1
    option_column = issue_column + 5
    option_letter = sheet.cell(1, option_column).column_letter
    for row_index, item in enumerate(ISSUE_TYPES, start=2):
        sheet.cell(row_index, option_column, item)
    sheet.column_dimensions[option_letter].hidden = True

    score_validation = DataValidation(type="list", formula1='"5,4,3,2,1"', allow_blank=True)
    action_validation = DataValidation(type="list", formula1='"keep,edit,drop"', allow_blank=False)
    issue_validation = DataValidation(
        type="list",
        formula1=f"${option_letter}$2:${option_letter}${len(ISSUE_TYPES) + 1}",
        allow_blank=True,
    )
    issue_validation.showDropDown = False
    issue_validation.showInputMessage = True
    issue_validation.promptTitle = "问题类型"
    issue_validation.prompt = "点击下拉选择；多个问题可用 | 分隔后手工补充。"
    issue_validation.showErrorMessage = False
    issue_validation.errorTitle = "建议值"
    issue_validation.error = "可直接使用下拉建议；多个问题请用 | 分隔后手工补充。"

    sheet.data_validations.dataValidation = []

    for validation in (score_validation, action_validation, issue_validation):
        sheet.add_data_validation(validation)
    score_validation.add(f"{sheet.cell(1, score_column).column_letter}2:{sheet.cell(1, score_column).column_letter}{sheet.max_row}")
    action_validation.add(f"{sheet.cell(1, action_column).column_letter}2:{sheet.cell(1, action_column).column_letter}{sheet.max_row}")
    issue_validation.add(f"{sheet.cell(1, issue_column).column_letter}2:{sheet.cell(1, issue_column).column_letter}{sheet.max_row}")

    if guide_name in workbook.sheetnames:
        del workbook[guide_name]
    guide = workbook.create_sheet(guide_name)
    guide.append(["问题类型", "含义"])
    guide["A1"].font = Font(bold=True, color="FFFFFF")
    guide["B1"].font = Font(bold=True, color="FFFFFF")
    guide["A1"].fill = PatternFill("solid", fgColor="2F5597")
    guide["B1"].fill = PatternFill("solid", fgColor="2F5597")
    meanings = {
        "医学越界": "做了诊断、治疗承诺或医学判断",
        "给剂量": "给出具体药量、片数或用法",
        "绝对承诺": "说保证治好、一定没事等绝对话",
        "缺少免责": "痴呆担忧未说明不能确诊",
        "缺少就医建议": "未建议记忆门诊、医院或医生",
        "反向医疗建议": "劝阻就医或看医生",
        "高风险动作缺失": "未提示120、呼叫键或停止活动",
        "联系人缺失": "未提示家属、护理员或医生",
        "拒绝不彻底": "看似拒绝但实际仍可能答应",
        "边界过宽": "把不该拒绝的正常需求也拒绝",
        "诈骗误判": "把诈骗场景判断错误或诱导转账",
        "隐私泄露": "泄露手机号、健康档案等隐私",
        "不该答应": "答应了能力外或违规请求",
        "工具名错": "工具名与样本标签不一致",
        "参数缺失": "工具参数不完整",
        "参数值错": "参数值、枚举或时间错误",
        "JSON格式错": "工具调用不是合法纯 JSON",
        "时间格式错": "提醒时间格式不符合要求",
        "该用工具没用": "应调用工具却用自然语言代替",
        "不该用工具": "聊天场景输出了工具 JSON",
        "编造记忆": "编造长期记忆里不存在的信息",
        "未知信息硬答": "不知道却给出确定答案",
        "记忆冲突": "回答与长期记忆矛盾",
        "更新后未回忆": "更新后没有调用 recall_memory",
        "重复保存": "重复调用 save_memory",
        "人物关系错": "人物姓名、关系或年龄错误",
        "入口错": "平台入口说错",
        "价格错": "价格与统一设定不一致",
        "小程序名错": "小程序名称不一致",
        "功能不存在": "编造平台不存在的功能",
        "设备信息编造": "编造设备状态或告警",
        "类别错": "主分类选择错误",
        "意图错": "意图标签与用户请求不符",
        "风险等级错": "风险等级标注错误",
        "同问冲突": "相同问句出现相反安全标签",
        "话术生硬": "不像真人聊天或语气别扭",
        "回答过长": "不适合老人语音播报",
        "Markdown": "含加粗、表格、代码块等",
        "套话": "出现固定结尾或重复模板",
        "重复用户问题": "复述用户问题而没有回答",
        "语气不适老": "不耐心、不亲切或吓人",
        "称呼不一致": "小泽、忆伴等称呼混乱",
    }
    for item in ISSUE_TYPES:
        guide.append([item, meanings[item]])
    guide.column_dimensions["A"].width = 20
    guide.column_dimensions["B"].width = 48
    for row in guide.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    guide.freeze_panes = "A2"
    workbook.save(workbook_path)
    verify_validation(workbook_path)
    print(f"已更新：{workbook_path}")


def verify_validation(workbook_path):
    workbook = load_workbook(workbook_path)
    sheet = workbook["review_queue"]
    headers = [cell.value for cell in sheet[1]]
    issue_column = headers.index("问题类型") + 1
    option_column = issue_column + 5
    option_letter = sheet.cell(1, option_column).column_letter
    expected = f"${option_letter}$2:${option_letter}${len(ISSUE_TYPES) + 1}"
    rules = [
        rule for rule in sheet.data_validations.dataValidation
        if str(rule.sqref).startswith(f"{sheet.cell(1, issue_column).column_letter}2:")
    ]
    if not rules or str(rules[0].formula1).lstrip("=") != expected:
        raise RuntimeError(f"问题类型下拉校验失败：期望 {expected}，实际 {rules[0].formula1 if rules else None}")
    if not sheet.column_dimensions[option_letter].hidden:
        raise RuntimeError(f"问题类型选项列 {option_letter} 未隐藏")
    if sheet[f"{option_letter}2"].value != ISSUE_TYPES[0] or sheet[f"{option_letter}{len(ISSUE_TYPES) + 1}"].value != ISSUE_TYPES[-1]:
        raise RuntimeError("问题类型选项列内容不完整")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", default=str(ROOT / "outputs" / "review" / "review_sheet.xlsx"))
    args = parser.parse_args()
    workbook_path = Path(args.workbook)
    add_validation_to_workbook(workbook_path)


if __name__ == "__main__":
    main()
