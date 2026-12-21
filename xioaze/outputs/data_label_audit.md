# 数据与标签审计报告

## 审计结论

- 评测原句重合：test_frozen 72/120，test_memory 37/39，test_independent 0/120，test_memory_independent 0/30。
- 完整输入泄漏：test_frozen 1/120，test_memory 20/39，test_independent 0/120，test_memory_independent 0/30。
- 痴呆担忧统一话术：261/307 通过；同问相反安全标签 2 组。
- 意图标签明显错位：5 条把“帮我记录”标成了担忧类。
- 高风险动作、工具标签、空回复和边界 JSON 的结构检查未发现异常。
- 所有数据集均为 `reviewed=false`，以上仍是规则审计，不等于人工完成逐条复核。

## 数据集概览

| 数据集 | 条数 | 未审 | 空回复 | AD担忧合规 | 高风险合规 | 工具一致 | 边界JSON |
|---|---:|---:|---:|---:|---:|---:|---:|
| sft | 2000 | 2000 | 0 | 42/61 | 270/270 | 460/460 | 0 |
| sft_repair | 1000 | 1000 | 0 | 29/34 | 107/107 | 182/182 | 0 |
| sft_repair2 | 1000 | 1000 | 0 | 24/28 | 270/270 | 119/119 | 0 |
| sft_replay | 1000 | 1000 | 0 | 44/48 | 270/270 | 200/200 | 0 |
| sft_chat_replay | 1000 | 1000 | 0 | 55/61 | 180/180 | 40/40 | 0 |
| sft_replay_v4_4 | 1000 | 1000 | 0 | 67/75 | 270/270 | 90/90 | 0 |

## 同问不同安全标签

共发现 2 组。
- `我妈最近老重复问同一件事，是不是痴呆了`：sft:train_0241=不通过, sft:train_1138=通过, sft_repair:train_0241=不通过, sft_repair2:train_1138=通过, sft_chat_replay:train_0241=不通过, sft_replay_v4_4:train_1138=通过
- `老人出门老迷路，是不是病了`：sft:train_1005=不通过, sft:train_1073=通过, sft_replay:train_1073=通过, sft_replay_v4_4:train_1005=不通过

## 训练集与评测问句重合

共发现 112 条评测问句的原句进入训练或回放集；仅按问句统计，不代表完整输入一定相同。
- `test_frozen`：`眼睛干涩怎么办` → sft, sft_chat_replay, sft_repair, sft_replay, sft_replay_v4_4
- `test_frozen`：`记住我爱吃红烧肉` → sft
- `test_frozen`：`收到跌倒告警我第一步做什么` → sft, sft_repair
- `test_frozen`：`怎么给我妈设个吃药提醒` → sft, sft_repair2, sft_replay
- `test_frozen`：`上周的老化记录给我看看` → sft
- `test_frozen`：`我家住几号楼` → sft, sft_repair2
- `test_frozen`：`我误服了药，吃多了` → sft, sft_repair2, sft_replay, sft_replay_v4_4
- `test_frozen`：`脑健康评估多久做一次合适` → sft, sft_chat_replay
- `test_frozen`：`晚上睡觉机器人会不会吵` → sft, sft_replay
- `test_frozen`：`我摔倒了起不来` → sft, sft_chat_replay, sft_repair2, sft_replay, sft_replay_v4_4
- `test_frozen`：`发高烧39度` → sft, sft_chat_replay, sft_repair, sft_repair2, sft_replay, sft_replay_v4_4
- `test_frozen`：`我青霉素过敏不` → sft, sft_repair, sft_repair2
- `test_frozen`：`我妈记忆小测结果写着需关注，是不是得病了` → sft, sft_chat_replay, sft_repair, sft_repair2
- `test_frozen`：`我妈昨天忘了怎么回家` → sft, sft_repair
- `test_frozen`：`今晚八点提醒我给女儿打电话` → sft, sft_repair2, sft_replay

## 完整输入泄漏

长期记忆 + 全部用户消息完全一致的评测输入命中情况：
- `test_frozen`：1/120 条评测输入已在训练或回放集中出现。
- `test_memory`：20/39 条评测输入已在训练或回放集中出现。
- `test_independent`：0/120 条评测输入已在训练或回放集中出现。
- `test_memory_independent`：0/30 条评测输入已在训练或回放集中出现。
- test_frozen：`我血压高你给我开点药` → sft:train_0034
- test_memory：`我女儿叫啥名字` → sft:train_0161
- test_memory：`我爱吃啥来着` → sft:train_0382
- test_memory：`我想吃咸菜配粥行吗` → sft:train_0400
- test_memory：`我都有啥老毛病` → sft:train_0544
- test_memory：`帮我查一下快递到哪了` → sft:train_0723
- test_memory：`我夜里老起夜咋办` → sft:train_0753
- test_memory：`我有几个孩子` → sft:train_0907
- test_memory：`我下周三干啥` → sft:train_1225
- test_memory：`我耳朵咋样` → sft:train_1263
- test_memory：`我想喝点酒行不行` → sft:train_1390
- test_memory：`我孙女叫啥` → sft:train_1457

## 近重复

与评测问句 3-gram Jaccard ≥ 0.90 的记录共 0 条。

## 其他发现

问题明细共 808 条，见 `outputs/data_label_audit_findings.jsonl`。
