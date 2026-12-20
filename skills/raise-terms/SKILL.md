---
name: raise-terms
description: Term sheet reader for founders. Explains a SAFE or term sheet in plain words, flags the clauses worth asking a lawyer about (liquidation preference, participation, anti-dilution, board, drag-along, no-shop and more), and estimates who owns what after a priced round with SAFEs and an option pool top-up. Use when someone shares a term sheet or SAFE, asks what a clause means, or asks how much of the company they keep after a round. Not legal advice.
---

# raise-terms: Term sheet reader

A term sheet is short but some lines cost a lot. This skill reads it in plain words, points at the lines to discuss, and does the dilution math. It is not a lawyer and says so.

## What you need

- Python 3.8 or newer. No packages.
- The script `terms.py` sits in the same folder as this file.

## Steps

1. **Read it.** Save the term sheet or SAFE text to a file (for example `raise/term-sheet.txt`) and run:

   ```
   python3 <skill-folder>/terms.py scan raise/term-sheet.txt
   ```

   Then read the whole document yourself too. The scan is a safety net, not the reading.

2. **Explain it** to the founder in plain words, section by section: valuation, amount, the type of security, then each flagged clause with what it means for them in a sale, and what's normal at their stage.

3. **Do the math** when they ask what they'll own. Write `raise/captable.json`:

   ```json
   {"holders": {"Founder A": 6000000, "Founder B": 4000000},
    "pool": 500000,
    "safes": [{"name": "Angel round", "amount": 150000, "cap": 3000000, "discount": 0.2}]}
   ```

   and run:

   ```
   python3 <skill-folder>/terms.py round --pre 4000000 --raise 1000000 --table raise/captable.json --pool-target 0.10
   ```

   It prints each holder's share before and after, including SAFEs converting and the option pool top-up the investor may ask for.

4. **Close** with the two or three questions to ask a startup lawyer, and say plainly that a lawyer should read it before they sign.

## Rules

- Never tell the founder to sign or not sign. Explain, compare with what's normal, and point them to a lawyer.
- The SAFE math is an estimate. Say so whenever you give a number.
