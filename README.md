# Raisefield

I kept scrolling past apps for finding VCs.

Most of them are stale data lists. The rest lock the useful part behind a Pro plan you have to pay for. And a lot of them are mostly US firms anyway.

So I built Raisefield. It's a set of skills you run in the AI coding tool you already use. Tell it what you're building and where. It finds investors who did a deal in the last 12 months, in any country, and shows you the deal that proves it. Then it helps with the rest of the raise.

Raisefield is free. No plan, no sign-up, no API key. You keep your money, your time and your energy for the raise itself.

Works in Claude Code, Codex, OpenCode, Cursor, Gemini CLI, GitHub Copilot, Windsurf, Zed, ZCode and anything else that can read a file.

Website: [raisefield.vercel.app](https://raisefield.vercel.app)

---

## What you get

11 skills. Each one writes to a `raise/` folder in your project, so the next skill picks up where the last one stopped.

| Skill | What it does |
| --- | --- |
| `raise-scout` | Reads the one and two star App Store reviews of the apps your customers use today and counts what people complain about. That's your gap. |
| `raise-market` | Sizes your market top down and bottom up (TAM, SAM, SOM), with a source next to every number. |
| `raise-model` | Builds a 36 month model: revenue, costs, burn, runway and the month you break even. |
| `raise-plan` | Writes a business plan from your idea, the model and the research, and checks the numbers agree. |
| `raise-deck` | Turns the plan into a 10 slide deck in one HTML file. Present it or print it to PDF. |
| `raise-investors` | Finds investors in any country who did a deal in your space in the last 12 months, ranks them by fit and links every deal. |
| `raise-outreach` | Drafts a personal email to each investor, tracks replies and drafts follow ups. You send them. |
| `raise-coach` | Asks you the hard questions an investor will ask, based on your own numbers. |
| `raise-terms` | Explains a SAFE or term sheet in plain words, does the dilution math and flags clauses to ask a lawyer about. |
| `raise-dataroom` | Builds the data room folder investors expect and tells you what's missing. |
| `raise-updates` | Writes the monthly investor update from a few numbers. |

The usual order:

```
scout -> market -> model -> plan -> deck       your story and your numbers
investors -> outreach -> coach                 who to talk to, and the call
terms -> dataroom                              when someone says yes
updates                                        every month after
```

You don't need to remember the names. Say what you want ("find investors for my idea in Southeast Asia", "write my deck") and your tool picks the skill.

## How it finds investors outside the US

Most free investor data is American, because US startups file a public form (SEC Form D) when they raise. Raisefield uses that for the US, but it doesn't stop there.

For every other country it searches public sources through your AI tool's own web search: funding announcements, the news, accelerator demo days and each firm's own portfolio page. Then a small script checks every result before it reaches you:

- It keeps an investor only if there's a link to a real deal.
- The deal has to be from the last 12 months. That's what "active" means here.
- It removes duplicates and ranks what's left by stage, sector and region.

Every row in your list has the link, so you can check it yourself before you write to anyone.

What it needs: a tool with web search or web fetch (most have one). If yours doesn't, paste in links you've found and it will check and rank those.

## Beginner guide: your first run in 10 minutes

You don't need to know how to code. You need two things.

**1. An AI coding tool.** Any of these works: Claude Code, Codex, OpenCode, Cursor, Gemini CLI, GitHub Copilot, Windsurf, Zed or ZCode. If you don't have one yet, install one and sign in.

**2. Python 3.8 or newer.** Open a terminal and type:

```
python3 --version
```

If you see a version number, you're set. If not, get it from python.org. On Windows, type `python` instead of `python3` everywhere below.

### Step 1: make a folder for your raise

```
mkdir my-raise
cd my-raise
```

### Step 2: install Raisefield

The easiest way, for any tool:

```
npx skills add Sadat-Rakib/raisefield
```

It finds the AI tools on your computer and installs the skills for each one. Or pick your tool below.

### Step 3: open your AI tool in that folder

For example `claude`, `codex`, `opencode` or `gemini` in the terminal, or open the folder in Cursor, Zed or ZCode.

### Step 4: tell it about your startup

Type something like:

```
I'm building a booking app for small clinics in Bangladesh.
Raising $300k pre-seed. Find active investors for me.
```

It runs `raise-investors`, asks a couple of questions if it needs to, and writes `raise/investors.csv` with each investor, why they fit and the deal that shows they're active.

### Step 5: keep going

```
Who are my competitors and what do their users hate?
Build my financial model.
Write my pitch deck.
Draft emails to my top 20 investors.
```

Everything lands in `raise/`. Open `raise/deck.html` in your browser to see your deck.

## Install for your tool

Clone once:

```
git clone https://github.com/Sadat-Rakib/raisefield.git
```

Then run the installer for your tool. Add `--global` to install for every project instead of just this one.

| Tool | Command | Where the skills go |
| --- | --- | --- |
| Claude Code | `python3 raisefield/install.py --tool claude` | `.claude/skills/` |
| Codex | `python3 raisefield/install.py --tool codex` | `.agents/skills/` |
| OpenCode | `python3 raisefield/install.py --tool opencode` | `.agents/skills/` |
| Cursor | `python3 raisefield/install.py --tool cursor` | `.agents/skills/` |
| Gemini CLI | `python3 raisefield/install.py --tool gemini` | `.agents/skills/` |
| GitHub Copilot | `python3 raisefield/install.py --tool copilot` | `.agents/skills/` |
| Windsurf | `python3 raisefield/install.py --tool windsurf` | `.agents/skills/` |
| Zed | `python3 raisefield/install.py --tool zed` | `.agents/skills/` |
| ZCode | `python3 raisefield/install.py --tool zcode` | `.agents/skills/` |
| Kiro, Continue, Trae | `--tool kiro`, `--tool continue`, `--tool trae` | `.kiro/skills/`, `.continue/skills/`, `.trae/skills/` |
| Anything else | `python3 raisefield/install.py --tool agents-md` | `.agents/skills/` + a section in `AGENTS.md` |
| All of the above | `python3 raisefield/install.py --all` | every folder above |

Run `python3 raisefield/install.py --list` to see every tool, and add `--uninstall` to remove the skills again.

Claude Code can also install it as a plugin:

```
/plugin marketplace add Sadat-Rakib/raisefield
/plugin install raisefield@raisefield
```

No installer at all? Open any `skills/<name>/SKILL.md`, paste it into a chat with any AI, and it works as a guide. You lose the scripts, but the method still works.

## Example run

`examples/kiosko/` is a full run on a made-up startup, Kiosko, "a stock and ordering app for small shops in Lagos and Accra", raising a $400K pre-seed. Every company, investor, review and number in it is sample data, so you can see what each skill writes before you run it on your own idea.

Open `examples/kiosko/raise/deck.html` in a browser to see the deck, or read `plan.md`, `investors.csv` and `coach.md` in the same folder. To run it again yourself:

```
cd examples/kiosko
python3 ../../skills/raise-model/model.py
python3 ../../skills/raise-investors/investors.py check --today 2026-12-20
```

## Fine print

**It drafts. You send.** `raise-outreach` writes emails to files. Nothing goes out unless you send it, or you tell your AI tool to send it through an email connection you set up. Every draft has your real name and a line to opt out, and a "no" ends that thread for good.

**Public sources only.** It never logs in anywhere and never scrapes behind a login. Check a fact before you lean on it in an email.

**No promise of funding.** It researches, drafts and does arithmetic. Investors decide.

**Not legal or financial advice.** Have a lawyer read anything before you sign it.

## Run the tests

```
python3 -m unittest discover tests
```

No internet needed. The tests use sample data in `tests/fixtures/` and `examples/kiosko/`.

## What's in this repo

```
skills/        the 11 skills, one folder each (SKILL.md + one Python script)
install.py     the installer for every AI tool
AGENTS.md      instructions for any AI tool that opens this repo
.claude-plugin Claude Code plugin files
examples/      a full sample run
tests/         offline tests
site/          the website
```

## License

MIT. See `LICENSE`.
