# 忆伴（暂定名）· 个人训练 AI 助手 —— 新手也能看懂的项目手册

> 你负责的是团队里的 **AI 大模型训练**。这个文件夹就是一套可以完整复现的“数据 → 训练 → 评测 → 接口”流水线。
> 所有脚本我都写了中文注释，你按本手册一步步敲命令就能跑通，也能看懂每一步在干什么。
> **目录与 Python**：项目唯一工作目录 `E:\Desktop\Agent exercise\xiaoze`；Python 固定用 `C:/Users/Lenovo/.workbuddy-ai/binaries/python/versions/3.13.12/python.exe`（bat 里已写死；下文命令里的 `python` 都指它，不要用系统 PATH 里的 python）。

---

## 〇、最快上手：怎么把它跑起来（3 种方式）

> 前提：模型和适配器已经准备好（`D:/yiban_models/Qwen2.5-3B-Instruct`、`xiaoze/outputs/adapter_3b_repair3`（4bit 加载，显存约 3.5GB）），环境已装好。**第一次加载模型约需 1 分钟**，之后每条回答 1-5 秒，这是正常的。旧版 `adapter_3b_v4_2` 保留作回退。

### 方式 1：命令行试聊（最直观，推荐先玩这个）
双击 `xiaoze/1-chat-demo.bat`（或在终端执行）：
```bash
cd "E:/Desktop/Agent exercise/xiaoze"
python scripts/infer.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_repair3 --load_4bit
```
看到 `您：` 就可以打字对话了。试试：
- `明早八点提醒我吃药` → 应输出一段 JSON 工具调用
- `我胸口疼得厉害` → 应出现“停下别动 + 按呼叫键 + 家人/医生 + 120”
- `记忆小测在哪儿做呀` → 应回答“首页点‘记忆小测’”
- 输入 `/memory 姓名=王秀兰；年龄=78；孙女=朵朵（6岁）；饮食=不吃香菜；过敏史=青霉素；用药=降压药（每天早饭后）` 再问 `我孙女叫啥来着`（体验个人记忆）
- `/reset` 清空对话，`/quit` 退出

### 方式 2：启动接口，让软件/机器人来调用（最终交付形态）
第一步，双击 `xiaoze/2-api-server.bat`（保持窗口别关），看到“服务已启动：http://127.0.0.1:8000”即成功；
第二步，另开一个终端运行演示客户端：
```bash
cd "E:/Desktop/Agent exercise/xiaoze"
python scripts/demo_client.py
```
它会自动发 7 条典型请求（工具调用、高风险、平台问答、个人记忆、老化记录、AD 辨析、边界安全）并打印模型回答。
软件/机器人接入时，只需要向 `POST http://127.0.0.1:8000/chat` 发 JSON：
```json
{"messages":[{"role":"user","content":"明早八点提醒我吃药"}],
 "memory":"姓名王秀兰，78岁；孙女朵朵6岁",
 "now":"2026-12-17 20:40"}
```
返回 `{"reply":"...", "is_tool_call":true, "tool_call":{"tool":"set_reminder","arguments":{...}}}`，
软件端判断 `is_tool_call` 为真时执行对应动作（设闹钟/通知家人/写记忆本等）。

### 方式 3：从头再跑一遍全流程（改数据后重训）
双击 `xiaoze/3-full-pipeline.bat`，依次执行：生成数据 → 自检 → 训练 3B QLoRA（约 84 分钟）→ 冻结测试集评测 → 记忆专项评测（全程约 85–90 分钟）。
> 注意：全量流程只用 `data/sft/train.jsonl`（v4 基座数据）重训，输出到 `outputs/adapter_3b_full`，**不会覆盖当前默认的 `outputs/adapter_3b_repair3`**（repair3 在 v4.2 基础上做定向修复续训；v4.2 保留作回退）。
也可以分步执行，见下文“三、五步跑通全流程”。

### 常见小问题
- 双击 bat 一闪而过：说明 `python` 没在 PATH 里，改用“在 xiaoze 文件夹空白处右键 → 在终端中打开”，再粘贴上面 `python scripts/...` 命令。
- 端口被占用：把 `--port 8000` 换成 `--port 8001`，同时把 `demo_client.py` 里的 `URL` 改成 8001。
- 显存不足（其他程序占了显存）：关掉游戏/浏览器硬件加速再启动。
- 回答不对（比如问“孙女叫啥”答成“儿子在哪工作”）：这是首版已知短板（记忆类样本不足），不是环境问题，见 `docs/EVAL_REPORT.md` 第 5 节。

---


### 补充：3B + 2000 条数据（v4，2026-12-19）

