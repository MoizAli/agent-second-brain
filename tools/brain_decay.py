#!/usr/bin/env python3
"""
brain_decay.py - deterministic decay sweep for the brain (P0.2 of architecture proposal v2).

What it does (V1, conservative):
  1. _index.md: moves dated header blocks (## STATUS / CORRECTION / MILESTONE)
     older than --keep-days to archive/index-snapshots/status-archive-YYYY-MM.md.
     Always keeps the newest --keep-min blocks regardless of age.
     The durable map sections (Active Projects, Contacts, ...) are never touched.
  2. Report-only: line counts of active files vs caps (no edits outside _index.md).

Safety:
  - Dry-run by default. Pass --apply to write.
  - Archive is append-only with per-block dedupe (block header line as key).
  - Designed to run AFTER a git commit (rollback exists). Run weekly via
    /brain-audit or launchd.

Usage:
  python3 brain_decay.py [--apply] [--keep-days 7] [--keep-min 2] [--brain PATH]
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

BLOCK_RE = re.compile(r"^## .*?(STATUS|CORRECTION|MILESTONE)", re.UNICODE)
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")
INDEX_CAP = 500          # decay-policy cap
INDEX_NORTH_STAR = 200   # north star
ACTIVE_FILE_CAP = 1500   # report threshold for other active files


def parse_blocks(lines):
    """Split _index.md into (preamble, [(header_idx, end_idx, date, header)], durable_tail_start)."""
    blocks = []
    current = None
    for i, line in enumerate(lines):
        if line.startswith("## "):
            if current is not None:
                blocks.append((*current, i))
                current = None
            if BLOCK_RE.match(line):
                m = DATE_RE.search(line)
                d = m.group(1) if m else None
                current = (i, d, line.rstrip())
    if current is not None:
        blocks.append((*current, len(lines)))
    # blocks: list of (start, date, header, end)
    return blocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="write changes (default: dry-run)")
    ap.add_argument("--keep-days", type=int, default=7)
    ap.add_argument("--keep-min", type=int, default=2)
    ap.add_argument("--brain", default=None, help="path to the brain root")
    args = ap.parse_args()

    brain = Path(args.brain) if args.brain else Path(__file__).resolve().parent.parent
    index = brain / "_index.md"
    if not index.exists():
        print(f"FATAL: {index} not found", file=sys.stderr)
        sys.exit(1)

    today = datetime.date.today()
    cutoff = today - datetime.timedelta(days=args.keep_days)
    lines = index.read_text(encoding="utf-8").splitlines(keepends=True)
    blocks = parse_blocks(lines)

    dated = [b for b in blocks if b[1] is not None]
    dated.sort(key=lambda b: b[1], reverse=True)  # newest first
    keep = set()
    for n, b in enumerate(dated):
        bdate = datetime.date.fromisoformat(b[1])
        if n < args.keep_min or bdate >= cutoff:
            keep.add(b[0])

    # undated blocks are instructional/structural - never move them
    to_move = [b for b in blocks if b[0] not in keep and b[1] is not None]
    if not to_move:
        print(f"decay: nothing to move. blocks={len(blocks)} lines={len(lines)}")
        return

    # Build archive content grouped by month
    archive_dir = brain / "archive" / "index-snapshots"
    archive_dir.mkdir(parents=True, exist_ok=True)
    by_month = {}
    move_idx = set()
    for start, d, header, end in to_move:
        month = (d or "undated")[:7]
        by_month.setdefault(month, []).append((start, end, header))
        move_idx.update(range(start, end))

    moved_lines = 0
    for month, items in sorted(by_month.items()):
        f = archive_dir / f"status-archive-{month}.md"
        existing = f.read_text(encoding="utf-8") if f.exists() else ""
        out = []
        for start, end, header in sorted(items):
            if header in existing:
                continue  # dedupe: block already archived
            out.append("".join(lines[start:end]).rstrip() + "\n\n")
            moved_lines += end - start
        if out:
            stamp = f"\n<!-- archived by brain_decay.py on {today.isoformat()} -->\n\n"
            if args.apply:
                with f.open("a", encoding="utf-8") as fh:
                    fh.write(stamp + "".join(out))
            print(f"  -> {f.relative_to(brain)}: +{len(out)} blocks")

    new_lines = [l for i, l in enumerate(lines) if i not in move_idx]
    print(f"decay: _index.md {len(lines)} -> {len(new_lines)} lines "
          f"({len(to_move)} blocks moved, {len(blocks) - len(to_move)} kept, cutoff {cutoff})")
    if len(new_lines) > INDEX_CAP:
        print(f"  WARNING: still over the {INDEX_CAP}-line cap (north star {INDEX_NORTH_STAR})")

    if args.apply:
        index.write_text("".join(new_lines), encoding="utf-8")
        print("APPLIED.")
    else:
        print("DRY-RUN. Re-run with --apply to write.")

    # Report-only: oversized active files
    print("\noversized active files (report only):")
    for p in sorted(brain.glob("*.md")) + sorted((brain / "projects").glob("*.md")):
        if p.name.startswith("_index"):
            continue
        n = sum(1 for _ in p.open(encoding="utf-8", errors="ignore"))
        if n > ACTIVE_FILE_CAP:
            print(f"  {p.relative_to(brain)}: {n} lines")


if __name__ == "__main__":
    main()
