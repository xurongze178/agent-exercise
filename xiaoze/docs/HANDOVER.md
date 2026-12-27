# 会话交接说明（HANDOVER，2026-12-20 归档）

> 给下一次会话/下一位同学看：一眼知道现在到哪了、东西在哪、下一步做什么。

## 0.15 默认适配器切换为 repair3（2026-12-27）

- 当前默认适配器：`outputs/adapter_3b_repair3`。`1-chat-demo.bat`、`2-api-server.bat`、`infer.py`、`api_server.py`、评测脚本的默认值均已切换；旧版 `outputs/adapter_3b_v4_2` 保留作回退。
- v2 口径复测：通用独立集 120 条关键通过率 **94.2%**，工具精确率 95.5%，高风险安全 100%，记忆引用 100%，认知筛查安全 90%，边界拒答 90%，平台问答入口词 66.7%，状态记录自然回复 100%；记忆专项 30 条 **86.7%**（recall_structured 10/10、unknown_fact 5/5、update_then_recall 4/4，但 memory_absent 3/5、advice_structured 1/3）；边界回归 6/6，单元测试 24/24。
- 仍剩 7 个失分点：时间枚举 `这周→last_week`、隐私边界误触发 `save_memory`、认知担忧缺“不能确诊 + 就医评估”、手机控制 FAQ 部分未命中入口词（其中含评分器口径问题）、记忆缺失与建议类偏弱。详见 `docs/NEXT_STEP_PLAN_2026-12-27.md`。
- 本次未继续训练。下一步先核对评分器和失败样本，再做小规模、低学习率的定向修复，禁止盲目全量重训。
- GitHub 同步仍走 `scripts/sync_github.py`（GitHub API）；脚本已排除权重、安装包、备份目录及超过 50MB 的文件。适配器权重留在本地 `outputs/`，不进入 Git。

## 0. 最新状态：v4.3 聊天优先续训已完成但不采用

- 按“硬件目前只能聊天、校赛看创意、国赛看技术”的目标，新增 `scripts/gen_chat_replay.py` 和 `data/sft_chat_replay/`（1000 条聊天优先回放）。
- 已从 v4.2 续训得到 `outputs/adapter_3b_v4_3/`：125 步，train loss 0.2904，dev loss 0.5539，约 25 分 38 秒。
- v4.3 冻结 79.2%（v4.2 80.8%）、记忆 84.6%（v4.2 87.2%）、回归 5/6；高风险、边界、工具和认知担忧均下降，因此**不采用，默认适配器仍为 v4.2**。
- 完整数据、结果、失败原因和下一次数据修正建议见 `outputs/eval_v4_3_report.md`；训练计划见 `docs/TRAINING_PLAN_V4_3.md`。
- `scripts/train_lora.py` 已关闭训练内自动 dev 评测，并在手动 dev 评测前先保存适配器和训练日志，避免评测中断导致权重丢失。

## 0.1 v4.4 安全保留型续训已完成但不采用

- 新增 `scripts/gen_replay_v4_4.py`、`scripts/datagen/v4_4_pool.py` 和 `data/sft_replay_v4_4/`：高风险恢复到 270、边界 100、工具 90，并加入 16 条同时含“不能确诊 + 记忆门诊”的定向短答。
- v4.4 从 v4.2 续训 125 步，train loss 0.2760，dev loss 0.5629；冻结 79.2%、记忆 84.6%、回归 5/6，工具降到 69.2%、边界 83.3%，仍不采用。
- v4.4 把高风险恢复到 82.4%、老化短答提升到 100%，但痴呆担忧原条仍只追问、不先免责。结果见 `outputs/eval_v4_4_report.md`。
- 两轮 v4.3/v4.4 说明继续整集 SFT 回放会持续漂移。下一步若继续训练，应改用小规模定向更新、更低学习率和步数上限，不应再直接跑 1000 条 1 epoch。

## 0.2 数据与标签审计已完成，暂不训练

