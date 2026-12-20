# Raisefield

This repository is a set of fundraising skills for AI coding tools. Each skill is a folder in `skills/` with a `SKILL.md` (the instructions) and a small Python script (standard library only, Python 3.8+).

## Using the skills from this folder

When the user asks for help raising money for their startup, find the matching skill below, read its `SKILL.md` and follow it step by step. Run each script with its full path, for example `python3 skills/raise-model/model.py`. All work is saved in `./raise/`.

| Skill | Use it when the user wants to |
| --- | --- |
| `skills/raise-scout/SKILL.md` | find competitors and what their users complain about |
| `skills/raise-market/SKILL.md` | size the market (TAM, SAM, SOM) |
| `skills/raise-model/SKILL.md` | build a financial model, runway, break-even |
| `skills/raise-plan/SKILL.md` | write a business plan |
| `skills/raise-deck/SKILL.md` | make a pitch deck |
| `skills/raise-investors/SKILL.md` | find active investors anywhere in the world |
| `skills/raise-outreach/SKILL.md` | draft investor emails and follow ups |
| `skills/raise-coach/SKILL.md` | practice for an investor call |
| `skills/raise-terms/SKILL.md` | understand a term sheet or SAFE, dilution |
| `skills/raise-dataroom/SKILL.md` | build a data room |
| `skills/raise-updates/SKILL.md` | write a monthly investor update |

## Rules for every skill

- Nothing is sent, posted or shared. Skills write drafts and files; the user sends.
- Every fact about a company or investor keeps a public source link. Never invent one.
- Public sources only. Never log in anywhere for the user.

## Working on this repository

- Run the tests with `python3 -m unittest discover tests`. They need no network.
- Scripts must stay standard library only and work on Python 3.8+.
- Keep `SKILL.md` front matter to `name` and `description`, with `name` matching the folder.
