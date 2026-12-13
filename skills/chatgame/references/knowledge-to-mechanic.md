# 知识点转游戏玩法底盘指南（Knowledge-to-Mechanic）

本指南沉淀自 Game-Anything 的核心可行方法论（去除云端大模型批处理负担，保留结构化教学策划底盘）：**规则必须在玩法力学内部运转，不能做成“图文卡片 + ABCD 选择题”套壳。**

## 一、六道防退化关卡（Six-Gate Veto）

在调用 `chatmaker-game --action generate` 前，必须通过 `plan_knowledge_game()`：
1. **明确知识内核 (`topic`)**：必须指向可检验的规律或机制，不能只有“做个小游戏”。
2. **禁止选择题/翻页壳 (`banned_framing`)**：默认拦截 `选择题` / `抽认卡` / `一直点下一步`，除非明确要求 `explicit_quiz`。
3. **玩家动词与正反馈闭环 (`role_verb` + `normal_rule`)**：玩家反复操作什么？按规律做为什么会得分或稳态提升？
4. **误区反噬机制 (`misconception_trap`)**：如果用常见错误直觉操作，界面和系统状态会发生什么可见灾难（跳闸、倾覆、能量抵消、防线被破）？

## 二、六大底盘选型表

| 底盘 ID | 中文名称 | 典型适用学科/知识 | 核心玩家动作 |
| :--- | :--- | :--- | :--- |
| `conveyor-sort` | 传送带阈值分拣底盘 | 条件分支、物理化学性质分类、词性辨析 | 放行合规样本 / 拦截误区样本 |
| `circuit-flow` | 管路电路连通与过载底盘 | 串并联、电压电流、逻辑门、瓶颈分析 | 接通稳态支路 / 复位过载保护 |
| `balance-scale` | 力矩与配重天平底盘 | 杠杆力矩、化学配平、预算/比例平衡 | 按力臂比例配平 / 微调支点 |
| `timing-wave` | 节拍时机窗口底盘 | 共振、周期频率、脉冲控制、节律同步 | 捕获同相安全窗口触发 |
| `card-duel` | 因果卡牌博弈底盘 | 病句排雷、历史因果应对、科学反驳 | 打出对症规律牌化解异变 |
| `tower-guard` | 防线布防拦截底盘 | 免疫防线、网络安全拦截、生态防控 | 沿防线部署克制单元拦截波次 |

## 三、Study Buddy 遥测协议与 `window.__CM__`

- 生成的每个离线单页 HTML 自动包含 `window.__CM__`：`reset(seed)`、`step(action)`、`legalActions()`、`state()`、`ablationReport()`。
- 每次核心操作都会通过 `window.parent.postMessage({ type: 'chatgame:telemetry', ... }, '*')` 上报 `score`、`combo`、`integrity`、`normalHits`、`trapHits`、`phase`，方便后续无缝嵌入 Study Buddy 学生端记录“学生在哪个误区反复踩坑”。
