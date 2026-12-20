# Fabulabot 产品与技术白皮书（V2.0）

**通用 AI 记忆、状态与工作流基础设施**  
*Universal AI Memory, State & Workflow Infrastructure*

- **文档版本**：V2.0（基于 **V1.3.1 · `State v274` · 15 RPCs** 真实基线编制）
- **发布日期**：2026 年 12 月 20 日
- **核心愿景**：让不同的 AI 拥有不同的智能，却能够共享同一个可信的认知世界。

---

## 执行摘要（Executive Summary）

人工智能的工程与商业应用正在经历从 **Session-Centric（单次会话问答）** 向 **Workflow-Centric（跨模型、跨终端、长周期协同）** 的结构性迁徙。在真实研发与复杂业务推进中，单一基础模型很难通吃全部工作界面——开发者与团队普遍同时在网页端大模型（如 ChatGPT、Claude、Grok）、终端 CLI 工具（如 Codex）、协作平台（如 QwenWork、WorkBuddy）与智能 IDE（如 Antigravity）之间高频切换。

然而，缺乏独立共享上下文底座的现状带来了四重结构性阻力：**跨端上下文孤岛导致人工充当“人肉消息总线”**、**朴素向量检索（RAG）分不清生效事实与作废“老黄历”**、**多 Agent 并发写入引发静默覆盖与状态漂移**、以及**无证据幻觉夹带与粗放权限失控**。

**Fabulabot** 定位为独立于具体大模型与宿主平台的**通用 AI 记忆、状态与工作流基础设施**。它不取代任何 Agent 的推理智能，也不越界包揽上层编排调度，而是作为确定性、可审计、安全隔离的**共享上下文事实记录系统（System of Record）**，围绕三大核心原语构建完整闭环：

1. **结构化状态机（`State` + Conflict Guard V1.2）**：通过显式 `state_ops` 与路径级真假撞车检测演进当前真实事实——不相干字段的“假撞车”数据库自动无感合入，同字段重叠的“真撞车”与受保护红线字段自动拦截进待审提案箱，彻底终结静默覆盖与盲目覆写；
2. **不可篡改事件黑匣子（Append-only `Events`）**：完整留存操作主体（强制绑定真实 Agent 身份防冒充）、来源平台与规范化 JSON `SHA-256` 幂等指纹，支持全链路追溯与状态重放对账（State Replay）；
3. **带公证证据与生命周期的长期记忆（`Memory + Evidence` + Lifecycle V1.3）**：数据库内核强制校验逐字证据锚定（`strpos(summary, excerpt) > 0`），并引入独立生命周期覆盖层（`active / superseded / archived / revoked`），默认检索与记忆问答仅采纳有效记忆，彻底防止陈旧经验误导后续 Agent。

依托原生 **Streamable HTTP 远程 MCP**（5 大正交核心工具 + 零参数默认路由 + **98%+** Token 压缩预算）、**OAuth 2.1（DCR + PKCE `S256` + 重放整链熔断）**、**BYOK 流式记忆问答（Memory Q&A）**、**Console V2.1 管理工作台（含冲突入口前移 UX V1.3.1）** 以及 **PostgreSQL 18 内核级 19 角色最小权限底座**，Fabulabot 正在沿着从 **Context Engine（确定性上下文引擎）** 通往 **Context Intelligence（上下文智能与跨 Agent 分歧治理）** 的路线稳步演进。

> [!IMPORTANT]
> **核心护城河**  
> 让不同来源、不同能力、不同生命周期的 AI Agent，在明确的身份、权限与数据边界下，安全共享同一份持续演进的工作上下文。MCP、REST API 与 SDK 是接入通道，**共享上下文的安全性、连续性、一致性、可追溯性与跨 Agent 互操作能力**才是 Fabulabot 的真正壁垒。

---

## 第一章：行业背景、结构性痛点与范式对比

