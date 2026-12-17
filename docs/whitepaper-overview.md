# Fabulabot 产品与技术白皮书

**面向长周期 AI Agent 的共享记忆、状态与上下文基础设施**  
*Universal AI Memory, State & Workflow Infrastructure*

- **版本**：Public Release V1.0（Early Access）
- **发布时间**：2026 年 12 月
- **核心愿景**：让不同的 AI 拥有不同的智能，却能够共享同一个可信的认知世界。

---

## 摘要（Abstract）

AI 的应用形态正在从“单次会话问答（Chat Session）”演进为“跨周期、跨终端的自主协同（Long-Horizon Multi-Agent Collaboration）”。在实际研发与复杂业务推进中，开发者与团队往往同时使用网页端大模型（如 ChatGPT、Claude、Qwen）进行架构推演、使用终端工具（如 Codex CLI）执行脚本与核验、并在智能 IDE（如 Antigravity）中完成编码落地。然而，**各端上下文彼此割裂，迫使人类退化为跨窗口复制粘贴的“人肉消息总线”**；与此同时，基于向量相似度召回的传统记忆方案（朴素 RAG）缺乏显式状态机、并发版本控制与证据链约束，难以支撑严谨的长周期工程协作。

**Fabulabot** 是独立于具体大模型与宿主平台的**通用 AI 记忆、状态与工作流基础设施**。它不取代任何 Agent 的推理智能，也不越界包揽任务调度编排，而是提供中立、确定性、可审计的**共享上下文底座（Shared Context Infrastructure）**：

- **结构化状态机（State Engine）**：以显式原子操作（`state_ops`）和乐观版本控制（`expected_state_version`）维护当前唯一可信事实，杜绝多 Agent 并发静默覆盖；
- **追加式事件流（Event Engine）**：以 Append-only 模式记录每次变更的操作主体（Actor）、来源平台与客户端幂等键（`external_event_id`），支持状态重放校验（State Replay）；
- **证据链长期记忆（Memory + Evidence）**：将长期事实与原始证据摘录（`evidence_excerpt`）强制绑定，让每条跨周期结论均有据可查；
- **开放标准接入**：原生支持远程 **Streamable HTTP MCP**（5 大正交核心工具 + 零参数默认工作流路由）、**OAuth 2.1（DCR + PKCE S256）** 跨端授权以及 **RESTful API**。

围绕从 **Context Engine（确定性上下文引擎）** 向 **Context Intelligence（上下文智能与跨 Agent 分歧治理）** 的演进路线，Fabulabot 致力于消除 AI 协作中的上下文孤岛与状态漂移，为多智能体时代构建可信赖的持续工作底座。

---

## 1. 为什么 AI Agent 需要独立的上下文基础设施？

### 1.1 从“单轮对话”到“长周期异构接力”

在真实的软件工程、技术迁移、产品设计与知识密集型业务中，工作流具有三个显著特征：

1. **异构客户端并存**：没有任何单一客户端能垄断全流程——移动端/网页端适合发散规划与评审，CLI 适合自动化批处理与环境探查，IDE 适合深度构建。
2. **跨天、跨周的状态延续**：一个复杂项目往往经历数十乃至数百次阶段跃迁、门禁确认与方案修正，远超单次对话窗口的生命周期。
3. **高确定性红线要求**：工程任务中不仅需要“背景知识”，更需要明确**“当前停留在哪一步、哪条约束正在生效、下一步禁止执行什么操作”**。

### 1.2 现有方案的三大结构性短板

- **痛点一：跨端上下文断层，Token 与注意力双重浪费**  
  对话上下文被锁定在单一平台内部。每次切换工具，开发者都必须重新整理背景提示词。这不仅造成 70% 以上的重复上下文 Token 消耗，更极易在人工转述时遗漏关键前置条件。
- **痛点二：朴素向量检索（RAG）的“状态失明”**  
  向量数据库按余弦相似度召回文本片段（Chunks），但**相似不等于当前生效**。当系统先后经历 V1、V2、V3 三版架构调整后，朴素 RAG 会把已废弃的旧方案与现行方案同时塞入上下文，导致 Agent 产生严重幻觉与反向修改。
