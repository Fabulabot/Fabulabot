# Fabulabot MCP Tools Reference

Fabulabot exposes **5 orthogonal Streamable HTTP MCP tools** (compatible with MCP protocol versions `2024-11-05` through `2025-11-25`) and supports URL-bound default routing (`?workspace_id=...&workflow_id=...`).

## 1. `nebula_list_workflows` (`readOnlyHint: true`)
- **Scope**: Workspace
- **Required Params**: None (uses URL-bound `workspace_id` by default)
- **Returns**: `{ workflows: [...], count }` — metadata, external semantic ID, status, and latest `state_version` for each accessible workflow.

## 2. `nebula_search_workspace` (`readOnlyHint: true`)
- **Scope**: Workspace
- **Params**: `query` (required), `limit` (optional, `1..50`)
- **Returns**: `{ query, total_hits, hits, workflows_scanned }` — compact cross-workflow search snippets with target `workflow_id` to avoid loading full states into the context window.

## 3. `nebula_get_state` (`readOnlyHint: true`)
- **Scope**: Workflow
- **Required Params**: None (uses URL-bound `workflow_id` by default, or pass explicit `workflow_id`)
- **Returns**: `{ id, current_state, state_version, updated_at }` — standard starting point before reading context or submitting optimistic-locked updates.

## 4. `nebula_search_context` (`readOnlyHint: true`)
- **Scope**: Workflow
- **Params**: `query` (required), optional `workflow_id`
- **Returns**: `{ state, state_version, memories, events, query_log_id }` — deep unified search across State, Evidence-backed Memories, and Events with an auditable `query_log_id`.

## 5. `nebula_append_event` (`readOnlyHint: false`)
- **Scope**: Workflow
- **Params**:
  - `event_type` (required): semantic event type (e.g., `handoff.completed`)
  - `actor_name` (required): acting user or agent name
  - `platform` (required): source client platform (e.g., `Antigravity`, `Codex-CLI`, `ChatGPT`)
  - `summary` (required): human-readable summary of the event
  - `external_event_id` (required): client-generated idempotency key
  - `expected_state_version` (required): optimistic lock version; mismatches return `409 Conflict`
  - `state_ops` (optional): explicit atomic state operations
  - `memory` (optional): structured memory object requiring `attribute_key`, `value_text`, and mandatory `evidence_excerpt`
- **Returns**: Updated `state_version` and commit receipt.