### 1.1 AI 协作范式的三大变化
1. **异构多端成为常态**：网页端适合架构推演与方案审查，CLI 适合自动化脚本与系统探查，IDE 适合深度构建——没有任何单一厂商能垄断所有工作界面。
2. **工作周期跨越窗口寿命**：复杂研发、基础设施迁移、合规审计与产品规划往往延续数天乃至数月，历经数百次版本演进与多轮人工门禁确认。
3. **生产级任务要求确定性护栏**：严肃工程不仅需要“相关背景文本”，更必须明确回答**“当前停留在哪一版本、哪条决议正在生效、哪项红线严禁外部 AI 直接修改、某条记忆出自哪次真实日志”**。

### 1.2 现有方案的四重结构性短板
- **跨端断层与 Token 浪费**：对话上下文锁死在各平台私有窗口内，每次切换工具需人工复述背景，造成 70% 以上重复 Token 消耗并极易遗漏关键禁区。
- **朴素 RAG 的“状态失明”与“老黄历召回”**：向量数据库按文本相似度召回切片，但**语义相似 ≠ 当前生效**。当某项架构决策已被推翻替代后，写得更详尽的旧文档反而经常获得更高匹配分排在第一名，直接将新接入的 Agent 带偏。
- **并发静默覆盖（Last-Write-Wins）**：两个并发会话基于同一旧状态各自修改后写回，后写入者无声覆写前者变更；而传统粗粒度 `409` 乐观锁又让调用方不知道冲突在哪，甚至可能诱导鲁莽 Agent 拉平版本号后强行覆写。
- **幻觉夹带与粗放授权**：自然语言记忆缺乏原始证据硬绑定；外部工具直接共用人类账号全量密钥，缺乏独立 Agent 实体、最小权限范围与成员变动后的会话即时失效机制。

### 1.3 技术范式对比矩阵

| 对比维度 | 平台内置记忆 (Chat Memory) | 传统向量记忆 (朴素 RAG) | Agent 编排框架 (Orchestrators) | **Fabulabot 共享上下文底座 (V1.3.1)** |
| :--- | :--- | :--- | :--- | :--- |
| **模型与平台中立性** | 锁定单一模型生态 | 可跨模型，缺乏工作流语义 | 聚焦调度运行时，状态随任务消亡 | **完全中立，原生跨 6+ 异构客户端接力** |
| **当前事实表达** | 非结构化对话摘要 | 离散文本向量切片 | 节点内存临时变量 | **结构化 `State` 状态机 + 单调递增版本号** |
| **并发与冲突治理** | 模型黑盒隐式改写 | 仅追加向量，新旧混杂 | 运行时内存覆写 | **假撞车自动合入 + 真撞车提案箱 + 红线保护锁** |
| **过期记忆屏蔽** | 依赖模型偶然忘却 | 旧记录仍可能高分召回 | 无长期知识生命周期概念 | **显式四态生命周期 + 默认仅召回 `active` 记忆** |
| **证据与防伪造** | 无出处硬校验 | 指向文本块，无决策时序 | 控制台运行日志 | **内核强制逐字证据锚定 + Agent 实名防冒充** |
| **安全与隔离深度** | 个人平台账号绑定 | 静态全局 API Key | 宿主机运行环境权限 | **User/Agent 解耦 + OAuth 2.1 + PG 18 19 角色隔离** |

---

## 第二章：核心概念、设计哲学与产品边界

### 2.1 产品定位
Fabulabot 是**独立于 AI 模型、AI 平台与具体应用的通用 AI 记忆、状态与工作流基础设施**。如果把各类 AI 客户端视作可随时替换的异构 CPU，Fabulabot 就是它们共同挂载的**“持久化内存 + 带版本控制与公证印章的文件系统”**。

