# Fabulabot 安全白皮书

**多智能体共享上下文基础设施的纵深防御架构与数据治理规范**  
*Fabulabot Security & Data Governance Whitepaper*

- **文档版本**：V1.0（Public Edition）
- **发布时间**：2026 年 12 月
- **安全治理原则**：默认零信任 · 内核级最小权限 · 宣称与实证严格对齐

---

## 1. 安全设计哲学与多 Agent 威胁模型

### 1.1 为什么多 Agent 共享上下文需要更高标准的安全底座？

当个人开发者与工程团队将核心架构决策、迁移状态、业务流程与长期经验托管在跨平台上下文底座上，并允许多个外部 AI 客户端（网页大模型连接器、终端 CLI 工具、智能 IDE）读写时，系统面临着传统单端 Web 应用所未有的复合威胁：

| 威胁类别 | 风险场景描述 | Fabulabot 核心防御机制 |
| :--- | :--- | :--- |
| **T1 · 过度授权与代理越权继承** | 外部 AI 客户端直接共用人类账号全量凭据，导致某个只读辅助 Agent 获得删除密钥、修改成员或篡改全局状态的特权。 | **User / Workspace / Agent 三元身份解耦** + 显式 Agent 授权绑定 + 细粒度最小权限域（Scopes）。 |
| **T2 · 成员变动后的“幽灵会话复活”** | 成员被移出空间后若再次被邀请加入，其被移除前的历史残留会话因仅检查“当前成员身份”而重新恢复访问权。 | **Authorization Epoch（授权纪元绑定）**：成员或角色每次变更即推进纪元，旧纪元会话与授权外键自动失效。 |
| **T3 · 令牌窃取、重放与授权混淆** | OAuth 授权码被拦截、刷新令牌遭重放、恶意客户端利用动态注册发起服务端请求伪造（SSRF）或日志泄露敏感参数。 | **强制 PKCE S256 + RFC 8707/9207 绑定 + 零出站 DCR + 刷新令牌重放整链自动熔断 + 边缘日志剥离 Query String**。 |
| **T4 · 多 Agent 并发状态投毒与覆盖** | 持有过期上下文的 Agent 静默覆盖最新业务门禁状态，或写入毫无依据的幻觉结论污染团队长期记忆。 | **显式 `state_ops` + 乐观并发锁（`expected_state_version`）+ 幂等事件键 + 强制 `evidence_excerpt` 校验**。 |
| **T5 · 单点突破后的横向跨租户越权** | 应用层代码缺陷或配置疏漏导致攻击者绕过应用逻辑直探管理接口或跨空间读取其他租户数据。 | **管理面与协议面物理隔离 + Systemd 内核级无出站进程沙箱 + PostgreSQL 18 19 个 `gate_*` 无登录角色与列级 ACL**。 |

### 1.2 六大核心安全工程准则

1. **安全不外包给概率模型**：所有身份核验、租户隔离、权限裁决与版本冲突控制均由确定性代码与数据库内核强制执行，绝不依赖大语言模型提示词充当安全边界。
2. **控制面与数据协议面严格分离**：人类管理控制面与面向公网 AI 客户端的协议网关在进程、监听端口与网络路由层完全物理隔离。
3. **安全边界下沉至数据库内核**：不将 Node.js 应用层视为唯一防线，在 PostgreSQL 18 内核层实施多 Schema 分离、专用无登录职能角色、受控 `SECURITY DEFINER` RPC 与精确到列级的最小权限（零 `PUBLIC` 暴露）。
4. **全生命周期零明文凭据落盘**：密码、会话 Cookie、API Key、OAuth 授权码、访问令牌与刷新令牌在数据库中均无明文存储。
5. **变更必预检、升级必防漂移、操作必可逆**：所有数据库演进内置 TLS 连接强断言、核心安全函数源码哈希漂移校验与无损回滚路径。
6. **工程诚实与宣称透明（Claim-Verification Alignment）**：如实披露已落地的安全控制措施与尚在推进的验证矩阵，在取得完整审计实证前绝不夸大安全合规认证结论。

---

## 2. 五层纵深防御总体架构（Defense-in-Depth）

Fabulabot 构建了从公网边缘网关、应用协议校验、操作系统进程沙箱、传输加密到数据库内核权限的五层纵深防御体系：

