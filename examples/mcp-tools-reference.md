# Fabulabot MCP Tools Reference (V1.3.1)

Fabulabot exposes **5 orthogonal Streamable HTTP MCP tools** (compatible with MCP protocol versions `2024-11-05` through `2025-11-25`) and supports URL-bound default routing (`?workspace_id=...&workflow_id=...`).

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
- **Returns**: `{ id, current_state, state_version, updated_at, state_budget }` — standard starting point before reading context or submitting updates.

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
