---
name: raise-dataroom
description: Data room builder for founders. Creates the folder structure investors expect for due diligence (company, team, pitch, financials, cap table, customers, legal), checks what's there for the founder's stage, and lists what's missing in plain words. Use when an investor asks for a data room, due diligence documents, or when a founder asks what documents they need for a raise.
---

# raise-dataroom: Data room builder

When an investor says yes, they ask for documents. A tidy data room makes that week fast. This skill sets up the folders, tells the founder what goes where, and keeps a list of what's still missing.

## What you need

- Python 3.8 or newer. No packages.
- The script `dataroom.py` sits in the same folder as this file.

## Steps

1. **Set it up** for the founder's stage (`pre-seed`, `seed` or `series a`):

   ```
   python3 <skill-folder>/dataroom.py init --stage seed
   ```

   It creates `raise/dataroom/` with seven numbered folders, each with a README of what belongs there.

2. **Fill it.** Copy files the founder already has into the right folders: `raise/deck.html`, `raise/plan.md`, `raise/model.csv`, `raise/market.md`. Ask the founder for the rest. Use clear file names, like `cap-table-2026-11.xlsx`.

3. **Check it:**

   ```
   python3 <skill-folder>/dataroom.py check --stage seed
   ```

   It writes `raise/dataroom/INDEX.md` and lists what's missing.

4. **Tell the founder** what's ready, what's missing, and which missing items need a lawyer or accountant. Remind them to share the folder through a tool with access control, not a public link.

## Rules

- Never upload or share the data room. The founder chooses who sees it.
- Don't write legal documents for the founder. Point to a lawyer for those.