```mermaid
flowchart TB
    subgraph L1["第一层：边缘网络与反向代理防护层（Edge & Transport Boundary）"]
        E1["TLS 1.2/1.3 强加密 · HSTS · 精确路径白名单路由（默认 404 拒绝未知路径）"]
        E2["接口分级限流（DCR / OAuth / MCP 独立速率池） · 剥离 Query String 的脱敏访问日志"]
    end

    subgraph L2["第二层：双平面隔离与协议鉴权层（Plane Separation & OAuth 2.1 / MCP Guard）"]
        P1["协议网关面：OAuth 2.1 (强制 PKCE S256 / RFC 8707 / __Host- 一次性授权会话 / 重放整链熔断)"]
        P2["管理控制面：仅绑定 127.0.0.1 本地回环 · 严格 Origin / Sec-Fetch-Site 同源校验 · scrypt 内存硬认证"]
    end

    subgraph L3["第三层：操作系统与主机进程沙箱层（OS & Systemd Cgroup Hardening）"]
        S1["DynamicUser 无特权运行 · ProtectSystem=strict · 零 Linux Capabilities · LimitCORE=0 禁转储"]
        S2["内核级网络封锁（IPAddressDeny=any / IPAddressAllow=localhost） · LoadCredential 进程外机密注入"]
    end

    subgraph L4["第四层：身份解耦与授权纪元治理层（Identity & Authorization Epoch）"]
        I1["User / Workspace / Agent 三元解耦 · 授权连接与 API Key 显式绑定已知 Agent 身份"]
        I2["Authorization Epoch 会话纪元外键联动 · 成员变动即时废止历史残留会话与关联授权"]
    end

    subgraph L5["第五层：PostgreSQL 18 数据库内核与密码学迁移底座（Database Kernel Defense）"]
        D1["私网 VPC 隔离（禁公网端点） · 全链路 TLS 1.3 (sslmode=verify-full 根证书链与主机名双向校验)"]
        D2["6 大受控 Schema · 19 个 NOLOGIN/NOBYPASSRLS gate_* 职能角色 · 120+ 列级最小 ACL · 函数源码哈希防漂移"]
        D3["Generation 代际围栏（Import Fence） + Batch Ledger 批次 SHA-256 账本对账"]
    end

    L1 --> L2 --> L3 --> L4 --> L5
```

---

## 3. 身份架构、密码学基线与授权纪元治理

### 3.1 User / Workspace / Agent 三元身份解耦

Fabulabot 在数据模型底层彻底拆解了“人类管理者”与“外部 AI 代理”的权限耦合：

- **管理特权严格锁定人类会话**：创建/撤销 API Key、管理空间成员、查看与吊销外部连接等高敏控制接口，在网关与数据库 RPC 双层强制断言调用主体必须为有效的管理员交互式 `session`，任何持 API Key 或 OAuth 令牌的 Agent 调用管理路由均直接被拦截（返回 `403 Forbidden`）。
- **外部凭据显式绑定 Agent 实体**：通过专用授权关联表将每一条 OAuth 2.1 授权链与 API Key 显式映射至空间内已注册的特定逻辑 Agent 实例。外部 Agent 仅能在授予的最小 Scope（`context:read`、`events:write`、`memories:write`）内执行工作流上下文操作。

### 3.2 密码学认证与零明文凭据存储

| 凭据类型 | 生成与传输机制 | 持久化存储形态 | 安全防护特性 |
| :--- | :--- | :--- | :--- |
| **管理员口令** | 仅允许同源 JSON POST（≤ 2 KiB）提交 | **`scrypt` 内存硬派生摘要**（`N=131072, r=8, p=1`, `64 Bytes` 输出, `256 MiB` 内存开销）+ 独立随机盐 | 使用 `crypto.timingSafeEqual` 恒定时间比对防时序侧信道；内置单实例并发互斥锁与每分钟 5 次滑动窗口防暴力破解。 |
| **管理端会话** | 256-bit CSPRNG 随机生成；`HttpOnly; SameSite=Strict; Path=/api; Max-Age=28800` (8h) | 仅存储单向 `SHA-256` 哈希摘要 | 登出时服务端与客户端 Cookie 同步销毁；严防跨站请求伪造（CSRF）与脚本窃取。 |
| **API 访问密钥** | 256-bit CSPRNG 随机生成 | 仅存储前 12 位识别前缀 + `SHA-256` 哈希摘要 | 明文密钥仅在创建响应中单次返回，数据库与后续查询接口永不暴露密钥哈希或原文。 |
| **OAuth 授权码与令牌** | 256-bit CSPRNG Base64URL 随机生成 | 授权码、Access Token（1h 有效期）与 Refresh Token 均仅存储 `SHA-256` 摘要 | 授权码严格一次性兑换并绑定 PKCE 摘要；令牌请求禁止在 URL 查询参数中传递凭据。 |