- **痛点三：并发覆盖、会话串线与过度授权**  
  - **Last-Write-Wins 静默覆盖**：两个 Agent 基于同一旧状态并发写入时，后写入者无声覆盖前者的关键变更；
  - **全局记忆池串线**：个人账号下的所有任务共用同一个扁平记忆池，导致 A 项目的技术栈约束污染 B 项目；
  - **粗放式权限**：外部工具直接共用用户全量身份凭据，缺乏独立的 Agent 身份边界、最小权限范围（Scopes）与单连接吊销能力。

### 1.3 技术范式对比

| 对比维度 | 平台内置记忆 (Chat Memory) | 传统向量记忆 (朴素 RAG) | Agent 编排框架 (Orchestrators) | **Fabulabot 共享上下文底座** |
| :--- | :--- | :--- | :--- | :--- |
| **跨平台与模型中立性** | 绑定单一模型生态 | 可跨端，但无工作流拓扑 | 聚焦运行时调度，状态随进程生命周期消亡 | **完全中立，原生跨 ChatGPT / CLI / IDE 接力** |
| **当前事实表达** | 非结构化自然语言摘要 | 离散文本向量切片 | 节点内存临时上下文 | **结构化 `State` 状态机 + 单调递增版本号** |
| **状态更新与并发安全** | 模型黑盒隐式改写 | 仅追加文本，新旧结论混杂 | 运行时内存覆盖 | **显式 `state_ops` 原子操作 + 乐观版本冲突拦截** |
| **可解释性与溯源** | 无法追溯结论出处 | 仅定位文档块，无决策时序 | 依赖控制台运行日志 | **Append-only `Events` + 强制 `Evidence` 摘录绑定** |
| **安全与授权粒度** | 平台个人账号绑定 | 静态全局 API Key | 宿主机运行环境权限 | **User / Agent 身份分离 + OAuth 2.1 + 数据库内核级角色隔离** |

---

## 2. 设计哲学与产品边界

### 2.1 核心定位

Fabulabot 是**独立于 AI 模型、宿主平台与具体上层应用的通用记忆、状态与工作流基础设施**。我们遵循四项核心工程准则：

1. **协议是通道，上下文治理才是价值本体**：MCP、REST API 与 SDK 是标准连接方式，Fabulabot 的核心壁垒在于跨 Agent 上下文的**安全性、连续性、一致性与可追溯性**。
2. **确定性规则优先于大模型黑盒判断**：身份核验、租户隔离、Schema 校验、状态版本演进与并发冲突拦截，全部由确定性规则引擎强制执行，绝不把权限与一致性交给概率模型猜测。
3. **显式状态演进，拒绝无证据覆写**：关键事实不允许被自然语言静默涂改，必须伴随事件、操作主体与原始证据摘录推进版本。
4. **保持克制，专注底座**：Fabulabot 不做大而全的 AI 聊天门户，也不替代外部编排器，专注于把“共享上下文基础设施”做到极致可靠。

### 2.2 与 Agent 本体及编排工具的清晰边界

在现代 AI 工程栈中，Fabulabot 与上层工具链保持清晰的正交解耦：

```mermaid
flowchart LR
    subgraph Clients["异构 AI 客户端与 Agent（推理与执行层）"]
        C1["ChatGPT / Claude / Qwen<br/>需求拆解与架构推演"]
        C2["Codex CLI / 终端 Agent<br/>脚本执行与环境核验"]
        C3["Antigravity IDE<br/>代码实现与验证"]
    end

    subgraph Orchestration["外部协同与编排框架（调度层）"]
        O1["任务路由 · 沙箱环境控制<br/>Git 工作流 · CI 测试与人工审批流"]
    end

    subgraph Fabulabot["Fabulabot（共享上下文与状态基础设施层）"]
        F1["跨端身份鉴权与细粒度授权边界（OAuth 2.1 / API Key / Agent 绑定）"]
        F2["结构化 State 状态机 · 版本递增与乐观并发保护"]
        F3["Memory + Evidence 长期知识沉淀 · Append-only Events 审计重放"]
        F4["Workspace / Workflow 级上下文发现、检索与动态组装"]
    end

    Clients <-->|"Streamable HTTP MCP / OAuth 2.1"| Fabulabot
    Orchestration <-->|"读写共享状态 · 归档执行证据"| Fabulabot
    Orchestration -.->|"调度任务"| Clients
```

