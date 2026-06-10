---
name: brain-audit
description: >
  Weekly scored health report for the second brain. Runs the deterministic
  decay sweep, computes a 0-100 score across index health, git safety net,
  decay discipline, feed freshness, and hygiene, then reports the single
  highest-value gap to close this week. Use whenever the user says "brain
  audit", "brain health", "brain score", "run the weekly audit", "decay
  sweep", or asks why the brain feels stale or bloated.
---

# Brain Audit

Weekly ritual. Watch the score climb; fix one gap per week.

## Steps

1. Pre-audit snapshot: `git add -A && git commit -q -m "pre-audit <date>" || true`
2. Decay sweep: `python3 tools/brain_decay.py` (dry-run). If blocks need
   moving, run with `--apply`. Decay only moves content to archive/, never
   deletes.
3. Score: `python3 tools/brain_audit_weekly.py`
4. Trend: compare with the previous report in `archive/brain-audit-reports/`.
5. Persist: save the report to `archive/brain-audit-reports/YYYY-MM-DD.md`;
   update stale feed notes in `connections.md`.
6. Post-audit commit with the score in the message.
7. Report: score + delta, one line per losing section, ONE gap to close.
   If the same gap repeats two weeks running, escalate it to the top.

## Boundaries

Read-only outside `_index.md` (decay), `archive/`, `connections.md`, and git.
Never push to a remote unless the owner set one up deliberately.
