#!/usr/bin/env python3
"""Install the Raisefield skills for your AI coding tool.

  python3 install.py --tool codex            this project only
  python3 install.py --tool claude --global  every project
  python3 install.py --all                   every supported folder
  python3 install.py --list                  show tools and folders
  python3 install.py --tool cursor --uninstall

Run it from the folder you want to use (your raise folder), pointing at this file,
for example: python3 raisefield/install.py --tool codex
Standard library only. Works on macOS, Linux and Windows.
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS_SRC = os.path.join(HERE, "skills")

# tool -> (project folder, global folder). Most tools now share .agents/skills.
TOOLS = {
    "claude":    (".claude/skills", "~/.claude/skills"),
    "codex":     (".agents/skills", "~/.agents/skills"),
    "opencode":  (".agents/skills", "~/.agents/skills"),
    "cursor":    (".agents/skills", "~/.agents/skills"),
    "gemini":    (".agents/skills", "~/.agents/skills"),
    "copilot":   (".agents/skills", "~/.agents/skills"),
    "windsurf":  (".agents/skills", "~/.agents/skills"),
    "zed":       (".agents/skills", "~/.agents/skills"),
    "zcode":     (".agents/skills", "~/.agents/skills"),
    "goose":     (".agents/skills", "~/.agents/skills"),
    "cline":     (".agents/skills", "~/.agents/skills"),
    "roo":       (".agents/skills", "~/.agents/skills"),
    "amp":       (".agents/skills", "~/.agents/skills"),
    "qwen":      (".agents/skills", "~/.agents/skills"),
    "kiro":      (".kiro/skills", "~/.kiro/skills"),
    "continue":  (".continue/skills", "~/.continue/skills"),
    "trae":      (".trae/skills", "~/.trae/skills"),
    "agents-md": (".agents/skills", None),
}
ALIASES = {"claude-code": "claude", "gemini-cli": "gemini", "github-copilot": "copilot", "z-code": "zcode", "kiro-cli": "kiro", "qwen-code": "qwen"}

MARK_START = "<!-- raisefield:start -->"
MARK_END = "<!-- raisefield:end -->"


def skill_names():
    return sorted(d for d in os.listdir(SKILLS_SRC) if os.path.isfile(os.path.join(SKILLS_SRC, d, "SKILL.md")))


def target(tool, is_global, base):
    proj, glob = TOOLS[tool]
    if is_global:
        if not glob:
            sys.exit("%s has no global folder. Run it inside your project instead." % tool)
        return os.path.expanduser(glob)
    return os.path.join(base, proj)


def copy_skills(dest):
    os.makedirs(dest, exist_ok=True)
    names = skill_names()
    for n in names:
        to = os.path.join(dest, n)
        if os.path.isdir(to):
            shutil.rmtree(to)
        shutil.copytree(os.path.join(SKILLS_SRC, n), to, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return names


def remove_skills(dest):
    removed = []
    for n in skill_names():
        p = os.path.join(dest, n)
        if os.path.isdir(p):
            shutil.rmtree(p)
            removed.append(n)
    return removed


def agents_md_block(skills_dir_rel):
    lines = [MARK_START, "## Raisefield fundraising skills", "",
             "When the user asks for help raising money for their startup, read the matching skill file below",
             "and follow it step by step. Each skill's script sits next to its SKILL.md. Work is saved in ./raise/.", ""]
    for n in skill_names():
        desc = ""
        with open(os.path.join(SKILLS_SRC, n, "SKILL.md"), encoding="utf-8") as f:
            for line in f:
                if line.startswith("description:"):
                    desc = line.split(":", 1)[1].strip().split(". ")[0]
                    break
        lines.append("- `%s/%s/SKILL.md`: %s" % (skills_dir_rel, n, desc))
    lines.append(MARK_END)
    return "\n".join(lines) + "\n"


def write_agents_md(base, skills_dir_rel):
    path = os.path.join(base, "AGENTS.md")
    block = agents_md_block(skills_dir_rel)
    text = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            text = f.read()
    if MARK_START in text and MARK_END in text:
        a, b = text.index(MARK_START), text.index(MARK_END) + len(MARK_END)
        text = text[:a] + block.rstrip("\n") + text[b:]
    else:
        text = (text.rstrip("\n") + "\n\n" if text.strip() else "") + block
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def main(argv=None):
    p = argparse.ArgumentParser(description="Install the Raisefield skills for your AI coding tool.")
    p.add_argument("--tool", help="one of: " + ", ".join(TOOLS))
    p.add_argument("--all", action="store_true", help="install into every supported project folder")
    p.add_argument("--global", dest="is_global", action="store_true", help="install for every project")
    p.add_argument("--dir", default=".", help="project folder (default: current folder)")
    p.add_argument("--uninstall", action="store_true")
    p.add_argument("--list", action="store_true")
    a = p.parse_args(argv)
    if a.list:
        for t, (proj, glob) in TOOLS.items():
            print("%-10s project: %-18s global: %s" % (t, proj, glob or "-"))
        return 0
    base = os.path.abspath(a.dir)
    if a.all:
        tools = [t for t in TOOLS if t != "agents-md"] + ["agents-md"]
    elif a.tool:
        t = ALIASES.get(a.tool.lower(), a.tool.lower())
        if t not in TOOLS:
            sys.exit("Unknown tool '%s'. Run with --list to see the options." % a.tool)
        tools = [t]
    else:
        p.print_help()
        return 1
    done = set()
    for t in tools:
        dest = target(t, a.is_global and t != "agents-md", base)
        if dest in done and t != "agents-md":
            continue
        if a.uninstall:
            removed = remove_skills(dest)
            print("Removed %d skills from %s" % (len(removed), dest))
        else:
            if dest not in done:
                names = copy_skills(dest)
                print("Installed %d skills for %s in %s" % (len(names), t, dest))
            if t == "agents-md":
                rel = os.path.relpath(dest, base).replace(os.sep, "/")
                print("Updated", write_agents_md(base, rel))
        done.add(dest)
    if not a.uninstall:
        print("Next: open your AI tool in %s and say what you're building." % base)
    return 0


if __name__ == "__main__":
    sys.exit(main())
