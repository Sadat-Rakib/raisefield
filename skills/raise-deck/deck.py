#!/usr/bin/env python3
"""raise-deck: a 10 slide pitch deck as one self-contained HTML file.

Commands:
  draft   write raise/deck.json: ten slides filled from the raise/ data, ready to edit
  build   turn raise/deck.json into raise/deck.html (arrow keys to move, print to PDF)
Standard library only.
"""
import argparse
import html
import json
import os
import sys

ORDER = ["Title", "Problem", "Solution", "Market", "Competition", "Business model",
         "Traction", "Go-to-market", "Team", "The ask"]


def load(d, name):
    p = os.path.join(d, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return None


def money(x):
    for unit, div in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(x) >= div:
            return "$%s%s" % (("%.1f" % (x / div)).rstrip("0").rstrip("."), unit)
    return "$%s" % format(round(x), ",")


def draft(d):
    cfg = load(d, "config.json") or {}
    comp = load(d, "competitors.json") or {}
    model = load(d, "model.json")
    market = load(d, "market.json")
    name = cfg.get("startup", "Your startup")
    slides = [{"title": name, "big": cfg.get("idea", "One line on what you do"), "points": [cfg.get("stage", "seed").capitalize() + " round"]}]
    slides.append({"title": "Problem", "points": ["EDIT: the pain, in the customer's words", "EDIT: what it costs them today"]})
    slides.append({"title": "Solution", "points": ["EDIT: what the product does", "EDIT: why it works better"]})
    m = (market or {}).get("bottom_up") or (market or {}).get("top_down")
    slides.append({"title": "Market", "points": ["TAM %s" % money(m["tam"]), "SAM %s" % money(m["sam"]), "SOM %s" % money(m["som"])] if m else ["EDIT: run raise-market"]})
    pts = ["%s: %s" % (r.get("app"), r.get("evidence")) for r in comp.get("rivals", [])][:3]
    slides.append({"title": "Competition", "points": pts or ["EDIT: run raise-scout"]})
    if model:
        s = model["summary"]
        slides.append({"title": "Business model", "points": ["$%s a month per customer" % s["arpu_monthly"], "%d%% gross margin" % round(s["gross_margin"] * 100), "LTV to CAC %.1fx" % (s["ltv_to_cac"] or 0)]})
    else:
        slides.append({"title": "Business model", "points": ["EDIT: run raise-model"]})
    slides.append({"title": "Traction", "points": ["EDIT: users, revenue, pilots or a waitlist, with dates"]})
    slides.append({"title": "Go-to-market", "points": ["EDIT: how you get the first 100 customers"]})
    slides.append({"title": "Team", "points": ["EDIT: name, role, one line on why them"]})
    ask = ["EDIT: what the money buys"]
    if model and model["summary"].get("total_raise"):
        s = model["summary"]
        ask = ["Raising %s" % money(s["total_raise"]), "Revenue year 3: %s" % money(s.get("revenue_year_3", 0)),
               "Break-even: month %s" % s["break_even_month"] if s.get("break_even_month") else "EDIT: path to break-even"]
    slides.append({"title": "The ask", "points": ask})
    return {"startup": name, "contact": cfg.get("contact", ""), "slides": slides}


CSS = """*{box-sizing:border-box;margin:0}html,body{height:100%;background:#0b0b0f}
body{font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;color:#0b0b0f}
.s{display:none;width:100vw;height:100vh;padding:7vh 8vw;background:#fff;flex-direction:column;justify-content:center;position:relative}
.s.on{display:flex}.s h2{font-size:clamp(28px,5vw,64px);letter-spacing:-.03em;line-height:1.05}
.s .big{font-size:clamp(20px,2.6vw,34px);margin-top:3vh;color:#33333a;max-width:30ch}
.s ul{margin-top:4vh;padding:0;list-style:none;display:grid;gap:2.2vh}
.s li{font-size:clamp(18px,2.2vw,30px);padding-left:1.2em;position:relative;max-width:46ch}
.s li::before{content:"";position:absolute;left:0;top:.45em;width:.5em;height:.5em;border-radius:50%;background:#1b48e8}
.s.first{background:#1b48e8;color:#fff}.s.first .big{color:#fff}.s.first li::before{background:#fff}
.n{position:absolute;right:4vw;bottom:4vh;font-size:14px;color:#8a8a94}
@media print{@page{size:landscape;margin:0}body{background:#fff}.s{display:flex!important;page-break-after:always;height:100vh}}"""

JS = """const s=[...document.querySelectorAll('.s')];let i=0;const go=n=>{s[i].classList.remove('on');i=Math.max(0,Math.min(s.length-1,n));s[i].classList.add('on')};
addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key))go(i+1);if(['ArrowLeft','PageUp'].includes(e.key))go(i-1)});
addEventListener('click',e=>go(e.clientX>innerWidth/2?i+1:i-1));"""


def build(deck):
    slides = deck.get("slides", [])
    if not slides:
        raise ValueError("deck.json has no slides")
    leftover = [sl["title"] for sl in slides if any("EDIT:" in str(p) for p in sl.get("points", [])) or "EDIT:" in str(sl.get("big", ""))]
    parts = []
    for n, sl in enumerate(slides, 1):
        cls = "s first" if n == 1 else "s"
        body = "<h2>%s</h2>" % html.escape(sl.get("title", ""))
        if sl.get("big"):
            body += '<p class="big">%s</p>' % html.escape(sl["big"])
        if sl.get("points"):
            body += "<ul>%s</ul>" % "".join("<li>%s</li>" % html.escape(str(p)) for p in sl["points"])
        parts.append('<section class="%s">%s<span class="n">%d / %d</span></section>' % (cls, body, n, len(slides)))
    title = html.escape(deck.get("startup", "Pitch deck"))
    doc = ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
           "<title>%s pitch deck</title><style>%s</style></head><body>%s<script>%s</script></body></html>") % (title, CSS, "".join(parts).replace('class="s first"', 'class="s first on"', 1), JS)
    return doc, leftover


def main(argv=None):
    p = argparse.ArgumentParser(description="Pitch deck in one HTML file.")
    p.add_argument("--dir", default="raise")
    sub = p.add_subparsers(dest="cmd", required=True)
    dr = sub.add_parser("draft"); dr.add_argument("--force", action="store_true")
    sub.add_parser("build")
    args = p.parse_args(argv)
    os.makedirs(args.dir, exist_ok=True)
    path = os.path.join(args.dir, "deck.json")
    if args.cmd == "draft":
        if os.path.exists(path) and not args.force:
            sys.exit("raise/deck.json already exists. Use --force to overwrite it.")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(draft(args.dir), f, indent=2, ensure_ascii=False)
        print("Wrote", path, "- edit every line that starts with EDIT:, then run build.")
        return
    if not os.path.exists(path):
        sys.exit("Missing raise/deck.json. Run: deck.py draft")
    with open(path, encoding="utf-8") as f:
        doc, leftover = build(json.load(f))
    out = os.path.join(args.dir, "deck.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    print("Wrote", out, "- open it in a browser. Arrow keys move, print to save a PDF.")
    if leftover:
        print("Still to edit:", ", ".join(leftover))


if __name__ == "__main__":
    main()
