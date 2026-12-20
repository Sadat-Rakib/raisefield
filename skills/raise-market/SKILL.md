---
name: raise-market
description: Market sizer for founders. Sizes a startup's market top down and bottom up (TAM, SAM, SOM) from inputs that each carry a source, checks the two methods agree, and writes raise/market.json and a short summary for the plan and the deck. Use when someone asks how big their market is, for TAM SAM SOM, market size or market sizing for a pitch.
---

# raise-market: Market sizer

Investors trust a market size they can check. This skill builds it from small, sourced numbers and shows the math, top down and bottom up. Every input needs a source. A number without one is marked as an assumption, out loud.

## What you need

- Python 3.8 or newer. No packages.
- The script `market.py` sits in the same folder as this file.
- Your tool's web search, to find the inputs and their sources.

## Steps

1. **Read the idea** from `raise/config.json` (run `raise-scout` first or ask the founder: what they sell, to whom, where, at what price).

2. **Find the inputs.** Search the web for recent, public numbers. Prefer government statistics, industry reports and company filings. For each number keep the page link and the year. You need:
   - **Top down:** the total spend in the category for the region (in USD), the share that fits this product (SAM %), and a realistic share to win in about 5 years (SOM %).
   - **Bottom up:** the number of possible customers, the share that can be reached (SAM %), the price per customer per year, and the share to win (SOM %).

3. **Write `raise/market-inputs.json`:**

   ```json
   {
     "currency": "USD",
     "top_down": {
       "category_spend": {"value": 4200000000, "source": "https://...", "note": "Nigeria retail software spend, 2025"},
       "sam_share": {"value": 0.15, "source": "https://...", "note": "share that is small shops"},
       "som_share": {"value": 0.03, "source": "assumption", "note": "3% of SAM in 5 years"}
     },
     "bottom_up": {
       "customers": {"value": 3100000, "source": "https://...", "note": "registered small retailers"},
       "sam_share": {"value": 0.25, "source": "https://...", "note": "have a smartphone and sell daily"},
       "price_per_year": {"value": 96, "source": "assumption", "note": "$8 a month"},
       "som_share": {"value": 0.04, "source": "assumption", "note": "4% of SAM in 5 years"}
     }
   }
   ```

   Shares are fractions (0.15 means 15%). Write `"source": "assumption"` when it's your or the founder's estimate.

4. **Run it:**

   ```
   python3 <skill-folder>/market.py
   ```

   It computes TAM, SAM and SOM both ways, flags any input with no source, flags when the two methods differ by more than 3x, and writes `raise/market.json` and `raise/market.md`.

5. **Tell the founder** the bottom up SOM first (it's the one investors believe), then TAM and SAM, and list any input that is only an assumption. Suggest `raise-model` next.

## Rules

- Never invent a source link. If you couldn't find one, it's an assumption.
- Use the bottom up numbers in the deck when the two methods disagree, and say why they differ.
