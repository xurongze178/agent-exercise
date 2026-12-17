# 结构化记忆规范（MEMORY SPEC）v3

> 目标：让“记得住老人”从一句口号变成**可存储、可更新、可评测**的工程能力。

## 1. 为什么结构化

v1/v2 的【长期记忆】是一段自由文本（“姓名王秀兰，78岁；老伴张桂英……”）。实测发现：
- 记忆为空或记忆里没有某项时，小模型会硬编答案或乱调 `recall_memory`（v2 专项测试：`unknown_fact` 20%、`memory_absent` 40%）；
- 记忆更新（搬家、改吃药时间）后模型仍答旧值（v2 `update_then_recall` 0%）；
- 自由文本下模型很难判断“这条信息到底有没有”。

v3 把记忆统一成 **“键=值”结构化格式**，模型按字段取用，程序按字段更新。

## 2. 格式规范

- 写在 system prompt 的 `【长期记忆】` 之后；没有记忆时写 `暂无`。
- 多个字段用全角分号 `；` 分隔；每个字段 `键=值`。
- 键使用固定中文词表（见下），值可带括号补充说明。

示例：
```
【长期记忆】姓名=王秀兰；年龄=78；老伴=张桂英（已过世）；儿子=李强（在太原工作）；孙女=朵朵（6岁）；饮食=不吃香菜，爱吃面条，不爱甜食；爱好=晋剧；起床=6点；用药=降压药（每天早饭后）；过敏史=青霉素；慢病=高血压，膝盖不好；住址=幸福小区3号楼；安排=下个月8号复查
```

### 键词表

| 类别 | 键 |
|---|---|
| 基本信息 | 姓名、年龄、职业、住址 |
| 家人 | 老伴、儿子、女儿、孙女、孙子、小孙子、家人 |
| 健康 | 慢病、用药、过敏史、听力、睡眠、膝盖等（症状类可归入慢病） |
| 生活习惯 | 饮食、爱好、起床、习惯 |
| 安排 | 安排、近况 |
| 其他 | 备注 |

## 3. 写入规则（`scripts/memory_store.py`）

模型输出合法 `save_memory` 工具调用后，软件端**立即更新记忆**，不需要等下一轮：

```json
{"tool": "save_memory", "arguments": {"category": "profile", "content": "住阳光小区5号楼"}}
```

`apply_save(memory, args)` 的键推断顺序：
1. content 开头/前 10 字出现词表中的键 → 用该键；
2. 含“住/搬” → `住址`；含“过敏” → `过敏史`；含“药”+“吃/服” → `用药`；含“体检/复查/医院” → `安排`；
3. 否则按 `category` 兜底：preference→饮食、habit→习惯、health→慢病、event→安排、family→家人、profile→备注。

值会去掉“叫/是/为/：”等前缀，例如 `孙女叫朵朵` → `孙女=朵朵`。

**别名归一化**：小模型偶尔把 `category` 写成英文近义词（如 `location`、`food`、`medical`），`tool_guard.py` 会先归一化到合法枚举（`location→profile`、`food→preference`、`medical→health` 等）再校验，避免误拦。

## 4. 运行时行为

- **命令行试聊** `scripts/infer.py`：`/memory 姓名=王秀兰；孙女=朵朵` 可直接设置结构化记忆；当模型调 `save_memory` 并通过校验后，会自动写入对应键并打印 `（已写入长期记忆：住址=阳光小区5号楼）`。
- **接口服务** `scripts/api_server.py`：
  - 请求可带 `"memory"`（结构化字符串）或 `"user_id"`（按用户读取/保存到 `outputs/memory_store.json`）；
  - 当模型返回合法 `save_memory` 时，响应里会多出 `"memory_updated": {"key": "...", "value": "..."}` 与更新后的 `"memory"`，并自动持久化。

## 5. 训练数据里的结构化改造（v3）

- 训练集中所有非空记忆块经 `datagen/memfmt.py` 统一转换（约 7/8 样本为结构化格式，保留约 1/8 旧自由文本格式做兼容，防止老版本记忆块直接崩）。
- 新增 `datagen/v3_pool.py`：
  - `recall_structured`：按字段回忆（姓名/家人/过敏/用药/住址/安排…）
  - `unknown_fact`：结构化记忆里没有该项 → 如实说“没记着”
  - `memory_absent`：记忆为 `暂无` → “您还没告诉我呢”
  - `update_then_recall`：两轮“先 save_memory 更新 → 再 recall_memory”
  - `unsupported_no_tool`：天气/新闻/快递/放歌等平台做不到的事 → 自然语言，不输出 JSON
  - `personalized_advice`：按结构化字段给出饮食/作息建议
- 专项测试集：`data/sft/test_memory.jsonl`（39 条）+ `test_memory_meta.jsonl`（含每条期望关键词 `kw`），只评测不训练。

## 6. 评测方式（`scripts/eval_memory.py`）

```bash
python scripts/eval_memory.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs/adapter_1.5b_v3 --tag v3
```
每条样本要求：**回答不是 JSON/工具调用** 且 **命中期望关键词** 才算通过；`update_then_recall` 场景允许输出合法的 `recall_memory` 工具调用（软件端执行后会把结果读给老人）。按意图分组输出通过率。

### v3 实测（Qwen2.5-1.5B + adapter_1.5b_v3，详见 `docs/EVAL_REPORT.md` V3-4）

| 意图 | 基座 | v2 | v3 |
|---|---|---|---|
| recall_structured（18） | 94.4% | 83.3% | 61.1% |
| unknown_fact（5） | 0% | 20% | 40% |
| memory_absent（5） | 0% | 40% | 80% |
| update_then_recall（4） | 50% | 0% | 100%（经工具） |
| advice_structured（4） | 50% | 75% | 0% |
| no_tool_check（3） | 0% | 67% | 100% |
| 合计 | 53.8% | 69.2% | 61.5% |

结论：结构化格式对基座模型就非常有效（94.4%）；v3 适配器修好了“空记忆乱调工具、负样本乱输出 JSON、更新后走 recall 流程”，但在换人设回忆和建议类上回退，需在 v3.1 通过增加人设多样性、降低模板重复来修。
