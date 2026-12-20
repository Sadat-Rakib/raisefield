#!/usr/bin/env python3
"""raise-scout: find rival apps, read their recent App Store reviews, count the complaints.

Commands:
  search "words" [--country us]          list matching apps
  reviews APP_ID [--country us] [--pages 10]   save up to 500 recent reviews
  analyze [--input FILE --app NAME]       sort 1-2 star reviews into themes

Everything is written under ./raise (change with --dir).
Standard library only.
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request

UA = "Raisefield/1.0 (+https://github.com/Sadat-Rakib/raisefield)"

# Themes and the words that signal them. Matching is on whole words, lower case.
THEMES = {
    "fees and pricing": ["fee", "fees", "price", "prices", "pricing", "expensive", "overpriced", "charge",
                          "charged", "charges", "subscription", "cost", "costs", "money", "refund", "refunds"],
    "cancellations and no-shows": ["cancel", "cancelled", "canceled", "cancellation", "cancels", "no-show",
                                    "no show", "didn't show", "never showed", "late", "stood up"],
    "customer support": ["support", "customer service", "help", "response", "respond", "responded",
                          "nobody", "no one", "ignored", "chat", "email", "contact"],
    "bugs and crashes": ["bug", "bugs", "crash", "crashes", "crashing", "glitch", "glitchy", "freeze",
                          "freezes", "broken", "error", "errors", "doesn't work", "not working", "slow", "update"],
    "trust and safety": ["scam", "fraud", "unsafe", "safety", "stolen", "theft", "trust", "fake", "police"],
    "payments": ["payment", "payments", "paid", "pay", "card", "billing", "billed", "payout", "payouts", "wallet"],
    "account and login": ["login", "log in", "account", "password", "verification", "verify", "locked", "banned", "sign in"],
    "availability": ["available", "availability", "no one available", "not available", "area", "coverage", "out of stock", "waitlist"],
}


def out_dir(args):
    d = args.dir
    os.makedirs(d, exist_ok=True)
    return d


def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except (OSError, ValueError) as e:
        raise NetworkError("Could not reach Apple's App Store feed (%s). If your network blocks it, paste reviews into a file and run: scout.py analyze --input FILE --app NAME" % e)


class NetworkError(Exception):
    pass


def search_url(term, country, limit=15):
    q = urllib.parse.urlencode({"term": term, "entity": "software", "country": country, "limit": limit})
    return "https://itunes.apple.com/search?" + q


def reviews_url(app_id, country, page):
    return "https://itunes.apple.com/%s/rss/customerreviews/page=%d/id=%s/sortby=mostrecent/json" % (country, page, app_id)


def parse_search(data):
    apps = []
    for r in data.get("results", []):
        apps.append({
            "id": str(r.get("trackId")),
            "name": r.get("trackName"),
            "seller": r.get("sellerName"),
            "rating": round(r.get("averageUserRating") or 0, 2),
            "ratings": r.get("userRatingCount") or 0,
            "url": r.get("trackViewUrl"),
        })
    apps.sort(key=lambda a: -a["ratings"])
    return apps


def parse_reviews(data):
    """Turn one page of Apple's review feed into plain review dicts."""
    feed = data.get("feed", {})
    entries = feed.get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    out = []
    for e in entries:
        if "im:rating" not in e:  # the first entry on page 1 can be the app itself
            continue
        out.append({
            "id": e.get("id", {}).get("label"),
            "rating": int(e["im:rating"]["label"]),
            "title": e.get("title", {}).get("label", ""),
            "text": e.get("content", {}).get("label", ""),
            "date": e.get("updated", {}).get("label", ""),
        })
    return out


def app_name_from_feed(data):
    title = data.get("feed", {}).get("title", {}).get("label", "")
    m = re.match(r"(?:iTunes Store|App Store): Customer Reviews - (.+)", title)
    return m.group(1) if m else title


def themes_for(text):
    t = " " + re.sub(r"[^a-z0-9' -]+", " ", text.lower()) + " "
    hits = []
    for theme, words in THEMES.items():
        for w in words:
            if (" " + w + " ") in t:
                hits.append(theme)
                break
    return hits