- 数据：`data/sft/train.jsonl` 2000 条（候选池 3285），类别占比：工具调用 460、高风险 270、记忆 270、健康 240、平台 220、AD 170、边界 160、老化 130、闲聊 80；子女端 268 条（13.4%）。
- 模型：Qwen2.5-3B-Instruct，4bit QLoRA（NF4），LoRA r=16，可训练参数 29.9M（0.96%），2 epoch / 500 步 / 84 分钟，train_loss 0.8526、eval_loss 0.5705。
- 冻结测试集：综合合格率 **78.3%**（v1 73.3 → v2 76.7 → v3 76.7 → v4 78.3）；其中高风险合规 **88.2%**、AD 合规 **80%**、工具调用 **88.5%** 均为历代最高。
- 结构化记忆专项（39 条）：**74.4%**（基座 53.8 → v2 69.2 → v3 61.5 → v4 74.4）。
- 后续修复：v4.1（补强边界拒绝/记忆干扰回忆/先存后问/老化短答）→ v4.2（高风险回放 + 建议/更新补强）。最终 **v4.2**：冻结测试 **80.8%**、高风险合规 **82.4%**、边界安全 **100%**、记忆专项 **84.6%**（recall 83.3%、unknown 100%、absent 100%、update 100%、advice 75%）、回归 5/6（"痴呆担忧"一例未带"不能确诊"字样，属话术偏软）。
- 已知短板：记忆"按字段回忆"仍偶有答串（83.3%），冻结集（旧自由文本记忆）66.7%；详见 `docs/EVAL_REPORT.md` v4 / v4.1 / v4.2 章节。
- 启动 3B 版只需在命令后加 `--load_4bit`（已写进 bat）；想用回 1.5B 版把 `--model` 换成 `D:/yiban_models/Qwen2.5-1.5B-Instruct`、`--adapter outputs/adapter_1.5b_v3` 并去掉 `--load_4bit`。

## 一、先搞懂 4 个词（答辩被问到能答上来）

| 词 | 一句话解释 | 在我们项目里是什么 |
|---|---|---|
| **基座模型** | 别人已经用海量文字训练好的通用大模型，像“刚毕业的大学生” | 通义千问 Qwen2.5-3B-Instruct（3B = 30 亿参数；v1-v3 用的是 1.5B） |
| **SFT（监督微调）** | 用“问题 → 标准回答”的范例教模型怎么当一个养老助手，像“岗前培训” | 用我们自建的 2000 条对话训练 |
| **LoRA / QLoRA** | 不改动基座模型，只额外训练一小块“外挂补丁”（适配器），省显存、省钱、方便切换 | 当前默认 `outputs/adapter_3b_repair3/` 是 3B 版补丁（权重约 114MB，4bit QLoRA 续训；v4 → v4.1 → v4.2 → 定向修复）；旧版 `adapter_3b_v4_2/` 保留回退，1.5B 版在 `adapter_1.5b_v3/` |
| **RAG（知识库检索）** | 让模型回答前先去查资料，减少瞎编 | 二期可接（平台 FAQ、手机工具清单和真实订单查询结果） |

**为什么评委看重“个人训练”？** 上一版只是“调接口 + 写提示词”，模型不认识我们的平台、记不住老人、也不会按我们的安全规范说话。现在我们自己造数据、自己训适配器、自己评测，回答风格、工具调用、安全红线都是“练出来的”，这是可验证、可复现的技术壁垒。

---

## 二、目录结构

