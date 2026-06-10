---
name: discover
description: >
  Optional second half of onboarding: scan the owner's filesystem (with
  explicit consent and scope) and propose brain content from evidence
  instead of memory. Produces a discovery report of CANDIDATE project
  files, connections rows, and observations that the owner approves
  before anything becomes canonical. Use when the user says "discover",
  "scan my files", "bootstrap from my filesystem", or right after the
  onboard interview.
---

# Discover

The interview asks what you think you work on. This skill checks what the
filesystem says you work on. The two rarely match perfectly; the gap is
usually the most useful output.

## Rules before anything else

1. **Consent and scope first.** Ask which folders are in scope (typical:
   ~/Documents, ~/Desktop, ~/Downloads, the code workspace). Never scan
   beyond what was named. Never scan without asking.
2. **Read-only, metadata-first.** Directory names, file names, sizes,
   modified dates, git metadata. Do not open file contents unless the
   owner explicitly approves it for a specific file.
3. **Candidates, not commits.** Everything lands in ONE report file:
   `_inbox/discovery-YYYY-MM-DD.md`. Nothing touches canonical files
   until the owner says "apply" per item.
4. Skip dotfiles, key material, anything that looks like credentials
   (`*.pem`, `*.key`, `*recovery*`, password exports). Do not list them,
   do not mention their names in the report.

## The scan

- **Git repos**: name, last commit date, remote (if any), branch. Repos
  committed to in the last 30 days are project candidates.
- **Activity clusters**: folders with many recently-modified files are
  active work; name them as project or workstream candidates.
- **App traces**: Obsidian vaults, meeting-note apps, note exports,
  task-manager exports -> candidate rows for `connections.md`.
- **Downloads/Desktop churn**: count and age of loose files -> a hygiene
  observation (this often becomes the owner's first automation).

## The report (one file, four sections)

1. Proposed `projects/*.md` files (one paragraph each: evidence, suggested
   current-state line)
2. Proposed `connections.md` rows (system, how to reach it, freshness)
3. Observations (mismatches with the interview answers, hygiene flags)
4. Suggested next automation (the single highest-frequency manual pattern)

## Apply step

Walk the report item by item. For each approved item, create the file or
row, update `last_updated`, and check the item off in the report. Finish
with `git add -A && git commit -m "discover: applied N items"`.