def analyze_reviews(reviews):
    low = [r for r in reviews if r.get("rating", 5) <= 2]
    counts = {k: 0 for k in THEMES}
    examples = {k: [] for k in THEMES}
    for r in low:
        text = (r.get("title", "") + ". " + r.get("text", "")).strip()
        for th in themes_for(text):
            counts[th] += 1
            if len(examples[th]) < 3:
                quote = r.get("text", "").strip().replace("\n", " ")
                examples[th].append(quote[:220] + ("..." if len(quote) > 220 else ""))
    ranked = sorted(((c, k) for k, c in counts.items()), reverse=True)
    top_count, top = ranked[0] if ranked else (0, None)
    result = {
        "reviews_read": len(reviews),
        "low_reviews": len(low),
        "themes": {k: counts[k] for k in sorted(counts, key=lambda k: -counts[k])},
    }
    if low and top_count >= 5:
        result["weak_point"] = top
        result["evidence"] = "%d of %d recent 1-2 star reviews mention %s" % (top_count, len(low), top)
        result["examples"] = examples[top]
    else:
        result["weak_point"] = None
        result["evidence"] = "not enough 1-2 star reviews to name a clear weak point (%d read)" % len(low)
        result["examples"] = []
    return result


def cmd_search(args):
    apps = parse_search(fetch_json(search_url(args.term, args.country)))
    for a in apps:
        print("%-12s %-40s %4.1f stars  %8d ratings  %s" % (a["id"], (a["name"] or "")[:40], a["rating"], a["ratings"], a["seller"] or ""))
    if not apps:
        print("No apps found. Try other words.")


def cmd_reviews(args):
    d = os.path.join(out_dir(args), "reviews")
    os.makedirs(d, exist_ok=True)
    all_reviews, name = [], None
    for page in range(1, args.pages + 1):
        try:
            data = fetch_json(reviews_url(args.app_id, args.country, page))
        except Exception as e:  # Apple returns errors past the last page
            if page == 1:
                sys.exit("Could not read reviews for %s: %s" % (args.app_id, e))
            break
        name = name or app_name_from_feed(data)
        batch = parse_reviews(data)
        if not batch:
            break
        all_reviews.extend(batch)
    path = os.path.join(d, "%s.json" % args.app_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"app_id": args.app_id, "app": name, "country": args.country, "reviews": all_reviews}, f, indent=2, ensure_ascii=False)
    low = sum(1 for r in all_reviews if r["rating"] <= 2)
    print("Saved %d reviews (%d are 1-2 stars) for %s to %s" % (len(all_reviews), low, name, path))


def cmd_analyze(args):
    d = out_dir(args)
    sources = []
    if args.input:
        with open(args.input, encoding="utf-8") as f:
            data = json.load(f)
        reviews = data["reviews"] if isinstance(data, dict) else data
        sources.append({"app_id": None, "app": args.app or os.path.basename(args.input), "reviews": reviews})
    else:
        rdir = os.path.join(d, "reviews")
        if not os.path.isdir(rdir):
            sys.exit("No saved reviews. Run: scout.py reviews APP_ID")
        for fn in sorted(os.listdir(rdir)):
            if fn.endswith(".json"):
                with open(os.path.join(rdir, fn), encoding="utf-8") as f:
                    sources.append(json.load(f))
    rivals = []
    for s in sources:
        r = analyze_reviews(s["reviews"])
        r.update({"app": s.get("app"), "app_id": s.get("app_id")})
        rivals.append(r)
    path = os.path.join(d, "competitors.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"rivals": rivals}, f, indent=2, ensure_ascii=False)
    for r in rivals:
        print("- %s: %s" % (r["app"], r["evidence"]))
    print("Wrote", path)


def main(argv=None):
    p = argparse.ArgumentParser(description="Competitor scout: read rival App Store reviews.")
    p.add_argument("--dir", default="raise", help="output folder (default: raise)")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("term"); s.add_argument("--country", default="us")
    r = sub.add_parser("reviews"); r.add_argument("app_id"); r.add_argument("--country", default="us"); r.add_argument("--pages", type=int, default=10)
    a = sub.add_parser("analyze"); a.add_argument("--input"); a.add_argument("--app")
    args = p.parse_args(argv)
    try:
        {"search": cmd_search, "reviews": cmd_reviews, "analyze": cmd_analyze}[args.cmd](args)
    except NetworkError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
