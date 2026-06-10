---
last_updated: YYYY-MM-DD
type: registry
---

# Connections Registry

One row per system the brain can reach. Add a row in the SAME commit that
wires a new tool in. The weekly audit flags stale feeds, so a feed that dies
silently gets caught within a week.

Status vocabulary: OK | STALE | BROKEN | NEVER_INSTALLED | MANUAL.

| Connection | Type | Feeds | Expected cadence | Freshness check | Known failure modes |
|---|---|---|---|---|---|
| (example) Calendar | MCP | calendar-live.md | every sync | file mtime | - |

## Permission notes (keys, not prompts)

Prefer scoped, read-only tokens per connection. An agent can only do what its
keys allow; a prompt is never a permission layer.