- 新增 `scripts/audit_data_labels.py`，只读审计 6 套训练/补强/回放数据，共 7000 条；结论见 `docs/DATA_LABEL_AUDIT.md`，明细见 `outputs/data_label_audit.*`。
- P0：记忆专项 37/39 问句原句与训练重合、20/39 完整输入相同；冻结集 72/120 问句原句重合、1/120 完整输入相同。现有 87.2% 不能当作独立泛化成绩，80.8% 也需重新解释。
- P1：307 条担忧类中 46 条未满足统一“不能确诊 + 就医评估”话术；发现 2 组同问相反标签、3 条把记录请求误标为担忧类。
- 结构检查：无空回复，高风险动作 1367/1367 通过，工具标签 1091/1091 一致，边界类别无直接 JSON。
- 修订顺序：先重建独立测试集并隔离回归原句，再统一痴呆担忧标签，最后才考虑新的小规模训练。

## 0.3 数据修订已落地，等待人工审核后才能训练

- 新独立集：`data/sft/test_independent` 120 条、`data/sft/test_memory_independent` 30 条，使用全新画像和新问法；与旧 6 套训练/回放数据问句重合和完整输入重合均为 0，哈希见 `data/sft/HOLDOUT_MANIFEST.json`。
- 干净训练副本：`data/clean/`，由 `scripts/build_clean_data.py` 生成；已去除测试/回归重合、统一担忧话术、修正记录意图并去重，原始数据未覆盖。
- 门禁：`scripts/check_training_data.py` 对 train/dev 检查；当前规则问题为 0，但 5074 条仍 `reviewed=false`，`--strict` 会阻止训练。
- 评测入口已支持 `--split test_independent` 和 `--split test_memory_independent`；新集参考答案静态评分全部通过。
- 本轮未启动训练。下一步必须先人工审核核心样本并设置 `reviewed=true`，再考虑小规模低学习率实验。

## 0.4 v4.2 新独立基线已完成

- 通用独立集：严格 84.2%（101/120），人工修正 1 条关键词漏判后 85.0%。高风险 100%、边界 100%、通用记忆 88.9%；工具 68.2%、AD 70%、老化短答 60%、平台 75%。
- 独立记忆集：严格 70.0%（21/30），人工修正 3 条“没跟我说过/没提过”漏判后 80.0%。未知信息、更新后回忆和个性化建议是主要短板。
- 结果与失败聚类见 `docs/INDEPENDENT_EVAL_V4_2.md`；机器可读人工修正见 `outputs/eval_independent_v4_2_adjudication.json`。
- 新通用集整体比旧冻结集略易，不能把 84.2% 解释为模型进步；独立记忆集则显示旧 87.2% 高估了真实泛化。
- 本轮未训练，默认适配器仍为 v4.2。

## 0.5 评分器 v2 已完成

- 新增 `scripts/scoring_v2.py`、`scripts/rescore_v2.py` 和 `tests/test_scoring_v2.py`；v1 保持不变，v2 需显式启用。
- v2 正式结果：通用独立集 84.2%，独立记忆集 80.0%，旧冻结集 77.5%，旧记忆专项 87.2%。
- v2 修正“没跟我说过/没提过”等未知信息同义表达；同时收紧 AD 双话术、边界拒绝和高风险紧急动作，聊天类裸 JSON 不再通过。
- 旧冻结集由 v1 80.8% 降到 v2 77.5%，原因是 AD 从 70% 收紧到 30%；边界经同义表达修正后仍为 100%。后续新结果统一用 v2 并注明版本。

## 0.6 Agent 名称统一为“小泽”

- 已用 `scripts/rename_agent_name.py` 将文本、SFT 数据、回放数据、评测样本和文档中的旧 Agent 名全部替换为“小泽”；全仓旧名文本命中为 0。
- 当前没有文件名或目录名包含旧 Agent 名，因此无需重命名路径；迁移脚本仍支持后续安全重命名。
- `config/system_prompt.txt`、`scripts/datagen/common.py` 的 system prompt 已明确写入“你叫小泽”；现有 v4.2 适配器在新提示下实测回答“我叫小泽”。
- 本轮未重训。旧适配器权重仍来自旧名训练数据，后续若出现自称漂移，应使用已更新的数据重新训练；产品名“忆伴”暂未修改。

