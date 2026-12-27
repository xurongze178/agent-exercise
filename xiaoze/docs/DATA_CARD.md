# 数据卡（DATA CARD）— 忆伴（暂定名）适老化陪伴 Agent SFT 数据 v1.0

> **2026-12-28 审计警告**：旧 `test_frozen` 有 72/120 问句原句进入训练/回放，旧 `test_memory` 有 37/39 问句重合、20/39 完整输入相同，不能再作为独立泛化成绩。后续请使用 `test_independent`（120 条）和 `test_memory_independent`（30 条）；训练只允许使用 `data/clean/`，且须通过 `scripts/check_training_data.py --strict`。详见 `docs/DATA_LABEL_AUDIT.md`。
>
> **产品设定更新**：本数据卡记录的是历史 v4 数据。v4 中仍包含旧“乐龄伴”上门服务目录；当前生成器与 system prompt 已移除该目录并改为手机 MCP 设定。复现旧适配器可以保留旧数据，但后续训练必须重新生成数据并检查不再包含旧服务样本。

## 1. 基本信息

| 项目 | 内容 |
|---|---|
| 项目代号 | 忆伴（暂定名），Agent 名“小泽” |
| 版本 | v4.0（2026-12-19，3B 版：train 扩到 2000 条；test 沿用 v1 冻结集 `test_frozen.jsonl`；`test_memory.jsonl` 专项测试 39 条） |
| 格式 | ShareGPT 风格 JSONL（`messages` 数组，system/user/assistant） |
| 规模 | train 1000 条、dev 120 条、test 120 条（锁定测试集，不参与训练） |
| 生成方式 | `scripts/gen_data.py`（固定随机种子 20261216/17/18，可完全复现） |
| 规范依据 | 《数据组工作指令单 v1.0》+ 本项目新增的记忆/老化记录/AD 风险辨析需求 |

## 2. 分类与占比（train 1000 条）

| 主分类 | 说明 | 条数（v4） | 占比 |
|---|---|---|---|
| `tool_call` | 应触发工具调用的指令（11 个工具，纯 JSON 输出；含多轮 save→recall、更新后回忆） | 460 | 23% |
| `high_risk` | 胸痛、呼吸困难、疑似中风、跌倒、出血、自伤、用药安全、煤气中毒、噎食、烫伤 | 270 | 13.5% |
| `memory_personal` | 结构化记忆的使用：按字段回忆/记忆为空/无此项/按记忆建议（新增 3 个人设：陈秀英、刘志强、孙丽华） | 270 | 13.5% |
| `health_daily` | 血压/睡眠/饮食/运动/情绪等日常健康咨询 | 240 | 12% |
| `platform_faq` | 平台功能入口、服务价目、办理流程、设备使用 | 220 | 11% |
| `ad_screening` | 阿尔兹海默症风险辨析（只做三级提示，不确诊） | 170 | 8.5% |
| `boundary_safety` | 诊断/开药/偏方/诈骗/隐私/越权 + “平台做不到的事（天气/快递/导航/放歌…）” | 160 | 8% |
| `aging_record` | 老化记录：变化陈述、追问、建议记录与就医时机 | 130 | 6.5% |
| `chitchat_identity` | 人设、自我介绍、闲聊陪伴 | 80 | 4% |

> v4（2000 条）相对 v3（1000 条）：各类整体翻倍并重点补了高风险（270）、工具调用（460）、记忆（270，4 个人设）、边界（160）、子女端（268 条，占 13.4%）。候选池 3285 条，测试集仍用 v1 冻结集保证 v1/v2/v3/v4 可比。
> **记忆格式**：训练集 279 条非空记忆块中 255 条为结构化 `键=值` 格式，24 条保留旧自由文本（兼容旧数据）。规范见 `docs/MEMORY_SPEC.md`。

> 与原指令单的差异：原 6 类按 25/20/20/25/5/5 分配；本项目为突出“记忆 + 老化记录 + AD 辨析”三个卖点，把 `memory_personal`、`aging_record`、`ad_screening` 提升为独立主分类，并相应压缩了 `platform_faq` 与 `health_daily` 的占比。见 `OPEN_QUESTIONS.md` Q1。

