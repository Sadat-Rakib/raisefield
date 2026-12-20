#!/usr/bin/env python3
"""raise-updates: a monthly investor update drafted from a few numbers.

Usage: update.py [--dir raise] [--month 2026-11]
Reads raise/metrics.json, writes raise/updates/<month>.md.
metrics.json:
  {"months": [{"month": "2026-10", "revenue": 4200, "customers": 310, "cash": 182000, "burn": 21000},
              {"month": "2026-11", "revenue": 5100, "customers": 362, "cash": 165000, "burn": 19500}],
   "highlights": ["Signed 3 distributors in Accra"], "lowlights": ["Android release slipped two weeks"],
   "asks": ["Intros to retail distributors in Ghana"]}
Standard library only.
"""
import argparse
import json
import os
import sys


def change(cur, prev):
    if prev in (None, 0) or cur is None:
        return ""
    return " (%+.0f%% vs last month)" % ((cur - prev) / prev * 100)


def money(x):
    return "$%s" % format(round(x), ",")


def draft(data, month=None, startup="We"):
    months = data.get("months", [])
    if not months:
        raise ValueError("metrics.json has no months")
    months = sorted(months, key=lambda m: m["month"])
    idx = len(months) - 1 if not month else next((i for i, m in enumerate(months) if m["month"] == month), None)
    if idx is None:
        raise ValueError("month %s not in metrics.json" % month)
    cur = months[idx]
    prev = months[idx - 1] if idx > 0 else {}
    lines = ["Subject: %s update, %s" % (startup, cur["month"]), "", "Hi all,", "",
             "[WRITE: one line on the month, honest and specific]", "", "**Numbers**", ""]
    for key, label, fmt in (("revenue", "Revenue", money), ("customers", "Customers", lambda v: format(v, ",")),
                            ("burn", "Net burn", money), ("cash", "Cash in the bank", money)):
        if key in cur:
            lines.append("- %s: %s%s" % (label, fmt(cur[key]), change(cur[key], prev.get(key))))
    if cur.get("cash") and cur.get("burn"):
        lines.append("- Runway: %.0f months" % (cur["cash"] / cur["burn"]))
    for key, label in (("highlights", "Wins"), ("lowlights", "What didn't go well"), ("asks", "How you can help")):
        items = data.get(key) or []
        if items:
            lines += ["", "**%s**" % label, ""] + ["- " + x for x in items]
    lines += ["", "Thanks for the support,", "[WRITE: founder name]"]
    return "\n".join(lines) + "\n", cur["month"]


def main(argv=None):
    p = argparse.ArgumentParser(description="Draft a monthly investor update.")
    p.add_argument("--dir", default="raise")
    p.add_argument("--month")
    args = p.parse_args(argv)
    path = os.path.join(args.dir, "metrics.json")
    if not os.path.exists(path):
        sys.exit("Missing raise/metrics.json. See SKILL.md for its format.")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    startup = "We"
    cfgp = os.path.join(args.dir, "config.json")
    if os.path.exists(cfgp):
        with open(cfgp, encoding="utf-8") as f:
            startup = json.load(f).get("startup", startup)
    try:
        text, month = draft(data, args.month, startup)
    except ValueError as e:
        sys.exit(str(e))
    os.makedirs(os.path.join(args.dir, "updates"), exist_ok=True)
    out = os.path.join(args.dir, "updates", "%s.md" % month)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    print("Wrote", out)


if __name__ == "__main__":
    main()
