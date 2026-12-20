---
name: raise-plan
description: Business planner for founders. Writes a nine section business plan (summary, problem, solution, market, competition, business model, go-to-market, team, financials and the ask) from the research and the model in the raise/ folder, then checks every section is filled and every number matches the data. Use when someone asks for a business plan, an investor memo or a written summary of their startup.
---

# raise-plan: Business planner

A plan is only as good as its numbers. This skill starts from the numbers the other skills worked out, fills in the words with the founder, and then checks that the words and the numbers still agree.

## What you need

- Python 3.8 or newer. No packages.
- The script `plan.py` sits in the same folder as this file.
- Best results after `raise-scout`, `raise-market` and `raise-model`. It works without them, with more gaps to fill.

## Steps

1. **Make the skeleton:**

   ```
   python3 <skill-folder>/plan.py skeleton
   ```

   It writes `raise/plan.md` with the nine sections, the numbers from `raise/model.json`, `raise/market.json` and `raise/competitors.json` already in place, and `[WRITE: ...]` gaps for the words.

2. **Fill the gaps.** Ask the founder about the problem, the first customers and the team, one question at a time. Write short, concrete sentences. Keep every number exactly as the skeleton wrote it. Replace every `[WRITE: ...]`.

3. **Check it:**

   ```
   python3 <skill-folder>/plan.py check
   ```

   Fix everything it lists and run it again until it passes.

4. **Tell the founder** the plan is ready at `raise/plan.md` and suggest `raise-deck` next.

## Rules

- Don't add numbers that aren't in the data. If a new number matters, add it to the model or the market inputs first and rerun that skill.
- If a number changes in the data later, rerun `check`. It will show which figures in the plan are now out of date.