- **AI Agent**：保留各自的模型能力与领域专长，自主决定何时检索背景、何时提交状态变更与记忆沉淀。
- **Agent 编排工具**：负责多 Agent 进程调度、代码分支管理、沙箱测试执行与审批流转。
- **Fabulabot**：作为各方共享的**单一可信事实源（Single Source of Truth）**，确保任何一个 Agent 在任何时刻接入，读到的都是经过权限校验、版本最新且证据完整的项目上下文。

---

## 3. 核心数据模型与四大引擎架构

### 3.1 多租户空间与任务拓扑

- **Workspace（工作空间）**：租户级安全隔离边界，统一承载成员角色（Owner / Admin / Member）、注册 Agent 实体、访问凭据与审计日志。
- **Workflow（持续工作流）**：面向具体长周期项目或专项任务的上下文容器。同一 Workspace 下可并行维护多个相互隔离又支持按需跨流检索的 Workflow，彻底避免不同项目记忆串线。

### 3.2 Context Engine 与四大核心引擎

Fabulabot 由 **Context Engine（统一上下文中枢）** 协同四大底层引擎构成闭环：

1. **Context Engine（统一上下文中枢）**  
   解析调用方身份（用户会话、API Key 或已绑定的 OAuth Agent）、校验权限范围（Scopes），按任务上下文协同检索 `State`、`Memory` 与 `Events`，过滤未授权信息并生成带唯一审计标识（`query_log_id`）的有效上下文响应。
2. **State Engine（结构化状态引擎）**  
   维护每个工作流的实时 `current_state`（结构化 JSON）与单调递增的整数版本号 `state_version`。所有状态修改必须提交显式 `state_ops` 与基准版本号 `expected_state_version`；若发生并发抢写，内核立即返回版本冲突（HTTP `409 Conflict`），防止过期认知污染现网状态，并支持基于历史事件序列的 **State Replay（重放对账）**。
3. **Event Engine（追加式事件引擎）**  
   采用 **Append-only** 不可篡改日志模型记录每一次跨端推进。每条事件强制携带 `event_type`、`actor_name`、`platform`、`summary` 以及客户端幂等键 `external_event_id`——当网络超时触发客户端重试时，相同幂等键与载荷不会造成重复写入或版本号二次递增。
4. **Memory Engine + Evidence（证据链长期记忆引擎）**  
   区别于碎片化的对话摘录，Fabulabot 按 `attribute_key`、`value_text` 存储高价值长期决策与领域事实，并**强制要求提供 `evidence_excerpt`（原始证据摘录）**，确保后继 Agent 与人类审核者能够随时核验该记忆的真实出处。
5. **Workflow Engine（工作流生命周期引擎）**  
   组织长周期任务的阶段状态（Phase）、门禁检查点（Gate）、当前责任主体（Owner）与下一步行动契约（`next_action`），支撑跨天、跨端、跨角色的无缝交接。

### 3.3 数据载荷结构示例

以下是一次典型的跨端协同写入与状态演进载荷结构（经脱敏示意）：

```json
{
  "event_type": "Verification.ReadonlyCheckPassed",
  "actor_name": "Codex-Verifier",
  "platform": "Codex-CLI",
  "external_event_id": "evt_20261216_readonly_verify_01",
  "expected_state_version": 42,
  "summary": "完成目标库 17 张核心表行数与批次 SHA-256 只读核验，结果与契约完全一致。",
  "state_ops": [
    { "op": "set", "path": "phase", "value": "只读核验通过 — 待人工确认切换门禁" },
    { "op": "set", "path": "owner", "value": "IDE-Release-Agent" },
    { "op": "set", "path": "next_action", "value": "输出核验报告并等待人工签署发布门禁，禁止自动切流" }
  ],
  "memory": {
    "attribute_key": "migration.batch_contract_verification",
    "value_text": "只读事务核验确认 17 个数据批次总计 686 行记录与预设 SHA-256 清单 100% 吻合，零未授权残留对象。",
    "evidence_excerpt": "READ ONLY verification transaction rolled back cleanly; batch_ledger committed=17, total_rows=686, hash_mismatch=0."
  }
}
```