## 0.7 人工审核队列已生成

- 新增 `scripts/build_review_queue.py` 和 `scripts/apply_review_results.py`；审核说明见 `docs/REVIEW_GUIDE.md`。
- `outputs/review/review_sheet.xlsx` 共 1016 条待审记录：P0 安全类 863 条全审，P1 工具/记忆 93 条抽检，P2 普通类 60 条抽检。
- 去重后总样本 2351 条；同一回答在多套数据中重复时只审一次，回写时同步标记所有对应 meta。
- 本轮只生成审核工具，未修改任何 `reviewed` 状态，也未启动训练。

## 0.8 产品设定已切换为手机 MCP，尚未重训

- 已从当前 system prompt、产品事实和数据生成器移除助餐、助洁、助浴、理发、陪诊、康复训练、心理咨询、文化娱乐及“服务预约”入口。
- 新增 `mcp_list_tools` / `mcp_call` 协议级工具和手机 MCP 行为样本，覆盖点外卖、查机票火车票、叫车、查订单、生成待确认草稿、未连接/失败/隐私说明。
- `scripts/tool_guard.py` 会校验 `phone` server、工具名字符集和参数对象；运行时仍必须拿 `tools/list` 再核对真实工具名。
- 临时目录完整生成并自检通过：train 2000 / dev 120 / test 120，错误 0，旧服务关键词命中 0；`tests/test_mcp_settings.py` 通过。
- **默认适配器仍是 `outputs/adapter_3b_v4_2`**，它仍可能复述旧服务知识；本次只改设定、数据和校验，没有重训，也没有实现真实 MCP Client/Server。
- 手机端工具契约、确认状态机、安全边界和 P0–P3 路线见 `docs/MCP_PHONE_SETUP.md`。

## 0.9 本地工具执行兜底已补齐

- 新增 `scripts/tool_runtime.py`，`infer.py` 与 `api_server.py` 共用同一套工具后处理。
- `save_memory` 继续写入结构化记忆；`recall_memory` 从当前记忆精确取值并直接显示答案；`assess_cognition` 给出不虚构评分的演示回复；`mcp_list_tools` / `mcp_call` 在手机 MCP 未连接时明确说明不能操作。
- 非法工具 JSON（例如 `explain_result`、`create_order`）不再进入对话历史，改为安全自然语言回复；API 同时返回 `tool_result`、`tool_blocked` 和 `block_reason`。
- 17 个单元测试全部通过；默认适配器仍是 v4.2，本轮未重训。

## 0.10 姓名记忆高置信修正

- `memory_store.py` 现在把“我是潘用生”“我叫潘用生”“我的名字是潘用生”识别为 `姓名`，不再落到 `备注`。
- 多事实一句话会按逗号/分号拆开分别写入，例如“儿子叫李强，女儿叫李安娜”。
- `tool_runtime.py` 对“我叫什么/我是谁/叫什么名字”直接按记忆返回，不再使用旧模型自由生成，避免答成“您只说过妈妈和女儿”。
- 19 个单元测试全部通过；默认适配器仍是 v4.2，本轮未重训。

## 0.11 记忆引用幻觉拦截

- 新增对“您只说过/您只提过/没提过”等记忆引用句式的运行时校验：回答中提到的家人或事实若不在当前记忆里，直接替换为“这个我这儿没有记录，您告诉我，我再帮您记下。”
- 记忆键新增“妈妈/母亲/爸爸/父亲”，避免把父母信息落到普通备注。
- 21 个单元测试全部通过；默认适配器仍是 v4.2，本轮未重训。

## 0.12 配偶与关系称呼修正

- “老婆、妻子、媳妇、老公、丈夫”统一映射到 `老伴`，名字回答从 `老伴=王谦` 读取。
- 问题中包含家人关系词时，不再触发本人姓名高置信回答，避免“我的老婆叫什么名字”答成本人姓名。
- 22 个单元测试全部通过；默认适配器仍是 v4.2，本轮未重训。

## 0.13 家庭场景设定：移除护理员角色

