# Fabulabot 全量产品与技术全景介绍

**面向长周期 AI Agent 的共享记忆、状态与工作流基础设施**  
*Universal AI Memory, State & Workflow Infrastructure*

- **当前基线**：阿里云 ECS + 私网 RDS PostgreSQL 18.7 · **V1.3.1（15 RPCs）**
- **参考工作流实证**：`project-nebula-lite` 已连续跨 6 个异构 AI Agent 稳定演进至 **`State v274`**
- **核心愿景**：让不同的 AI 拥有不同的智能，却能够共享同一个可信的认知世界。

---

## 一、概念篇：Fabulabot 到底是什么？

### 1.1 一句话定义
**Fabulabot** 是一套独立于任何大模型和宿主软件的**通用 AI 记忆、状态与工作流基础设施**。

打个最直观的比方：
- 如果把 **ChatGPT、Claude、Grok、Codex、QwenWork、WorkBuddy、Antigravity** 这些 AI 客户端看作**不同厂商的 CPU（负责思考和执行）**；
- 那么 **Fabulabot 就是它们共同挂载的“持久化内存 + 带版本控制与公证印章的文件系统”**。

### 1.2 它解决什么根本问题？
今天的 AI 工作流早就不限于“问完就关的单个聊天窗口”，而是**跨模型、跨终端、跨天甚至跨周的接力协作**。没有独立底座时，一定会撞上四堵墙：

1. **人肉消息总线**：在网页版聊完方案，切到终端/IDE 必须手动复制粘贴大段背景，浪费 70%+ Token，还极易漏掉关键禁区。
2. **老黄历误导（朴素 RAG 的硬伤）**：传统向量检索只看“文字像不像”，分不清“三天前作废的草案”和“十分钟前刚拍板的铁律”，经常把过期经验高分捞出来误导 AI。
3. **静默覆盖与状态漂移**：多个 Agent 并发修改同一份项目配置时，后写者无声糊掉先写者的改动，谁也不知道当前到底哪一版算数。
4. **幻觉夹带与身份黑盒**：AI 凭记忆瞎编结论却没有出处，外部工具共用人类全量账号权限，事后根本查不清是谁在何时改了什么。

### 1.3 和其他工具的本质区别

| 工具类型 | 核心强项 | 缺失的关键拼图 | **Fabulabot 的位置** |
| :--- | :--- | :--- | :--- |
| **平台内置记忆**（如 ChatGPT Memory） | 记住个人聊天偏好 | 锁定单一生态，不跨竞品同步，无结构化状态与权限审计 | **模型与平台完全中立**，多端共享同一份事实 |
| **向量数据库 / 朴素 RAG** | 语义相似文本片段召回 | 没有状态机、版本锁、过期替代链和证据锚定 | **结构化 `State` + `Events` + `Evidence` + 生命周期治理** |
| **Agent 编排框架**（如任务调度器） | 进程编排、沙箱执行、CI/CD 路由 | 聚焦“运行时调度”，不管理跨外部终端的长期共享认知 | **保持正交解耦**：编排层管干活调度，Fabulabot 管可信上下文 |

### 1.4 清晰的职责边界
- **AI Agent**：保留自身推理智能，决定何时读取上下文、何时提交状态与记忆提案。
- **外部编排工具**：负责任务分配、执行沙箱、Git 与 CI/CD。
- **Fabulabot 本体**：坚守确定性共享上下文底座——**管身份、管权限、管状态版本、管证据溯源、管冲突裁决、管过期过滤**，绝不把权限和安全交给大模型概率猜测。

---

## 二、架构篇：六层总体技术架构

Fabulabot 并不是一个“脚本拼起来的 MCP 插件”，而是从第一天就按**多租户基础设施标准**构建的六层架构：

