#!/usr/bin/env python3
"""raise-investors: turn researched deals into a checked, ranked list of active investors.

Commands:
  check [--months 12] [--today YYYY-MM-DD] [--verify-links]
        read raise/deals.csv, keep only deals with a source link and a date in the
        last N months, group them by investor, rank by fit, write raise/investors.csv
  sec "keywords" [--months 12]
        US only: list venture funds that filed a Form D with the SEC recently
        (they are raising, so they are active). Needs SEC_USER_AGENT="Name email".
Standard library only.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request

DEAL_FIELDS = ["investor", "startup", "date", "round", "amount_usd", "country", "sector", "source_url", "investor_url", "notes"]
OUT_FIELDS = ["rank", "investor", "score", "deals_last_12m", "latest_deal", "countries", "sectors", "rounds", "why", "evidence", "website"]

STAGES = {
    "pre-seed": ["pre-seed", "preseed", "pre seed", "angel", "friends and family"],
    "seed": ["seed", "seed+", "seed extension"],
    "series a": ["series a", "a round"],
    "series b": ["series b"],
}
UA = "Raisefield/1.0 (+https://github.com/Sadat-Rakib/raisefield)"


def norm_name(s):
    s = re.sub(r"[^a-z0-9 ]+", " ", (s or "").lower())
    s = re.sub(r"\b(the|llc|lp|ltd|inc|fund|funds|capital|ventures|venture|partners|vc)\b", " ", s)
    return " ".join(s.split())


def parse_date(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%Y-%m", "%d %b %Y", "%b %d, %Y", "%B %d, %Y", "%d %B %Y", "%Y/%m/%d"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def stage_of(text):
    t = (text or "").lower()
    for stage, words in STAGES.items():
        if any(w in t for w in words):
            return stage
    return None


def words(s):
    return set(w for w in re.split(r"[^a-z0-9]+", (s or "").lower()) if len(w) > 2)


def read_deals(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(f)]


def validate(rows, today, months):
    cutoff = today - dt.timedelta(days=int(months * 30.44))
    good, bad = [], []
    for r in rows:
        why = []
        if not r.get("investor"):
            why.append("no investor name")
        url = r.get("source_url", "")
        if not re.match(r"^https?://[^\s/]+\.[^\s/]+", url):
            why.append("no source link")
        d = parse_date(r.get("date"))
        if not d:
            why.append("date missing or unreadable (use YYYY-MM-DD)")
        elif d > today:
            why.append("date is in the future")
        elif d < cutoff:
            why.append("older than %d months" % months)
        if why:
            bad.append(dict(r, reason="; ".join(why)))
        else:
            good.append(dict(r, _date=d))
    return good, bad


def dedupe(deals):
    seen, out = set(), []
    for d in deals:
        key = (norm_name(d["investor"]), norm_name(d.get("startup")), d["_date"].isoformat()[:7])
        if key in seen:
            continue
        seen.add(key)
        out.append(d)
    return out


def rank(deals, cfg, today):
    want_stage = (cfg.get("stage") or "").lower()
    want_sectors = set()
    for s in cfg.get("sectors", []):
        want_sectors |= words(s)
    want_places = set()
    for s in cfg.get("regions", []) + [cfg.get("country_name", ""), cfg.get("country", "")]:
        want_places |= words(s)
    groups = {}
    for d in deals:
        groups.setdefault(norm_name(d["investor"]), []).append(d)
    out = []
    for key, ds in groups.items():
        ds.sort(key=lambda x: x["_date"], reverse=True)
        name = max((d["investor"] for d in ds), key=len)
        stages = [stage_of(d.get("round")) for d in ds]
        sector_hits = [d for d in ds if want_sectors & words(d.get("sector") + " " + d.get("notes", ""))]
        place_hits = [d for d in ds if want_places & words(d.get("country"))]
        stage_hits = [s for s in stages if s and want_stage and s == want_stage]
        days = (today - ds[0]["_date"]).days
        score = 0.0
        score += 30 * len(stage_hits) / len(ds) if want_stage else 0
        score += 30 * len(sector_hits) / len(ds) if want_sectors else 0
        score += 25 * len(place_hits) / len(ds) if want_places else 0
        score += min(10, 4 * len(ds))
        score += 5 * max(0, 1 - days / 365)
        why = []
        if stage_hits:
            why.append("%d of %d deals at %s" % (len(stage_hits), len(ds), want_stage))
        if sector_hits:
            why.append("%d in your sector" % len(sector_hits))
        if place_hits:
            why.append("%d in your region" % len(place_hits))
        why.append("latest deal %s (%s)" % (ds[0]["_date"].isoformat(), ds[0].get("startup") or "undisclosed"))
        out.append({
            "investor": name,
            "score": round(score, 1),
            "deals_last_12m": len(ds),
            "latest_deal": ds[0]["_date"].isoformat(),
            "countries": ", ".join(sorted({d["country"] for d in ds if d.get("country")})),
            "sectors": ", ".join(sorted({d["sector"] for d in ds if d.get("sector")})),
            "rounds": ", ".join(sorted({d["round"] for d in ds if d.get("round")})),
            "why": "; ".join(why),
            "evidence": " ".join(sorted({d["source_url"] for d in ds})),
            "website": next((d["investor_url"] for d in ds if d.get("investor_url")), ""),
        })
    out.sort(key=lambda r: (-r["score"], r["investor"].lower()))
    for i, r in enumerate(out, 1):
        r["rank"] = i
    return out


def verify_links(deals):
    dead = []
    for d in deals:
        try:
            req = urllib.request.Request(d["source_url"], method="HEAD", headers={"User-Agent": UA})
            urllib.request.urlopen(req, timeout=10)
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                dead.append(d)
        except Exception:
            pass  # a timeout or block is not proof the page is gone
    return dead


def cmd_check(args):
    path = os.path.join(args.dir, "deals.csv")
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(DEAL_FIELDS)
        sys.exit("Created an empty %s. Add one row per deal you found, then run check again." % path)
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    cfg = {}
    if os.path.exists(os.path.join(args.dir, "config.json")):
        with open(os.path.join(args.dir, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    good, bad = validate(read_deals(path), today, args.months)
    good = dedupe(good)
    if args.verify_links:
        dead = verify_links(good)
        for d in dead:
            good.remove(d)
            bad.append(dict(d, reason="source link is gone (404)"))
    ranked = rank(good, cfg, today)
    with open(os.path.join(args.dir, "investors.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=OUT_FIELDS)
        w.writeheader()
        w.writerows(ranked)
    with open(os.path.join(args.dir, "deals-rejected.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=DEAL_FIELDS + ["reason"], extrasaction="ignore")
        w.writeheader()
        w.writerows(bad)
    print("%d deals kept, %d rejected (see deals-rejected.csv)" % (len(good), len(bad)))
    print("%d active investors ranked in %s" % (len(ranked), os.path.join(args.dir, "investors.csv")))
    for r in ranked[:10]:
        print("%2d. %s (score %s): %s" % (r["rank"], r["investor"], r["score"], r["why"]))


def sec_query(keywords, months, today):
    start = today - dt.timedelta(days=int(months * 30.44))
    q = '"Venture Capital Fund"' + (" " + keywords if keywords else "")
    params = {"q": q, "forms": "D", "dateRange": "custom", "startdt": start.isoformat(), "enddt": today.isoformat()}
    return "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(params)


def parse_sec(data):
    out = {}
    for h in data.get("hits", {}).get("hits", []):
        src = h.get("_source", {})
        names = src.get("display_names") or []
        if not names:
            continue
        name = re.sub(r"\s*\(CIK \d+\)\s*$", "", names[0]).strip()
        adsh = (h.get("_id") or "").split(":")[0]
        ciks = src.get("ciks") or [""]
        cik = ciks[0].lstrip("0")
        url = "https://www.sec.gov/Archives/edgar/data/%s/%s/" % (cik, adsh.replace("-", "")) if cik and adsh else ""
        date = src.get("file_date", "")
        if name not in out or date > out[name]["filed"]:
            out[name] = {"fund": name, "filed": date, "form": src.get("form", "D"), "link": url}
    return sorted(out.values(), key=lambda r: r["filed"], reverse=True)


def cmd_sec(args):
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if not re.search(r"\S+@\S+\.\S+", ua):
        sys.exit('The SEC asks every caller to say who they are. Set SEC_USER_AGENT="Your Name you@example.com" and run again.')
    today = dt.date.today()
    req = urllib.request.Request(sec_query(args.keywords, args.months, today), headers={"User-Agent": ua, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            rows = parse_sec(json.loads(r.read().decode("utf-8")))
    except (OSError, ValueError) as e:
        sys.exit("Could not reach SEC EDGAR search (%s). Try again later or skip this step." % e)
    path = os.path.join(args.dir, "sec-funds.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["fund", "filed", "form", "link"])
        w.writeheader()
        w.writerows(rows)
    print("%d US venture funds filed a Form D in the last %d months. Saved to %s" % (len(rows), args.months, path))
    print("These are leads: look up each fund's recent deals before adding them to deals.csv.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Find and rank active investors.")
    p.add_argument("--dir", default="raise")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("--months", type=int, default=12); c.add_argument("--today"); c.add_argument("--verify-links", action="store_true")
    s = sub.add_parser("sec"); s.add_argument("keywords", nargs="?", default=""); s.add_argument("--months", type=int, default=12)
    args = p.parse_args(argv)
    os.makedirs(args.dir, exist_ok=True)
    {"check": cmd_check, "sec": cmd_sec}[args.cmd](args)


if __name__ == "__main__":
    main()