### 3.3 授权纪元（Authorization Epoch）：根治“幽灵会话复活”

针对多租户协作中“成员被移除后重新加入空间，旧会话因仅校验当前成员表状态而恢复越权访问”的深层架构隐患，Fabulabot 在内核层实现了 **`Authorization Epoch`（授权纪元）** 机制：

- 系统为每个空间内的授权主体维护独立单调递增的授权主体与纪元记录；
- 所有活跃会话与 OAuth Agent 授权记录均通过数据库复合外键强绑定至签发时刻的 `(generation_id, workspace_id, user_id, authorization_epoch)`；
- 一旦成员被移出空间或发生关键角色变更，其授权纪元即时推进，此前纪元下签发的一切历史会话与外部 Agent 授权自动失去有效性，即便该成员日后重新加入空间，旧凭据亦无法“复活”。

---

## 4. OAuth 2.1 与远程 MCP 协议安全控制

### 4.1 零 SSRF 攻击面的受控动态客户端注册（DCR）
为兼容云端大模型平台与本地 CLI 工具的自动化接入，Fabulabot 提供符合规范的 `/oauth/register` 端点，并做了严格的安全收窄：
- **零外部 URL 抓取**：仅支持无密钥公共客户端（`token_endpoint_auth_method: "none"`），显式拒绝包含 `jwks_uri` 或 `client_secret` 的注册请求，服务端**绝不向客户端提交的任何外部 URL 发起网络请求**，从根源消灭 DCR 场景常见的 SSRF 攻击面。
- **严格的回调地址白名单（Redirect URI Policy）**：
  - 云端连接器回调必须精确匹配受信任的 HTTPS 平台回调白名单（禁止携带用户名密码、Fragment 锚点或额外 Query 参数）；
  - 本地 CLI 回调遵循 RFC 8252 规范，仅在显式启用本地回环支持时允许严格匹配 `http://127.0.0.1(:port)/callback` 正则格式（并在授权确认页醒目提示*“本机应用（身份未验证）”*，防范钓鱼诱导）。
- **双重速率限制**：网关层与应用内存层双重限流，阻断恶意批量注册泛洪。

### 4.2 强制 PKCE、受众绑定与防混淆攻击
- **强制 PKCE（S256）**：拒绝 `plain` 模式及一切无 `code_challenge` 的授权请求，兑换令牌时严格校验 `43~128` 位 `code_verifier` 的 SHA-256 Base64URL 摘要。
- **RFC 8707 资源指示符精确绑定**：`/oauth/authorize` 与 `/oauth/token` 均强制校验 `resource` 参数精确等于当前 MCP 受保护资源 URI，防止令牌在不同资源服务间被跨界滥用。
- **RFC 9207 签发者标识防混淆**：授权重定向响应强制携带 `iss` 参数并声明 `authorization_response_iss_parameter_supported: true`，协助多连接器客户端防御授权服务器混淆攻击（Mix-up Attack）。

### 4.3 硬化交互式授权确认页（Hardened Consent Flow）
- **一次性 `__Host-` 前缀安全 Cookie**：授权流程使用浏览器最高安全等级的 `__Host-` 前缀安全 Cookie（强制 `Secure; HttpOnly; Path=/; SameSite=Strict; Max-Age=300` 5 分钟自动过期），服务端会话表仅存其 SHA-256 键，且**表单一经提交立即从内存中单次销毁**；内存挂起会话上限锁定为 500 个以防内存耗尽攻击。
- **反点击劫持与反 XSS 锁定**：授权页响应强制注入极严苛的 `Content-Security-Policy`（`default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'`），彻底禁止任何外部脚本加载、禁止被任何第三方页面通过 `<iframe/>` 嵌套诱导点击，并配合一次性隐藏 `csrf` 令牌与 `Origin` 强校验。
- **权限域层级依赖校验**：强制包含基础 `context:read`；若请求勾选 `memories:write` 而未同时授予 `events:write`，服务端直接判定非法请求并中止签发，确保记忆沉淀始终挂靠在可审计事件之上。

### 4.4 刷新令牌轮换与重放攻击整链自动熔断（Replay Detection）
- 每次调用 `refresh_token` 换取新凭据时，系统自动签发全新的访问令牌与刷新令牌，并将原刷新令牌标记为已轮换；
- **重放攻击熔断机制**：一旦数据库内核检测到某个**已被轮换或已被撤销的旧 Refresh Token 被再次提交**，系统立即判定发生凭据泄漏或重放攻击，**在单事务内自动吊销该 `grant_id` 授权记录及其名下全部活跃令牌**，迫使客户端重新经过人类所有者显式登录授权。

