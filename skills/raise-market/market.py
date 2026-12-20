#!/usr/bin/env python3
"""raise-market: TAM, SAM and SOM, top down and bottom up, with a source on every input.

Usage: market.py [--dir raise] [--input raise/market-inputs.json]
Standard library only.
"""
import argparse
import json
import os
import sys

TD_KEYS = ["category_spend", "sam_share", "som_share"]
BU_KEYS = ["customers", "sam_share", "price_per_year", "som_share"]


def money(x):
    for unit, div in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(x) >= div:
            return "$%s%s" % (("%.1f" % (x / div)).rstrip("0").rstrip("."), unit)
    return "$%.0f" % x


def _get(block, key, where, problems):
    item = block.get(key)
    if not isinstance(item, dict) or "value" not in item:
        problems.append("%s.%s is missing" % (where, key))
        return None
    try:
        v = float(item["value"])
    except (TypeError, ValueError):
        problems.append("%s.%s is not a number" % (where, key))
        return None
    if key.endswith("share") and not 0 < v <= 1:
        problems.append("%s.%s should be a fraction between 0 and 1 (got %s)" % (where, key, v))
    if v < 0:
        problems.append("%s.%s is negative" % (where, key))
    return v


def size(inputs):
    problems, assumptions = [], []
    for where, keys in (("top_down", TD_KEYS), ("bottom_up", BU_KEYS)):
        block = inputs.get(where) or {}
        for k in keys:
            item = block.get(k) or {}
            src = str(item.get("source", "")).strip()
            if not src:
                problems.append("%s.%s has no source" % (where, k))
            elif src.lower() == "assumption":
                assumptions.append("%s.%s (%s)" % (where, k, item.get("note", "no note")))
    res = {"currency": inputs.get("currency", "USD")}
    td = inputs.get("top_down")
    if td:
        spend, sam, som = (_get(td, k, "top_down", problems) for k in TD_KEYS)
        if None not in (spend, sam, som):
            res["top_down"] = {"tam": spend, "sam": spend * sam, "som": spend * sam * som}
    bu = inputs.get("bottom_up")
    if bu:
        cust, sam, price, som = (_get(bu, k, "bottom_up", problems) for k in BU_KEYS)
        if None not in (cust, sam, price, som):
            tam = cust * price
            res["bottom_up"] = {"tam": tam, "sam": tam * sam, "som": tam * sam * som,
                                "customers_at_som": round(cust * sam * som)}
    if "top_down" in res and "bottom_up" in res:
        a, b = res["top_down"]["som"], res["bottom_up"]["som"]
        ratio = max(a, b) / min(a, b) if min(a, b) > 0 else float("inf")
        res["som_ratio"] = round(ratio, 2)
        if ratio > 3:
            problems.append("top down and bottom up SOM differ by %.1fx; check the shares and the price" % ratio)
    res["problems"] = problems
    res["assumptions"] = assumptions
    return res


def summary_md(res):
    lines = ["# Market size", ""]
    for key, label in (("bottom_up", "Bottom up"), ("top_down", "Top down")):
        if key in res:
            m = res[key]
            lines.append("**%s:** TAM %s, SAM %s, SOM %s" % (label, money(m["tam"]), money(m["sam"]), money(m["som"])))
    if "bottom_up" in res:
        lines.append("")
        lines.append("Bottom up SOM means about %s paying customers." % format(res["bottom_up"]["customers_at_som"], ","))
    if res["assumptions"]:
        lines += ["", "## Assumptions (no source)", ""] + ["- " + a for a in res["assumptions"]]
    if res["problems"]:
        lines += ["", "## Check these", ""] + ["- " + p for p in res["problems"]]
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="Size a market top down and bottom up.")
    p.add_argument("--dir", default="raise")
    p.add_argument("--input")
    args = p.parse_args(argv)
    path = args.input or os.path.join(args.dir, "market-inputs.json")
    if not os.path.exists(path):
        sys.exit("Missing %s. See SKILL.md for its format." % path)
    with open(path, encoding="utf-8") as f:
        res = size(json.load(f))
    os.makedirs(args.dir, exist_ok=True)
    with open(os.path.join(args.dir, "market.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    md = summary_md(res)
    with open(os.path.join(args.dir, "market.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(md)


if __name__ == "__main__":
    main()