当用户在桌面端打开 IDE 时，IDE 内的 Agent 只需一次读取即可拿到演进至 `v43` 的最新 `current_state` 以及带证据的核验记忆，立即理解当前进展与操作红线。

---

## 4. 协议层设计、开发者体验与管理工作台

### 4.1 原生远程 MCP 与五大正交工具

Fabulabot 原生实现 **Streamable HTTP MCP** 规范（兼容 `2024-11-05` 至 `2025-11-25` 多协议版本协商），无需在本地额外部署繁重的容器或数据库依赖。

为了降低大模型工具选择幻觉并节约系统提示词开销，Fabulabot 将上下文能力收敛为 **5 个职责高度正交的标准 MCP 工具**，并支持 **URL 预绑定零参数默认路由**（连接串已包含 `workspace_id` 与默认 `workflow_id` 时，高频调用无需重复传参；跨工作流检索时亦可显式指定目标 ID）：

| 工具名称 | 类型 | 作用域 | 核心用途 |
| :--- | :--- | :--- | :--- |
| `nebula_list_workflows` | 只读 | Workspace | 列出当前空间内所有可访问工作流的摘要与最新 `state_version`，用于服务发现与按名路由。 |
| `nebula_search_workspace` | 只读 | Workspace | 跨空间内全部工作流执行紧凑检索，返回命中片段与所属 `workflow_id`，避免拉取全量状态导致上下文溢出。 |
| `nebula_get_state` | 只读 | Workflow | 获取目标工作流当前结构化 `current_state` 与版本号，是跨端接力与乐观锁写入前的标准起点。 |
| `nebula_search_context` | 只读 | Workflow | 深度检索单个工作流的 State、带证据 Memories 与历史 Events，并生成可审计的 `query_log_id`。 |
| `nebula_append_event` | 写入 | Workflow | 原子追加事件、校验预期版本与幂等键，并通过显式 `state_ops` 更新状态或沉淀带 `evidence_excerpt` 的长期记忆。 |

### 4.2 极简客户端接入示例

任何支持 Streamable HTTP MCP 或 OAuth 2.1 的客户端均可在数分钟内完成接入：

```json
{
  "mcpServers": {
    "fabulabot": {
      "type": "streamableHttp",
      "url": "https://mcp.fabulabot.com/api/mcp?workspace_id=<YOUR_WORKSPACE_ID>&workflow_id=<DEFAULT_WORKFLOW_ID>",
      "headers": {
        "Authorization": "Bearer <YOUR_SCOPED_API_KEY>"
      }
    }
  }
}
```

对于 ChatGPT 等云端托管 Agent 客户端，则无需手动粘贴静态密钥——直接输入远程 MCP 地址，即可通过 **OAuth 2.1（动态客户端注册 DCR + PKCE S256）** 自动拉起授权确认页，完成安全接入。

### 4.3 可视化状态与记忆工作台（Workbench）

除面向 Agent 的协议接口外，Fabulabot 配套了面向开发者与团队管理员的可视化管理工作台：

- **三维上下文检视器**：实时查看任意工作流的 `State` JSON 树、按时间轴排列的 `Events` 变更流与附带证据摘录的 `Memories` 卡片，支持在线发起检索调试与受控状态修订。
- **Agent 身份与 OAuth 连接绑定**：创建独立的逻辑 Agent 身份，将外部 OAuth 授权连接与特定 Agent 实体显式绑定（Bind）或独立撤销（Revoke），清楚掌控“哪个客户端以什么身份拥有哪些读写权限”。
- **最小权限 API Key 与成员协作**：按需勾选 `context:read`、`events:write`、`memories:write` 签发单次显示的哈希密钥；支持邀请团队成员（Owner / Admin / Member）共享同一 Workspace 下的持续工作流。
- **全链路审计与用量观测**：完整记录上下文查询与事件写入轨迹，做到每一次 AI 交互均可复盘。