### 4.5 MCP JSON-RPC 输入净化与边界校验
- **严格载荷防御**：请求体上限锁定 `1 MiB`（OAuth 表单上限 `16 KiB`），超过立即返回 `413 Payload Too Large`；启用 `TextDecoder('utf-8', { fatal: true })` 阻断畸形字节序列；拒绝重复 URL 参数污染。
- **数值安全校验**：事件写入载荷递归校验所有整数满足 IEEE-754 `Number.isSafeInteger` 且浮点数有限，防止跨语言 JSON 解析精度溢出导致版本号异常。
- **路由参数防篡改**：当连接 URL 已预绑定 `workspace_id` 或 `workflow_id` 时，若工具调用参数显式传入了不一致的 UUID，网关直接以 `400 Invalid Request` 拒绝，防止提示词注入诱导跨流越权读写。

---

## 5. 网络平面隔离、边缘脱敏与操作系统进程沙箱

### 5.1 管理控制面与公网协议面物理隔离
- **管理控制面零公网暴露**：管理后台服务仅监听主机本地回环地址（`127.0.0.1`），不绑定公网网卡，日常运维通过加密 SSH 隧道访问，并在应用层强制校验 `Host`、`Origin` 与 `Sec-Fetch-Site: same-origin`。
- **反向代理精确白名单暴露**：公网 HTTPS 反向代理仅精确转发 OAuth 发现端点（`/.well-known/oauth-*`）、OAuth 授权端点（`/oauth/{register,authorize,decision,token,revoke}`）与标准 MCP 端点（`/api/mcp`）；其余一切路径（包括内部健康探针 `/healthz`、管理 API、内部 RPC 服务）一律在边缘直接返回 `404`。
- **边缘脱敏访问日志（Redacted Access Logging）**：反向代理定制专用脱敏日志格式，**仅记录请求方法与纯路径 `$uri`，主动剥离 `$args`（URL Query String）与 `Authorization` 请求头**，从根源防止 OAuth `code`、`state` 或预绑定工作流参数落入磁盘日志文件。

### 5.2 Linux Systemd 内核级进程沙箱加固
对外协议网运行在经过深度裁剪的 Systemd 安全沙箱中，即便应用层遭遇未知漏洞，攻击者亦被锁死在极小边界内：
- **零特权与文件系统只读隔离**：启用 `DynamicUser=yes`、`NoNewPrivileges=yes`、`ProtectSystem=strict`、`ProtectHome=yes`、`PrivateTmp=yes`、`PrivateDevices=yes`，清空全部内核特权能力（`CapabilityBoundingSet=`），设置 `UMask=0077` 与 `LimitCORE=0`（禁止生成核心内存转储文件，防止内存态令牌外泄）。
- **内核级网络封锁**：配置 `IPAddressDeny=any` 与 `IPAddressAllow=localhost`——服务进程在操作系统内核网络栈层面**仅被允许与本机回环通信，彻底丧失向互联网任意外部 IP 发起反向 Shell 或数据外传连接的能力**。
- **进程外机密注入（`LoadCredential`）**：内部 RPC 签名密钥、管理员验证盐值与能力令牌均通过 Systemd `LoadCredential` 安全挂载至受保护凭据目录按需读取，**绝不写入环境变量**，消除通过环境变量转储泄密的隐患。

---

## 6. PostgreSQL 18 数据库内核级安全底座

### 6.1 私网隔离与全链路强制 TLS 1.3 双向校验
- 数据库实例部署于隔离 VPC 私网内，**禁用公网访问端点**，白名单精确收敛至计算节点私网地址。
- 应用与数据库间强制启用 **TLS 1.3**（如 `TLS_AES_256_GCM_SHA384`）并配置 `sslmode=verify-full`，完整校验云厂商根证书链与服务端主机名；所有生产数据库升级脚本首行均内置 `pg_stat_ssl` 实时连接断言，非加密连接直接抛出 `TLS_REQUIRED` 中止事务。

### 6.2 多 Schema 分离与 19 个 `gate_*` 无登录职能角色
数据库摒弃传统的“单一高权限应用账号直连业务表”模式，划分为 6 个受控 Schema，并构建了 **19 个专用内部职能角色（`gate_*` Roles）**：

