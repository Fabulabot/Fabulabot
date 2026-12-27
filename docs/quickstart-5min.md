<p align="left">
  <img src="../brand/fabulabot-lockup-light.svg" alt="Fabulabot" width="220" />
</p>

# Fabulabot 5 分钟快速上手指南（V1.7-B）

这份指南帮你在 **5 分钟内**完成从「拿到邀请码」到「第一次跨端接力 + 验证语义自动替代」的完整闭环。

> **上线提示**：`mcp.fabulabot.com` 公网入口将在阿里云 ICP 备案完成后（预计下周）正式开放。如果你已提前在种子群拿到预约资格，备案通过当天即可按以下步骤直接开通。

---

## 第 1 步：凭邀请码自助开通账号（1 分钟）

1. 打开 Fabulabot 控制台注册页（备案开闸后公布），输入你领到的一次性邀请码（如 `WX-XXXX` / `JK-XXXX` / `V2-XXXX`）。
2. 创建独立账号并登录，系统会为你准备个人隔离空间（Workspace）。
3. 新建你的第一个工作流（Workflow），例如 `my-first-project`，记下页面上显示的：
   - `workspace_id`
   - `workflow_id`
4. 在「Agent 治理与接入」页面创建一个最小权限 API Key（建议勾选 `context:read`、`events:write`、`memories:write`），**复制保存一次**（后台只存哈希，不保存明文）。

---

## 第 2 步：接入你的前 2 个 AI 客户端（2 分钟）

强烈建议**至少接 2 个不同客户端**（例如 ChatGPT + IDE，或 Codex + IDE），才能第一时间感受到「不再当复制粘贴工」的价值。

### 方式 A：IDE / CLI（Streamable HTTP MCP + API Key）

将以下配置粘贴到客户端的 MCP 配置文件中（替换三个 `<...>` 占位符）：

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

### 方式 B：ChatGPT 等云端连接器（OAuth 2.1）

1. 在客户端的自定义 MCP / Connector 设置中新建连接。
2. 填入远程 MCP 地址：
   ```text
   https://mcp.fabulabot.com/api/mcp?workspace_id=<YOUR_WORKSPACE_ID>&workflow_id=<DEFAULT_WORKFLOW_ID>
   ```
3. 自动拉起 OAuth 2.1 授权确认页（强制 PKCE `S256`）：
   - 选择要绑定的独立 Agent 身份；
   - 按需勾选最小权限范围（`context:read` / `events:write` / `memories:write`）；
   - 点击确认即可完成连接，无需暴露你的主账号密码。

---

## 第 3 步（团队强烈推荐）：绑定钉钉机器人（1 分钟）

如果你和团队在用钉钉办公，推荐顺手接入，让不写代码的同事也能随时查项目决策：

1. 在 Fabulabot 控制台「工作区设置 / 钉钉接入」中选择目标 Workspace 与默认工作流。
2. 按控制台提示将凭证配置到你的钉钉企业内部机器人。
3. 拉进项目群，直接发送：
   ```text
   @Fabulabot 我们上周定的数据库选型和发布门禁是什么？
   ```
4. 机器人会**只检索 `active` 有效记忆**作答，并标出引用出处；证据不足时会诚实回复 `insufficient_evidence`，绝不瞎编。

---

## 第 4 步：验证「Aha 时刻」的 3 步实操（1 分钟）

打开你的第一个 AI 客户端（客户端 A），依次试跑这 3 句话，亲眼验证 V1.7-B 的核心能力：

1. **写入一条旧结论**：
   > 「请调用 `nebula_append_event` 记一条项目决策：我们决定主数据库先用 MySQL，并附上逐字证据摘录。」
2. **换一种说法写入新结论（触发写时语义自动替代）**：
   > 「请调用 `nebula_append_event` 再记一条决策：线上库切换为 PostgreSQL 18，不再使用之前的 MySQL 方案。」
   - 回到控制台 `Memory / Evidence` 查看：高置信场景下，原来的 MySQL 记忆会自动变为 `superseded`（已被替代，指向 PostgreSQL 18）；如果系统觉得说法有歧义，会放进**「记忆冲突提案箱」**等你点一下拍板。
3. **切到第二个客户端（或钉钉群）核验**：
   > 「查一下我们当前主数据库用什么？并给出依据。」
   - 你会看到客户端 B / 钉钉直接回答 **PostgreSQL 18**，不会再被作废的 MySQL 旧方案带偏。