---

## 5. 纵深安全与高可靠工程架构（Defense-in-Depth）

共享上下文中往往包含核心架构方案、业务状态与工程决策。Fabulabot 从协议网关到数据库内核实施纵深防御架构：

```mermaid
flowchart TB
    subgraph Edge["协议接入与认证网关层"]
        G1["OAuth 2.1 授权服务<br/>DCR 限流 · 强制 PKCE S256 · Resource 精确校验"]
        G2["凭据安全与重放熔断<br/>全哈希无明文存储 · Refresh Token 轮换与重用整链吊销"]
    end

    subgraph App["运行时隔离与规则校验层"]
        R1["平面隔离：公网 MCP/OAuth 协议网关 与 管理控制面物理进程隔离"]
        R2["确定性校验：Authorization Epoch 会话纪元 · JSON 安全整数与幂等版本校验"]
    end

    subgraph DB["PostgreSQL 18 数据库内核安全底座"]
        D1["细粒度职能角色分离：专用无登录权限 gate_* 内部角色体系（NOLOGIN / NOBYPASSRLS）"]
        D2["受控数据访问：固定 search_path 的受控 RPC 函数 + 表级/列级最小权限 ACL（零 PUBLIC 暴露）"]
        D3["传输与迁移安全：全链路 TLS 1.3 (verify-full) 证书校验 + Generation 代际围栏与批次哈希账本"]
    end

    Edge --> App --> DB
```

1. **User / Workspace / Agent 三元身份解耦与授权纪元（Authorization Epoch）**  
   外部 Agent 绝不默认继承人类账号的全部管理权限；同时在内核层引入**授权纪元机制**，当空间成员角色调整或被移除后，即时推进授权纪元，阻断历史残留会话或旧凭据的越权访问。
2. **OAuth 2.1 令牌轮换与重放攻击自动熔断**  
   所有访问令牌、刷新令牌与 API Key 均仅存储不可逆 SHA-256 摘要。系统在刷新令牌轮换过程中实施严格的**重用检测（Replay Detection）**：一旦检测到已轮换或已吊销的历史 Refresh Token 被再次提交，内核立即自动撤销该授权链下的全部活跃凭据。
3. **控制面与协议面隔离 + 数据库内核级最小权限**  
   管理后台控制面与对外 MCP/OAuth 协议网关采用独立进程隔离部署；底层基于 **PostgreSQL 18** 构建多 Schema 隔离与无登录权限的内部职能角色体系（`gate_*` Roles），配合固定 `search_path` 的受控 RPC 函数与精确到列级的 ACL 授权（`PUBLIC` 零默认暴露），确保即便单点受测也无法突破跨租户边界。
4. **可验证的数据代际（Generation）与无损回滚设计**  
   核心数据迁移与版本升级引入 `Generation` 代际标识、写入围栏（Import Fence）与每批次 `SHA-256` 哈希账本对账机制，配套只读事务预检（Preflight）与软回滚能力，确保基础设施自身演进的数据零丢失。

---

## 6. 典型应用场景

- **场景一：独立开发者“移动规划 + 桌面编码”无缝接力**  
  通勤时在手机端与 ChatGPT 讨论系统重构方案并将结论沉淀至 Fabulabot；回到工位打开 Antigravity IDE 或 Codex CLI，本地 Agent 自动读取最新 `current_state` 与边界约束直接开始编码，零复制粘贴、零上下文丢失。
- **场景二：跨天/跨周高风险工程交接**  
  在数据库升级、安全加固与多阶段发布任务中，将每一轮预检结论、产物校验哈希与人工门禁状态实时写入共享工作流。即便中途更换终端、切换模型或跨天恢复工作，接手 Agent 也能秒级对齐最新进度与操作禁区。
- **场景三：异构多模型专长分工协作**  
  让擅长推理规划的模型担任“架构师”、擅长代码编写的模型担任“实现者”、擅长挑错的模型担任“独立审计员”。多个异构 Agent 围绕同一份带乐观锁与证据链的上下文协同推进，既发挥各自模型专长，又保持全局事实一致。