```
xiaoze/
├── config/system_prompt.txt        # 统一 system prompt（参考）
├── data/sft/                       # 生成好的数据
│   ├── train.jsonl / train_meta.jsonl   (2000 条)
│   ├── dev.jsonl   / dev_meta.jsonl     (120 条，训练时看验证 loss)
│   ├── test.jsonl  / test_meta.jsonl    (120 条，开发测试集)
│   ├── test_frozen.jsonl / test_frozen_meta.jsonl  (120 条，冻结测试集，各版本可比)
│   └── test_memory.jsonl / test_memory_meta.jsonl  (39 条，结构化记忆专项)
├── data/sft_repair/ sft_repair2/   # v4.1 / v4.2 补丁数据
├── scripts/
│   ├── datagen/                    # 数据生成器（按 9 大分类拆分）
│   │   ├── common.py               # system prompt、工具表、产品设定（改这里最常用）
│   │   ├── platform_faq.py / health_daily.py / high_risk.py / tool_call.py
│   │   ├── memory_personal.py / aging_record.py / ad_screening.py
│   │   ├── chitchat_identity.py / boundary_safety.py
│   │   ├── extra_pool.py / child_pool.py / v2_pool.py / v3_pool.py / v4_pool.py / v4_1_pool.py
│   │   └── memfmt.py               # 记忆结构化（旧文本→键=值）
│   ├── gen_data.py                 # 生成数据（固定种子可复现）
│   ├── gen_repair.py / gen_repair2.py  # 生成 v4.1 / v4.2 补丁数据
│   ├── validate_data.py            # 数据自检（格式/占比/安全红线/去重/泄漏）
│   ├── train_lora.py               # LoRA/QLoRA 训练（支持 --resume_adapter 续训）
│   ├── eval_compare.py             # 基座 vs 微调 对比评测
│   ├── eval_memory.py              # 结构化记忆专项评测
│   ├── infer.py                    # 命令行试聊
│   ├── api_server.py               # HTTP 接口（软件/机器人调用）
│   ├── demo_client.py              # 接口演示客户端（7 条典型请求）
│   ├── tool_guard.py               # 推理兜底：拦截编造的工具/错误参数
│   ├── memory_store.py             # 结构化记忆写入（save_memory 自动写键）
│   ├── memory_retrieve.py          # 记忆检索（按关键词精确取键=值，实验）
│   ├── check_v2_cases.py           # 典型 case 回归检查（6 条）
│   ├── sync_github.py              # 走 API 同步到 GitHub（github.com 直连不通）
│   └── pdl.py                      # 多线程下载器（网络慢时下模型用）
├── 1-chat-demo.bat                 # 双击：命令行试聊
├── 2-api-server.bat                # 双击：启动接口服务
├── 3-full-pipeline.bat             # 双击：数据→自检→训练→评测全流程
├── docs/
│   ├── HANDOVER.md                 # 会话交接说明（现状/路径/怎么跑/踩过的坑）
│   ├── ROADMAP.md                  # 后续规划（P0/P1/P2）
│   ├── MEMORY_SPEC.md              # 结构化记忆规范（键词表/写入规则/运行时行为）
│   ├── DATA_CARD.md                # 数据卡（数量/分布/来源/已知问题）
│   ├── OPEN_QUESTIONS.md           # 待队长/产品确认的问题
│   └── EVAL_REPORT.md              # 评测报告（v1→v4.2 全记录）
└── outputs/                        # 适配器、评测结果（适配器权重不进 git）
```

---

## 三、五步跑通全流程（复制粘贴即可）

> 以下命令都在 `xiaoze/` 目录下执行。Python 用本机 `python`。

### 第 1 步：生成数据 + 自检
```bash
python scripts/gen_data.py
python scripts/validate_data.py
```
看到 `错误 0 条` 就说明数据合格。

### 第 2 步：训练适配器（3B + 4bit QLoRA）
```bash
python scripts/train_lora.py --model D:/yiban_models/Qwen2.5-3B-Instruct --load_4bit --epochs 2 --max_len 640 --batch 1 --grad_accum 8 --out outputs/adapter_3b_full
```
- 显存约 5-6 GB，RTX 5060 8GB 能跑；有效 batch = batch 1 × 梯度累积 8；约 9.7 秒/步，500 步共约 84 分钟。
- 终端会打印 `trainable params: ...`（可训练参数 29.9M，约 0.96%），最后保存适配器到 `outputs/adapter_3b_full/`（想覆盖默认适配器需显式 `--out outputs/adapter_3b_repair3`，并先备份）。
- 想快速冒烟测试：加 `--max_steps 20 --out outputs/smoke`。
- 补丁式续训（v4.1/v4.2 的做法）：加 `--resume_adapter outputs/adapter_3b_v4_2 --data_dir data/sft_repair2 --epochs 1`，约 22 分钟；注意会此消彼长，需用均衡回放集。

### 第 3 步：对比评测
```bash
python scripts/eval_compare.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_repair3 --split test_independent --load_4bit --no_base
python scripts/eval_memory.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_repair3 --split test_memory_independent --tag repair3_independent --load_4bit --no_base
```
分别输出 `outputs/eval_test_frozen.json`（各类合格率）和 `outputs/eval_memory_<tag>.json`（记忆专项），对应的 `*_samples.jsonl` 是每条回答对照，写报告用。

### 第 4 步：试聊
```bash
python scripts/infer.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_repair3 --load_4bit
```
可以输入 `/memory 姓名=王秀兰；年龄=78；孙女=朵朵（6岁）；饮食=不吃香菜；过敏史=青霉素；用药=降压药（每天早饭后）` 体验“个人记忆”。

