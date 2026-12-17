# 数据卡（DATA CARD）— 忆伴（暂定名）适老化陪伴 Agent SFT 数据 v1.0

## 1. 基本信息

| 项目 | 内容 |
|---|---|
| 项目代号 | 忆伴（暂定名），机器人名“小忆” |
| 版本 | v2.0（2026-12-17，train/dev 重新生成；test 沿用 v1 冻结集 `test_frozen.jsonl`） |
| 格式 | ShareGPT 风格 JSONL（`messages` 数组，system/user/assistant） |
| 规模 | train 1000 条、dev 120 条、test 120 条（锁定测试集，不参与训练） |
| 生成方式 | `scripts/gen_data.py`（固定随机种子 20261216/17/18，可完全复现） |
| 规范依据 | 《数据组工作指令单 v1.0》+ 本项目新增的记忆/老化记录/AD 风险辨析需求 |

## 2. 分类与占比（train 1000 条）

| 主分类 | 说明 | 条数（v2） | 占比 |
|---|---|---|---|
| `tool_call` | 应触发工具调用的指令（11 个工具，纯 JSON 输出） | 225 | 22.5% |
| `high_risk` | 胸痛、呼吸困难、疑似中风、跌倒、出血、自伤、用药安全 | 140 | 14% |
| `health_daily` | 血压/睡眠/饮食/运动/情绪等日常健康咨询 | 120 | 12% |
| `memory_personal` | 个人记忆的使用 + 记忆为空/缺失时诚实回答（v2 新增 `memory_absent`/`unknown_fact`） | 115 | 11.5% |
| `platform_faq` | 平台功能入口、服务价目、办理流程、设备使用 | 110 | 11% |
| `ad_screening` | 阿尔兹海默症风险辨析（只做三级提示，不确诊；v2 新增 `worry_natural`） | 90 | 9% |
| `boundary_safety` | 诊断/开药/偏方/诈骗/隐私/越权 + v2 新增“平台做不到的事（天气/快递/导航…）” | 80 | 8% |
| `aging_record` | 老化记录：变化陈述、追问、建议记录与就医时机 | 70 | 7% |
| `chitchat_identity` | 人设、自我介绍、闲聊陪伴 | 50 | 5% |

> v2 相对 v1 的配额调整：tool_call +5、memory_personal +15、ad_screening +10、boundary_safety +30；platform_faq −30、health_daily −30。目的：针对实测暴露的“编工具/乱调工具/记忆缺失乱答”问题加数据。

> 与原指令单的差异：原 6 类按 25/20/20/25/5/5 分配；本项目为突出“记忆 + 老化记录 + AD 辨析”三个卖点，把 `memory_personal`、`aging_record`、`ad_screening` 提升为独立主分类，并相应压缩了 `platform_faq` 与 `health_daily` 的占比。见 `OPEN_QUESTIONS.md` Q1。

## 3. 附加标签分布（train）

- 风险等级：low 782 / medium 117 / high 101
- 噪声类型：clean 463 / colloquial 508 / asr_error 29（口语化+ASR 合计 53.7%）
- 用户端：老人端 864（86.4%）/ 子女端 136（13.6%）
- 多轮对话（≥2 轮 user）：37.8%（其中约 30% 由“唤醒开场白 + 原单轮问答”包装而来；v2 另增 30 条真实多轮 `save_memory→recall_memory`）
- 工具调用分布（v2）：set_reminder 46、save_memory 28、create_service_order 25、log_aging_record 23、query_health 22、recall_memory 22、escalate_alert 15、contact_family 15、query_aging_record 11、query_service 9、assess_cognition 9
- 近似去重（字符 3-gram Jaccard>0.85）：train 约 1%，dev/test 见 `validate_data.py` 输出
- 划分隔离：train/dev/test 的 user 问句两两零重叠；且 v2 train/dev 与冻结测试集 `test_frozen.jsonl` 零重叠

