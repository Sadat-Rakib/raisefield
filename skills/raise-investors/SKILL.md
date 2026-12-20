---
name: raise-investors
description: Investor finder for founders anywhere in the world. Searches public sources (funding news, accelerator demo days, firm portfolio pages and, for the US, SEC Form D filings) for investors who did a deal in the founder's stage, sector and region in the last 12 months, then checks every deal has a source link and a recent date, removes duplicates and ranks investors by fit with the reasons. Writes raise/investors.csv. Use when someone asks who to pitch, for a list of investors or VCs, angels in a country, or active investors for their startup.
---

# raise-investors: Investor finder

Most "100+ VCs" lists are US firms, copied from older lists, with no dates. This skill starts from real, recent deals instead. An investor only makes the list if you found a deal they did in the last 12 months, with a link anyone can open.

## What you need

- Python 3.8 or newer. No packages.
- The script `investors.py` sits in the same folder as this file.
- Your tool's web search or web fetch. Without it, the founder can paste links they found and you check those.

## Steps

1. **Know the target.** Read `raise/config.json`. You need the stage (pre-seed, seed, series a), the sectors and the regions. Ask the founder if any is missing and save the answers there.

2. **Search for recent deals.** Run several web searches, mixing the sector, the stage, the region and the year, for example:
   - `"pre-seed" retail software Nigeria 2026 raises`
   - `Lagos startup seed round led by 2026`
   - `<accelerator in the region> demo day 2026 cohort investors`
   - `<a firm you found> portfolio` (to see their other recent deals)

   Use local language news sites and regional startup media too, not only US outlets. Open each article and read who invested, when and how much.

3. **Write every deal to `raise/deals.csv`**, one row per investor per deal. Columns:

   ```
   investor,startup,date,round,amount_usd,country,sector,source_url,investor_url,notes
   Example Ventures,Kiosko Pay,2026-09-14,Seed,1200000,Nigeria,retail fintech,https://...,https://...,co-led
   ```

   - `date` as YYYY-MM-DD (the announcement date if that's all you have).
   - `source_url` is the article or page you read. Never invent or guess one.
   - Leave a field blank rather than guess it.

   Aim for 40 or more deals before ranking. More deals means a better list.

4. **Check and rank:**

   ```
   python3 <skill-folder>/investors.py check
   ```

   It rejects deals with no link, no readable date or a date older than 12 months (they go to `raise/deals-rejected.csv` with the reason), removes duplicates, and writes `raise/investors.csv` ranked by stage, sector and region fit, with the reason and the links. Add `--verify-links` to also drop links that return "not found".

5. **US only, optional:** to find US venture funds that are raising right now (so they're active), run:

   ```
   SEC_USER_AGENT="Founder Name founder@example.com" python3 <skill-folder>/investors.py sec "fintech"
   ```

   It saves `raise/sec-funds.csv`. These are leads, not deals: look up each fund's recent portfolio and add real deals to `deals.csv`.

6. **Tell the founder** the top 10 with one line each (why they fit and their latest deal), how many deals were checked and rejected, and where the full list is. Suggest `raise-outreach` next.

## Rules

- Public sources only. Never log in anywhere or read pages behind a login.
- Every fact keeps its link. The founder should check a fact before leaning on it in an email.
- Never add personal emails or phone numbers to the list. A firm's website or public contact page is enough.
