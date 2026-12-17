# Fabulabot 产品功能白皮书

**面向长周期 AI Agent 协同的状态管理、证据链记忆与共享上下文功能规范**  
*Fabulabot Product Functional Whitepaper*

- **文档版本**：V1.0（Public Edition）
- **发布时间**：2026 年 12 月
- **适用阶段**：Early Access 产品基线及演进规划

---

## 1. 产品功能全景与设计目标

在多模型、多客户端并存的 AI 工作流中，**Fabulabot** 为个人开发者、团队成员及其使用的异构 AI Agent（如 ChatGPT、Claude、Grok、Codex CLI、QwenWork、WorkBuddy、Antigravity IDE 等）提供统一、持久、可审计的**共享上下文功能底座**。

不同于仅支持模糊文本问答召回的传统记忆插件，Fabulabot 围绕**“状态确定性、过程可重放、结论有证据、身份可治理”**四大功能目标，构建了覆盖**协议接入层、核心上下文引擎层与人类可视化管理工作台**的完整功能矩阵：

```mermaid
flowchart TB
    subgraph Access["一、多端接入与授权功能域"]
        A1["Streamable HTTP 远程 MCP 服务<br/>多版本协商 · 零参数默认工作流路由"]
        A2["OAuth 2.1 交互式连接授权<br/>DCR 动态注册 · 显式选择接入 Agent 身份 · 按需勾选权限"]
        A3["RESTful API 与细粒度 API Key<br/>按 Scope 签发 · 系统集成与受控逻辑导出"]
    end

    subgraph Engine["二、核心上下文与状态功能域"]
        E1["Workspace & Workflow 组织管理<br/>多空间隔离 · 并行项目工作流 · 按名路由发现"]
        E2["结构化 State 状态机<br/>实时快照读取 · 显式 state_ops 更新 · 乐观并发保护 · 状态重放"]
        E3["Append-only Events 事件流<br/>多端 Actor 追踪 · 客户端幂等重试防重"]
        E4["Memory + Evidence 长期记忆<br/>结构化键值事实 · 强制绑定原始证据摘录"]
        E5["双级上下文检索引擎<br/>跨空间紧凑检索 · 单工作流深度联合检索与查询审计"]
    end

    subgraph Workbench["三、可视化管理工作台功能域（Admin Workbench）"]
        W1["空间全景概览与三维工作流检视器（State / Events / Memories）"]
        W2["在线上下文检索调试台与受控手动事件/状态写入器"]
        W3["Agent 身份实体注册 · OAuth 连接与 API Key 显式身份绑定/一键吊销"]
        W4["多成员角色协作（Owner / Admin / Member） · 全链路审计与用量面板"]
    end

    Access --> Engine --> Workbench
```

---

## 2. 多空间与持续工作流组织功能（Workspace & Workflow）

Fabulabot 采用清晰的二层拓扑管理所有上下文资产，从源头杜绝不同项目、不同团队之间的记忆混杂与上下文串线。

### 2.1 Workspace（工作空间）管理
- **多空间逻辑隔离**：单个用户可创建或加入多个独立的 Workspace（例如将“核心产品研发”、“基础设施迁移专项”与“个人学习研究”分置不同空间），各空间拥有独立的成员列表、注册 Agent 名录、访问凭据与审计账本。
- **空间全局概览（Workspace Overview）**：实时聚合统计当前空间下的工作流总数、已注册与活跃 Agent 数量、累计事件写入规模、长期记忆条目数与团队成员构成。

### 2.2 Workflow（持续工作流）生命周期管理
- **长周期任务容器**：每个 Workflow 对应一项跨天、跨周或跨端推进的具体工程或业务专项。
- **双标识寻址体系**：每个工作流同时具备系统全局唯一 `UUID` 与人类可读的语义化外部标识 `external_workflow_id`（如 `project-core-migration`），既满足接口精确寻址，又便于人类与 AI 按语义快速识别路由。
- **工作流元数据与状态追踪**：内置工作流标题（`title`）、活跃状态（`status`）、当前状态版本号（`state_version`）与最后演进时间戳（`updated_at`）。

---

## 3. 核心上下文三大引擎功能详解

### 3.1 结构化状态机功能（State Management）

结构化 `State` 是 Fabulabot 区别于传统向量知识库的核心功能原语，用于表达工作流**“此时此刻唯一生效的真实事实与操作契约”**（如当前阶段 `phase`、当前接力负责人 `owner`、各质量门禁状态 `gate_status`、下一步指令 `next_action` 及明确的操作红线）。

