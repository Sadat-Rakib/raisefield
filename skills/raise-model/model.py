#!/usr/bin/env python3
"""raise-model: a 36 month financial model from a short list of assumptions.

Usage: model.py [--dir raise] [--input raise/assumptions.json]
Writes raise/model.json (summary + every month) and raise/model.csv.
Standard library only.
"""
import argparse
import csv
import json
import os
import sys

DEFAULTS = {
    "months": 36,
    "start_cash": 0,
    "raise": 0,
    "raise_month": 1,
    "price_per_month": 10,
    "new_customers_month1": 50,
    "growth_rate": 0.10,
    "max_new_per_month": 100000,
    "churn_monthly": 0.05,
    "cogs_pct": 0.20,
    "cac": 20,
    "team": [],
    "other_costs_monthly": 1000,
    "other_costs_growth": 0.0,
}

REQUIRED = ["price_per_month", "new_customers_month1", "churn_monthly", "cac"]


def validate(a):
    problems = []
    for k in REQUIRED:
        if k not in a:
            problems.append("missing %s" % k)
    for k in ("churn_monthly", "cogs_pct", "growth_rate"):
        v = a.get(k, DEFAULTS[k])
        if not 0 <= v < 1:
            problems.append("%s should be a fraction between 0 and 1 (got %s)" % (k, v))
    if a.get("months", 36) < 1 or a.get("months", 36) > 120:
        problems.append("months should be between 1 and 120")
    return problems


def run(assumptions):
    a = dict(DEFAULTS)
    a.update(assumptions)
    problems = validate(assumptions)
    if problems:
        raise ValueError("; ".join(problems))
    rows = []
    customers = 0.0
    cash = float(a["start_cash"])
    for m in range(1, int(a["months"]) + 1):
        new = min(a["new_customers_month1"] * (1 + a["growth_rate"]) ** (m - 1), a["max_new_per_month"])
        lost = customers * a["churn_monthly"]
        customers = customers - lost + new
        revenue = customers * a["price_per_month"]
        cogs = revenue * a["cogs_pct"]
        marketing = new * a["cac"]
        payroll = sum(t["salary"] for t in a["team"] if t.get("start", 1) <= m and m <= t.get("end", 10 ** 6))
        other = a["other_costs_monthly"] * (1 + a["other_costs_growth"]) ** (m - 1)
        net = revenue - cogs - marketing - payroll - other
        funding = a["raise"] if m == a["raise_month"] else 0
        cash += net + funding
        rows.append({
            "month": m, "new_customers": round(new), "customers": round(customers),
            "revenue": round(revenue, 2), "cogs": round(cogs, 2), "gross_profit": round(revenue - cogs, 2),
            "marketing": round(marketing, 2), "payroll": round(payroll, 2), "other": round(other, 2),
            "net": round(net, 2), "funding": funding, "cash": round(cash, 2),
        })
    return summarize(a, rows)


def summarize(a, rows):
    arpu = a["price_per_month"]
    gm = 1 - a["cogs_pct"]
    churn = a["churn_monthly"]
    ltv = arpu * gm / churn if churn > 0 else None
    s = {
        "arpu_monthly": arpu,
        "gross_margin": round(gm, 4),
        "ltv": round(ltv, 2) if ltv else None,
        "cac": a["cac"],
        "ltv_to_cac": round(ltv / a["cac"], 2) if ltv and a["cac"] else None,
        "payback_months": round(a["cac"] / (arpu * gm), 1) if arpu * gm > 0 else None,
    }
    for y in (1, 2, 3):
        yr = rows[(y - 1) * 12: y * 12]
        if len(yr) == 12:
            s["revenue_year_%d" % y] = round(sum(r["revenue"] for r in yr), 2)
            s["customers_end_year_%d" % y] = yr[-1]["customers"]
    be = next((r["month"] for r in rows if r["net"] >= 0 and all(x["net"] >= 0 for x in rows[r["month"] - 1:])), None)
    s["break_even_month"] = be
    worst = min(rows, key=lambda r: r["net"])
    s["peak_burn"] = round(-worst["net"], 2) if worst["net"] < 0 else 0
    s["peak_burn_month"] = worst["month"] if worst["net"] < 0 else None
    low = min(rows, key=lambda r: r["cash"])
    s["lowest_cash"] = low["cash"]
    s["lowest_cash_month"] = low["month"]
    out = next((r["month"] for r in rows if r["cash"] < 0), None)
    s["runs_out_of_cash_month"] = out
    s["total_raise"] = a["raise"]
    warnings = []
    if s["ltv_to_cac"] is not None and s["ltv_to_cac"] < 3:
        warnings.append("LTV to CAC is %.1fx. Investors usually look for 3x or more." % s["ltv_to_cac"])
    if out:
        warnings.append("Cash runs out in month %d. Raise more, cut costs or grow faster." % out)
    if be is None:
        warnings.append("The model does not break even within %d months." % len(rows))
    s["warnings"] = warnings
    return {"summary": s, "months": rows, "assumptions": a}


def main(argv=None):
    p = argparse.ArgumentParser(description="Build a 36 month financial model.")
    p.add_argument("--dir", default="raise")
    p.add_argument("--input")
    args = p.parse_args(argv)
    path = args.input or os.path.join(args.dir, "assumptions.json")
    if not os.path.exists(path):
        sys.exit("Missing %s. See SKILL.md for its format." % path)
    with open(path, encoding="utf-8") as f:
        try:
            model = run(json.load(f))
        except ValueError as e:
            sys.exit("Fix the assumptions: %s" % e)
    os.makedirs(args.dir, exist_ok=True)
    with open(os.path.join(args.dir, "model.json"), "w", encoding="utf-8") as f:
        json.dump(model, f, indent=2)
    with open(os.path.join(args.dir, "model.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(model["months"][0].keys()))
        w.writeheader()
        w.writerows(model["months"])
    s = model["summary"]
    print("Year 1 revenue: $%s | Year 3 revenue: $%s" % (format(round(s.get("revenue_year_1", 0)), ","), format(round(s.get("revenue_year_3", 0)), ",")))
    print("LTV:CAC %sx | payback %s months | break-even month %s" % (s["ltv_to_cac"], s["payback_months"], s["break_even_month"]))
    print("Peak burn $%s (month %s) | lowest cash $%s (month %s)" % (format(round(s["peak_burn"]), ","), s["peak_burn_month"], format(round(s["lowest_cash"]), ","), s["lowest_cash_month"]))
    for w in s["warnings"]:
        print("WARNING:", w)
    print("Wrote", os.path.join(args.dir, "model.json"), "and model.csv")


if __name__ == "__main__":
    main()
