---
name: raise-model
description: Financial modeler for founders. Builds a 36 month model from a few assumptions (price, new customers, growth, churn, CAC, team, costs, the raise) and reports revenue by year, burn, runway, break-even month, LTV to CAC and payback. Writes raise/model.json and raise/model.csv. Use when someone asks for a financial model, projections, runway, burn rate, break-even, unit economics or how much to raise.
---

# raise-model: Financial modeler

A seed model doesn't need 40 tabs. It needs a few honest assumptions and the math done right. This skill writes the assumptions down, runs 36 months, and tells the founder what the numbers say, including the parts that look weak.

## What you need

- Python 3.8 or newer. No packages.
- The script `model.py` sits in the same folder as this file.

## Steps

1. **Collect the assumptions.** Use `raise/config.json` and `raise/market.json` if they exist. Ask the founder for anything missing, one question at a time. Offer a sensible default they can accept.

2. **Write `raise/assumptions.json`:**

   ```json
   {
     "months": 36,
     "start_cash": 20000,
     "raise": 400000,
     "raise_month": 2,
     "price_per_month": 8,
     "new_customers_month1": 60,
     "growth_rate": 0.12,
     "max_new_per_month": 900,
     "churn_monthly": 0.035,
     "cogs_pct": 0.18,
     "cac": 14,
     "team": [
       {"role": "Founder", "salary": 2000, "start": 1},
       {"role": "Engineer", "salary": 3000, "start": 3},
       {"role": "Sales lead", "salary": 2200, "start": 6}
     ],
     "other_costs_monthly": 1500,
     "other_costs_growth": 0.02
   }
   ```

   Money is monthly, in USD. `growth_rate` is how fast new customers per month grow. Rates are fractions (0.035 is 3.5%).

3. **Run it:**

   ```
   python3 <skill-folder>/model.py
   ```

4. **Tell the founder** in plain words: revenue in year 1 and year 3, peak monthly burn, the month cash is lowest and whether it runs out, the break-even month, and LTV to CAC with payback. Repeat every warning the script prints. Offer one or two changes that would fix the biggest weakness, then rerun if they agree.

5. Suggest `raise-plan` next.

## Rules

- Never change an assumption without telling the founder.
- Don't round numbers in a way that changes the story. Use the script's output.
- If the founder asks "how much should I raise", find the lowest raise where cash never goes below zero with a few months of buffer, by rerunning with different `raise` values, and show the result.