1. **实时状态快照读取**：任意获授权客户端可在毫秒级拉取目标工作流的最新 JSON 结构化 `current_state` 及当前整数版本号 `state_version`。
2. **显式原子状态指令（`state_ops`）**：
   - 系统**禁止通过模糊自然语言对话隐式涂改状态**；
   - 所有状态变更必须随事件显式提交 `state_ops` 操作数组，实现精准、可预期的局部或结构化字段演进，并驱动 `state_version` 严格单调递增（`vN → vN+1`）。
3. **乐观并发冲突保护（`expected_state_version`）**：
   - 客户端发起状态推进时，必须携带其决策所依据的基准版本号 `expected_state_version`；
   - 若期间已有其他终端或 Agent 先行提交了更新，系统将立即拒绝本次写入并返回明确的 **`409 Conflict`（版本冲突）** 提示，引导客户端重新拉取最新事实后再做合并决策，彻底消灭多 Agent 并发场景下的“静默覆盖（Last-Write-Wins）”。
4. **状态重放与一致性对账（State Replay）**：支持基于历史事件与状态变更序列执行确定性重放核验，用于检验长期演进后的状态完整性与可解释性。

### 3.2 追加式事件时间线功能（Append-only Event Stream）

每一次跨端推进、方案获批、检查点达成或异常记录，均以事件（Event）形式落库：

- **只追加不可篡改（Append-only）**：历史事件一旦写入不可被静默抹除或篡改，构成完整、按时间线排列的项目演进黑匣子。
- **跨平台多主体溯源（Actor Attribution）**：每条事件标准化记录 `event_type`（语义化事件分类，如 `handoff.completed`、`gate.approved`）、`actor_name`（操作者或 Agent 名称）、`platform`（来源终端平台，如 `ChatGPT`、`Codex`、`Antigravity`）、`summary`（事件摘要）及精确时间戳。
- **客户端幂等重试保障（`external_event_id`）**：
  - 每次写入要求提供客户端生成的唯一外部事件标识 `external_event_id`；
  - 当移动网络或长耗时推理出现超时重发时，相同 `external_event_id` 与一致载荷的重试请求具备严格幂等性，绝不产生重复事件或错误累加状态版本号。

### 3.3 带证据链的长期记忆功能（Memory & Evidence）

针对需要跨周期沉淀、供后续不同 Agent 反复检索参考的长期知识、技术决策、配置基线与经验教训，Fabulabot 提供结构化记忆与强制证据锚定功能：

- **结构化键值组织**：每条记忆具备明确的 `memory_type`（如事实类 `fact`）、主体标识 `subject_key`、结构化属性键 `attribute_key`（如 `architecture.boundary_principle`）以及详实的正文 `value_text`。
- **强制证据摘录绑定（Mandatory `evidence_excerpt`）**：
  - 无论通过 MCP 协议还是管理工作台写入 Memory，系统均强制校验 `attribute_key`、`value_text` 与 **`evidence_excerpt`（原始证据摘录）** 三要素完整；
  - 缺少原始证据支撑的孤立结论将被确定性拒绝写入，从而保证知识库中每一条结论都能追溯至具体的执行日志、用户原话确认或核验输出。

---

## 4. 双级上下文发现与检索功能（Discovery & Context Search）

随着单个 Workspace 内并行开展的工作流数量增长，Agent 既需要**“全局找得到目标项目”**，又需要**“单次查询不被无关项目的全量数据撑爆上下文窗口”**。Fabulabot 为此设计了分层递进的双级检索功能：

| 检索层级 | 对应功能模式 | 返回数据粒度 | 典型使用场景 |
| :--- | :--- | :--- | :--- |
| **一级：空间服务发现** | 工作流列表发现 (`list_workflows`) | 仅返回工作流 ID、外部语义 ID、标题、状态、版本号与更新时间（不含大体积 State JSON） | Agent 初次接入时了解当前有哪些活跃项目，按名称或语义自动路由定位目标 `workflow_id`。 |
| **二级：跨工作流紧凑搜索** | 空间全局检索 (`search_workspace`) | 扫描空间内全部工作流的 Memory/Events/State，仅返回**紧凑命中摘录、来源类型与所属 `workflow_id`**（支持 `1~50` 条上限控制） | 用户询问“之前哪个项目里处理过某类配置？”时，快速跨库定位目标工作流，节省 80%+ Token。 |
| **三级：单工作流深度检索** | 工作流上下文精查 (`search_context`) | 返回目标工作流完整 `state`、`state_version`、命中的结构化 `memories`（含证据）与相关 `events`，并生成唯一 `query_log_id` | 锁定目标工作流后，拉取完整业务背景、历史决策依据与最新行动契约投入深度推理。 |