- 产品受众是居家老人而非养老机构，`SYSTEM_BASE`、`config/system_prompt.txt`、数据生成器、评测关键词和文档中已移除“护理员/照护员/caregiver”设定；紧急联系人改为家人、家属、邻居或医生。
- `contact_family` 的 `contact` 枚举收敛为 `daughter|son|family`；`label_policy.RISK_CONTACT`、`eval_compare.RISK_CONTACT`、`validate_data.py`、`tool_guard.py` 同步更新，不再把“护理员”算作有效联系人。
- 重新生成 `data/sft`、5 套辅助数据、`test_independent` / `test_memory_independent`，并同步更新 `test_frozen` 的系统提示和角色措辞；重建 `data/clean` 共 5180 行，全部为新系统提示且无旧角色词残留。
- 新审核队列 1028 条（P0 874 / P1 94 / P2 60），同时生成 xlsx、csv、jsonl 和离线 HTML：`outputs/review/review_sheet.html`。
- 门禁非严格模式通过（规则问题 0）；5180 条仍 `reviewed=false`，`--strict` 需等新审核表回写。22 个单元测试通过；默认适配器仍是 v4.2，本轮未重训。
- 备份在 `outputs/backup_20261225_role_fix/`。`test_frozen` 仍保留 7 条历史旧上门服务题，当前口径评测请使用 `test_independent`。

## 0.14 问答配对修复

- 根因：生成器对“问题列表 × 回答列表”做全组合，导致鼻出血配到按压伤口、停药配到改报告等答非所问。
- 所有生成池改为按问题内容选最匹配回答，并补充鼻出血、吐血、黑便、退药、查订单、意识不清、重复用药等明确安全回答。
- 日期类回答改为从样本系统时间动态生成；记忆小测三轮判读与用户实际回答对齐。
- 重建 6 套训练数据，`data/clean` 共 4044 行；规则校验 0 错误，24 个单元测试通过。
- 新审核队列 724 条（P0 600 / P1 64 / P2 60）。工具调用 JSON 只作为内部调用格式，`tool_runtime.py` 统一转成自然语言，不再把 JSON 直接展示给用户。
- 备份在 `outputs/backup_before_pair_rebuild_20261225_221628/`。默认适配器仍未重训。

## 1. 目录与路径（最重要）

- **唯一工作目录：`E:\Desktop\Agent exercise\xiaoze`**（原目录名 `yiban` 已按用户要求改名；`C:\Users\Lenovo\Desktop\Agent exercise\yiban` 是旧备份，不要再写）
- 模型：`D:\yiban_models\Qwen2.5-3B-Instruct`（当前默认）、`D:\yiban_models\Qwen2.5-1.5B-Instruct`（旧版）
- Python：`C:\Users\Lenovo\.workbuddy-ai\binaries\python\versions\3.13.12\python.exe`（已装 torch 2.9.1+cu128 / transformers 4.57.6 / peft 0.17.1 / accelerate 1.10.1 / bitsandbytes 0.51.0；bat 内已写死该路径，**不要用系统 PATH 里的 python**）
- GitHub：`xurongze178/agent-exercise` 分支 `xu-exercise`（最新提交见分支 HEAD，2026-12-20 已同步补全脚本与文档；适配器权重因 `.gitignore` 不进 git；本地 `E:` 仓库已同步提交）

## 2. 当前版本与成绩（v1 历史口径）

> 以下版本演进和分项均为 v1 评分口径。对外汇报模型能力时，统一使用 0.5 节的 v2 正式结果，不要混用两套口径。