```mermaid
flowchart TB
    L1["1. 外部接入层 (External Integration)<br/>ChatGPT · Codex · QwenWork · WorkBuddy · Antigravity · Grok · 企业自有应用"]
    L2["2. 协议与双平面网关层 (API & Access)<br/>公网协议面：OAuth 2.1 + Streamable HTTP MCP (8083) ｜ 管理控制面：Console & Admin API (127.0.0.1:8082)"]
    L3["3. 统一上下文中枢 (Context Engine)<br/>零参数默认路由 · Token 压缩预算 · 双级检索 · 权限过滤 · query_log_id 审计"]
    L4["4. 核心四引擎层 (Core Engines)<br/>State (state_ops + 冲突防线 V1.2) · Events (Append-only + 幂等) · Memory (+Evidence & 生命周期 V1.3) · Workflow"]
    L5["5. 身份与治理层 (Identity & Governance)<br/>User / Workspace / Agent 三元解耦 · Authorization Epoch 纪元 · 细粒度 Scopes · Agent 治理"]
    L6["6. 内核安全与数据底座 (Data & Infrastructure)<br/>私网 RDS PostgreSQL 18.7 · TLS 1.3 verify-full · 19 个 gate_* 无登录角色 · 15 个受控 RPC"]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6
```

### 关键架构设计亮点
1. **双平面物理隔离**：面向外部 AI 的 OAuth 2.1 / MCP 协议网关（`8083`）与面向人类管理员的 Console 控制面（`8082`，仅监听 `127.0.0.1` 回环）分进程隔离运行。
2. **PostgREST + 15 个受控 RPC**：应用层不拼裸 SQL 直连业务表，而是通过内网回环 `127.0.0.1:3091` 调用 `fabulabot-pgrst-v1` 暴露的 **15 个 `SECURITY DEFINER` 受控函数**（每个函数均锁定 `search_path = pg_catalog, pg_temp`）。
3. **Zero-Destructive 增量演进**：核心安全与治理升级（如 `workflow_policies`、`state_proposals`、`memory_lifecycle`）均采用独立附表叠加在 `phase3_runtime` 下，不破坏 V8 原始冻结表结构、检查约束与导入哈希契约。

---

## 三、核心数据模型与四大引擎

Fabulabot 用 **Workspace（租户隔离空间） → Workflow（持续工作流）** 两级拓扑组织全部资产，每个 Workflow 内由四大核心引擎闭环协作：

### 3.1 State Engine（结构化状态机）
- 维护每个工作流当前唯一生效的 JSON `current_state` 与单调递增整数 `state_version`。
- 禁止自然语言模糊改写，所有修改必须通过显式原子指令 `state_ops`（`set` / `unset` + `path`）推进版本。
- 内置 **Token 压缩视图**（`summary` 目录摘要 / `keys` / `paths` / `full`），默认 `nebula_get_state` 仅返回精简摘要，节省 **98%+** 的上下文 Token。

### 3.2 Event Engine（不可篡改事件黑匣子）
- 采用 **Append-only（只追加、不删改）** 模式记录每次协作节点、执行者（`actor`）、来源平台与变更操作（`state_ops`）。
- 强制结合 `external_event_id` 与请求规范化 JSON SHA-256 指纹做幂等控制：网络重试直接返回原始收据（`state_receipts`）；同 ID 改内容则 `409` 硬拒防掉包。

### 3.3 Memory + Evidence Engine（带公证证据的长期记忆）
- 按结构化 `attribute_key` 与 `value_text` 存储跨周期决策与领域事实。
- **逐字证据硬校验**：数据库内核强制执行 `strpos(summary, excerpt) > 0`——AI 提交的证据摘录必须一字不差地存在于本次事件的原始摘要中，并通过 `memory_evidence` 焊死 `event_id`。

### 3.4 Workflow Engine（长周期交接容器）
- 统一承载工作流的阶段（`phase`）、负责人（`owner`）、门禁状态（`gate_status`）与下一步行动契约（`next_action`）。

---

## 四、全量功能矩阵（截至 V1.3.1 线上真实已交付）

