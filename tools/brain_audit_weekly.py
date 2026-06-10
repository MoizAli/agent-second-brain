#!/usr/bin/env python3
"""
brain_audit_weekly.py - scored weekly health report for a markdown second brain.

Read-only. Prints a markdown report scored out of 100 across five sections
(index health, git safety net, decay discipline, feed freshness, hygiene)
and names the single highest-value gap to close this week.

Configure feeds and caps in tools/audit_config.json.
Usage: python3 brain_audit_weekly.py [--brain PATH]
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

now = datetime.datetime.now()
today = now.date()


def age_days(p: Path):
    if not p.exists():
        return None
    return (now - datetime.datetime.fromtimestamp(p.stat().st_mtime)).total_seconds() / 86400


class Audit:
    def __init__(self):
        self.sections = []
        self.gaps = []

    def section(self, name, max_pts):
        s = {"name": name, "max": max_pts, "pts": max_pts, "findings": []}
        self.sections.append(s)
        return s

    def dock(self, s, pts, finding, fix=None):
        s["pts"] = max(0, s["pts"] - pts)
        s["findings"].append(f"-{pts}: {finding}")
        if fix:
            self.gaps.append((pts, fix))

    def report(self):
        total = sum(s["pts"] for s in self.sections)
        mx = sum(s["max"] for s in self.sections)
        lines = [f"# Brain Audit - {today.isoformat()}", "", f"## Score: {total}/{mx}", ""]
        for s in self.sections:
            lines.append(f"### {s['name']}: {s['pts']}/{s['max']}")
            lines.extend(f"- {f}" for f in s["findings"]) if s["findings"] else lines.append("- clean")
            lines.append("")
        if self.gaps:
            self.gaps.sort(reverse=True)
            lines += ["## Gap to close this week", f"- {self.gaps[0][1]}"]
        return "\n".join(lines), total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brain", default=None)
    args = ap.parse_args()
    brain = Path(args.brain) if args.brain else Path(__file__).resolve().parent.parent

    cfg = {}
    cfgp = brain / "tools" / "audit_config.json"
    if cfgp.exists():
        cfg = json.loads(cfgp.read_text())
    index_cap = cfg.get("index_cap", 500)
    index_warn = cfg.get("index_warn", 1000)
    file_cap = cfg.get("active_file_cap", 1500)

    a = Audit()

    # 1. Index health (25)
    s = a.section("Index health", 25)
    index = brain / "_index.md"
    if not index.exists():
        a.dock(s, 25, "_index.md missing", "restore _index.md")
    else:
        n = sum(1 for _ in index.open(encoding="utf-8", errors="ignore"))
        if n > index_warn:
            a.dock(s, 10, f"_index.md {n} lines (cap {index_cap})", "run tools/brain_decay.py --apply")
        elif n > index_cap:
            a.dock(s, 5, f"_index.md {n} lines (cap {index_cap})", "run tools/brain_decay.py --apply")
        text = index.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"last_updated:\s*(\d{4}-\d{2}-\d{2})", text)
        if m and (today - datetime.date.fromisoformat(m.group(1))).days > 7:
            a.dock(s, 10, f"index last_updated {m.group(1)}", "your sync process has stopped - investigate")

    # 2. Git safety net (20)
    s = a.section("Git safety net", 20)
    if not (brain / ".git").exists():
        a.dock(s, 20, "brain is not a git repo", "git init + .gitignore + baseline commit")
    else:
        try:
            out = subprocess.run(["git", "-C", str(brain), "log", "-1", "--format=%ct"],
                                 capture_output=True, text=True, timeout=20)
            if out.returncode == 0 and out.stdout.strip():
                d = (now - datetime.datetime.fromtimestamp(int(out.stdout.strip()))).days
                if d > 7:
                    a.dock(s, 10, f"last commit {d} days ago", "commit the brain weekly at minimum")
        except Exception as e:
            a.dock(s, 10, f"git check failed: {e}")
        if not (brain / ".gitignore").exists():
            a.dock(s, 5, ".gitignore missing (binaries would be committed)")

    # 3. Decay discipline (15)
    s = a.section("Decay discipline", 15)
    snaps = list((brain / "archive" / "index-snapshots").glob("status-archive-*.md"))
    if snaps:
        newest = min(age_days(p) for p in snaps)
        if newest > 10:
            a.dock(s, 8, f"last decay sweep {newest:.0f} days ago (weekly expected)",
                   "run tools/brain_decay.py --apply")
    for p in brain.glob("*.md"):
        if p.name == "_index.md":
            continue
        n = sum(1 for _ in p.open(encoding="utf-8", errors="ignore"))
        if n > file_cap:
            a.dock(s, 3, f"{p.name}: {n} lines (>{file_cap})", f"archive closed items out of {p.name}")

    # 4. Feed freshness (25)
    s = a.section("Feed freshness", 25)
    feeds = cfg.get("feeds", [])
    if not feeds:
        a.dock(s, 5, "no feeds configured in tools/audit_config.json",
               "register your data feeds in audit_config.json + connections.md")
    for f in feeds:
        d = age_days(brain / f["path"])
        if d is None:
            a.dock(s, f["points"], f"{f['label']}: file missing ({f['path']})", f"check feed: {f['label']}")
        elif d > f["max_age_days"]:
            a.dock(s, f["points"], f"{f['label']}: stale {d:.1f}d (expect <{f['max_age_days']}d)",
                   f"check feed: {f['label']}")
    if not (brain / "connections.md").exists():
        a.dock(s, 3, "connections.md registry missing", "create connections.md")

    # 5. Hygiene (15)
    s = a.section("Hygiene", 15)
    binaries = [p.name for p in brain.glob("*") if p.suffix.lower() in
                (".pptx", ".pdf", ".docx", ".xlsx", ".zip", ".mov")]
    if binaries:
        a.dock(s, 4, f"{len(binaries)} binaries in brain root", "move binaries to archive/ or project folders")
    baks = [p.name for p in brain.rglob("*.bak*")
            if not {".git", "archive", "_archive"} & set(p.parts)]
    if baks:
        a.dock(s, 3, f"{len(baks)} .bak files: {', '.join(baks[:3])}")
    for pair in cfg.get("duplicate_pairs", []):
        if (brain / pair[0]).exists() and (brain / pair[1]).exists():
            a.dock(s, 4, f"duplicates coexist: {pair[0]} / {pair[1]}", "keep one source of truth")

    report, total = a.report()
    print(report)
    return 0 if total >= 70 else 1


if __name__ == "__main__":
    sys.exit(main())
