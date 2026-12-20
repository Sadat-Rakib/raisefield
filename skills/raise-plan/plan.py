#!/usr/bin/env python3
"""raise-plan: build a business plan skeleton from the raise/ data, then check the finished plan.

Commands:
  skeleton   write raise/plan.md with the nine sections and every number filled in
  check      check raise/plan.md: all sections there, no gaps left, numbers match the data
Standard library only.
"""
import argparse
import json
import os
import re
import sys

SECTIONS = ["Summary", "Problem", "Solution", "Market", "Competition",
            "Business model", "Go-to-market", "Team", "Financials and the ask"]
GAP = "[WRITE:"


def load(d, name):
    p = os.path.join(d, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return None


def money(x):
    if x is None:
        return "n/a"
    for unit, div in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(x) >= div:
            return "$%s%s" % (("%.1f" % (x / div)).rstrip("0").rstrip("."), unit)
    return "$%s" % format(round(x), ",")


def key_numbers(d):
    """The numbers the plan must agree with, as display strings."""
    nums = {}
    cfg = load(d, "config.json") or {}
    model = load(d, "model.json")
    market = load(d, "market.json")
    if model:
        s = model["summary"]
        if s.get("total_raise"):
            nums["raise"] = money(s["total_raise"])
        if s.get("revenue_year_1") is not None:
            nums["revenue year 1"] = money(s["revenue_year_1"])
        if s.get("revenue_year_3") is not None:
            nums["revenue year 3"] = money(s["revenue_year_3"])
        if s.get("break_even_month"):
            nums["break-even month"] = "month %d" % s["break_even_month"]
        if s.get("ltv_to_cac"):
            nums["LTV to CAC"] = "%.1fx" % s["ltv_to_cac"]
    if market:
        m = market.get("bottom_up") or market.get("top_down")
        if m:
            nums["TAM"] = money(m["tam"])
            nums["SAM"] = money(m["sam"])
            nums["SOM"] = money(m["som"])
    if cfg.get("raise") and "raise" not in nums:
        nums["raise"] = money(cfg["raise"])
    return nums


def skeleton(d):
    cfg = load(d, "config.json") or {}
    comp = load(d, "competitors.json") or {}
    model = load(d, "model.json")
    nums = key_numbers(d)
    name = cfg.get("startup", "Your startup")
    out = ["# %s: business plan" % name, ""]
    out += ["## Summary", "", "%s is %s." % (name, cfg.get("idea", GAP + " one line on what you do]")),
            "%s Who it's for, why now, and the ask: %s.]" % (GAP, nums.get("raise", "the amount")), ""]
    out += ["## Problem", "", GAP + " the pain, who feels it, and what it costs them today]", ""]
    out += ["## Solution", "", GAP + " what the product does, in three plain sentences]", ""]
    out += ["## Market", ""]
    if "SOM" in nums:
        out += ["- TAM: %s" % nums["TAM"], "- SAM: %s" % nums["SAM"], "- SOM: %s" % nums["SOM"],
                "", GAP + " one sentence on how these were sized; see raise/market.md]", ""]
    else:
        out += [GAP + " run raise-market first]", ""]
    out += ["## Competition", ""]
    for r in comp.get("rivals", []):
        out.append("- **%s:** %s" % (r.get("app"), r.get("evidence")))
    out += ["", GAP + " the gap you win in, and why rivals can't close it fast]", ""]
    out += ["## Business model", "", GAP + " who pays, how much, how often]", ""]
    if model:
        s = model["summary"]
        out += ["- Price: $%s a month" % s["arpu_monthly"], "- Gross margin: %d%%" % round(s["gross_margin"] * 100),
                "- LTV to CAC: %s" % nums.get("LTV to CAC", "n/a"), "- CAC payback: %s months" % s["payback_months"], ""]
    out += ["## Go-to-market", "", GAP + " the first 100 customers: channel, cost, timeline]", ""]
    out += ["## Team", "", GAP + " who, and why this team wins]", ""]
    out += ["## Financials and the ask", ""]
    if model:
        out += ["- Revenue year 1: %s" % nums.get("revenue year 1"), "- Revenue year 3: %s" % nums.get("revenue year 3"),
                "- Break-even: %s" % nums.get("break-even month", "not within the model"),
                "- Raising: %s" % nums.get("raise", "n/a"), "", GAP + " what the money buys and the milestones it reaches]", ""]
    else:
        out += [GAP + " run raise-model first]", ""]
    return "\n".join(out)


def check(d):
    path = os.path.join(d, "plan.md")
    if not os.path.exists(path):
        return ["raise/plan.md does not exist. Run: plan.py skeleton"]
    with open(path, encoding="utf-8") as f:
        text = f.read()
    problems = []
    heads = [h.strip().lower() for h in re.findall(r"^##\s+(.+)$", text, re.M)]
    for s in SECTIONS:
        if s.lower() not in heads:
            problems.append("missing section: %s" % s)
    gaps = text.count(GAP)
    if gaps:
        problems.append("%d [WRITE: ...] gaps still to fill" % gaps)
    for label, val in key_numbers(d).items():
        if val not in text:
            problems.append("%s should read %s (from the data) but that figure isn't in the plan" % (label, val))
    return problems


def main(argv=None):
    p = argparse.ArgumentParser(description="Business plan skeleton and checks.")
    p.add_argument("--dir", default="raise")
    sub = p.add_subparsers(dest="cmd", required=True)
    sk = sub.add_parser("skeleton"); sk.add_argument("--force", action="store_true")
    sub.add_parser("check")
    args = p.parse_args(argv)
    os.makedirs(args.dir, exist_ok=True)
    if args.cmd == "skeleton":
        path = os.path.join(args.dir, "plan.md")
        if os.path.exists(path) and not args.force:
            sys.exit("raise/plan.md already exists. Use --force to overwrite it.")
        with open(path, "w", encoding="utf-8") as f:
            f.write(skeleton(args.dir))
        print("Wrote", path, "- now replace every [WRITE: ...] gap.")
    else:
        problems = check(args.dir)
        if problems:
            print("The plan needs work:")
            for x in problems:
                print("-", x)
            sys.exit(1)
        print("Plan looks complete and its numbers match the data.")


if __name__ == "__main__":
    main()
