# Changelog

All notable public milestones and documentation updates for Fabulabot will be documented in this file.

## [v2.0-early-access] - 2026-12-27

### Added
- **V2.0 — Shared Perception Space Phase 3 (Attention Lens, MCP Resources + SSE & DingTalk Active Notifications)**:
  - Added `phase3_runtime.attention_subscriptions` and `phase3_runtime.notification_deliveries` overlays plus 2 new controlled RPCs (`29 → 31 RPCs`) with soft rollback preserving table data
  - Added role-based `watch_paths` attention filtering (parent/child path matching, strict per-agent vs. admin-only channel permissions)
  - Added standard MCP Resources (`resources/list`, `resources/read`, `resources/subscribe`, `resources/unsubscribe`) exposing `fabulabot://workflow/{workflow_id}/awareness` (~67-token compact projection within a 400-byte budget)
  - Added Streamable HTTP `GET /api/mcp` SSE live push (`notifications/resources/updated` with 25s keepalive, per-process/credential/session connection limits, and HTTP 429 protection) across both Admin and OAuth planes
  - Added async non-blocking DingTalk active notification worker (conflict proposals, memory conflicts, and watched-path updates) with concurrent deduplication and per-group rate limiting (3/min)
  - Added Console **Perception & Notifications** panel (desktop & mobile verified) for managing `watch_paths`, toggles, test pushes, and delivery logs
- **Documentation**:
  - Updated `README.md`, `docs/quickstart-5min.md`, and `examples/mcp-tools-reference.md` to formal **V2.0**

## [v1.9-early-access] - 2026-12-27

### Added
- **V1.9 — Shared Perception Space Phase 2 (Presence & Soft Leases)**:
  - Added non-destructive `phase3_runtime.agent_presence` overlay with TTL auto-expiry (`30..1800s`, default `300s`) and zero `state_version` / event pollution
  - Added 6th MCP tool `nebula_presence` (`checkin` / `checkout`, `observing` / `working` / `waiting_human`, dotted `focus_paths` advisory soft leases with parent/child `overlapping_leases` warnings, and strict least-privilege scope enforcement)
  - Enhanced `nebula_get_state` with compact `presence` roster by default (`include_presence`, capped at 5 peers / ≤120 estimated tokens, graceful fallback)
  - Added `GET /api(/v1)/workspaces/:wid/workflows/:wfid/presence` and a live **Active Agent Presence Bar** in Console (desktop & mobile verified, XSS-safe, pauses polling when tab is hidden)
- **Documentation**:
  - Updated `examples/mcp-tools-reference.md` with `nebula_presence` and `include_presence`
  - Updated `examples/auto-sync/AGENTS.md` with soft-lease check-in, renewal, overlap coordination, and check-out rules

## [v1.8-early-access] - 2026-12-27

### Added
- **V1.8 — Shared Perception Space Phase 1**:
  - Added per-agent workflow perception cursors (`agent_cursors`) and incremental delta awareness on `nebula_get_state` (`delta`, optional `since_version` and `include_delta=false`)
  - Automatically advances the acting agent's cursor after successful `nebula_append_event` writes to avoid self-notifying unread changes, with graceful fallback if cursor queries fail
  - Added MCP `initialize.instructions` across both Admin and OAuth planes so connected clients receive built-in auto-read, auto-sync, and Conflict Guard guidelines without manual setup
- **Client Auto-Sync Kit (`examples/auto-sync/`)**:
  - Added ready-to-use client rules (`examples/auto-sync/AGENTS.md`) and optional Antigravity lifecycle fallback hooks (`examples/auto-sync/hooks.json` + `examples/auto-sync/hooks/fabula_sync_guard.py`)
  - Updated `README.md` and `docs/quickstart-5min.md` with auto-sync setup and verification instructions

## [v1.7-b-early-access] - 2026-12-26

