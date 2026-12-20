#!/usr/bin/env python3
"""raise-dataroom: build the data room folders investors expect and list what is missing.

Commands:
  init [--stage seed]    create raise/dataroom/ with numbered folders and a README in each
  check [--stage seed]   list missing items and write raise/dataroom/INDEX.md
Standard library only.
"""
import argparse
import os

# folder -> list of (item, stages that need it, file name hints)
ROOM = {
    "01-company": [
        ("Certificate of incorporation", {"pre-seed", "seed", "series a"}, ["incorporation", "certificate", "registration"]),
        ("Bylaws or articles of association", {"seed", "series a"}, ["bylaws", "articles", "constitution"]),
        ("Board and shareholder approvals", {"series a"}, ["consent", "resolution", "minutes"]),
    ],
    "02-team": [
        ("Founder bios", {"pre-seed", "seed", "series a"}, ["bio", "team", "founder"]),
        ("Founder agreements and vesting", {"seed", "series a"}, ["vesting", "founder agreement", "stock purchase"]),
        ("IP assignment from every founder and contractor", {"seed", "series a"}, ["ip assignment", "invention", "piia"]),
        ("Org chart and hiring plan", {"series a"}, ["org", "hiring"]),
    ],
    "03-pitch": [
        ("Pitch deck", {"pre-seed", "seed", "series a"}, ["deck"]),
        ("Business plan or memo", {"seed", "series a"}, ["plan", "memo"]),
        ("Product demo or screenshots", {"pre-seed", "seed", "series a"}, ["demo", "screenshot", "video"]),
    ],
    "04-financials": [
        ("Financial model", {"pre-seed", "seed", "series a"}, ["model"]),
        ("Bank statements or monthly accounts, last 12 months", {"seed", "series a"}, ["bank", "statement", "p&l", "pnl", "accounts"]),
        ("Market sizing", {"seed", "series a"}, ["market"]),
    ],
    "05-cap-table": [
        ("Cap table", {"pre-seed", "seed", "series a"}, ["cap table", "captable", "cap-table"]),
        ("SAFEs and convertible notes signed so far", {"pre-seed", "seed", "series a"}, ["safe", "note", "convertible"]),
        ("Option plan and grants", {"seed", "series a"}, ["option", "esop", "grant"]),
    ],
    "06-customers": [
        ("Key metrics (users, revenue, retention)", {"pre-seed", "seed", "series a"}, ["metrics", "kpi", "traction"]),
        ("Customer contracts or letters of intent", {"seed", "series a"}, ["contract", "loi", "letter of intent", "pilot"]),
        ("Customer references", {"series a"}, ["reference"]),
    ],
    "07-legal": [
        ("Material contracts", {"series a"}, ["agreement", "contract"]),
        ("Trademarks, patents and domains", {"seed", "series a"}, ["trademark", "patent", "domain"]),
        ("Privacy policy and terms", {"seed", "series a"}, ["privacy", "terms"]),
    ],
}


def needed(stage):
    for folder, items in ROOM.items():
        for name, stages, hints in items:
            if stage in stages:
                yield folder, name, hints


def files_in(path):
    out = []
    for root, _, files in os.walk(path):
        for f in files:
            if f.upper() != "README.MD" and not f.startswith("."):
                out.append(os.path.relpath(os.path.join(root, f), path))
    return out


def check(base, stage):
    have, missing = [], []
    for folder, name, hints in needed(stage):
        fs = files_in(os.path.join(base, folder)) if os.path.isdir(os.path.join(base, folder)) else []
        match = [f for f in fs if any(h in f.lower().replace("_", " ").replace("-", " ") for h in hints)]
        (have if match else missing).append((folder, name, match))
    return have, missing


def index_md(have, missing, stage):
    lines = ["# Data room (%s)" % stage, "", "%d of %d items ready." % (len(have), len(have) + len(missing)), ""]
    lines += ["## Ready", ""] + ["- %s: %s" % (n, ", ".join(m)) for _, n, m in have] + [""]
    lines += ["## Missing", ""] + ["- %s (put it in %s/)" % (n, f) for f, n, _ in missing]
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="Data room builder.")
    p.add_argument("--dir", default="raise")
    sub = p.add_subparsers(dest="cmd", required=True)
    for c in ("init", "check"):
        x = sub.add_parser(c); x.add_argument("--stage", default="seed", choices=["pre-seed", "seed", "series a"])
    args = p.parse_args(argv)
    base = os.path.join(args.dir, "dataroom")
    if args.cmd == "init":
        for folder, items in ROOM.items():
            os.makedirs(os.path.join(base, folder), exist_ok=True)
            with open(os.path.join(base, folder, "README.md"), "w", encoding="utf-8") as f:
                f.write("# %s\n\nPut these here:\n\n" % folder[3:].replace("-", " ").title())
                for name, stages, _ in items:
                    f.write("- %s%s\n" % (name, "" if args.stage in stages else " (later stage)"))
        print("Created", base, "with", len(ROOM), "folders.")
    have, missing = check(base, args.stage)
    with open(os.path.join(base, "INDEX.md") if os.path.isdir(base) else os.devnull, "w", encoding="utf-8") as f:
        f.write(index_md(have, missing, args.stage))
    print("%d of %d items ready for %s." % (len(have), len(have) + len(missing), args.stage))
    for folder, name, _ in missing:
        print("Missing: %s (%s/)" % (name, folder))


if __name__ == "__main__":
    main()