- **全员零超管与无直连属性**：全部 19 个职能角色均强制设定 `NOLOGIN`、`NOSUPERUSER`、`NOCREATEDB`、`NOCREATEROLE`、`NOBYPASSRLS`；关键鉴权、读取、审计与摘要校验角色（涵盖鉴权、只读、审计与摘要校验等核心角色）显式配置 `NOINHERIT`，严防隐式权限叠加。
- **职责严格分立**：存储所有者、OAuth 授权操作者、只读鉴权者、审计记录者、运行时状态追加者各司其职。

### 6.3 受控 `SECURITY DEFINER` RPC、列级最小 ACL 与函数防漂移校验
- **零 `PUBLIC` 暴露与列级精确授权**：显式执行 `REVOKE ALL ... FROM PUBLIC`，配置超过 100 项表级与 120 项**列级（Column-Level）精确 `GRANT`**。例如，OAuth 职能角色对授权关联表仅拥有 `SELECT, INSERT` 及**单列 `UPDATE(revoked_at)`** 权限——在数据库内核层面，该角色即使被滥用也无法篡改既有授权记录绑定的用户、空间或权限范围，只能执行吊销操作。
- **固定 `search_path` 防劫持**：全部 `SECURITY DEFINER` 受控函数均强制锁定 `SET search_path = pg_catalog, pg_temp`，彻底免疫 PostgreSQL 对象同名劫持攻击。
- **核心安全函数源码 SHA-256 漂移守卫（Function Drift Guard）**：在执行增量架构升级时，数据库事务自动计算 `pg_proc` 系统表中核心鉴权、令牌兑换、审计记录与状态写入函数的源码 `SHA-256` 摘要及所有者归属；若与冻结基线存在哪怕一个字符的未授权偏差，立即抛出 `FUNCTION_DRIFT` 异常并回滚整个升级事务。

---

## 7. 数据完整性、密码学可对账迁移与回滚机制

- **零明文加密逻辑导出**：在跨环境数据导出场景中，导出工具仅使用 `context:read` 只读凭据，采用前后全局计数夹逼校验确保导出窗口稳定性，并直接在内存中封装为 **`AES-256-GCM`** 认证加密归档，杜绝明文数据集落盘。
- **Generation 代际围栏与批次哈希账本（Batch Ledger）**：数据导入与架构切换采用不可变 `Generation` 代际机制——写入前必须验证 32 字节加密写入围栏令牌（`Import Fence`），并逐表核对预注册的精确行数契约与载荷 `SHA-256` 哈希收据；在全部只读对账完成前，活跃代际指针（`active_generation`）保持冻结不切流，确保任何异常均可无损废弃候选代际。
- **无损软回滚设计**：生产变更均配套经实测验证的只读预检脚本（`READ ONLY` + `ROLLBACK`）、锁超时保护（`lock_timeout` / `statement_timeout`）、事务级咨询锁（`pg_advisory_xact_lock`）以及保留审计历史的无损软回滚脚本。

---

## 8. 安全验证治理与透明声明（Security Assurance & Transparency）

Fabulabot 坚持以**可复核的工程实证**而非营销辞令作为安全沟通的唯一标准：

> [!IMPORTANT]
> **安全状态透明披露**
> 1. **当前已落地的架构控制**：本文档第 2 至第 7 章所述之双平面隔离、OAuth 2.1（PKCE S256 / DCR 防 SSRF / `__Host-` 授权保护 / 刷新令牌重放整链熔断）、`scrypt` 认证与全凭据 SHA-256 哈希存储、授权纪元绑定、Systemd 内核级进程沙箱、PostgreSQL 18 19 角色与列级 ACL 底座、全链路 TLS 1.3 `verify-full` 以及函数源码漂移守卫，均已在当前生产就绪代码与数据库冻结架构中实际构建落地。
> 2. **正在推进的 Pre-GA 专项验证任务**：在面向公众全面正式开放（GA）前，团队正按既定发布门禁推进大规模确定性与高并发边界验证矩阵（涵盖跨租户横向越权穷举、并发角色变更锁序、请求至数据库事务精确关联审计）以及自动化异地备份恢复实测演练（确立并实测 RPO / RTO 指标）。
> 3. **合规声明边界**：截至本文档发布之日，Fabulabot 正处于 Early Access / Pre-GA 阶段，**尚未进行亦不宣称已获得第三方商业安全合规认证（如 SOC 2 或 ISO/IEC 27001）**。每完成一项专项安全测试与灾备演练，我们将基于真实通过证据持续更新本白皮书。

---

*© 2026 Fabulabot · Security & Data Governance Whitepaper V1.0*