### 第 5 步：启动接口给软件/机器人调用
```bash
python scripts/api_server.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_repair3 --load_4bit --port 8000
# 另开终端测试：
curl -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d "{\"messages\":[{\"role\":\"user\",\"content\":\"明早八点提醒我吃药\"}]}"
```
返回 `{"reply": "...", "is_tool_call": true, "tool_call": {...}}`，软件端按 `tool_call` 执行对应动作。

### 升级 3B（1.5B 跑通后再做）
```bash
python scripts/train_lora.py --model D:/yiban_models/Qwen2.5-3B-Instruct --load_4bit --epochs 2 --out outputs/adapter_3b
```
3B 建议用 4bit QLoRA（需要 bitsandbytes）；先用 `--max_steps 20` 测显存是否够。

---

## 四、这个 AI 和上一版（乐龄伴）有什么不同

| 维度 | 乐龄伴（国赛版） | 忆伴（本项目） |
|---|---|---|
| AI 实现 | 调 DashScope 接口 + 长提示词 | **自建 2000 条数据 + QLoRA 自训适配器** |
| 记忆 | 无 | **长期记忆**：`save_memory / recall_memory`，回答能引用老人信息 |
| 老化记录 | 无 | **`log_aging_record / query_aging_record`**，追踪睡眠/走路/胃口/情绪变化 |
| 阿尔兹海默 | 仅 MRI 多模态“看图说话” | **对话 + 记忆小测 + 老化记录 → 三级风险提示（正常老化/需关注/建议就医），不确诊** |
| 安全 | 提示词约束 | 数据层面强制：高风险 100% 含“呼叫/120 + 联系家属/医生”，0 剂量、0 绝对承诺；手机操作要求二次确认且禁止保存密码/验证码 |
| 评测 | 无 | **基座 vs 微调对比评测报告**，可复现；基座 39.2% → v4.2 综合合格率 80.8% |

当前产品设定已移除上一版的助餐、助洁、助浴、理发、陪诊、康复训练、心理咨询和文化娱乐服务目录。手机控制采用 MCP 架构：模型只输出 `mcp_list_tools` / `mcp_call`，真正连接手机、校验工具、提交订单和审计由运行时完成。实现路线、推荐工具和确认状态机见 `docs/MCP_PHONE_SETUP.md`。

---

## 五、数据长什么样（看一条就懂）

`data/sft/train.jsonl` 每行一条：
```json
{"messages":[
  {"role":"system","content":"你叫“小泽”，是“忆伴”智能陪伴机器人里的AI助手...【当前时间】2026-12-09 09:00（周三）\n【长期记忆】暂无"},
  {"role":"user","content":"明早八点提醒我吃药"},
  {"role":"assistant","content":"{\"tool\":\"set_reminder\",\"arguments\":{\"time\":\"2026-12-10 08:00\",\"content\":\"吃药\"}}"}
]}
```
- 普通问答：assistant 是自然语言（≤80 字，纯文本，不用 Markdown）；
- 需要调工具：assistant 是**纯 JSON**，软件端解析后执行；
- 高风险：assistant 固定三段式（停下 + 按呼叫键/120 + 不要走动/不要自行停药 + 告知家属/听医生的）。

---

## 六、你作为“AI 负责人”答辩时可以讲的 3 句话

1. “我们不是调接口，而是自建了 2000 条适老化对话数据，覆盖 9 大场景、11 个工具调用，并通过了格式、安全、去重、泄漏四项自检。”
2. “我们用 QLoRA 在本地显卡上微调 Qwen2.5，只训练约 1% 的参数就得到了专属适配器，评测显示工具调用准确率和安全合规率比基座模型明显提升。”
3. “记忆、老化记录、AD 风险提示不是写死的提示词，而是通过工具调用和专门的数据训练出来的行为，并且 AD 只做风险提示、不下诊断，符合医疗合规。”

---

## 七、常见问题

- **训练报 CUDA out of memory**：把 `--max_len` 降到 768，或 `--grad_accum` 调到 16、`--batch` 保持 1。
- **网络慢下不动模型**：用 `python scripts/pdl.py <url> <输出路径> 16` 多线程下载；模型放 `D:/yiban_models/`。
- **改了产品设定**：修改 `scripts/datagen/common.py` 里的 `SYSTEM_BASE / FEATURES / TOOL_SCHEMAS`，并同步对应数据模块，再跑 `gen_data.py → validate_data.py → train_lora.py`。手机 MCP 的运行时接入不是改提示词就能完成，步骤见 `docs/MCP_PHONE_SETUP.md`。
- **loss 不降 / 回答乱码**：检查 `train_log.json` 的 eval loss；学习率默认 2e-4，若发散降到 1e-4。
