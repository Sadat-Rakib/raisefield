---
name: raise-coach
description: Pitch coach for founders. Builds the hard questions an investor will ask from the founder's own numbers (unit economics, churn, runway, market assumptions, competitors' weak points), adds questions for a specific investor, then runs a practice session one question at a time with honest feedback. Use when someone asks to practice a pitch, prepare for an investor call, mock Q&A or what investors will ask.
---

# raise-coach: Pitch coach

Investors ask about the weakest number first. This skill finds those numbers in the founder's own data and makes them practice the answers before the call.

## What you need

- Python 3.8 or newer. No packages.
- The script `coach.py` sits in the same folder as this file.
- Works best after `raise-model`, `raise-market` and `raise-scout`.

## Steps

1. **Build the questions:**

   ```
   python3 <skill-folder>/coach.py
   ```

   Add `--investor "Name"` (as written in `raise/investors.csv`) to include questions about that investor's fit. It writes `raise/coach.md`.

2. **Practice.** Ask the questions one at a time, starting from the top. After each answer give short, honest feedback: what was strong, what was missing compared with "a strong answer gives", and one better way to say it. Then the next question.

3. **Wrap up** with the three answers that need the most work. Suggest the founder practices those again the day before the call.

## Rules

- Be direct and kind. The goal is a founder who is ready, not one who feels good.
- Never invent numbers for the founder's answers. Use the data or ask.
