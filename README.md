<p align="left">
  <img src="brand/fabulabot-lockup-light.svg" alt="Fabulabot" width="280" />
</p>

**面向长周期 AI Agent 的共享记忆、状态与上下文基础设施**  
*Universal AI Memory, State & Workflow Infrastructure*

> 让不同的 AI 拥有不同的智能，却能够共享同一个可信的认知世界。

[![Status](https://img.shields.io/badge/Stage-Early%20Access%20(V2.0)-blue)](#当前阶段与免费早期体验)
[![Protocol](https://img.shields.io/badge/MCP-Streamable%20HTTP-green)](#快速接入)
[![Auth](https://img.shields.io/badge/Auth-OAuth%202.1%20%7C%20Scoped%20API%20Key-orange)](#安全架构)

---

## 为什么需要 Fabulabot？

在真实工程与长周期任务中，开发者与团队常常同时使用多种异构 AI 工具——用网页端大模型（ChatGPT / Claude / Grok）做架构推演，用终端与协作工具（Codex / QwenWork / WorkBuddy）执行脚本与核验，在智能 IDE（Antigravity 等）中完成代码落地。

但传统方案存在三大痛点：
1. **跨端上下文割裂**：切换工具就得手动复制粘贴背景，大量 Token 与注意力消耗在重复对齐上。
2. **朴素 RAG“状态失明”与“老黄历召回”**：向量相似度分不清“三天前废弃的旧草案”和“十分钟前签字的现行铁律”。
3. **并发静默覆盖与过度授权**：多 Agent 并发写入互相覆盖，外部工具直接共享人类账号全量凭据。

**Fabulabot** 独立于具体模型与宿主平台，提供中立、确定性、可审计的**共享上下文底座**：

- **结构化状态机（State Engine + Conflict Guard V1.2）**：显式原子指令（`state_ops`）+ 路径级真假撞车检测——不相干字段与纯日志的**“假撞车”数据库无感自动合入**；同字段/父子重叠**“真撞车”与受保护红线字段**自动拦截进待审提案箱（退回中间版本 Diff），争议路径防强行覆盖。
- **追加式事件流（Event Engine）**：Append-only 不可篡改时间线，内核强制绑定真实 Agent 身份防冒充，结合 `external_event_id` 与规范化 JSON `SHA-256` 指纹防重防掉包。
- **公证级证据链与记忆生命周期（Memory + Evidence + V1.3）**：内核强制校验逐字证据锚定（`strpos(summary, excerpt) > 0`）；支持 `active / superseded / archived / revoked` 四态流转，**默认检索与 BYOK 记忆问答仅采纳有效记忆**，彻底防陈旧经验误导 AI。
- **混合检索与时间衰减（V1.4 + V1.7-A）**：基于 `pgvector` 的语义 + 关键词 RRF 融合重排，叠加时间半衰期加权（近期记忆优先），写入时后台异步向量化且外部接口异常时自动无缝降级为纯关键词检索。
- **双层自动替代（V1.4 + V1.7-B）**：同 `subject_key + attribute_key` 写入新结论时确定性自动淘汰旧记忆；即使换了说法，写时也会调用轻量模型 `qwen3.8-flash` 识别是否推翻旧结论——高置信自动替代、拿不准进「记忆冲突提案箱」等人拍板，历史始终保留可一键恢复。
- **多用户隔离与钉钉接入（V1.5 + V1.6）**：支持多用户独立账号与一次性邀请码自助开通（数据库层 Workspace 隔离，已通过 T1–T8 内部越权隔离测试），并支持在**钉钉**里直接 `@` 机器人提问项目记忆、标注引用出处（证据不足诚实拒答）。
- **共享感知空间（V1.8–V2.0）**：完整打通多 Agent 实时协同闭环——按 Agent 维护感知游标与增量 `delta`（V1.8）、带 TTL 自动过期的路径软租约 `nebula_presence` 与 Console 在线态势栏（V1.9）、角色注意力视角 `watch_paths` + MCP Resources / Streamable HTTP SSE 实时推送 + 钉钉高信号主动播报（V2.0），并提供开箱即用的客户端自动同步规则与钩子模板。
- **Token 压缩与标准协议**：原生支持远程 **Streamable HTTP MCP**（默认 `summary` 视图最高节省 **98%+** 上下文 Token）、**OAuth 2.1（DCR + PKCE S256）**、Agent 独立身份绑定与 PostgreSQL 18 内核级多租户隔离。

---

## 六大正交 MCP 工具

Fabulabot 将上下文交互收敛为 6 个职责清晰的标准 MCP 工具，并支持 URL 预绑定默认工作流（零参数路由）：

| 工具名称 | 类型 | 作用域 | 核心用途 |
| :--- | :--- | :--- | :--- |
| `nebula_list_workflows` | 只读 | Workspace | 列出当前空间内可访问工作流摘要与最新 `state_version` |
| `nebula_search_workspace` | 只读 | Workspace | 跨工作流紧凑搜索（默认仅召回 `active` 记忆，支持 `include_inactive`） |
| `nebula_get_state` | 只读 | Workflow | 读取目标工作流结构化状态（默认 `view=summary` 省 Token，附带 `delta` 与 `presence` 态势） |
| `nebula_search_context` | 只读 | Workflow | 联合检索 State、带证据 Memories 与 Events，返回审计 `query_log_id` |
| `nebula_append_event` | 写入 | Workflow | 原子追加事件、真假撞车判定（无感合入 / 提案箱 + Diff）、强制逐字证据校验 |
| `nebula_presence` | 协作 | Workflow | 声明在场状态（`working`/`observing`/`waiting_human`）、路径软租约与重叠提醒，TTL 到期自动释放 |

详细参数与返回说明见 [examples/mcp-tools-reference.md](examples/mcp-tools-reference.md)。

---

## 快速接入

### 1. 支持 Streamable HTTP MCP 的 IDE / CLI（API Key 方式）

在客户端 MCP 配置中添加（完整模板见 [examples/mcp-config.json](examples/mcp-config.json)）：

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

### 2. 云端托管客户端（OAuth 2.1 方式）

对于支持远程 MCP + OAuth 2.1（DCR + PKCE S256）的云端客户端（如 ChatGPT 连接器），直接配置远程 MCP 端点地址即可自动拉起交互式授权确认页，按需绑定特定 Agent 身份并勾选最小权限（`context:read` / `events:write` / `memories:write`）。

### 3. 事件写入与状态演进示例

参考 [examples/append-event-payload.json](examples/append-event-payload.json) 查看标准的 `nebula_append_event` 请求结构（包含 `expected_state_version`、`external_event_id`、`state_ops` 与强制证据摘录 `memory.evidence_excerpt`）。

---

## 开启自动同步

将 [自动同步规则](examples/auto-sync/AGENTS.md) 合并到项目规则中，确认客户端已绑定目标工作流，并只授予任务需要的权限。支持 Antigravity 生命周期钩子的客户端还可安装 [提醒钩子](examples/auto-sync/hooks.json)。详见 [快速上手](docs/quickstart-5min.md#开启自动同步)。

V1.8 服务会在 MCP 初始化时下发同步建议。客户端是否自动调用工具由宿主和用户授权决定。没有增量字段时，仍可读取现有状态。

---

## 文档与品牌资产目录

- **5 分钟快速上手指南（新手必读）**：[docs/quickstart-5min.md](docs/quickstart-5min.md)
- **产品与技术白皮书（V2.0 · 基线架构版）**：[docs/whitepaper-overview.md](docs/whitepaper-overview.md)
- **全量产品与技术全景介绍（V1.3.1）**：[docs/complete-overview.md](docs/complete-overview.md)
- **记忆可置信与可溯源深度解析**：[docs/memory-trust-and-traceability.md](docs/memory-trust-and-traceability.md)
- **产品功能白皮书**：[docs/whitepaper-functional.md](docs/whitepaper-functional.md)
- **安全与数据治理白皮书**：[docs/whitepaper-security.md](docs/whitepaper-security.md)
- **工程实战复盘（六端协同跨云迁移）**：[docs/blog-six-agents-migration.md](docs/blog-six-agents-migration.md)
- **官方品牌资产（Logo SVG 与色板规范）**：[brand/BRAND-GUIDELINES.md](brand/BRAND-GUIDELINES.md)
- **变更日志**：[CHANGELOG.md](CHANGELOG.md) ｜ **安全披露边界**：[SECURITY.md](SECURITY.md)

---

## 安全架构

Fabulabot 坚持**确定性规则优先，不把权限与一致性外包给大模型**，实施五层纵深防御：
- 边缘网关精确白名单路由与查询参数脱敏日志
- OAuth 2.1（强制 PKCE S256、RFC 8707/9207 绑定、刷新令牌重放整链自动熔断）
- 管理控制面与协议面物理隔离 + 操作系统内核级进程沙箱
- User / Workspace / Agent 三元身份解耦 + Authorization Epoch（授权纪元防幽灵会话）
- PostgreSQL 18 多 Schema、19 个细粒度无登录职能角色、120+ 列级最小权限 ACL 与函数源码防漂移守卫

详见 [安全白皮书](docs/whitepaper-security.md)。

---

## 当前阶段与免费早期体验

Fabulabot 目前处于 **Early Access (V2.0)** 阶段。**前 3 个月全面向真实场景用户免费开放，优先打磨产品与收集反馈：**

- **个人种子体验版（¥0 免费）**：凭一次性邀请码自助开通账号，连接 ChatGPT / Codex / IDE 等多端 AI 工具，体验冲突防线、混合检索与写时语义自动替代。
- **团队 & 钉钉共创试点（前 3 个月免费 · 限 10 支团队）**：多用户独立账号与隔离空间、钉钉机器人问答接入（非技术同事直接查决策出处）、1v1 接入陪跑与专属反馈通道。
- **后续产品形态规划**：在完成早期共创与合规准备后，平滑演进至 **Personal / Pro / Team / Enterprise / Developer Platform** 体系。

> **安全与合规透明说明**：T1–T8 为上线前执行的**内部越权隔离测试**。在完成正式第三方安全审计前，我们不会宣称已获得 SOC 2 / ISO 27001 等第三方安全合规认证。

> **仓库与许可说明**：本公开仓库包含 Fabulabot 的公开技术文档、快速上手指南、官方品牌 SVG 资产、协议参考、客户端接入示例与社区问题追踪。Fabulabot 云托管服务端引擎、管理工作台与数据库内核为闭源商业软件（All Rights Reserved）。

---

## 反馈与社区

- 发现文档或接入问题？请提交 [Bug Report](.github/ISSUE_TEMPLATE/bug_report.md)
- 有新的客户端适配或功能建议？欢迎提交 [Feature Request](.github/ISSUE_TEMPLATE/feature_request.md)
- 安全漏洞报告请查阅 [SECURITY.md](SECURITY.md)
