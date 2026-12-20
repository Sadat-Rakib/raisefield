---
name: raise-outreach
description: Investor outreach for founders. Drafts a short, personal email to each ranked investor (opening with one of their real recent deals), keeps a simple pipeline of who was emailed, who replied and who said no, drafts day 3 and day 7 follow ups, and writes a calendar invite when a call is agreed. It only writes drafts; the founder sends them. Use when someone asks to email investors, write cold outreach, follow up with VCs or book an investor call.
---

# raise-outreach: Outreach drafts

Good outreach is short, personal and polite, and it stops when someone says no. This skill writes the drafts and keeps track. It never sends anything itself.

## What you need

- Python 3.8 or newer. No packages.
- The script `outreach.py` sits in the same folder as this file.
- `raise/investors.csv` from `raise-investors`.
- In `raise/config.json`: `startup`, `idea`, `founder_name` (the founder's real name), and if they want them `founder_email`, `one_liner`, `traction`, `raise`, `stage`, `deck_link`.

## Steps

1. **Write the first lines.** For each of the top investors, read their evidence links in `raise/investors.csv` and write one specific, true sentence about a recent deal of theirs. Save them in `raise/outreach/hooks.json`:

   ```json
   {"Example Ventures": "Saw you co-led Kiosko Pay's seed in September, so retail tools for small shops are clearly on your radar."}
   ```

2. **Draft:**

   ```
   python3 <skill-folder>/outreach.py draft --top 20
   ```

   One draft per investor lands in `raise/outreach/drafts/`. Show the founder two or three of them and let them edit. Each draft has the founder's real name and a line that lets the investor say no.

3. **Sending is the founder's job.** They send from their own email. If they ask you to send through an email tool they connected, show each email and its address and wait for their yes. Keep to 20 new emails a day.

4. **Log what happens** as the founder tells you:

   ```
   python3 <skill-folder>/outreach.py log "Example Ventures" sent
   python3 <skill-folder>/outreach.py log "Example Ventures" replied --note "asked about churn"
   ```

   Events: `sent`, `replied`, `meeting`, `no`, `opt-out`, `bounce`. After `no`, `opt-out` or `bounce`, that investor is closed for good.

5. **Follow ups.** Each day, run:

   ```
   python3 <skill-folder>/outreach.py followups
   ```

   It drafts a short follow up on day 3 and a last one on day 7 for anyone who hasn't replied, and never more than two.

6. **Answering replies.** Draft answers from `raise/plan.md` and `raise/model.json`, never from guesses. When a time is agreed:

   ```
   python3 <skill-folder>/outreach.py invite "Example Ventures" --start 2026-11-05T10:00-05:00
   ```

   It writes an `.ics` invite the founder can attach or import. Then suggest `raise-coach` to prepare.

## Rules

- Never send, and never claim something was sent. Only the founder sends.
- Never guess an email address. Use one the founder gives or one the investor publishes for pitches.
- A "no" is final. Don't argue with it or write again.
