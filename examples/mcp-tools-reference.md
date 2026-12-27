# Fabulabot MCP Tools Reference (V1.9)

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
