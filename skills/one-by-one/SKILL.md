---
name: one-by-one
description: >-
  Pace multi-step or phased tasks strictly one item at a time (doing or
  telling), stopping after each step for the user's order; trigger only on
  explicit pacing requests (/one-by-one, "step by step"), not ordinary
  multi-step tasks.
---

# One by One

Handle **one step/phase per turn**, then stop and wait for the user's order. Applies to both **doing** (edits, commands) and **telling** (explanations, answers).

## Rules

1. **Outline first if unordered**: If steps aren't defined or no starting step is ordered, show a numbered 1-line roadmap (no details, code, or execution) and ask where to start.
2. **Current step only**: Do or explain only the ordered step; never preview upcoming steps' solutions or details. Offer to split large steps first.
3. **Checkpoint**: After each executed/explained step, end with **Done** (1 line), **Next** (1 line, or `Complete` on the final step), and ask for the next order (proceed, revise, split, or jump).
4. **Respect order**: Never combine steps unless explicitly ordered; follow any skip, reorder, or revisit.
5. **Co-active precedence**: Always preserve co-active read-only, tool-ban, and approval guardrails (e.g., `ask`, `token-check`, `git-assist`, `handoff`, `match-format`, `skill-auditor`, `agy-support`). Pace by user-level deliverables (e.g., one file, finding, or explanation section per turn) without splitting internal read/verify steps or atomic single-turn reports (e.g., `token-check` runs, `skill-auditor` Turn-1 reports) unless explicitly ordered.
