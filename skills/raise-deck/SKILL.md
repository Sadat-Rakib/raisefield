---
name: raise-deck
description: Pitch deck designer for founders. Turns the plan and the numbers in the raise/ folder into a clean 10 slide pitch deck (title, problem, solution, market, competition, business model, traction, go-to-market, team, the ask) as one HTML file that opens in any browser and prints to PDF. Use when someone asks for a pitch deck, investor slides or a deck for a demo day.
---

# raise-deck: Pitch deck designer

Ten slides, one idea each, big type. The numbers come straight from the data so the deck never disagrees with the plan.

## What you need

- Python 3.8 or newer. No packages.
- The script `deck.py` sits in the same folder as this file.
- Best after `raise-plan`. It works earlier, with more to fill in.

## Steps

1. **Draft the slides:**

   ```
   python3 <skill-folder>/deck.py draft
   ```

   It writes `raise/deck.json`: ten slides with the market, competition, model and ask numbers already filled in, and `EDIT:` lines for the rest.

2. **Write the words.** Use `raise/plan.md` and the founder's answers. Each slide gets a title and at most 3 short points (under 12 words each). Replace every `EDIT:` line. Keep the numbers exactly as drafted. The first slide's `big` line is the one sentence pitch.

3. **Build it:**

   ```
   python3 <skill-folder>/deck.py build
   ```

   It writes `raise/deck.html` and lists any slide that still has an `EDIT:` line. Fix those and build again.

4. **Tell the founder** to open `raise/deck.html` in a browser: arrow keys or clicks move between slides, and printing saves a PDF (landscape). Suggest `raise-investors` next.

## Rules

- One message per slide. If a slide needs a fourth point, it's two slides, or one point is noise.
- No claims the data doesn't back. Traction is only what the founder can show.
