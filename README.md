# Agent Second Brain

A plain-markdown second brain for AI agents (Claude Code, Codex, Cowork, or
any harness that can read files), with the maintenance layer most second
brains are missing: **git safety net, deterministic decay, a weekly scored
audit, a feed registry, and a knowledge graph.**

Extracted from a production personal brain that has run multiple synced
feeds, twice-daily updates, and 30+ skills since early 2026. The lesson it
encodes: **architecture is easy, upkeep is what fails.** Files on disk are a
validated memory substrate; what kills these systems is silent rot - an index
that doubles in two weeks, feeds that die quietly, facts that contradict each
other with nothing to reconcile them. This kit ships the anti-rot machinery.

## The loop

```
   write freely  ──────────────►  brain grows
        ▲                              │
        │                              ▼
   git commit  ◄──  weekly ritual  ──  decay sweep (move, never delete)
   (rollback)       /brain-audit       │
                    score 0-100        ▼
                    one gap/week   scored report + knowledge graph
```

## Layout

```
├── CLAUDE.md            ← agent operating manual (router, rules)
├── _index.md            ← THE router: agents read this first
├── connections.md       ← registry of every feed/system, with freshness
├── action-items.md      ← live tracker
├── contacts.md          ← people
├── decisions/log.md     ← append-only decisions
├── projects/            ← one source-of-truth file per project
├── preferences/         ← profile, voice, operating rules
├── archive/             ← history; things move here, never get deleted
├── _inbox/              ← unsorted, review-pending (gitignored)
└── tools/
    ├── brain_decay.py         ← archives stale status blocks from the index
    ├── brain_audit_weekly.py  ← 0-100 scored health report
    ├── audit_config.json      ← your feeds, caps, duplicate checks
    └── brain_graph.py         ← interactive knowledge graph (D3, one HTML file)
```

## Quick start

1. Clone, open in your agent harness.
2. Fill `preferences/profile.md` and `CLAUDE.md`'s owner context (or have
   the agent interview you).
3. Work out of it for a week. Let the agent read `_index.md` first, always.
4. `git init && git add -A && git commit -m baseline`
5. Register your feeds in `connections.md` + `tools/audit_config.json`.
6. Weekly: run the brain-audit ritual (`.claude/skills/brain-audit`).
   Fix one gap per week. Watch the score climb.
7. Any time: `python3 tools/brain_graph.py` and open `brain-graph.html`.

## Cadence: scheduling the loop

**This kit deliberately ships no scheduler.** Your OS already has one, and the
right wiring depends on where you run. What the kit DOES ship is the single
entrypoint a scheduler needs: `tools/weekly_ritual.sh` runs the entire loop
(pre-commit, decay sweep, scored audit, knowledge graph, post-commit)
deterministically, with no AI and no network. Pick one wiring:

**cron (Linux, or macOS if you prefer it):**

```
0 9 * * 1  /path/to/your-brain/tools/weekly_ritual.sh >> /tmp/brain-ritual.log 2>&1
```

**launchd (macOS native):** create
`~/Library/LaunchAgents/com.you.brain-ritual.plist` pointing at the script
with a `StartCalendarInterval` of weekday 1, hour 9, then `launchctl load` it.

**Claude scheduled task / agent (richest option):** schedule a weekly agent
run that follows `.claude/skills/brain-audit/SKILL.md`. The agent version adds
what a cron job can't: score trend vs last week, judgment on which gap matters
most, and a human-readable summary. Run the script from cron AS WELL if you
want a guarantee that the loop survives weeks when no agent runs.

The point of the design: the loop's correctness never depends on an LLM being
awake. Agents make the ritual smarter; cron makes it inevitable.

## Design principles

1. **Plain markdown on disk.** Portable, greppable, model-agnostic. No
   vector DB, no graph DB - at personal-corpus size, search plus an LLM
   reading files beats infrastructure.
2. **Append, don't overwrite. Timestamp everything.** History is evidence.
3. **Decay is a feature.** Status blocks expire to archive on a schedule.
   An index that only grows is a log wearing an index's clothes.
4. **Move, never delete.** `archive/` plus git means zero destructive
   operations anywhere in the system.
5. **Feeds must fail loud.** A stale feed means the brain is confidently
   wrong. The registry + audit catch silence within a week.
6. **Keys, not prompts.** Scoped credentials are the permission layer;
   instructions are not.
7. **One source of truth per topic.** The audit's duplicate check enforces it.

## Credits

- Weekly-ritual cadence inspired by Nate Herk's
  [AIS-OS](https://github.com/nateherkai/AIS-OS) starter kit (MIT).
- File-based LLM wiki lineage: Andrej Karpathy's LLM-wiki idea and the
  broader files-as-memory convergence (Anthropic memory tool, Letta MemFS).

MIT licensed. Use freely.