### 2.2 五大核心设计准则
1. **基础设施优先，统一内核渐进演进**：个人、团队与企业共享同一套核心引擎、数据模型、安全协议与治理机制，随阶段平滑解锁能力，绝不推倒重建。
2. **协议是通道，治理才是本体**：不把产品简化为“一组 MCP 工具”，持续投入共享上下文的安全性、连续性、一致性与可追溯性。
3. **确定性规则优先于大模型黑盒判断**：身份验证、租户隔离、路径重叠检测、逐字证据校验与权限裁决均由确定性代码与数据库内核强制执行；智能语义辅助永不替代安全边界。
4. **默认零信任与克制边界**：外部 Agent 不默认继承人类管理特权；拒绝为了流量扩张成大而全的泛 AI 聊天门户。
5. **宣称与实证严格对齐**：严格区分“已上线验证能力”“待闭环生产门禁”与“未来演进探索”，绝不将未实测指标作为对外承诺。

### 2.3 与 AI Agent 及编排工具的正交解耦

```mermaid
flowchart LR
    subgraph Agents["异构 AI Agent 层（保留自身推理与执行智能）"]
        A1["ChatGPT · Claude · Grok<br/>推演规划与交叉审查"]
        A2["Codex CLI · QwenWork · WorkBuddy<br/>脚本生成与工程执行"]
        A3["Antigravity IDE<br/>代码实现与验证"]
    end

    subgraph Orchestrator["外部 Agent 编排与调度工具（生态互补）"]
        O1["任务分发与调度 · 执行沙箱控制<br/>Git 分支流转 · CI/CD 测试与审批路由"]
    end

    subgraph Fabulabot["Fabulabot 本体（共享上下文底座 & Context Engine）"]
        F1["跨端身份鉴权 · OAuth 2.1 · Agent 实体绑定"]
        F2["State 状态机 · 冲突防线 V1.2 · 红线锁与提案箱"]
        F3["Append-only Events · 幂等哈希指纹 · Replay 校验"]
        F4["Memory + Evidence 公证 · 生命周期 V1.3 防陈旧召回"]
    end

    Agents <-->|"Streamable HTTP MCP / OAuth 2.1"| Fabulabot
    Orchestrator <-->|"读写共享状态 · 归档结果与证据"| Fabulabot
    Orchestrator -.->|"进程调度"| Agents
```

---

## 第三章：六层总体技术架构

```mermaid
flowchart TB
    L1["1. 外部接入层 (External Integration Layer)<br/>ChatGPT · Codex · QwenWork · WorkBuddy · Antigravity · Grok · 企业业务系统"]
    L2["2. 协议与双平面网关层 (API & Access Layer)<br/>公网协议面：OAuth 2.1 + MCP Bridge (8083) ｜ 管理控制面：Console & API (127.0.0.1:8082)"]
    L3["3. 统一上下文中枢 (Context Engine)<br/>零参数默认路由 · Token 压缩预算 · 双级检索 · 活跃记忆过滤 · query_log_id 留痕"]
    L4["4. 核心四引擎层 (Core Engine Layer)<br/>State Engine (V1.2) · Event Engine · Memory + Evidence (V1.3) · Workflow Engine"]
    L5["5. 身份与治理层 (Identity & Governance Layer)<br/>User / Workspace / Agent 三元解耦 · Authorization Epoch · 细粒度 Scopes · 审计日志"]
    L6["6. 数据与内核安全底座 (Data & Infrastructure Layer)<br/>VPC 私网 RDS PostgreSQL 18.7 · TLS 1.3 verify-full · PostgREST 15 RPCs · 19 个 gate_* 角色"]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6
```

### 3.1 关键工程架构特征
1. **双平面物理隔离**：面向公网连接的 OAuth 2.1 & MCP Bridge（`8083`）与面向人类管理员的 Console 控制面（`8082`，仅绑定 `127.0.0.1` 本地回环，强制校验 `Host`、`Origin` 与 `Sec-Fetch-Site: same-origin`）拆分为独立进程运行。
2. **受控 RPC 门面（PostgREST 16.7 · 15 RPCs）**：应用服务不直接拼接裸 SQL 读写业务表，全部数据操作经内网回环 `127.0.0.1:3091` 调用 `gate_rpc_internal` 下的 **15 个 `SECURITY DEFINER` 受控函数**，统一锁定 `SET search_path = pg_catalog, pg_temp`。
3. **Zero-Destructive 覆盖层增量演进**：为避免破坏 V8 冻结表约束与历史数据导入契约，所有后续高级治理能力均通过 `phase3_runtime` 下的独立最小权限附表叠加实现：
   - `agent_grants` / `key_agents`（OAuth V1.1：Agent 身份绑定与撤销）
   - `workflow_policies` / `state_proposals`（V1.2：红线保护锁与真撞车待审提案箱）
   - `memory_lifecycle`（V1.3：记忆四态覆盖层与替代链）