---

## 开启自动同步

1. 将 [AGENTS.md](../examples/auto-sync/AGENTS.md) 合并到 Codex 项目规则，或放入 Claude Code、Cursor、Antigravity 对应的项目规则区。先核对项目绑定的工作区和工作流。只读任务只需 `context:read`，写事件需 `events:write`，写长期记忆还需 `memories:write`。
2. 可选的 Antigravity 提醒需要 Python 3.9+。将 [hooks.json](../examples/auto-sync/hooks.json) 的顶层条目合并到插件配置，复制 [hooks/fabula_sync_guard.py](../examples/auto-sync/hooks/fabula_sync_guard.py) 至同级 `hooks/`。示例命令以插件根目录为工作目录，若宿主使用其他目录，请将命令改成带引号的本机绝对路径。重载插件。钩子只提醒一次，不持有凭据，也不会自行发送数据。仅在用户缓存目录保存按会话区分的提醒标记。
3. 用两个不同 Agent 验证。在 A 读一次状态，让 B 提交一条已授权的测试里程碑。A 再读应看到变化，再次读取应清零。纯搜索管道不应触发停止提醒。遇到 `conflict=true` 时向用户展示提案和差异，等待控制台审批。

启用 V1.8 后，`nebula_get_state` 默认返回增量。传 `since_version` 可指定历史起点，传 `include_delta=false` 可跳过查询且不移动游标。搜索中的 `delta_hint` 不移动游标。共享同一 Agent 身份的客户端也共享游标。若摘要被裁剪，请按路径读取状态或搜索相关事件。旧服务请省略新参数。

### 可选体验 · V2.0 实时感知与主动通知

先查看 MCP 握手返回的 `capabilities.resources.subscribe`。已支持时，把 `workspace_id` 绑定到 MCP 地址，沿用已授权的 Key 或 OAuth。用 `resources/list` 找到工作流的 `awareness` 地址，再调用 `resources/read`。读取不会推进增量游标。

例如，负责发布的 Agent 可关注 `release.phase` 和 `gate_status`。在支持 Streamable HTTP 的客户端保留握手返回的会话头，连接 GET 事件流并调用 `resources/subscribe`。收到更新提示后重新读取资源。断线后重新握手、订阅并读取。订阅示例见 [MCP 工具与资源参考](../examples/mcp-tools-reference.md#awareness-resources-v20)。

工作区所有者或管理员可在工作流页面打开「感知与通知」。先确认运维已绑定目标群，填写关注路径并保存，再按需要发送一条测试。测试会向实际目标群发消息，计入每群每分钟 3 条的上限。「已入队」表示后台已接收请求，可点击「刷新记录」查看投递结果。留空路径时只播报冲突和提案。机器人凭据由服务端管理，请勿粘贴到工作流或对话里。

## 第 5 步：常见问题排查

- **提示 `evidence_excerpt` 校验失败？**  
  Fabulabot 内核强制执行逐字证据锚定（`strpos(summary, excerpt) > 0`）。告诉 AI：「请保证 `evidence_excerpt` 是 `summary` 中的连续原话」。
- **写入返回 `409 Conflict` / `isError: true`（提示提案已进入待审箱）？**  
  这是**冲突防线 V1.2** 在保护你：当两个 AI 改到同一字段，或触碰了你设定的红线锁（`protected_paths`）时，主 `State` 不会被静默覆盖。去控制台该工作流的「冲突防线」对比新旧 Diff，点「批准并合入」或「驳回」即可。
- **想找回被替代的旧决策？**  
  旧记忆永远不会被物理删除。在后台筛选 `superseded` 即可查看，或检索时显式传 `include_inactive: true`。
- **想给重要状态加锁防止 AI 乱改？**  
  进入工作流的 `当前 State` 标签页，点右上角「红线锁」即可把 `gate_status`、`next_action` 等字段锁住。

---

## 需要帮忙或申请团队共创陪跑？

- **种子用户反馈群**：`[在此填入微信群二维码或链接]`
- **提交问题 / 建议**：[GitHub Issues](https://github.com/Fabulabot/fabulabot/issues)
- **透明说明**：T1–T8 为上线前内部越权隔离测试。在完成第三方审计前，我们不宣称已获得 SOC 2 / ISO 27001 等第三方安全合规认证。
