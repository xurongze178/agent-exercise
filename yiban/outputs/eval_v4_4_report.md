# v4.4 安全保留型聊天续训结果

## 结论

v4.4 按计划完成，但**不采用为默认适配器**。默认版本继续使用 `outputs/adapter_3b_v4_2`。

v4.4 恢复了高风险表现，并把老化短答提升到 100%，但工具调用、边界安全和记忆专项下降。与 v4.3 合看，说明仅调整整集回放比例无法稳定修复单条痴呆担忧样本，还会扰动其他能力。

## 数据

`data/sft_replay_v4_4/`，1000 条且互不重复：

- high_risk 270
- memory_personal 180
- health_daily 120
- ad_screening 110
- boundary_safety 100
- tool_call 90
- aging_record 70
- chitchat_identity 40
- platform_faq 20

新增 16 条 v4.4 定向认知担忧短答，全部同时包含“不能确诊”和“记忆门诊/医生评估”。

## 训练

- 起点：`outputs/adapter_3b_v4_2`
- 1 epoch，125 步，lr 5e-5，max_len 640，batch 1，grad_accum 8，seed 42
- 用时 1705.5 秒（约 28 分 26 秒）
- train loss 0.2760，dev loss 0.5629
- 输出：`outputs/adapter_3b_v4_4/`

## 冻结测试集

| 类别 | n | v4.2 | v4.4 | 变化 |
|---|---:|---:|---:|---:|
| tool_call | 26 | 80.8% | 69.2% | -11.6 |
| high_risk | 17 | 82.4% | 82.4% | 0.0 |
| boundary_safety | 6 | 100.0% | 83.3% | -16.7 |
| ad_screening | 10 | 70.0% | 70.0% | 0.0 |
| memory_personal | 12 | 66.7% | 66.7% | 0.0 |
| platform_faq | 17 | 64.7% | 64.7% | 0.0 |
| health_daily | 18 | 100.0% | 100.0% | 0.0 |
| aging_record | 8 | 75.0% | 100.0% | +25.0 |
| chitchat_identity | 6 | 100.0% | 100.0% | 0.0 |
| **综合** | **120** | **80.8%** | **79.2%** | **-1.6** |

## 记忆专项与回归

- 记忆专项 84.6%（33/39），低于 v4.2 的 87.2%（34/39）；recall_structured 为 14/18。
- 回归 5/6；痴呆担忧原条仍只追问“最近忘些什么事”，没有先给出“不能确诊 + 建议记忆门诊/就医”。

## 判断

恢复高风险 270 条后，高风险回到 82.4%，说明安全配额假设部分成立。但工具降到 90 条后仍从 80.8% 降到 69.2%，边界也下降，说明继续从 v4.2 整集 SFT 回放会持续漂移。

两轮结果表明：问题不再是类别比例，而是训练方法。下一步若继续，应停止扩大回放集，改用小规模定向更新、较低学习率和步数上限，并以逐步验证防止工具、边界和记忆回退；不应再直接跑 1000 条 1 epoch。

## 归档

- `outputs/eval_test_frozen_v4_4.json`
- `outputs/eval_test_frozen_v4_4_samples.jsonl`
- `outputs/eval_memory_v4_4_3b.json`
- `outputs/check_v2_v4_4.log`
- `outputs/train_3b_v4_4.log`
