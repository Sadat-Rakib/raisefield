#!/usr/bin/env python3
"""raise-coach: the hard questions an investor will ask, built from your own numbers.

Usage: coach.py [--dir raise] [--investor "Name"]
Writes raise/coach.md. Standard library only.
"""
import argparse
import csv
import json
import os

CORE = [
    ("Problem", "Who has this problem badly enough to pay today, and how do you know?", "a named customer type, and proof: interviews, a waitlist or payments"),
    ("Product", "What does a customer do in their first five minutes?", "a concrete walkthrough, not a feature list"),
    ("Why now", "Why couldn't this have worked five years ago?", "one change in tech, behavior or rules"),
    ("Competition", "What stops a bigger company from copying this?", "what you know or own that they don't"),
    ("Go-to-market", "How do you get your first 100 paying customers, and what does each cost?", "one channel, a cost per customer and a timeline"),
    ("Team", "Why are you the people to build this?", "relevant experience or an unfair insight"),
    ("Money", "What exactly will this round pay for, and where does it get you?", "hires and milestones that make the next round easy"),
    ("Risk", "What is the most likely reason this fails?", "an honest answer and what you're doing about it"),
]


def load(d, name):
    p = os.path.join(d, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return None


def data_questions(d):
    qs = []
    model = load(d, "model.json")
    if model:
        s = model["summary"]
        a = model.get("assumptions", {})
        if s.get("ltv_to_cac") is not None and s["ltv_to_cac"] < 3:
            qs.append(("Unit economics", "Your LTV to CAC is %.1fx. Investors look for 3x. How does that improve?" % s["ltv_to_cac"],
                       "which lever moves (price, churn or CAC), by how much, and the evidence"))
        if a.get("churn_monthly", 0) > 0.05:
            qs.append(("Retention", "You assume %.1f%% of customers leave every month. Why so many, and how do you bring it down?" % (a["churn_monthly"] * 100),
                       "the main reason customers leave and a fix you've tested"))
        if s.get("runs_out_of_cash_month"):
            qs.append(("Runway", "Your model runs out of cash in month %d. What's the plan?" % s["runs_out_of_cash_month"],
                       "a bigger raise, lower costs or an earlier milestone"))
        if not s.get("break_even_month"):
            qs.append(("Profitability", "Your model never breaks even. When does this make money?", "the path and the assumptions that change"))
        elif s["break_even_month"] > 24:
            qs.append(("Profitability", "Break-even is in month %d. What has to go right for that?" % s["break_even_month"], "the two or three key assumptions"))
        qs.append(("Assumptions", "Your growth assumes new customers grow %.0f%% a month. What's that based on?" % (a.get("growth_rate", 0) * 100),
                   "early data or a comparable company"))
    market = load(d, "market.json")
    if market:
        if market.get("assumptions"):
            qs.append(("Market", "%d of your market inputs have no source. How confident are you in them?" % len(market["assumptions"]),
                       "why each estimate is reasonable, or a source"))
        bu = market.get("bottom_up")
        if bu:
            qs.append(("Market", "Your SOM means about %s paying customers. Who are the first thousand?" % format(bu["customers_at_som"], ","),
                       "a specific segment and how you reach it"))
    comp = load(d, "competitors.json")
    if comp:
        for r in comp.get("rivals", [])[:2]:
            if r.get("weak_point"):
                qs.append(("Competition", "%s's users complain about %s. How do you avoid the same problem at scale?" % (r["app"], r["weak_point"]),
                           "what in your product or model prevents it"))
    return qs


def investor_questions(d, name):
    path = os.path.join(d, "investors.csv")
    if not (name and os.path.exists(path)):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["investor"].lower() == name.lower():
                return [("This investor", "Why are we a fit for you? (They: %s.)" % row["why"], "connect your startup to their recent deals"),
                        ("This investor", "How is this different from the companies we already back in %s?" % (row.get("sectors") or "this space"),
                         "a clear difference, and no conflict with their portfolio")]
    return []


def build(d, investor=None):
    qs = investor_questions(d, investor) + data_questions(d) + CORE
    lines = ["# Pitch practice" + (": " + investor if investor else ""), "",
             "Answer each out loud in under a minute. The first ones come from your own numbers.", ""]
    for i, (topic, q, good) in enumerate(qs, 1):
        lines += ["%d. **%s:** %s" % (i, topic, q), "   A strong answer gives: %s." % good, ""]
    return "\n".join(lines), len(qs)


def main(argv=None):
    p = argparse.ArgumentParser(description="Investor question practice.")
    p.add_argument("--dir", default="raise")
    p.add_argument("--investor")
    args = p.parse_args(argv)
    os.makedirs(args.dir, exist_ok=True)
    text, n = build(args.dir, args.investor)
    path = os.path.join(args.dir, "coach.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print("Wrote %d questions to %s" % (n, path))


if __name__ == "__main__":
    main()
