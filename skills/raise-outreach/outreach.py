#!/usr/bin/env python3
"""raise-outreach: personal investor emails as drafts, a simple pipeline, follow ups and call invites.

Nothing here sends email. It writes drafts you send yourself.

Commands:
  draft [--top 20] [--cap 20]        one draft per investor in raise/investors.csv
  log "Investor" EVENT [--date D] [--note TEXT]
        EVENT is one of: sent, replied, meeting, no, opt-out, bounce
  followups [--today D]              drafts day 3 and day 7 follow ups for quiet threads
  invite "Investor" --start 2026-11-05T10:00-05:00 [--minutes 30]   writes a calendar invite (.ics)
  status                              counts by stage
Standard library only.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import uuid

EVENTS = ["sent", "replied", "meeting", "no", "opt-out", "bounce"]
CLOSED = {"no", "opt-out", "bounce"}
FOLLOW_DAYS = [3, 7]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "investor"


def paths(d):
    o = os.path.join(d, "outreach")
    os.makedirs(os.path.join(o, "drafts"), exist_ok=True)
    return o, os.path.join(o, "pipeline.json")


def load_json(p, default):
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(p, data):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def money(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    for unit, div in (("M", 1e6), ("K", 1e3)):
        if x >= div:
            v = x / div
            return "$%s%s" % (("%.1f" % v).rstrip("0").rstrip("."), unit)
    return "$%d" % x


def email_text(inv, cfg, hook):
    first = cfg["founder_name"].split()[0]
    lines = []
    lines.append("Subject: %s: %s" % (cfg["startup"], cfg.get("one_liner") or cfg.get("idea", "")))
    lines.append("")
    lines.append("Hi %s team," % inv["investor"])
    lines.append("")
    lines.append(hook.strip() if hook else "[WRITE: one specific line about a recent deal of theirs, from raise/investors.csv]")
    lines.append("")
    body = "I'm building %s, %s." % (cfg["startup"], cfg.get("idea", ""))
    if cfg.get("traction"):
        body += " " + cfg["traction"].rstrip(".") + "."
    if cfg.get("raise"):
        body += " We're raising %s %s." % (money(cfg["raise"]), cfg.get("stage", "seed"))
    lines.append(body)
    lines.append("")
    lines.append("Would you be open to a 20 minute call next week?" + (" Deck: %s" % cfg["deck_link"] if cfg.get("deck_link") else ""))
    lines.append("")
    lines.append(first)
    lines.append(cfg["founder_name"] + (", " + cfg["founder_email"] if cfg.get("founder_email") else ""))
    lines.append("")
    lines.append("If this isn't a fit, just reply \"no\" and I won't write again.")
    return "\n".join(lines) + "\n"


def followup_text(inv, cfg, n):
    first = cfg["founder_name"].split()[0]
    if n == 1:
        msg = "Quick follow up on my note about %s. Happy to send the deck or a 2 minute demo if that's easier." % cfg["startup"]
    else:
        msg = "Last note from me on %s. If the timing is wrong, no problem at all, and I'd value a one line reason if you have a moment." % cfg["startup"]
    return "Subject: Re: %s\n\nHi %s team,\n\n%s\n\n%s\n\nIf this isn't a fit, just reply \"no\" and I won't write again.\n" % (cfg["startup"], inv, msg, first)


def need_cfg(d):
    cfg = load_json(os.path.join(d, "config.json"), {})
    missing = [k for k in ("startup", "founder_name") if not cfg.get(k)]
    if missing:
        sys.exit("Add %s to raise/config.json first. Every email carries the founder's real name." % " and ".join(missing))
    return cfg


def cmd_draft(args):
    cfg = need_cfg(args.dir)
    inv_path = os.path.join(args.dir, "investors.csv")
    if not os.path.exists(inv_path):
        sys.exit("No raise/investors.csv yet. Run raise-investors first.")
    with open(inv_path, newline="", encoding="utf-8") as f:
        investors = list(csv.DictReader(f))[: args.top]
    o, pp = paths(args.dir)
    pipe = load_json(pp, {})
    hooks = load_json(os.path.join(o, "hooks.json"), {})
    made, missing_hooks = 0, []
    for inv in investors:
        name = inv["investor"]
        if name in pipe and pipe[name]["status"] in CLOSED:
            continue
        hook = hooks.get(name, "")
        if not hook:
            missing_hooks.append(name)
        with open(os.path.join(o, "drafts", slug(name) + ".md"), "w", encoding="utf-8") as f:
            f.write(email_text(inv, cfg, hook))
        pipe.setdefault(name, {"status": "drafted", "events": []})
        made += 1
    save_json(pp, pipe)
    print("Wrote %d drafts to %s" % (made, os.path.join(o, "drafts")))
    print("Send at most %d new emails a day. Nothing has been sent." % args.cap)
    if missing_hooks:
        print("Add a first line for these in raise/outreach/hooks.json, then run draft again:")
        for n in missing_hooks:
            print("-", n)


def cmd_log(args):
    o, pp = paths(args.dir)
    pipe = load_json(pp, {})
    if args.event not in EVENTS:
        sys.exit("EVENT must be one of: " + ", ".join(EVENTS))
    rec = pipe.setdefault(args.investor, {"status": "drafted", "events": []})
    if rec["status"] in CLOSED and args.event not in CLOSED:
        sys.exit("%s is closed (%s). Respect it and don't write again." % (args.investor, rec["status"]))
    date = args.date or dt.date.today().isoformat()
    rec["events"].append({"event": args.event, "date": date, "note": args.note or ""})
    rec["status"] = args.event
    save_json(pp, pipe)
    print("%s: %s on %s" % (args.investor, args.event, date))


def cmd_followups(args):
    cfg = need_cfg(args.dir)
    o, pp = paths(args.dir)
    pipe = load_json(pp, {})
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    due = []
    for name, rec in pipe.items():
        if rec["status"] != "sent":
            continue
        sent = [e for e in rec["events"] if e["event"] == "sent"]
        first = dt.date.fromisoformat(sent[0]["date"])
        done = len(sent) - 1
        if done >= len(FOLLOW_DAYS):
            continue
        if (today - first).days >= FOLLOW_DAYS[done]:
            n = done + 1
            path = os.path.join(o, "drafts", "%s-followup-%d.md" % (slug(name), n))
            with open(path, "w", encoding="utf-8") as f:
                f.write(followup_text(name, cfg, n))
            due.append((name, n, path))
    if not due:
        print("No follow ups due today.")
    for name, n, path in due:
        print("Follow up %d due for %s: %s (log it as 'sent' once you send it)" % (n, name, path))


def ics_time(t):
    return t.astimezone(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def cmd_invite(args):
    cfg = need_cfg(args.dir)
    try:
        start = dt.datetime.fromisoformat(args.start)
    except ValueError:
        sys.exit("Use --start like 2026-11-05T10:00-05:00 (with the time zone offset).")
    if start.tzinfo is None:
        sys.exit("Add the time zone offset to --start, for example 2026-11-05T10:00-05:00.")
    end = start + dt.timedelta(minutes=args.minutes)
    o, pp = paths(args.dir)
    title = "%s x %s" % (cfg["startup"], args.investor)
    ics = "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Raisefield//raise-outreach//EN", "METHOD:REQUEST", "BEGIN:VEVENT",
        "UID:%s@raisefield" % uuid.uuid4(), "DTSTAMP:%s" % ics_time(dt.datetime.now(dt.timezone.utc)),
        "DTSTART:%s" % ics_time(start), "DTEND:%s" % ics_time(end), "SUMMARY:%s" % title,
        "DESCRIPTION:Intro call. Organized by %s." % cfg["founder_name"], "END:VEVENT", "END:VCALENDAR", ""])
    path = os.path.join(o, "%s-invite.ics" % slug(args.investor))
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ics)
    pipe = load_json(pp, {})
    rec = pipe.setdefault(args.investor, {"status": "drafted", "events": []})
    rec["events"].append({"event": "meeting", "date": start.date().isoformat(), "note": "invite drafted"})
    rec["status"] = "meeting"
    save_json(pp, pipe)
    print("Wrote %s (%s). Attach it to your reply or import it into your calendar." % (path, title))


def cmd_status(args):
    o, pp = paths(args.dir)
    pipe = load_json(pp, {})
    counts = {}
    for rec in pipe.values():
        counts[rec["status"]] = counts.get(rec["status"], 0) + 1
    for k in ["drafted"] + EVENTS:
        if counts.get(k):
            print("%-9s %d" % (k, counts[k]))
    if not pipe:
        print("No investors in the pipeline yet.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Investor outreach drafts and pipeline. Sends nothing.")
    p.add_argument("--dir", default="raise")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draft"); d.add_argument("--top", type=int, default=20); d.add_argument("--cap", type=int, default=20)
    l = sub.add_parser("log"); l.add_argument("investor"); l.add_argument("event"); l.add_argument("--date"); l.add_argument("--note")
    f = sub.add_parser("followups"); f.add_argument("--today")
    i = sub.add_parser("invite"); i.add_argument("investor"); i.add_argument("--start", required=True); i.add_argument("--minutes", type=int, default=30)
    sub.add_parser("status")
    args = p.parse_args(argv)
    os.makedirs(args.dir, exist_ok=True)
    {"draft": cmd_draft, "log": cmd_log, "followups": cmd_followups, "invite": cmd_invite, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    main()
