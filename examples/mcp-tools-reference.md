# Fabulabot MCP Tools Reference (V1.9 + V2.0 candidate)

V1.9 adds a sixth Streamable HTTP MCP tool, `nebula_presence`, to the five V1.8 tools (compatible with MCP protocol versions `2024-11-05` through `2025-11-25`) and supports URL-bound default routing (`?workspace_id=...&workflow_id=...`).

## 1. `nebula_list_workflows` (`readOnlyHint: true`)
- **Scope**: Workspace
- **Required Params**: None (uses URL-bound `workspace_id` by default)
- **Returns**: `{ workflows: [...], count }` — metadata, external semantic ID, status, and latest `state_version` for each accessible workflow.

## 2. `nebula_search_workspace` (`readOnlyHint: true`)
- **Scope**: Workspace
- **Params**:
  - `query` (required): search keyword or phrase
  - `limit` (optional, `1..50`)
  - `include_inactive` (optional boolean, default `false`): only when `true`, includes `superseded` / `archived` / `revoked` memories for audit lookup
- **Returns**: `{ query, total_hits, hits, workflows_scanned }` — compact cross-workflow search snippets with target `workflow_id`.

## 3. `nebula_get_state` (`readOnlyHint: true`)
- **Scope**: Workflow
- **Params**:
  - `workflow_id` (optional if URL-bound)
  - `view` (optional): `summary` (default for MCP, saves 98%+ tokens on large workflows), `keys`, `paths`, or `full`
  - `paths` (optional array): select specific top-level/nested subtrees when `view=paths`
  - `max_tokens` (optional integer): token budget hint (default `2000` for `summary`)
  - `since_version` (optional nonnegative integer) requests a delta from a specific version.
  - `include_delta` (default `true`) controls delta lookup and cursor advancement.
  - `include_presence` (default `true` in V1.9) includes a compact roster independently of the delta. Set it to `false` to skip this lookup.
- **Returns** the existing state and budget fields, plus optional `delta` and `presence`. The roster includes `active_count`, `has_lease_overlap` and up to five agents ordered by latest heartbeat. When `truncated` is true, some agents or fields have been shortened or omitted to fit the estimated 120-token budget. A missing roster means availability is unknown. Reading state does not check you in.

## 4. `nebula_search_context` (`readOnlyHint: true`)
- **Scope**: Workflow
- **Params**:
  - `query` (required), optional `workflow_id`
  - `include_state` (optional, default `matched`), `limit_memories` (optional, default `5`), `limit_events` (optional, default `5`), `max_tokens` (optional, default `2000`)
  - `include_inactive` (optional boolean, default `false`): defaults to `active` memories only (excluding events whose sole evidence belongs to inactive memories)
- **Returns**: `{ state, state_version, memories, events, query_log_id }` — unified search with an auditable `query_log_id`.

## 5. `nebula_append_event` (`readOnlyHint: false`)
- **Scope**: Workflow
- **Params**:
  - `event_type` (required): semantic event type (e.g., `handoff.completed`)
  - `actor_name` (required): acting user or agent name (automatically overridden by bound Agent identity on OAuth/bound API Key calls)
  - `platform` (required): source client platform (automatically overridden when bound)
  - `summary` (required): human-readable summary of the event
  - `external_event_id` (required): client-generated idempotency key (verified via canonical JSON SHA-256)
  - `expected_state_version` (required): base state version
  - `state_ops` (optional): explicit atomic state operations (`set` / `unset` + `path`)
  - `memory` (optional): structured memory object requiring `attribute_key`, `value_text`, and mandatory `evidence_excerpt` (must be a verbatim substring of `summary`)
  - `return_state` (optional): `none` (default for MCP), `summary`, or `full`
- **Conflict Guard V1.2 Outcomes**:
  - **Committed (`resolution: "committed"`)**: Version matches and no redline/dispute lock hit; advances `state_version`.
  - **Auto-Merged (`resolution: "auto_merged"`)**: Concurrent `expected_state_version` is stale, **but** either `state_ops` is empty or edited paths do not overlap any intervening commits, pending disputes, or redline locks.
  - **Queued Proposal (`conflict: true`, HTTP `409` on REST / `isError: true` on MCP)**: Returns `proposal_id`, `conflict_reason` (`path_collision` / `disputed_path_locked` / `protected_path` / `version_gap_unverified`), `conflicting_paths`, and `intervening_changes` diff for human review in the Console.

