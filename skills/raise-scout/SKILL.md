---
name: raise-scout
description: Competitor scout for founders. Finds the apps your customers already use, reads their most recent App Store reviews and counts what the one and two star reviews complain about (fees, cancellations, bugs, support and more). Writes raise/competitors.json for the plan, the deck and the pitch coach. Use when someone asks who their competitors are, what users hate about a rival app, to read competitor reviews or to find the gap they can win in.
---

# raise-scout: Competitor scout

People who already pay for a rival tell the App Store what is wrong with it, in public. This skill reads those reviews in bulk and turns them into one plain sentence per rival, backed by a count, that a business plan and a pitch deck can stand on.

It reports what reviewers wrote and how often. It never invents a complaint and never calls a rival bad in general.

## What you need

- Python 3.8 or newer. No packages to install.
- The script `scout.py` sits in the same folder as this file. Run it with the full path to that folder.
- Internet access to `itunes.apple.com` (Apple's public search and review feeds).

## Steps

1. **Get the idea.** Read `raise/config.json` if it exists. If it doesn't, ask the founder for their idea in one sentence and their main country, then create it:

   ```json
   {"startup": "Kiosko", "idea": "stock and ordering app for small shops", "country": "ng", "stage": "pre-seed", "sectors": ["retail", "b2b saas"], "regions": ["West Africa"]}
   ```

   `country` is a two letter App Store country code (us, gb, in, ng, bd, br, de...).

2. **Find the rivals.** Search the App Store with a few words from the idea:

   ```
   python3 <skill-folder>/scout.py search "inventory app small shop" --country ng
   ```

   It prints app ids, names, ratings and rating counts. Pick 2 to 4 apps that real customers would use instead of this startup. Ask the founder if you're unsure. Skip apps with under 50 ratings, there's not enough to read.

3. **Read the reviews.** For each app:

   ```
   python3 <skill-folder>/scout.py reviews 1234567890 --country ng
   ```

   It fetches up to 500 of the most recent reviews (Apple's limit) and saves them to `raise/reviews/<id>.json`.

4. **Count the complaints.**

   ```
   python3 <skill-folder>/scout.py analyze
   ```

   It sorts every one and two star review into themes and writes `raise/competitors.json` with, for each rival: the counts per theme, its top weak point, and three short example quotes.

5. **Tell the founder** in a few lines: each rival's top weak point with the count ("41 of 96 recent 1 to 2 star reviews mention fees"), and the gap that suggests. Then suggest `raise-market` as the next step.

## Rules

- Quote reviewers exactly. Don't edit their words or merge two reviews into one.
- Always give the count and the sample size together.
- A theme with fewer than 5 mentions is noise. Say so rather than build a story on it.
- If the network is blocked, say so and offer to work from review text the founder pastes in: save it as a JSON list of `{"rating": 1, "title": "...", "text": "..."}` and run `analyze --input that-file.json --app "Name"`.