### Added
- **V1.7-B — Write-Time Semantic Auto-Supersede**:
  - Evaluates newly written memories at write time using `qwen3.8-flash` to detect when a differently worded new decision overrides an older active memory
  - Automatically marks high-confidence superseded memories as `superseded` (preserving full history and one-click restore); routes uncertain conflicts to the **Memory Conflict Proposal Box** for human review
- **V1.7-A — Recency Half-Life Decay & Async Embeddings**:
  - Applies recency half-life decay re-ranking across web Console, CLI, IDE (MCP), and DingTalk retrieval so newer confirmed decisions rank above stale records
  - Moves embedding generation to background async processing so writes are never blocked by embedding latency
- **V1.6 — DingTalk Bot Integration**:
  - Enables non-technical teammates to `@` the DingTalk bot directly in group chats to query active project memories with cited references (honestly returning `insufficient_evidence` when evidence is lacking)
- **V1.5 — Multi-User Isolation & Invite-Code Onboarding**:
  - Adds independent multi-user accounts with database-enforced workspace isolation (verified via internal isolation tests T1–T8; not a third-party certification)
  - Adds one-time invite-code self-registration for Early Access users
- **V1.4 — Hybrid Retrieval & Deterministic Auto-Supersede**:
  - Adds `pgvector` semantic + keyword RRF hybrid retrieval (DashScope embedding with automatic keyword fallback on error or missing key)
  - Adds deterministic auto-supersede on matching `(subject_key, attribute_key)` inside the workflow lock transaction
- **Documentation**:
  - Added 5-minute onboarding guide (`docs/quickstart-5min.md`)
  - Aligned `README.md` with V1.7-B capabilities and the 3-month free Early Access / Team & DingTalk co-creation pilot

## [v1.3.1-early-access] - 2026-12-20

### Added
- **Conflict Guard V1.2**:
  - Path-level false vs. true collision detection (`extract_op_paths` / `paths_overlap`) supporting nested parent/child path overlaps
  - Seamless auto-merge for non-overlapping concurrent edits and pure log-only events (`resolution: "auto_merged"`)
  - True collision interception queuing pending proposals with structured intervening diffs (`409 Conflict` on REST / `isError: true` on MCP)
  - Disputed-path lock (`disputed_path_locked`) preventing forced overwrites while a conflict awaits human review
  - Protected redline paths (`protected_paths`) requiring admin approval before mutating critical fields
- **Memory Lifecycle V1.3**:
  - Non-destructive `memory_lifecycle` overlay supporting explicit `active`, `superseded` (linked to replacement memory), `archived`, `revoked`, and `restore` transitions (admin-session only)
  - Default active-only recall filtering across `context_query`, MCP search tools, REST search, and BYOK Memory Q&A
  - Optional `include_inactive: true` parameter on search endpoints for explicit audit retrieval
- **Console UX V1.3.1 & V2.1 Baseline**:
  - Pending conflict badge on sidebar & workflow rows, smart default tab routing to Conflict Guard when conflicts are pending, Overview action card, and `State` toolbar redline lock shortcut
  - Token Compaction (`view=summary/keys/paths/full`, `return_state`), streaming BYOK Memory Q&A, and Agent Governance V1 overview
- **Documentation & Brand Assets**:
  - Upgraded Product & Technical Whitepaper to **V2.0** (`docs/whitepaper-overview.md`)
  - Added Complete Overview (`docs/complete-overview.md`) and Memory Trust & Traceability Guide (`docs/memory-trust-and-traceability.md`)
  - Added official **Orbital Spark** SVG brand kit & guidelines (`brand/`)
  - Updated MCP Tools Reference (`examples/mcp-tools-reference.md`)

## [v1.0-early-access] - 2026-12

### Added
- Public Release V1.0 documentation suite:
  - Product & Technical Whitepaper
  - Product Functional Whitepaper
  - Security & Data Governance Whitepaper
  - Engineering Retrospective: 6 Heterogeneous AI Agents Cross-Cloud Migration
- Streamable HTTP MCP 5-tool reference and client configuration examples
- OAuth 2.1 (DCR + PKCE S256) and Agent identity binding overview