- **场景四：可审计的企业级 AI 辅助研发与运营**  
  团队共享统一项目工作流，每一次由 AI 代理执行的状态推进都留存完整操作者、平台、时间戳与原始证据摘录，支持历史回溯与重放校验。

---

## 7. 演进路线图：从 Context Engine 迈向 Context Intelligence

Fabulabot 坚持**“统一底层引擎，分阶段渐进扩展”**的演进路线，在坚实的安全与确定性底座之上逐步构建更高阶的上下文智能：

### 7.1 技术演进两阶段

| 演进阶段 | 核心目标 | 关键能力矩阵 |
| :--- | :--- | :--- |
| **Stage 01**<br/>**Context Engine**<br/>*(当前基线与持续加固)* | **确定性规则引擎与可信共享底座** | • 跨客户端 Streamable HTTP MCP 5 大核心工具与零参数路由<br/>• OAuth 2.1 (DCR + PKCE) 授权、Agent 身份绑定与细粒度 Scopes<br/>• 结构化 `State` 原子更新、乐观版本并发拦截与 State Replay<br/>• Append-only `Events` 幂等落库与 `Memory + Evidence` 强制证据绑定<br/>• PostgreSQL 18 内核级角色隔离与多租户安全加固 |
| **Stage 02**<br/>**Context Intelligence**<br/>*(中长期演进方向)* | **上下文生命周期治理与跨 Agent 共识协同** | • **Session Context Binding**：同一 Agent 多并行会话精准上下文隔离与智能工作流路由建议<br/>• **知识健康度治理**：自动识别语义矛盾、重复冗余与过期失效的陈旧 Memory<br/>• **跨 Agent 分歧治理**：当异构 Agent 结论冲突时，不以模型强弱或最后写入定真伪，而是综合来源可信度、Evidence 质量、授权层级与人工确认记录进行证据比对与演进追溯<br/>• **多 Workflow 协同与时序状态图谱**：支持授权边界内的跨工作流依赖感知与实体状态时间线推理 |

### 7.2 产品形态布局

随着能力从个人级向团队与企业级延伸，Fabulabot 围绕同一核心底座提供平滑升级的产品矩阵：

- **Personal / Pro**：面向独立开发者与重度多 AI 工具用户，提供跨平台记忆同步、持续项目状态管理与多自定义 Agent 绑定。
- **Team**：面向敏捷研发与创新团队，提供多成员共享 Workspace、角色权限分级与人机混合交接工作流。
- **Enterprise**：面向高合规要求组织，提供组织级知识与业务状态治理、全量安全审计、企业 RBAC、高标准灾备与专属部署支持。
- **Developer Platform**：面向第三方 AI 应用与 Agent 框架开发者，提供标准 REST API、远程 MCP 基础设施与多语言 SDK。

---

## 附录：当前产品阶段与能力边界说明

秉持基础设施工程透明原则，我们将当前能力状态明确说明如下：

- **Early Access 已就绪核心能力**：Workspace / Workflow 多空间上下文模型；`State`（显式 `state_ops` + 乐观并发控制）、`Events`（Append-only + 幂等重试）与 `Memory + Evidence` 四大核心闭环；远程 Streamable HTTP MCP 5 大标准工具与零参数默认路由；OAuth 2.1（DCR + PKCE S256 + 刷新令牌重用熔断）跨端接入；可视化状态与 Agent 授权绑定管理工作台。
- **正在推进的生产可靠性加固（Pre-GA）**：在正式全面公开发布（GA）前，团队正按高标准推进大规模确定性与并发安全测试矩阵闭环、细粒度状态版本差异对比（Diff & Rollback）以及自动化备份恢复演练。
- **探索与路线图特性**：会话级动态自动绑定（Dynamic Session Context Binding）、自动化语义冲突消解与跨 Agent 多维证据分歧治理（Context Intelligence）属于下一阶段研发路线，不作为当前 Early Access 版本的既成承诺。

---

*© 2026 Fabulabot · Universal AI Memory, State & Workflow Infrastructure*
