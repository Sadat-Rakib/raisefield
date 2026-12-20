---
name: raise-updates
description: Investor updates for founders. Drafts the monthly update to investors and warm leads from a few numbers (revenue, customers, burn, cash) with month over month change, runway, wins, misses and clear asks. Use when someone asks for an investor update, a monthly update email or how to keep investors warm.
---

# raise-updates: Investor updates

A short update every month keeps investors, and the ones who said "not now", close. This skill does the arithmetic and the layout so the founder only writes two lines.

## What you need

- Python 3.8 or newer. No packages.
- The script `update.py` sits in the same folder as this file.

## Steps

1. **Collect the numbers.** Ask the founder for this month's and last month's revenue, customers, net burn and cash, plus one to three wins, misses and asks. Add them to `raise/metrics.json`:

   ```json
   {"months": [
      {"month": "2026-10", "revenue": 4200, "customers": 310, "cash": 182000, "burn": 21000},
      {"month": "2026-11", "revenue": 5100, "customers": 362, "cash": 165000, "burn": 19500}],
    "highlights": ["Signed 3 distributors in Accra"],
    "lowlights": ["Android release slipped two weeks"],
    "asks": ["Intros to retail distributors in Ghana"]}
   ```

   Keep old months in the file. The script compares with the month before.

2. **Draft it:**

   ```
   python3 <skill-folder>/update.py
   ```

   Add `--month 2026-11` for a specific month. It writes `raise/updates/<month>.md`.

3. **Finish it with the founder.** Replace the `[WRITE: ...]` lines. Keep it under 200 words. Bad news goes in, plainly, with what's being done about it.

4. Remind the founder the update goes out from their own email. You only draft it.

## Rules

- Never hide a bad number or round it into a better story.
- Asks should be specific enough that an investor can act on them in one email.