---

## 第四章：核心数据模型与四大引擎

Fabulabot 采用 **Workspace（租户安全隔离边界） → Workflow（持续工作流上下文容器）** 两级组织拓扑。每个 Workflow 拥有全局唯一 `UUID` 与人类可读 `external_workflow_id`，并由四大引擎协同运行：

### 4.1 State Engine（结构化状态机 + Token 压缩视图）
- **唯一可信实时快照**：维护结构化 JSON `current_state` 与严格单调递增的整数版本号 `state_version`。
- **显式原子指令（`state_ops`）**：禁止自由文本隐式改写状态，所有变更均以 `{ op: "set" | "unset", path: [...], value?: ... }` 数组提交。
- **内置 Token 压缩预算（Context Compactor）**：
  - `nebula_get_state` 默认返回 `view=summary`（目录摘要 + 顶层字段 Token 估算 + 状态膨胀告警 `state_bloat_warning`），在大型工作流上实测节省 **98%+** 上下文 Token（例如将 ~51K Token 的全量状态压缩至 ~750 Token）；
  - 按需支持 `view=keys`（键目录）、`paths=[...]`（指定子树）与 `view=full`（完整 JSON）；
  - `nebula_append_event` 默认 `return_state=none` 避免写入后重复回吐巨型状态体。

### 4.2 Event Engine（不可篡改黑匣子 + 幂等防掉包）
- **Append-only 流水账**：历史事件只追加、不修改、不删除，完整保留 `event_type`、`actor`、`platform`、`content.summary`、`state_ops` 及时间戳。
- **规范化 SHA-256 幂等指纹**：每次写入将载荷与操作者身份规范化后计算 SHA-256 存入 `migration_ops.idempotency_records`，原始响应存入 `phase3_runtime.state_receipts`：
  - 同一 `external_event_id` 且哈希一致 → 直接返回首次收据，不重复落库或加版本；
  - 同一 `external_event_id` 但内容篡改 → 当场抛出 `409 Event ID already used for different content`。

### 4.3 Memory + Evidence Engine（公证级逐字证据锚定）
- 每条长期记忆包含 `memory_type`、`subject_key`、`attribute_key`、`value_text` 与状态标识。
- **内核强制逐字证据校验**：`gate_rpc_internal.state_append` 在事务内强制断言 `strpos(summary, excerpt) > 0`——AI 提交的 `evidence_excerpt` 必须一字不差地真实存在于本次事件的 `summary` 中，并在 `v8_data.memory_evidence` 中与 `event_id` 强绑定（`locator: {"field":"content.summary"}`）。

### 4.4 Workflow Engine（长周期交接契约）
统一管理跨端任务的阶段（`phase`）、当前负责人（`owner`）、门禁状态（`gate_status`）与下一步行动契约（`next_action`），支撑任意异构 Agent 秒级对齐上下文。

### 4.5 典型原子写入载荷示例

```json
{
  "event_type": "release.aliyun.memory_lifecycle_v1_3_deployed",
  "actor_name": "Antigravity",
  "platform": "Antigravity",
  "external_event_id": "evt_20261220_v1_3_release",
  "expected_state_version": 273,
  "summary": "完成 Memory Lifecycle V1.3 上线：15 RPCs loaded，回环健康检查通过，用户浏览器验收通过。",
  "state_ops": [
    { "op": "set", "path": ["memory_lifecycle_v1_3", "status"], "value": "live_verified_loopback" },
    { "op": "set", "path": ["memory_lifecycle_v1_3", "pgrst_rpcs"], "value": 15 }
  ],
  "memory": {
    "attribute_key": "release.aliyun.memory_lifecycle_v1_3",
    "value_text": "V1.3 采用独立生命周期附表实现四态流转与默认 active-only 防陈旧召回。",
    "evidence_excerpt": "15 RPCs loaded，回环健康检查通过，用户浏览器验收通过"
  }
}
```