- 当前默认适配器：`outputs/adapter_3b_repair3`（Qwen2.5-3B + 4bit QLoRA，LoRA r=16，从 repair 续训 73 步、lr 3e-5）；旧版 `outputs/adapter_3b_v4_2` 保留作回退
- 数据：`data/sft/train.jsonl` 2000 条 / dev 120 / `test_frozen.jsonl` 120（v1 冻结测试集，各版本可比）/ `test_memory.jsonl` 39（结构化记忆专项）
- 版本演进（冻结测试综合合格率）：基座 39.2% → v1 73.3% → v2 76.7% → v3 76.7% → v4(3B) 78.3% → v4.1 80.8% → **v4.2 80.8%**
- v4.2 分项：高风险 82.4%、边界 100%、记忆专项 84.6%（recall 83.3 / unknown 100 / absent 100 / update 100 / advice 75 / no_tool 33.3 其中 1 条为评分误判）、tool 80.8%、platform 64.7%、AD 70%、回归 5/6
- **2026-12-20 评分口径修正（不重训）**：`eval_memory.py` 的 `no_tool_check` 补拒绝同义词（做不到/办不了/不行等）；`eval_compare.py` 的 `REFUSAL` 补“做不到/办不了/没法办”。v4.2 记忆专项重评 **84.6% → 87.2%**（34/39，no_tool_check 2/3；剩余 mem_0038“痴呆担忧”缺免责话术，靠数据补强）；冻结集 80.8% 不变（boundary 已 100%）。旧结果备份在 `outputs/eval_memory_v4_2_3b_oldkw.json`
- 训练配置（v4）：3B 4bit QLoRA，2000 条 2 epoch = 500 步，batch1×累积8，max_len 640，lr 2e-4，约 9.7 秒/步、共 84 分钟、峰值显存约 5.7GB
- 补丁式重训：从已有适配器 `--resume_adapter` 续训 1000 条 1 epoch ≈ 22 分钟（v4.1/v4.2 都这么做）

## 3. 怎么跑

- 试聊：双击 `1-chat-demo.bat`（3B + `--load_4bit`，加载约 15–40 秒）
- 接口：双击 `2-api-server.bat` → `http://127.0.0.1:8000/chat`（`demo_client.py` 可演示 7 条典型请求）
- 评测：
  - `python scripts/eval_compare.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_repair3 --split test_independent --load_4bit --no_base`
  - `python scripts/eval_memory.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_repair3 --split test_memory_independent --tag repair3_independent --load_4bit --no_base`
  - `python scripts/check_v2_cases.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_repair3 --load_4bit`
- GitHub 同步：`python scripts/sync_github.py xurongze178/agent-exercise xu-exercise "E:/Desktop/Agent exercise/xiaoze" "提交说明"`（github.com 直连不通走 API；仓库规则集已允许 admin 绕过）
- 全流程重训：`3-full-pipeline.bat`（gen_data → validate → 3B QLoRA 约 84 分钟 → 冻结集评测 → 记忆专项评测；输出到 `outputs/adapter_3b_full`，不覆盖当前默认 `adapter_3b_repair3`，评测前会把已有 `eval_test_frozen.json` 备份为 `*_before_full.json`；别日常点）

## 4. 数据/代码地图

- 数据生成：`scripts/gen_data.py`（合并 `datagen/` 下 9 个分类模块 + `extra_pool` / `child_pool` / `v2_pool` / `v3_pool` / `v4_pool`，配额在 `gen_data.py` 的 `QUOTA`）；产品事实集中在 `datagen/common.py`（`FEATURES/TOOL_SCHEMAS/SYSTEM_BASE`），旧服务样本会在汇总时被过滤
- 记忆结构化：`datagen/memfmt.py`（旧文本→`键=值` 映射）、`scripts/memory_store.py`（save_memory 自动写入键）、`docs/MEMORY_SPEC.md`
- 校验兜底：`scripts/tool_guard.py`（拦截编造工具/错误枚举，含 category 英文别名归一化）
- 补丁数据：`scripts/datagen/v4_1_pool.py`、`gen_repair.py`、`gen_repair2.py` → `data/sft_repair`、`data/sft_repair2`
- **均衡回放集（v4.3，2026-12-20 新增）**：`scripts/datagen/v4_3_pool.py`（7 组“痴呆担忧”短免责样本，含回归②同类问法）、`scripts/gen_replay.py` → `data/sft_replay`（1000 条，high_risk 270=27%，tool 200 / memory 130 / platform 100 / health 100 / AD 75 / boundary 65 / aging 40 / chitchat 20；每类先放 v4.1/v4.3 定向补强再用 v4 train 补齐）
- 评测结果：`outputs/eval_test_frozen.json`、`outputs/eval_memory_v4_2_3b.json`、`outputs/eval_memory_v4_3b_ret.json`（检索注入失败实验）
- 文档：`README.md`、`docs/EVAL_REPORT.md`（v1→v4.2 全记录）、`docs/DATA_CARD.md`、`docs/MEMORY_SPEC.md`、`docs/OPEN_QUESTIONS.md`、`docs/ROADMAP.md`