---

## 5. 外部协议接入与跨端协同功能

### 5.1 Streamable HTTP 远程 MCP 协议能力
- **免本地运维即插即用**：采用标准远程 HTTP JSON-RPC 2.0 MCP 传输协议，原生支持 `ping`、`initialize`、`notifications/initialized`、`tools/list` 与 `tools/call`，自动适配 `2024-11-05`、`2025-03-26`、`2025-06-18` 与 `2025-11-25` 多代客户端协议版本。
- **零参数默认工作流路由（Zero-Argument Routing）**：
  - 用户可在客户端 MCP 连接 URL 中预置 `?workspace_id=...&workflow_id=...`；
  - 预置后，Agent 调用工具时可省略空间与工作流参数，直接对默认工作流读写，大幅降低小参数模型或高频指令下的 UUID 拼写错误率；同时支持在非预置模式下按需传参跨流调用。
- **工具读写语义提示（Tool Annotations）**：在 `tools/list` 响应中自动为 4 个查询类工具标注 `readOnlyHint: true`，仅为 `nebula_append_event` 标注 `readOnlyHint: false`，便于主流 IDE 与网页客户端实现“只读工具免弹窗自动放行、写入工具按需确认”的丝滑体验。

### 5.2 五大标准 MCP 工具功能规格表

| 工具名称 | 核心入参（除可选路由 ID 外） | 核心返回结构 | 功能说明 |
| :--- | :--- | :--- | :--- |
| `nebula_list_workflows` | 无必选参数 | `{ workflows: [...], count }` | 发现当前授权空间下的全部工作流元数据与状态版本。 |
| `nebula_search_workspace` | `query` (必填), `limit` (可选 1~50) | `{ query, total_hits, hits, workflows_scanned }` | 跨空间全部工作流执行紧凑搜索并定位目标工作流。 |
| `nebula_get_state` | 无必选参数 | `{ id, current_state, state_version, updated_at }` | 极速读取目标工作流当前结构化状态与最新版本号。 |
| `nebula_search_context` | `query` (必填) | `{ state, state_version, memories, events, query_log_id }` | 联合检索指定工作流的状态、证据记忆与事件并记录审计日志 ID。 |
| `nebula_append_event` | `event_type`, `actor_name`, `platform`, `summary`, `external_event_id`, `expected_state_version`, 可选 `state_ops` 与 `memory` | 最新 `state_version` 及写入确认收据 | 单事务原子追加事件、推进状态机版本并沉淀带证据摘录的记忆。 |

### 5.3 OAuth 2.1 交互式授权与显式 Agent 身份选择功能

针对 ChatGPT 连接器及支持 OAuth 的本地 CLI 客户端，Fabulabot 提供开箱即用的可视化连接授权流程：

1. **自动元数据发现与动态注册（DCR）**：客户端输入 MCP 地址后自动发现授权端点并完成免人工干预的客户端注册。
2. **三步可视化连接确认页**：
   - **选择目标工作空间**：从当前登录管理员拥有的工作空间中选定授权边界；
   - **显式指定“以哪个 Agent 的身份访问”**：从空间已注册的已知 Agent 名录中明确选定本次连接绑定的 Agent 身份（杜绝匿名未知连接混入）；
   - **按需勾选细粒度权限域**：除必选的基础读取权限（`context:read`）外，用户可自主勾选是否授予*“追加事件并更新工作流状态（`events:write`）”*、*“写入记忆与证据（`memories:write`）”*及*“允许离线刷新访问令牌（`offline_access`）”*。

### 5.4 标准 RESTful API 接口
除 MCP 协议外，系统同步提供结构化 RESTful API（`/api/v1/workspaces/{workspace_id}/...`），覆盖空间详情、全景概览、Agent 列表、工作流列表与详情、结构化记忆读取、状态读取、上下文检索与事件追加，方便企业自有后端服务、自动化脚本与受控数据导出工具直接集成。

---

## 6. 可视化管理工作台功能详解（Admin Workbench）

管理工作台为人类用户提供对 AI 共享上下文的**完全可视性、可调试性与最高控制权**，包含六大核心功能面板：