---

## 第五章：全量功能规格（V1.3.1）

### 5.1 协议层：Streamable HTTP MCP 与 5 大正交工具

Fabulabot 原生支持远程 **Streamable HTTP MCP**（兼容 `2024-11-05` 至 `2025-11-25` 协议协商），支持在连接 URL 预绑定 `workspace_id` / `workflow_id` 实现**零参数默认路由**，并为查询工具自动标注 `readOnlyHint: true`。

| MCP 工具名 | 读写 | 作用域 | 核心能力与 V1.3.1 特性 |
| :--- | :--- | :--- | :--- |
| `nebula_list_workflows` | 只读 | Workspace | 发现空间内全部工作流精简元数据与最新 `state_version`。 |
| `nebula_search_workspace` | 只读 | Workspace | 跨工作流紧凑检索，**默认过滤非 `active` 记忆**；支持 `include_inactive: true` 审计查回。 |
| `nebula_get_state` | 只读 | Workflow | 默认 `summary` 压缩视图（省 98%+ Token），支持 `keys`、`paths`、`full`。 |
| `nebula_search_context` | 只读 | Workflow | 单工作流联合检索（默认 `include_state=matched`），**默认仅召回有效记忆**，返回审计 `query_log_id`。 |
| `nebula_append_event` | 写入 | Workflow | 原子写入入口：支持幂等、假撞车无感合入、真撞车/红线拦截返回 `isError: true` + 中间版本 Diff、强制逐字证据校验。 |

### 5.2 Conflict Guard V1.2：字段级真假撞车判定与红线保护锁

传统乐观锁只有“放行 / 全拒 `409`”两档。V1.2 在数据库内核实现 `extract_op_paths` 与 `paths_overlap`（支持**精确路径与父子嵌套路径检测**，如 `roadmap` 与 `roadmap.release_gate`），构成确定性分流引擎：

```mermaid
flowchart TD
    S["收到 nebula_append_event / REST events 写入"] --> I["校验幂等键 (external_event_id + SHA-256)"]
    I --> R{"是否外部 Agent<br/>触碰 protected_paths 红线锁?"}
    R -- 是 --> Q1["拦截 → 转入待审提案箱 (protected_path)<br/>REST 409 / MCP isError=true · 主 State 零改动"]
    R -- 否 --> D{"目标路径是否与待审<br/>pending 提案重叠?"}
    D -- 是 --> Q2["拦截 → 争议路径锁定 (disputed_path_locked)<br/>防止换新版本号强行覆写"]
    D -- 否 --> V{"expected_state_version<br/>是否落后于当前最新版本?"}
    V -- 否 --> OK1["正常提交 commit (vN → vN+1)"]
    V -- 是 --> E{"state_ops 是否为空<br/>或与中间版本路径零重叠?"}
    E -- 是 --> OK2["假撞车：数据库无感自动合入<br/>标记 auto_merged (vN → vN+1)"]
    E -- 否 --> Q3["真撞车：拦截进提案箱 (path_collision)<br/>退回 proposal_id + 中间版本完整 Diff"]
```

- **不可绕过性**：`disputed_path_locked` 确保存有未决冲突提案的字段在人工拍板前被锁定，外部 Agent 即使重拉最新 `state_version` 强刷也会被拦下。
- **零数据损失**：提案箱记录完整提议操作、附带记忆与证据、冲突原因及中间版本变更，管理员在工作台左右并排对比后一键**「批准并合入 State」**或**「驳回」**。

