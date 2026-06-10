#!/usr/bin/env bash
# weekly_ritual.sh - one deterministic entrypoint for the maintenance loop.
# Safe to run from cron/launchd/any scheduler: no AI, no network, no deletes.
#
#   pre-commit -> decay sweep -> scored audit -> knowledge graph -> post-commit
#
# The .claude/skills/brain-audit skill is the richer, agent-run version of this
# (adds trend vs last week, narrative, judgment calls). This script is the
# guarantee that the loop runs even if no agent ever does.

set -u
BRAIN="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BRAIN"
TODAY="$(date +%F)"
REPORT_DIR="archive/brain-audit-reports"
mkdir -p "$REPORT_DIR"

# 1. safety net first - never let a git hiccup block the ritual
git add -A >/dev/null 2>&1 && git commit -q -m "pre-ritual $TODAY" >/dev/null 2>&1 || true

# 2. decay: archive stale status blocks (moves to archive/, never deletes)
python3 tools/brain_decay.py --apply || echo "WARN: decay sweep failed"

# 3. scored audit -> dated report (exit code 1 just means score < 70)
python3 tools/brain_audit_weekly.py > "$REPORT_DIR/$TODAY.md"
SCORE="$(grep -m1 '^## Score' "$REPORT_DIR/$TODAY.md" || echo 'Score: ?')"

# 4. refresh the knowledge graph
python3 tools/brain_graph.py || echo "WARN: graph generation failed"

# 5. snapshot the result
git add -A >/dev/null 2>&1 && git commit -q -m "weekly ritual $TODAY: $SCORE" >/dev/null 2>&1 || true

echo "ritual complete - $SCORE - report: $REPORT_DIR/$TODAY.md"