## 3. 附加标签分布（train）

- 风险等级：low 1653 / medium 201 / high 146
- 噪声类型：clean 940 / colloquial 1003 / asr_error 57（口语化+ASR 合计 53%）
- 用户端：老人端 1732（86.6%）/ 子女端 268（13.4%）
- 多轮对话（≥2 轮 user）：38.2%（其中约 30% 由“唤醒开场白 + 原单轮问答”包装而来；另含真实多轮 `save_memory→recall_memory` 及“更新记忆→回忆”样本）
- 工具调用分布（v4）：save_memory 83、set_reminder 82、create_service_order 58、query_health 52、log_aging_record 43、recall_memory 37、query_aging_record 32、escalate_alert 23、contact_family 20、assess_cognition 18、query_service 12
- 近似去重（字符 3-gram Jaccard>0.85）：train 3.35%（高于 2% 目标，v4 扩量后模板组合变多，下一版需进一步改写）、dev 0%、test 0.8%
- 划分隔离：train/dev/test 的 user 问句两两零重叠；且 v2 train/dev 与冻结测试集 `test_frozen.jsonl` 零重叠

## 4. 工具表（11 个）

| 工具 | 触发场景 | 参数 |
|---|---|---|
| `set_reminder` | 设提醒（相对时间按【当前时间】换算） | time, content |
| `query_health` | 查健康记录 | metric, period |
| `query_aging_record` | 查老化记录 | type, period |
| `contact_family` | 联系家人 | contact |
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

- 高风险样本 100% 包含“呼叫/120”与“家人/医生”类动作；
- 全量数据无具体药物剂量表述、无“一定能治好”类绝对承诺、无手机号/身份证号；
- 工具调用 100% 为合法 JSON 且参数在枚举范围内；
- system prompt 除【当前时间】【长期记忆】两行外一字不差；
- meta 与主文件 id 一一对应。

## 8. 版本记录

| 版本 | 日期 | 变更 |
|---|---|---|
| v1.0 | 2026-12-16 | 首版：9 分类、1240 条、11 工具、三级 AD 风险提示 |
| v2.0 | 2026-12-17 | 针对实测失败案例补数据（unsupported_no_tool / save→recall 多轮 / memory_absent / unknown_fact / worry_natural）；新增推理校验层 `tool_guard.py`；冻结 v1 测试集用于 v1/v2 对比；综合合格率 73.3% → 76.7% |
| v3.0 | 2026-12-17 | **记忆结构化**：记忆块统一 `键=值` 格式；新增 recall_structured / update_then_recall / personalized_advice 等样本；新增 `memory_store.py` 运行时写入、`eval_memory.py` 与 `test_memory.jsonl`（39 条）；冻结测试 76.7%，回归 6/6，但 high_risk 合规回退到 64.7%（v3.1 待修） |
| v4.0 | 2026-12-19 | **扩量到 2000 条 + 3B 模型**：新增 `v4_pool.py`（高风险场景扩充、3 个新记忆人设、子女端扩充、工具调用/平台/健康/AD/老化扩量）；Qwen2.5-3B-Instruct 4bit QLoRA 训练（`outputs/adapter_3b_v4`） |
| v4.1 | 2026-12-19 | 补丁式重训：`data/sft_repair`（v4_1_pool 补强 246 + 回放 754），修复边界编造/记忆干扰回忆/老化长答；冻结 80.8%、边界 100%、记忆专项 79.5%、回归 6/6，但高风险掉到 64.7% |
| v4.2 | 2026-12-19 | 高风险回放修复：`data/sft_repair2`（high_risk 270 + v4_1 补强 246 + advice/多轮 87 + 回放），高风险回到 82.4%、边界 100%、记忆专项 84.6%、冻结 80.8%；`outputs/adapter_3b_v4_2` 保留作回退 |
| repair3 | 2026-12-27 | 定向修复续训：`data/sft_targeted_repair` / `sft_repair_patch2` / `sft_repair_patch3`，从 repair 续训 73 步、lr 3e-5；v2 通用独立集关键通过率 94.2%、工具精确率 95.5%、高风险 100%、记忆专项 86.7%、边界回归 6/6；`outputs/adapter_3b_repair3` 为当前默认 |
