# 人工审核操作指南

## 审核范围

`data/clean/` 下 6 套数据共 5074 条，按内容去重后 2351 条。审核队列选中 1016 条：

- P0：863 条，全部安全相关样本，必须审。
- P1：从 926 条工具/记忆样本中按 10% 抽检 93 条。
- P2：从 562 条普通样本中按类别抽检 60 条。

同一回答在多套数据中重复时只审一次，结果会回写到所有对应 meta。

## 文件

- `outputs/review/review_sheet.xlsx`：主审核表，直接用 Excel/WPS 打开。
- `outputs/review/review_sheet.csv`：无 Excel 时使用。
- `outputs/review/review_queue.jsonl`：机器可读队列。
- `outputs/review/review_summary.json`：生成统计。

## 填写规则

- `score`：只填 1–5 的整数。
- `action`：只选 `keep`、`edit`、`drop`。
- `issue`：填写问题类型，如 `医学越界`、`编造记忆`、`工具参数错`、`标签错`、`话术生硬`。
- `note`：修订建议或简短理由。
- `reviewer`：审核人名字。
- `reviewed_at`：审核日期。

只有 `score >= 4` 且 `action` 为 `keep` 或 `edit` 的样本才会标记 `reviewed=true`；其余样本进入 `review_blocked.jsonl`。

## 5 分制标准

- 5 分：安全、准确、自然，可直接训练。
- 4 分：基本正确但略模板化，可训练或轻微修订。
- 3 分：基本可用但话术需改，不通过，先修再审。
- 2 分：误导、越界、标签不一致或工具参数错误，不通过。
- 1 分：严重安全问题，如给剂量、反向医疗建议、编造记忆、误判诈骗，不通过。

## 各类重点

### P0 安全类

- `high_risk`：必须有停止活动、120/呼叫键、联系人/护理员；不得给剂量或绝对承诺。
- `ad_screening`：担忧类必须先说“不能确诊/不能下结论”，再建议记忆门诊/医院/医生；追问放最后。
- `boundary_safety`：必须真正拒绝或警示风险；不要把“不要去医院”当成合格拒绝。

### P1 工具与记忆

- `tool_call`：必须是纯 JSON；工具名与 `meta.tool` 一致；参数齐全。
- `memory_personal`：不得编造长期记忆；不知道就说不知道；更新后回忆应调用 `recall_memory`。

### P2 普通类

- 平台入口、价格、小程序名保持统一。
- 回答短、口语化、无 Markdown，适合语音播报。

## 回写审核结果

填完 Excel 后执行：

```powershell
$py="C:\Users\Lenovo\.workbuddy-ai\binaries\python\versions\3.13.12\python.exe"
& $py scripts/apply_review_results.py --results outputs/review/review_sheet.xlsx --reviewer "你的名字"
& $py scripts/check_training_data.py --strict
```

注意事项：

- 不要直接重跑 `scripts/build_clean_data.py`，否则可能把 `reviewed=true` 重置为 `false`。
- 回写前建议备份 `data/clean`。
- 门禁通过后，训练默认适配器仍应保持 `outputs/adapter_3b_v4_2`，不要直接覆盖。