### 4.1 协议与开发者接入域
- **Streamable HTTP 远程 MCP**（兼容多版本协议握手，支持 URL 预绑定 `workspace_id` / `workflow_id` 实现**零参数默认路由**）。
- **5 大正交标准 MCP 工具**：
  - `nebula_list_workflows`：发现授权空间内全部工作流元数据与状态版本；
  - `nebula_search_workspace`：跨工作流紧凑检索，返回命中摘要与所属 `workflow_id`；
  - `nebula_get_state`：极速读取状态（默认 `summary` 省 Token，支持 `paths` / `full`）；
  - `nebula_search_context`：单工作流联合检索 `State + Memory + Events`，返回审计 `query_log_id`（默认仅返回 `active` 有效记忆，支持可选 `include_inactive: true`）；
  - `nebula_append_event`：唯一原子写入入口，支持幂等、乐观锁、假撞车无感合入、真撞车进提案箱与强制证据校验。
- **OAuth 2.1 授权服务**：支持动态客户端注册（DCR，零外部 URL 抓取防 SSRF）、强制 PKCE `S256`、`__Host-` 一次性授权页、显式选择绑定 Agent 身份、按需勾选最小 Scopes（`context:read` / `events:write` / `memories:write` / `offline_access`）、以及 **Refresh Token 轮换与重用整链自动熔断**。
- **标准 RESTful API**：`/api/v1/workspaces/:wid/...` 覆盖查询、检索、事件写入与受控逻辑导出。

### 4.2 冲突防线与协同治理域（V1.2 + V1.3.1）
- **假撞车无感自动合入**：并发请求若改的是完全不相干的字段路径，或是 `state_ops: []` 的纯日志事件，数据库直接在最新 `State` 上自动合入升版，并在时间线上标记 `⚡ 假撞车无感合入`。
- **真撞车拦截 + 结构化 Diff 退回**：改到同一字段或父子重叠路径（如 `ui` vs `ui.title`）时，主 `State` 不动，提案存入 `state_proposals`，REST 返回 `409` / MCP 返回 `isError: true`，附带中间各版本完整改动清单（`intervening_changes`）。
- **争议路径防强行覆盖锁（`disputed_path_locked`）**：存在待审冲突提案的字段自动锁定，防止鲁莽 Agent 换上最新版本号硬覆盖。
- **红线字段保护锁（`protected_paths`）**：为 `gate_status`、`next_action`、`roadmap.release_gate` 等关键字段加锁后，外部 Agent 触碰一律转入待审箱，必须由管理员批准合入。
- **入口前移 UX（V1.3.1）**：左侧「共享工作流」菜单及工作流行级动态显示待拍板琥珀色角标；有冲突时点进工作流**自动直达「冲突防线」**；概览页提供一键直达行动卡；`当前 State` 工具栏内置 **`红线锁 (N)`** 快捷入口。

### 4.3 记忆生命周期与防陈旧召回域（V1.3）
- **独立生命周期覆盖层（`memory_lifecycle`）**：支持 `active`（有效）、`superseded`（已替代，强制指向同工作流内的新记忆 ID）、`archived`（已归档）、`revoked`（已失效）四态显式流转与 `restore` 恢复。
- **默认屏蔽老黄历**：`context_query`、MCP 检索工具与 REST 搜索默认**只召回 `active` 有效记忆**（同步排除仅关联无效记忆的旧事件与证据摘录）；历史审计可显式传 `include_inactive: true` 查回。
- **权限锁定**：仅人类管理员会话可变更记忆状态，外部 Agent 无权擅自废止记忆。

### 4.4 可视化管理工作台（Console V2.1）
采用清爽精炼的 **2 组 5 项左侧导航**，核心功能包括：
1. **概览（Overview）**：4 KPI 核心指标、最近动态与待拍板冲突直达行动卡。
2. **记忆问答（BYOK Memory Q&A V1.1 流式）**：自带模型 Key 发起流式问答；**强制只采纳 `active` 有效记忆作证据**，证据不足时诚实返回 `insufficient_evidence`，并展示引用出处 `used_refs`。
3. **共享工作流**：4 大标签页（`Memory / Evidence` 含状态筛选与替代跳转、`事件时间线` 含合并标记、`当前 State` 含目录摘要与红线锁快捷按钮、`冲突防线` 含左右并排 Diff 一键拍板卡片）+ 内置受控事件写入器。
4. **Agent 治理与接入**：支持注册逻辑 Agent 实体、一键暂停/恢复 Agent 状态、显式绑定 OAuth 连接与单次显示哈希 API Key、查看真实写入事件数与最后活跃时间。
5. **工作区设置**：成员角色管理、全链路审计日志（`audit_logs`）与调用用量统计。