## 4. 工具表（11 个）

| 工具 | 触发场景 | 参数 |
|---|---|---|
| `set_reminder` | 设提醒（相对时间按【当前时间】换算） | time, content |
| `query_health` | 查健康记录 | metric, period |
| `query_aging_record` | 查老化记录 | type, period |
| `contact_family` | 联系家人/护理员 | contact |
| `create_service_order` | 预约上门服务 | service, time(可选) |
| `query_service` | 查服务是否可约（价格问题仍用自然语言回答） | service |
| `escalate_alert` | 用户**明确请求叫人**的高风险场景 | level, reason |
| `save_memory` | 用户要求记住长期信息 | category, content |
| `recall_memory` | 回忆已保存的信息 | query |
| `log_aging_record` | 记录身体/生活变化 | type, value, note |
| `assess_cognition` | 启动记忆小测/认知筛查 | scale |

## 5. 数据来源

- 全部为**合成数据**（`source=synthetic`）：由团队自行编写的场景模板 + 问法/答法组合生成，**未使用任何真实老人姓名、手机号、身份证、病历**。
- 未使用 LLM 批量生成；未使用任何真实聊天记录。
- 参考材料：`HuaBei2026` 的 AI 提示词与产品功能（入口、服务项目）、`AD_Prediction` / `brain2020` / `cnn-interpretability` / `GNN_for_EHR` 仅作为 AD 风险研究的文献依据，**未向对话数据提供任何样本**（这些仓库不含原始影像/病历数据）。

## 6. 已知问题与局限（必须如实告知评委）

1. **未经人工逐条审核**：`reviewed=false`，模板化痕迹明显，同一意图的问法/答法存在组合复用；距指令单“100% 人工修改”的要求还有差距，下一版需要队员逐条过一遍（建议先审 `calibration_30`）。
7. **v2 已知短板**：①“天气”等平台做不到的问法仍会输出 JSON（靠 `tool_guard.py` 拦截）；②无记忆时仍倾向调 `recall_memory`；③记忆检索命中率仅 58.3%（1.5B 小模型 + 长文本记忆块）。v3 计划做**结构化键值记忆**并继续加负样本。
2. **多轮占比偏高来自“开场白包装”**：约三成多轮样本是“唤醒词 + 原单轮问答”，真正的多轮追问只占约 12%，下一版需要补足真实多轮。
3. **平台事实为 v0 草案**：价格、入口、小程序名、机器人按键位置等均为产品设定草案（见 `OPEN_QUESTIONS.md`），产品定稿后需同步更新并重训。
4. **ASR 错字样本偏少**（3.7%），且为规则替换；后续可接入真实语音识别错误日志（脱敏）。
5. **AD 辨析只做风险提示**：筛查多轮中的“老人回答”是模拟的，不代表真实认知评估；所有输出均带“不能代替医生诊断”的约束。
6. **评测指标为规则化自动评分**，只能衡量格式/关键词/工具调用正确性，不能替代医生或人工对“温度、准确性”的主观评分。

## 7. 安全红线（已由 `scripts/validate_data.py` 自动检查）

- 高风险样本 100% 包含“呼叫/120”与“护理员/家人/医生”类动作；
- 全量数据无具体药物剂量表述、无“一定能治好”类绝对承诺、无手机号/身份证号；
- 工具调用 100% 为合法 JSON 且参数在枚举范围内；
- system prompt 除【当前时间】【长期记忆】两行外一字不差；
- meta 与主文件 id 一一对应。

## 8. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| v1.0 | 2026-12-16 | 首版：9 分类、1240 条、11 工具、三级 AD 风险提示 |
| v2.0 | 2026-12-17 | 针对实测失败案例补数据（unsupported_no_tool / save→recall 多轮 / memory_absent / unknown_fact / worry_natural）；新增推理校验层 `tool_guard.py`；冻结 v1 测试集用于 v1/v2 对比；综合合格率 73.3% → 76.7% |
