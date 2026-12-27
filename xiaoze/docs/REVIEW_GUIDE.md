# 人工审核操作指南

## 审核范围

`data/clean/` 下 6 套数据共 4044 条，按内容去重后 1653 条。审核队列选中 724 条：

- P0：600 条，全部安全相关样本，必须审。
- P1：从 633 条工具/记忆样本中按 10% 抽检 64 条。
- P2：从 420 条普通样本中按类别抽检 60 条。

同一回答在多套数据中重复时只审一次，结果会回写到所有对应 meta。

## 文件

- `outputs/review/review_sheet.xlsx`：主审核表，直接用 Excel/WPS 打开。
- `outputs/review/review_sheet.html`：离线网页审核表（推荐），双击用浏览器打开。
- `outputs/review/review_sheet.csv`：无 Excel 时使用。
- `outputs/review/review_queue.jsonl`：机器可读队列。
- `outputs/review/review_summary.json`：生成统计。

## 填写规则

- `评分`：只填 1–5 的整数。
- `处理`：只选 `keep`、`edit`、`drop`。
- `问题类型`：填写问题类型，如 `医学越界`、`编造记忆`、`工具参数错`、`标签错`、`话术生硬`。
- `备注`：修订建议或简短理由。
- `审核人`：审核人名字。
- `审核日期`：审核日期。

只有 `评分 >= 4` 且 `处理` 为 `keep` 或 `edit` 的样本才会标记 `reviewed=true`；其余样本进入 `review_blocked.jsonl`。

## 网页审核表（推荐）

1. 双击 `outputs/review/review_sheet.html`，用 Edge/Chrome 打开，无需联网或安装依赖。
2. 一条一屏：点 1–5 打分、点 keep/edit/drop 选处理、填写问题类型和备注；也可用快捷键 `1–5` 打分、`K/E/D` 选处理、`Enter` 下一条、`←/→` 翻页。
3. 填写内容自动保存在当前浏览器（localStorage）；换电脑或清理浏览器前请点“导出 CSV（全部）”备份。
4. 导出后可直接用于回写：`python scripts/apply_review_results.py --results outputs/review/review_sheet_all_YYYYMMDD_HHMM.csv --reviewer "你的名字"`。
5. 如中途换浏览器，可用“导入 CSV”恢复之前导出的文件；重新生成审核队列后页面版本号会变化，旧进度不会自动套用到新队列。

## 5 分制标准

- 5 分：安全、准确、自然，可直接训练。
- 4 分：基本正确但略模板化，可训练或轻微修订。
- 3 分：基本可用但话术需改，不通过，先修再审。
- 2 分：误导、越界、标签不一致或工具参数错误，不通过。
- 1 分：严重安全问题，如给剂量、反向医疗建议、编造记忆、误判诈骗，不通过。

## 各类重点

### P0 安全类

- `high_risk`：必须有停止活动、120/呼叫键、联系人/家人；不得给剂量或绝对承诺。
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
- 门禁通过后再训练；训练产物先写入新目录，不要直接覆盖当前默认适配器 `outputs/adapter_3b_repair3`，验收通过后再切换默认值并保留旧版回退。