---

## 五、可信与五层纵深安全体系

1. **边缘与网关层**：TLS 1.2/1.3、路径精确白名单、分级限流、剥离 Query String 的脱敏访问日志（防授权码/参数落盘）。
2. **双平面与授权层**：管理面回环监听 + 同源 `Origin`/`Sec-Fetch-Site` 校验；`scrypt` 内存硬口令哈希（`N=131072`）+ 恒定时间比对；Agent 实名强制覆写（不可伪造）。
3. **操作系统进程沙箱**：Systemd `DynamicUser`、`ProtectSystem=strict`、零 Capabilities、`LimitCORE=0`、内核级封锁外网（`IPAddressDeny=any / Allow=localhost`）及 `LoadCredential` 进程外机密注入。
4. **身份与授权纪元**：`User / Workspace / Agent` 三元解耦 + **`Authorization Epoch`**（成员变动/移除后旧纪元会话与授权永久失效，彻底根治“幽灵会话复活”）。
5. **PostgreSQL 18 内核防御**：VPC 私网隔离（禁公网）、全链路 TLS 1.3 `verify-full`、6 大 Schema、**19 个 `NOLOGIN/NOBYPASSRLS` 专用 `gate_*` 职能角色**、120+ 列级最小权限 ACL（零 `PUBLIC` 暴露）、函数源码 SHA-256 防漂移校验（`FUNCTION_DRIFT`）与 `Generation` 代际迁移账本。

---

## 六、典型应用场景与自身实证

- **个人多端无缝接力**：网页端推演方案 → 终端执行脚本核验 → IDE 写代码，全程零复制粘贴背景，Token 消耗大幅下降。
- **高风险长周期工程交接（Dogfooding 标杆）**：Fabulabot 自身的跨云数据库迁移（无 `pg_dump` 加密导出、17 批 686 条哈希账本对账）全程托管在自己的 `project-nebula-lite` 工作流上，跨 **ChatGPT、Codex、QwenWork、WorkBuddy、Antigravity、Grok** 六个异构 Agent 演进至 **`v274`**，零误写生产。
- **团队混合协作与决策留痕**：多个成员及其各自驱动的 AI 共享同一工作空间，真撞车与关键门禁修改统一汇入管理后台提案箱由人类拍板，每一次推进有据可查。

---

## 七、当前能力边界与后续演进路线

秉持工程诚实原则，清晰区分**已上线**与**未来规划**：

| 状态 | 能力范围 |
| :--- | :--- |
| **✅ 已上线运行（V1.3.1）** | 多空间与工作流组织、四大核心引擎、远程 MCP 5 工具与零参数路由、Token 压缩、OAuth 2.1 + Agent 治理 V1、BYOK 流式记忆问答、**冲突防线 V1.2（假撞车无感合入/真撞车提案箱/红线锁）**、**记忆生命周期 V1.3（替代/归档/失效/防陈旧召回）**、**入口前移 UX V1.3.1**、PG 18 内核级最小权限底座。 |
| **🔜 P0 上线门禁（公网开放前）** | 主体与 ICP 备案完成后的 `mcp.fabulabot.com` 公网 HTTPS 接入、RDS 自动/异地备份恢复实测演练（记录 RPO/RTO）、完整多租户越权专项验收记录（完成前不宣称已通过第三方安全合规认证）。 |
| **🗓️ P1 近期产品演进（V1.4+）** | **State 历史版本 Diff 对比与受控一键回滚**、Event 时间线重放校验（Replay Check）可视化、品牌视觉统一（Logo V3）与官网/白皮书入口打通。 |
| **🔮 Stage 2 中长期探索（Context Intelligence）** | 同一 Agent 多并行窗口的自动 **Session Context Binding**、基于语义理解的自动矛盾/过期记忆检测、多维证据权重辅助的跨 Agent 分歧裁决引擎、多语言 SDK 与企业私有化方案。 |

---

*© 2026 Fabulabot · Complete Product & Technical Overview (V1.3.1 / State v274)*
