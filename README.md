<p align="left">
  <img src="brand/fabulabot-lockup-light.svg" alt="Fabulabot" width="280" />
</p>

**面向长周期 AI Agent 的共享记忆、状态与上下文基础设施**  
*Universal AI Memory, State & Workflow Infrastructure*

> 让不同的 AI 拥有不同的智能，却能够共享同一个可信的认知世界。

[![Status](https://img.shields.io/badge/Stage-Early%20Access%20(V1.3.1)-blue)](#当前阶段与商业化说明)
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
- **Token 压缩与标准协议**：原生支持远程 **Streamable HTTP MCP**（默认 `summary` 视图最高节省 **98%+** 上下文 Token）、**OAuth 2.1（DCR + PKCE S256）**、Agent 独立身份绑定与 PostgreSQL 18 内核级多租户隔离。

---

## 五大正交 MCP 工具

Fabulabot 将上下文交互收敛为 5 个职责清晰的标准 MCP 工具，并支持 URL 预绑定默认工作流（零参数路由）：

| 工具名称 | 类型 | 作用域 | 核心用途 |
| :--- | :--- | :--- | :--- |
| `nebula_list_workflows` | 只读 | Workspace | 列出当前空间内可访问工作流摘要与最新 `state_version` |
| `nebula_search_workspace` | 只读 | Workspace | 跨工作流紧凑搜索（默认仅召回 `active` 记忆，支持 `include_inactive`） |
| `nebula_get_state` | 只读 | Workflow | 读取目标工作流结构化状态（默认 `view=summary` 省 Token，支持 `keys`/`paths`/`full`） |
| `nebula_search_context` | 只读 | Workflow | 联合检索 State、带证据 Memories 与 Events，返回审计 `query_log_id` |
| `nebula_append_event` | 写入 | Workflow | 原子追加事件、真假撞车判定（无感合入 / 提案箱 + Diff）、强制逐字证据校验 |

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

## 文档与品牌资产目录

- **产品与技术白皮书（V2.0 · 最新全量版）**：[docs/whitepaper-overview.md](docs/whitepaper-overview.md)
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

## 当前阶段与商业化说明

Fabulabot 目前处于 **Early Access (V1.3.1)** 阶段，提供以下产品形态演进：
- **Personal / Pro**：面向独立开发者与重度多 AI 工具用户的跨端共享记忆与状态同步
- **Team**：多成员共享 Workspace、角色分级与人机混合交接工作流
- **Enterprise**：组织级上下文治理、全量审计、高标准灾备与专属部署支持
- **Developer Platform**：标准 RESTful API、远程 MCP 基础设施与多语言 SDK

> **仓库与许可说明**：本公开仓库包含 Fabulabot 的公开技术文档、官方品牌 SVG 资产、协议参考、客户端接入示例与社区问题追踪。Fabulabot 云托管服务端引擎、管理工作台与数据库内核为闭源商业软件（All Rights Reserved）。

---

## 反馈与社区

- 发现文档或接入问题？请提交 [Bug Report](.github/ISSUE_TEMPLATE/bug_report.md)
- 有新的客户端适配或功能建议？欢迎提交 [Feature Request](.github/ISSUE_TEMPLATE/feature_request.md)
- 安全漏洞报告请查阅 [SECURITY.md](SECURITY.md)
