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

## Requirements

Python 3.10+ and git. Nothing else: the tools are stdlib-only, no pip
installs, no database, no cloud account.

## Your first week

**Day 1 (15 min):** clone, open in your agent harness (Claude Code, Cowork,
Codex), and run the **onboard** skill (`.claude/skills/onboard`). It
interviews you with 7 questions and fills the template with your real
context, then takes the baseline git commit. Optionally follow with the
**discover** skill: it scans the folders you name (read-only, consent-first)
and proposes projects and connections from filesystem evidence; the gap
between what you SAID you work on and what your disk says is usually the
most useful output. Delete `projects/example.md` once you've seen what a
good project file looks like.

**Days 2-6: work out of it.** Open your agent harness in the brain folder
(`CLAUDE.md` tells the agent to read `_index.md` first, so you just talk).
The daily loop is: ask before, capture after. Some real prompts:

- Start of day: *"What's open on my plate? Check action items and the
  newest status block."*
- Before a meeting: *"I'm meeting Jane in 20 minutes. Prep me: who is she,
  what did we last discuss, what's unresolved?"*
- After a meeting: *"Notes from the Jane call: [paste]. Update her contact
  entry, log the decision, add the action items."*
- When you decide something: *"We're going with vendor B because of the API.
  Log that with the reasoning."*
- When you finish any work session: *"Update the brain with what we did."*

Around day 4, run the test that matters: ask it something you've already
told it (*"what did I decide about the vendor and why?"*). If the answer
comes back with the reasoning intact, the loop is working; you stop being
the only copy of your own context. The brain earns trust by being
consulted, not by being built.

**Day 7:** run the **brain-audit** skill. First score lands somewhere
imperfect; that's the point. Fix the one gap it names. Then schedule the
ritual (next section) and let the loop take over: one gap per week.

**Any time:** `python3 tools/brain_graph.py` and open `brain-graph.html`
to see what your brain actually knows.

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