## 6. `nebula_presence` (V1.9)

The tool advertises `readOnlyHint: false` and `idempotentHint: true`. Pass `workspace_id` and `workflow_id` unless already bound in the URL. With both IDs bound, an empty argument object checks in as working. Use this tool only when advertised by the server.

- `action` accepts `checkin` (default, also renews a lease) or `checkout`.
- `status` accepts `working` (default), `waiting_human` or `observing`.
- `focus_paths` is an optional array of up to 10 nonempty dotted paths, each at most 120 characters. Use complete segments such as `database.migration`. Empty segments and surrounding whitespace are rejected.
- `intent` is a short message visible to the workspace, up to 240 characters. Omit sensitive details.
- `ttl_seconds` accepts integers from 30 to 1800 and defaults to 300. Send the complete declaration again before expiry to renew. Omitted values revert to defaults.
- `actor_name` and `platform` are optional display labels for unbound credentials. Bound identities always use the server's name and platform.

With `context:read` alone, check in using `{"status":"observing","focus_paths":[]}` or check out. Working, waiting for human review and declaring any focus path require `events:write`. Checkout requires `context:read`.

With both IDs bound, a typical request uses these arguments.

```json
{
  "action": "checkin",
  "status": "working",
  "focus_paths": ["database.migration"],
  "intent": "Review the migration plan",
  "ttl_seconds": 300
}
```

Inspect `active_peers_count` and `overlapping_leases`. A peer on `database` overlaps `database.migration`. An overlap is advisory and leaves the existing conflict checks in force. Coordinate, narrow the scope or work elsewhere. Send `{"action":"checkout"}` when done. Presence operations do not advance State or create events.

## Awareness resources (V2.0)

The six tools above keep their existing names. Check `initialize.result.capabilities.resources.subscribe` before using the new methods. Use the [Streamable HTTP transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports) and the same authenticated endpoint for every request. Bind `?workspace_id=<uuid>` to the URL. Adding `&workflow_id=<uuid>` restricts discovery and reads to that workflow. For a client with an unbound URL, supply `params._meta.workspace_id` on every resource call. Keys and OAuth grants need `context:read`.

1. Initialize and keep the returned `Mcp-Session-Id` header. Send it with your bearer token and negotiated protocol version on subsequent requests.
2. POST `resources/list` with empty params. Select a returned URI of the form `fabulabot://workflow/{workflow_id}/awareness`.
3. Open GET on the same endpoint with `Accept: text/event-stream`. POST `resources/subscribe` with the URI. Optionally save your own perspective as part of the subscription.

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "resources/subscribe",
  "params": {
    "uri": "fabulabot://workflow/00000000-0000-4000-8000-000000000001/awareness",
    "_meta": {
      "fabulabot/attention": {
        "enabled": true,
        "perspective": "Release reviewer",
        "watch_paths": ["release.phase", "gate_status"]
      }
    }
  }
}
```

Replace the example URI with the discovered one. Send `resources/read` with `{"uri":"…"}` after subscribing and after each `notifications/resources/updated`. Parse `contents[0].text` as JSON. Its 400-byte UTF-8 budget covers a projected state, delta counts, presence and watch paths. Null supplemental fields mean unavailable. Values can be shortened or omitted. For full data use `nebula_get_state` with `view:"full"` and `include_delta:false`. Resource reads leave the cursor unchanged.

The perspective is a label. The server derives identity and permissions from the credential. Bound credentials for one Agent share preferences. Watch up to eight unique dot-separated paths using ASCII letters, digits, underscores or hyphens. Changes to the workflow can still trigger refreshes outside that projection. Omit the extension to keep existing preferences. Use `enabled:false` with an empty path list to clear the projection. An authenticated GET or POST to `/api/v1/workspaces/{wid}/workflows/{wfid}/subscriptions` on Admin reads or replaces the same preferences.

POST `resources/unsubscribe` with the URI to stop a live subscription. Stored preferences persist. On disconnect initialize again, resubscribe and reread. Notifications are coalesced hints with no replay. Back off on HTTP 429. Each process accepts up to 64 streams, four per credential and one per session. Each session can subscribe to eight workflows. Use a fresh session per independent client.
