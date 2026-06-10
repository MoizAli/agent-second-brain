---
name: onboard
description: >
  One-time guided setup for a freshly cloned agent-second-brain. Interviews
  the owner, fills the template files with their real context, and takes the
  baseline git snapshot. Use when the user says "onboard", "set up my brain",
  "get me started", or opens a brain whose profile.md still contains template
  placeholder text.
---

# Onboard

Goal: 15 minutes from clone to a brain that answers like a teammate.
Ask ONE question at a time. Write answers into the files as you go.

## Interview (7 questions)

1. **Who are you and what do you do?** One paragraph: role, company/venture,
   what a good week looks like. -> `preferences/profile.md`
2. **What are your 1-3 active projects?** Name, current state, what done
   looks like. -> one file each in `projects/` (copy `_template.md`,
   replace the example project link in `_index.md`)
3. **Who are the 5-10 people who matter right now?** Name, role, relationship,
   open loops. -> `contacts.md`
4. **What systems hold your data?** Email, calendar, meeting notes, task
   tracker, chat. For each: can an agent reach it (MCP/API/file export),
   and how fresh must it be? -> rows in `connections.md`
5. **What decisions are you carrying around in your head right now?**
   Capture each as a dated line. -> `decisions/log.md`
6. **How do you like to be communicated with?** Tone, length, formatting
   pet peeves. -> `preferences/profile.md` (Voice section)
7. **What is the ONE recurring task you most wish would do itself?**
   -> note it at the top of `action-items.md` as the first automation candidate.

## After the interview

1. Replace the placeholder STATUS block in `_index.md` with a real one,
   dated today, summarizing what was just set up.
2. Update every `last_updated: YYYY-MM-DD` frontmatter you touched.
3. Baseline snapshot: `git add -A && git commit -m "onboard: <name>'s brain"`.
4. Tell the owner the two next steps: use it daily for a week, then run
   the brain-audit skill on day 7 (see `README.md` -> "Your first week").

## Boundaries

Never invent answers. If the owner skips a question, leave the template
text in place; the audit will flag unfilled files later, which is correct.