### 6.1 工作流三维上下文检视器（Workflow 3D Inspector）
- **实时 State 视图**：格式化展示目标工作流当前完整的 JSON `current_state` 与当前版本号，明确提示“State 仅允许通过事件中的 `state_ops` 受控演进”。
- **Events 事件时间线**：按时间轴清晰呈现历次跨端操作的主体名称、来源平台、事件类型、版本跃迁与摘要。
- **Memories & Evidence 知识库视图**：集中展示工作流沉淀的全部结构化记忆属性键、正文内容及其对应的原始证据摘录。

### 6.2 在线上下文调试与受控写入台
- **在线上下文检索测试**：无需打开外部 AI 客户端，即可在工作台输入自然语言或关键词查询，即时预览 Context Engine 返回的命中记忆与关联事件，用于验证知识沉淀质量。
- **可视化事件与状态写入器**：支持管理员通过表单直接填写事件元数据、可视化编排 `state_ops` 操作项及带证据的 Memory，并在发生版本冲突时自动保护草稿、提示重新对齐版本。

### 6.3 Agent 身份注册与连接授权绑定中心（Agents & Connections）
- **创建与管理 Agent 身份**：在空间内预先定义不同职责的逻辑 Agent（如“架构评审 Agent”、“终端核验 Agent”），跟踪活跃状态与权限等级。
- **统一连接治理面板**：
  - 集中展示所有通过 OAuth 2.1 建立的外部客户端授权记录（含关联 Agent 名称、授予的 Scopes、创建时间以及**当前是否存在有效活跃令牌 `live` 状态指示**）；
  - 支持将已签发的 API Key 显式绑定（`Bind`）至具体的逻辑 Agent 实体；
  - 支持对任意 OAuth 授权连接执行**一键即时撤销（`Revoke`）**，同步废止该连接下的全部访问令牌与刷新令牌。

### 6.4 最小权限 API Key 密钥中心
- 支持自定义密钥名称并按需组合勾选 `context:read`、`events:write`、`memories:write` 最小必要权限；
- 完整明文密钥**仅在创建成功瞬间展示一次**（支持一键复制并附带防泄漏安全提示），后续列表仅展示密钥前 12 位识别前缀、权限标签与创建时间，支持随时一键吊销。

### 6.5 成员协作与审计用量面板（Members, Audit & Usage）
- **多成员共享协作**：空间所有者与管理员可查看管理空间成员，邀请团队协作者共享同一空间下的全部持续工作流，并支持角色调整（如只读成员、管理员）与成员移除。
- **全链路审计与用量观测**：聚合展示空间内的历史事件写入、上下文检索调用与关键管理变更审计记录，做到每一次人机协同有账可查。

---

## 7. 功能交付阶段说明与后续演进路线

为便于开发者与团队清晰规划接入方案，Fabulabot 当前功能状态与后续功能路线界定如下：

| 功能模块 | 当前状态 | 说明 |
| :--- | :--- | :--- |
| **Workspace / Workflow 多空间组织** | **已就绪 (Early Access)** | 支持多空间隔离、工作流列表发现与详情检视。 |
| **State / Events / Memory+Evidence 核心闭环** | **已就绪 (Early Access)** | 支持显式 `state_ops`、乐观并发拦截、幂等事件追加、证据强制校验与状态重放。 |
| **Streamable HTTP MCP 5 工具 & 零参数路由** | **已就绪 (Early Access)** | 兼容主流 MCP 协议版本、读写工具注解与双级上下文检索。 |
| **OAuth 2.1 授权与 Agent 连接绑定工作台** | **已就绪 (Early Access)** | 支持 DCR + PKCE、授权页显式指定 Agent 身份、API Key 绑定与连接一键撤销。 |
| **State 版本历史差异对比（Visual Diff & Rollback）** | **近期规划 (P1)** | 在工作台中可视化对比任意两个 `state_version` 间的字段差异并支持受控版本回滚。 |
| **记忆生命周期治理（冲突检测与过期标记）** | **近期规划 (P1)** | 自动识别同一属性键下的前后矛盾或过期失效记忆，辅助保持长期记忆高信噪比。 |
| **Session Context Binding（多会话上下文绑定）** | **中长期演进 (Stage 2)** | 支持同一 Agent 客户端开启多个并行对话窗口时自动隔离并精准路由至对应工作流。 |
| **跨 Agent 分歧证据比对视图（Context Intelligence）** | **中长期演进 (Stage 2)** | 当不同 Agent 提出冲突判断时，综合来源可信度、证据质量与人工确认记录提供并列比对决策支持。 |

---

*© 2026 Fabulabot · Product Functional Whitepaper V1.0*