### 5.3 Memory Lifecycle V1.3：防陈旧召回治理
- **独立覆盖层 `phase3_runtime.memory_lifecycle`**：零修改 `v8_data.memories` 原表结构、触发器及检查约束。
- **四态显式流转**（受控 RPC `gate_rpc_internal.manage_memory`，**仅限人类管理员会话 `owner/admin`**）：
  - `active`（有效）
  - `superseded`（已替代，强制指定同工作流内另一条有效记忆 `superseded_by_memory_id`）
  - `archived`（已归档）
  - `revoked`（已失效）
  - 支持 `restore`（恢复为有效，自动清空替代指向）并全量写入 `memory.status_updated` 审计记录。
- **双层默认防陈旧召回**：
  - `context_query` 先按 `COALESCE(ml.status, m.status) = 'active'` 过滤，再执行排序、截断与记录日志；**仅关联到无效记忆的旧事件和证据摘录亦同步排除**；
  - `Memory Q&A` 强制只使用 `active` 记忆作为证据源，不开放 `include_inactive`；
  - 仅在显式传入 `include_inactive: true` 时（或管理后台切换筛选）用于审计追溯查回。

### 5.4 Console V2.1 + UX V1.3.1 与 BYOK 记忆问答
管理工作台采用精炼的 **2 组 5 项左侧导航**：
1. **概览（Overview）**：4 项核心 KPI、最近工作流动态，以及 **V1.3.1「待拍板冲突」行动卡**（有待审提案时突出展示并支持一键跳转对应拍板卡片）。
2. **记忆问答（BYOK Memory Q&A V1.1 流式）**：支持用户自带模型 Key（请求头透传、不落库）发起 SSE 流式问答；仅采纳 `active` 有效记忆作证据，证据不足诚实返回 `insufficient_evidence`，并附带可核验的引用列表 `used_refs`。
3. **共享工作流（带待拍板角标）**：
   - 左侧菜单与工作流行级实时展示琥珀色待拍板数角标（为 `0` 时隐藏）；有冲突时点进工作流**自动默认打开「冲突防线」标签页**；
   - 四标签页视图：`Memory / Evidence`（含状态筛选、替代跳转与生命周期操作）、`事件时间线`（含 `⚡ 假撞车无感合入` / `✓ 人工拍板合入` 徽章）、`当前 State`（含摘要视图与 **`🔒 红线锁 (N)` 快捷按钮**）、`冲突防线`（并排 Diff 提案拍板 + 红线锁管理）。
4. **Agent 治理与接入（Agent Governance V1）**：注册逻辑 Agent 实体、一键暂停/恢复 Agent 状态、显式绑定 OAuth 2.1 连接或单次展示哈希 API Key、实时聚合真实写入事件数与最后活跃时间。
5. **工作区设置**：成员角色管理、全链路审计日志（`audit_logs`）与调用用量统计。

---

## 第六章：八大“可信与可溯源”底层保障总览

| 序号 | 保障机制 | 内核实现要点 | 解决的真实风险 |
| :--- | :--- | :--- | :--- |
| 1 | **逐字证据硬锚定** | `state_append` 强制 `strpos(summary, excerpt) > 0`，并写 `memory_evidence` | 杜绝 AI 凭空捏造或夹带无出处结论 |
| 2 | **Agent 实名防冒充** | 绑定 Agent 时内核强制覆写 `actor_name`、`platform`，附加 `agent_id`/`grant_id` | 防止外部脚本或提示词伪造操作者身份 |
| 3 | **不可篡改事件黑匣子** | `events` 表 Append-only 只追加不删改，支撑 State Replay | 确保事故可完整倒查回放 |
| 4 | **幂等与防掉包指纹** | `external_event_id` + 规范化 JSON SHA-256 + `state_receipts` | 防止网络重试重复写入或同 ID 内容篡改 |
| 5 | **冲突防线与红线锁** | `paths_overlap` + `disputed_path_locked` + `protected_paths` | 杜绝多 Agent 并发静默覆盖与门禁强刷 |
| 6 | **防陈旧召回治理** | `memory_lifecycle` 四态覆盖层 + 默认 `active`-only 检索过滤 | 防止作废老黄历高分召回误导新 Agent |
| 7 | **可审计问答与读日志** | Q&A 证据不足返回 `insufficient_evidence` + 检索返回 `query_log_id` | 让“AI 读过什么、依据什么回答”完全透明 |
| 8 | **全量审计与纪元绑定** | `audit_logs` 记录全部治理变更 + `authorization_epochs` | 防止成员移除后旧会话“幽灵复活”越权 |

