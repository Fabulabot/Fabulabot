# Changelog

All notable public milestones and documentation updates for Fabulabot will be documented in this file.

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