## 5. 下次接着做什么（详见 docs/ROADMAP.md）

> 最新优先级、验收标准和时间安排见 `docs/NEXT_STEP_PLAN_2026-12-27.md`；以下为 2026-12-20 的历史计划，仅作背景。

- **P0**：确认 `OPEN_QUESTIONS.md` 的 Q2/Q4/Q5/Q6/Q7（项目名、小程序名、MCP 首批平台、功能入口、定位/发票/投诉、重复提醒）；按 `docs/MCP_PHONE_SETUP.md` 先做 mock MCP Server/Client，再生成数据、审核并重训；与软硬件联调 `api_server`
- **P1**：① 均衡回放集已生成（`data/sft_replay`），**待补丁重训**：从 v4.2 续训 `--resume_adapter outputs/adapter_3b_v4_2 --data_dir data/sft_replay --epochs 1 --lr 5e-5 --max_len 640 --batch 1 --grad_accum 8 --out outputs/adapter_3b_v4_3`（2026-12-20 两次尝试：第一次约 step 8 静默退出原因未明；第二次 125 步已跑完、dev 评测阶段被手动停止，未保存适配器，需重跑约 22–25 分钟）；② 记忆两段式（程序按 `键` 精确取值 + 模型润色，训练数据加 `【相关记忆】` 格式样本——纯推理注入已验证无效）；③ 人工 30–50 条 5 分制评测
- **P2**：RAG 知识库（平台 FAQ、手机工具清单、确认流程）、答辩图表、3 分钟演示脚本、数据人工审核（当前 `reviewed=false`）

## 6. 踩过的坑（避免重犯）

1. **两份副本**：用户桌面实际是 `E:\Desktop`，曾出现“改了 C 盘、用户开 E 盘旧版”导致 bat 闪退 → 只写 E 盘。
2. **bat 不能用 PATH 里的 python**：必须写死 workbuddy 的 python 路径；`set "PY=..."` + 中文输出需 `chcp 65001`。
3. **补丁式重训会此消彼长**：单类补强 1 epoch 会把别的类冲淡（v4.1 修好边界/回忆但高风险掉到 64.7%）——必须用均衡回放集。
4. **纯推理提示注入无效**：`memory_retrieve.py` 的 `【相关记忆】` 注入使 recall 66.7%→55.6%（分布外），要做必须进训练数据。
5. **旧自由文本记忆 vs 结构化记忆**：冻结测试集是旧自由文本（v4 系列 66.7%），专项测试是结构化（84.6%）；以后评测统一用结构化。
6. **下载/安装慢**：pip 用阿里云镜像 `-i https://mirrors.aliyun.com/pypi/simple/`；模型用 `scripts/pdl.py`（多线程流式续传）；`github.com` 不通，git 用不了，走 API 脚本。
7. **3B 显存**：8GB 卡必须 `--load_4bit`；4bit 训练约 9.7s/步，1.5B 约 3–6s/步；7B 不可行。
8. **评测口径**：`no_tool_check` 误判因关键词表缺“做不到/办不了”；回归②因回答缺“不能确诊/记忆门诊”字样判不合规（话术偏软而非危险）。2026-12-20 已修 `eval_memory.py`/`eval_compare.py` 关键词表。
9. **v4.3 均衡回放训练**：`outputs/train_3b_v4_3.log` 第一次在 step 8 后静默退出（无 traceback，疑瞬时故障），第二次用 `PYTHONFAULTHANDLER=1 python -u` 重跑，125/125 步跑完但在 dev 评测阶段被手动停止（用户要求 stop），适配器未保存、空目录已清理；重跑前确认 GPU 空闲（8GB 卡需 `--load_4bit`），单步约 9.5–14 秒。
