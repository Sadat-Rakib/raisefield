#!/usr/bin/env python3
"""raise-terms: dilution math for a priced round with SAFEs and an option pool, and a term sheet clause scan.

Commands:
  round --pre 4000000 --raise 1000000 --table raise/captable.json [--pool-target 0.10]
        estimate who owns what after the round. captable.json looks like:
        {"holders": {"Founder A": 6000000, "Founder B": 4000000}, "pool": 500000,
         "safes": [{"name": "Angel", "amount": 150000, "cap": 3000000, "discount": 0.2}]}
  scan FILE     flag the clauses in a term sheet or SAFE that are worth asking a lawyer about
This is arithmetic and plain explanations, not legal advice.
Standard library only.
"""
import argparse
import json
import re
import sys

CLAUSES = [
    ("Liquidation preference above 1x", r"\b(1\.5|2|3)\s*[x×]\s*(non-?participating\s+)?liquidation|liquidation preference (of|equal to)\s+(1\.5|two|2|three|3)", "Investors get paid back more than they put in before anyone else in a sale. 1x non-participating is the norm at seed."),
    ("Participating preferred", r"(?<!non-)(?<!non)\bparticipating\b(?!\s+rights?)", "Investors get their money back and then also share the rest. This is expensive for founders in a modest sale."),
    ("Full ratchet anti-dilution", r"full[- ]ratchet", "If a later round is cheaper, investors are repriced to that lower price in full. Broad-based weighted average is the norm."),
    ("Weighted average anti-dilution", r"weighted[- ]average", "Standard protection if a later round is cheaper. Check it's broad-based."),
    ("Redemption rights", r"\bredemption\b|\bredeem\b", "Investors can force the company to buy back their shares after some years. Rare at seed."),
    ("Board seats", r"board (of directors )?(seat|composition|shall consist)|\bboard seat", "Who controls the board. At seed, founders usually keep the majority."),
    ("Protective provisions", r"protective provisions|consent of (the )?(majority|holders) of (the )?(series|preferred)", "Decisions that need investor approval. Check the list is short and normal."),
    ("Drag-along", r"drag[- ]along", "A majority can force everyone to accept a sale. Check who can trigger it and the minimum price."),
    ("Pro rata rights", r"pro[- ]rata|participation right|right of first offer", "Investors can invest again in later rounds to keep their share. Normal."),
    ("Most favored nation", r"most favou?red nation|\bMFN\b", "This SAFE gets the best terms you give any later SAFE. Normal for uncapped SAFEs."),
    ("No valuation cap", r"no (valuation )?cap|uncapped", "Without a cap, early investors take on more risk. Check the discount."),
    ("Exclusivity or no-shop", r"no[- ]shop|exclusiv", "You agree not to talk to other investors for a period. Keep it short, 30 to 45 days."),
    ("Founder vesting", r"vesting|vest\b|reverse vesting", "Founder shares may vest over time. Check credit for time already served."),
    ("Pay-to-play", r"pay[- ]to[- ]play", "Investors who don't join later rounds lose rights. Unusual at seed."),
]


def scan(text):
    flat = " ".join(text.split())
    found = []
    for name, pattern, why in CLAUSES:
        m = re.search(pattern, flat, re.I)
        if m:
            s = max(0, m.start() - 80)
            found.append({"clause": name, "why": why, "quote": "..." + flat[s:m.end() + 80].strip() + "..."})
    return found


def priced_round(pre, raise_amt, table, pool_target=None):
    holders = dict(table.get("holders", {}))
    pool = float(table.get("pool", 0))
    safes = table.get("safes", [])
    existing = sum(holders.values()) + pool
    if existing <= 0:
        raise ValueError("the cap table has no shares")
    top_up, safe_shares = 0.0, {}
    for _ in range(200):  # the price, the SAFE shares and the pool top-up depend on each other
        pre_shares = existing + sum(safe_shares.values()) + top_up
        price = pre / pre_shares
        new_safe = {}
        for s in safes:
            cap_price = s["cap"] / existing if s.get("cap") else price
            disc_price = price * (1 - s.get("discount", 0))
            new_safe[s["name"]] = s["amount"] / min(cap_price, disc_price)
        new_shares = raise_amt / price
        post = pre_shares + new_shares
        want_top_up = top_up
        if pool_target:
            want_top_up = max(0.0, pool_target * post - pool)
        if abs(want_top_up - top_up) < 0.5 and all(abs(new_safe[k] - safe_shares.get(k, 0)) < 0.5 for k in new_safe):
            break
        top_up, safe_shares = want_top_up, new_safe
    pre_shares = existing + sum(safe_shares.values()) + top_up
    price = pre / pre_shares
    new_shares = raise_amt / price
    post = pre_shares + new_shares
    rows = [(k, v, v / existing) for k, v in holders.items()]
    out = []
    for k, v, before in rows:
        out.append({"holder": k, "before": round(before, 4), "after": round(v / post, 4)})
    out.append({"holder": "Option pool", "before": round(pool / existing, 4), "after": round((pool + top_up) / post, 4)})
    for k, v in safe_shares.items():
        out.append({"holder": "SAFE: " + k, "before": 0, "after": round(v / post, 4)})
    out.append({"holder": "New investors", "before": 0, "after": round(new_shares / post, 4)})
    return {"price_per_share": round(price, 6), "post_money": round(pre + raise_amt, 2),
            "pool_top_up_shares": round(top_up), "table": out}


def pct(x):
    return "%.1f%%" % (x * 100)


def main(argv=None):
    p = argparse.ArgumentParser(description="Term sheet helper. Not legal advice.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("round")
    r.add_argument("--pre", type=float, required=True, help="pre-money valuation in USD")
    r.add_argument("--raise", dest="raise_amt", type=float, required=True)
    r.add_argument("--table", required=True)
    r.add_argument("--pool-target", type=float)
    s = sub.add_parser("scan"); s.add_argument("file")
    args = p.parse_args(argv)
    if args.cmd == "round":
        with open(args.table, encoding="utf-8") as f:
            res = priced_round(args.pre, args.raise_amt, json.load(f), args.pool_target)
        print("Price per share $%s, post-money $%s" % (res["price_per_share"], format(round(res["post_money"]), ",")))
        print("%-24s %8s %8s" % ("Holder", "Before", "After"))
        for row in res["table"]:
            print("%-24s %8s %8s" % (row["holder"][:24], pct(row["before"]), pct(row["after"])))
        print("Estimate only. SAFE conversion depends on its exact wording; have a lawyer check it.")
    else:
        with open(args.file, encoding="utf-8") as f:
            found = scan(f.read())
        if not found:
            print("No clauses from the watch list were found. A lawyer should still read it.")
        for x in found:
            print("- %s: %s\n  %s" % (x["clause"], x["why"], x["quote"]))


if __name__ == "__main__":
    main()