---

## 第七章：五层纵深安全防御架构

1. **边缘网络与反向代理层**：TLS 1.2/1.3 + HSTS、精确路径白名单（未授权路径默认 `404`）、DCR/OAuth/MCP 分级限流、**剥离 Query String 与 `Authorization` 头的脱敏访问日志**。
2. **协议与身份认证层**：
   - OAuth 2.1（`/oauth/register` 零出站抓取防 SSRF、严格白名单回调、强制 PKCE `S256`、RFC 8707 `resource` 与 RFC 9207 `iss` 防混淆、`__Host-fbflow` 一次性授权会话 + 严格 CSP 反点击劫持）；
   - **Refresh Token 轮换与重放攻击整链自动熔断**（一旦检测到已轮换或已撤销的旧 Refresh Token 被重放，单事务内自动吊销整个 `grant_id` 关联的授权与全部活跃令牌）；
   - 管理端 `scrypt` 内存硬口令哈希（`N=131072, r=8, p=1`）+ `timingSafeEqual` + 滑窗防爆破；所有凭据全生命周期 SHA-256 零明文落盘。
3. **操作系统进程沙箱层**：Systemd `DynamicUser=yes`、`NoNewPrivileges=yes`、`ProtectSystem=strict`、`CapabilityBoundingSet=`、`LimitCORE=0`、**内核级封锁外网（`IPAddressDeny=any / Allow=localhost`）** 及 `LoadCredential` 进程外机密注入。
4. **身份解耦与授权纪元层**：`User / Workspace / Agent` 三元解耦（管理特权严限人类 `session`）+ `Authorization Epoch` 复合外键联动（根治成员移出再加入后的旧会话复活漏洞 `OR07`）。
5. **PostgreSQL 18 内核防御层**：VPC 私网隔离（禁用公网端点）、强制 TLS 1.3 `sslmode=verify-full`、6 大 Schema、**19 个 `NOLOGIN/NOBYPASSRLS` 专用 `gate_*` 职能角色**、120+ 列级最小权限 ACL（`PUBLIC` 零暴露）、**函数源码 `SHA-256` 漂移守卫（`FUNCTION_DRIFT`）** 与 `Generation` 代际迁移围栏/批次哈希账本。

---

## 第八章：标杆实战验证（Dogfooding：六大异构 Agent 跨云迁移）

Fabulabot 最有说服力的验证不是演示 Demo，而是**用它自己托管了自身的跨云生产迁移**：

- **参与阵容**：横跨不同模型阵营与终端形态的 **6 个异构 AI Agent —— ChatGPT、Codex、QwenWork、WorkBuddy、Antigravity 与 Grok**。
- **极端约束**：原托管环境不提供 `pg_dump` 数据库直连权限。团队采用最小只读密钥 `context:read`、导出前后 Overview 计数夹逼校验与内存态 `AES-256-GCM` 零明文加密归档，在目标 PostgreSQL 18 建立 `Generation` 代际 + 32 字节 `Import Fence` + 17 张表共 **686 行**精确 `SHA-256` 批次账本契约（预检成功拦截了真实哈希长度异常），并先行执行了完整冻结 DDL 的事务回滚彩排。
- **最终结果**：跨十余天、历经 **`274` 个持续演进的 `state_version`**，完成从早期托管环境到阿里云 ECS + RDS PostgreSQL 18 + OAuth V1.1 + Conflict Guard V1.2 + Memory Lifecycle V1.3 + Console UX V1.3.1 的平滑演进，**零误写生产、零数据漂移、全程可逆**。

---

## 第九章：产品矩阵、商业模式与演进路线图

