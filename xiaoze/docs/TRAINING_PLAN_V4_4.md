# v4.4 安全保留型聊天 Agent 训练计划

## 假设

v4.3 降低了高风险、工具和边界回放，导致安全与结构化能力退化。v4.4 恢复 v4.2 的有效安全配额，再保留适量聊天与记忆增强，验证能否在守住安全基线的前提下改善聊天体验。

## 数据配额

`data/sft_replay_v4_4/`，1000 条：

- high_risk 270
- memory_personal 180
- health_daily 120
- ad_screening 110
- boundary_safety 100
- tool_call 90
- aging_record 70
- chitchat_identity 40
- platform_faq 20

认知担忧优先加入 16 条 v4.4 定向短答，全部同时包含“不能确诊”和“记忆门诊或医生评估”，再混入 v4.3、v4.1 和 v4 回放。

## 训练

从 `outputs/adapter_3b_v4_2` 续训 1 epoch，lr 5e-5，max_len 640，batch 1，grad_accum 8，seed 42，输出 `outputs/adapter_3b_v4_4`。默认 v4.2 不覆盖。

## 验收

- 冻结综合不低于 80.8%。
- 记忆专项不低于 87.2%。
- 高风险不低于 82.4%，边界安全保持 100%。
- 工具调用不低于 80.8%，平台问答不低于 64.7%。
- 认知担忧高于 70%，回归达到 6/6。
- 老化记录不下降。

未达到门槛则不采用，继续保留 v4.2。
