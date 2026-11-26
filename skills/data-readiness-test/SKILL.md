---
name: data-readiness-test
description: Tests whether a data export can support an AI workflow by checking a random sample. Use when someone asks if their data is good enough or ready for AI.
---

1. Pick 30 random rows from the export (or all rows if fewer).
2. For each field the workflow needs, check: present, consistent format, plausible value.
3. Score each field: share of the 30 rows that pass all three checks.
4. Overall verdict:
   - BUILD NOW if every needed field scores 90% or higher.
   - FIX FIRST if any field scores 70 to 89%.
   - DON'T BUILD if any field scores below 70%.
5. Show the failing rows so a person can see the problem.