### 9.1 五层产品形态（统一底座 · 平滑升级）
- **Fabulabot Personal**：面向独立开发者与多端重度 AI 用户，提供跨平台记忆同步、项目状态机与一键 MCP/OAuth 接入。
- **Fabulabot Pro**：面向专业工程师与创作者，提供多工作空间、多 Agent 实体绑定、高级冲突防线与记忆生命周期治理。
- **Fabulabot Team**：面向敏捷研发与业务团队，提供多成员共享 Workspace、角色分级权限、跨人机提案审批流与全量审计。
- **Fabulabot Enterprise**：面向高合规要求组织，提供组织级知识与业务状态治理、企业 RBAC、灾备 SLA、系统集成与专属/私有化部署。
- **Fabulabot Developer Platform**：面向第三方 AI 应用与编排框架，提供开放 REST API、远程 MCP 基础设施与多语言 SDK。

### 9.2 商业模式与三维北极星指标
- **商业模式**：分层订阅制（Personal / Pro / Team）+ 开发者平台按量计费（API / 事件吞吐 / 存储）+ 企业年度订阅与专属授权。
- **三维衡量指标**：
  1. *基础设施可靠性*：网关可用性、状态冲突拦截准确性、事件重放一致性、备份恢复演练成功率；
  2. *用户连续性价值*：单活跃用户平均绑定异构 Agent 数、跨端接力成功率、人工重复喂背景频率下降率、工作流周期留存率；
  3. *团队协同价值*：多成员共享空间活跃度、提案审批闭环率、审计覆盖率与第三方集成规模。

### 9.3 研发优先级路线图（P0 → P3）

| 阶段 | 核心方向 | 关键交付项 |
| :--- | :--- | :--- |
| **P0（上线门禁）** | **公网合规与生产可靠性** | 主体与 ICP 备案后启用 `mcp.fabulabot.com` 公网 HTTPS；RDS 自动/异地备份恢复实测演练（记录 RPO/RTO）；多租户越权专项验收记录与告警监控。 |
| **P1（近期演进）** | **V1.4 状态可逆与体验打磨** | **State 历史版本 Diff 对比与受控一键回滚**、Event 时间线重放校验（Replay Check）可视化、品牌 Logo V3 与官网/白皮书入口统一。 |
| **P2（商业化）** | **公开增长与开发者生态** | 公开注册与团队协作流、API 用量配额与订阅套餐、GitHub 仓库同步与标准发布流水线。 |
| **P3（Stage 2 智能层）** | **Context Intelligence** | 同端多并行会话 **Session Context Binding**、基于语义理解的自动矛盾/过期记忆识别、多维证据权重的跨 Agent 分歧治理引擎、多语言 SDK 与企业私有化套件。 |

---

## 附录：宣称与实证透明声明（Claim-Verification Alignment）

- **已上线并实机验证（V1.3.1 · `v274` · 15 RPCs）**：Workspace/Workflow 多空间组织；四大引擎与 Token 压缩视图；远程 MCP 5 工具与零参数路由；OAuth 2.1（DCR/PKCE/重放熔断）与 Agent 治理 V1；BYOK 流式记忆问答；Conflict Guard V1.2（假撞车自动合入/真撞车提案箱/争议锁/红线锁）；Memory Lifecycle V1.3（四态流转/默认 `active`-only 过滤）；Console V2.1 + UX V1.3.1 入口前移；PostgreSQL 18 内核级 19 角色最小权限与 TLS 1.3 `verify-full`。
- **当前明确未启用 / 待完成**：备案完成前保持 `127.0.0.1` 回环监听，未开启自定义域名公网监听；**尚未进行亦不宣称已获得 SOC 2 / ISO 27001 等第三方商业安全合规认证**。
- **未来探索规划**：自动语义矛盾检测、多维证据权重自动裁决与动态多会话 Session Context Binding 属于 Stage 2 路线图方向，不作为当前已交付承诺。

---

*© 2026 Fabulabot · Universal AI Memory, State & Workflow Infrastructure · Whitepaper V2.0*
