<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Launch Planner Agent: Plan a launch where Hacker News and Product Hunt never land on the same day. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Launch Planner: where to launch, when and what to say

AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>Plan a launch where Hacker News and Product Hunt never land on the same day.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.6.1" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/launch-planner-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of ladder.py: by default Hacker News and Product Hunt get different days, and a flag puts them on the same day." width="100%"></picture></p>

</div>

**Launch Planner Agent** is a free, open-source AI agent skill for Claude Code and any coding agent that reads `AGENTS.md`. Plans a software launch as a dated ladder across your own channels, communities, launch sites, directories and review sites, with each site's rules, timing, draft posts and tracking links. Use it to plan a Product Hunt or Show HN launch, pick launch directories, write launch posts, run the launch day hour by hour or plan the follow-up after a launch spike.

It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>One team, one place at a time</h3>

<img align="right" src="assets/row-1.svg" alt="One team, one place at a time: a captured run" width="470">

By default the two big sites get different days, so your team is never answering both at once.

<br clear="all">

<h3>Your choice when you want both</h3>

<img align="right" src="assets/row-2.svg" alt="Your choice when you want both: a captured run" width="470">

A flag puts both on the launch day, for a team that can cover it.

<br clear="all">

<h3>Places that do not fit are left out</h3>

<img align="right" src="assets/row-3.svg" alt="Places that do not fit are left out: quoted from the worked example" width="470">

It says which sites it skipped and why, so a thin list is a choice and not a gap.

<br clear="all">

**What it won't do:** the one-liner and claims (use the [Product Marketing Manager Agent](https://github.com/bhaweshtibrewal/product-marketing-manager-agent)) or filming the launch video (use the [Launch Video Producer Agent](https://github.com/bhaweshtibrewal/launch-video-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

1. Collects the product type, launch date, time zone, one-liner, owned channels and who can answer comments when.
2. Builds a dated ladder (`scripts/ladder.py`): prep, owned channels, communities, launch sites, directories and review sites, each row with an action, a rule note and a tracking tag. Hacker News and Product Hunt land on different days by default, and the Product Hunt 00:01 Pacific start is converted to your zone.
3. Drafts the copy for each place: the email to existing users, Show HN title and first comment, a Reddit story with one question, the Product Hunt tagline and maker comment, the directory one-liner.
4. Writes the launch day run of show hour by hour, with a rota of who answers where.
5. Lists the launch kit, the relaunch rules and the readout that decides what worked.

The scripts use only the Python standard library. On Windows, install the optional `tzdata` package for time zones. They plan and never post or pay. Run the tests with `python3 -I tests/run_all.py`.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/launch-planner-agent
cd launch-planner-agent/skills/launch-planner-agent
python3 scripts/ladder.py 2027-03-09 --kind devtool | grep -E "Hacker|Product" | cut -d'|' -f2-4
python3 scripts/ladder.py 2027-03-09 --kind devtool --same-day | grep -E "Hacker|Product" | cut -d'|' -f2-4
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/launch-planner-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add launch-planner -- npx -y bhaweshtibrewal-crew --only launch-planner-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run and how it works</b></summary>

## First run

On first use in a project the skill sets itself up. It reads `.crew/profile.md` (shared by every crew member) and
`.crew/launch-planner-agent.md`, or detects what it can from your project and asks at most 5 short questions with suggested
defaults. It reads your product facts, owned channels and earlier listings, then asks for the product type and time zone. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

## How it works

1. The skill is one folder: `skills/launch-planner-agent/SKILL.md` plus 5 reference files and two scripts that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The scripts run locally with the Python standard library. No account and no background process.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "We launch on March 9. Plan where and when we post."
- "Should we launch on Product Hunt or Hacker News first?"
- "Write our Show HN post and a Reddit story post."
- "Plan launch day hour by hour and who answers where."
- "Our launch spiked for a day and then died. Plan the follow-up."
- "We shipped a big new version. Can we launch again?"

## Example prompts

```text
We launch our developer tool on 2027-03-09. Plan the launch ladder in the Europe/Berlin time zone.

Write our Show HN post and the first comment. Here is our one-liner and demo link.

Two of us can answer comments on launch day. Write the run of show and the rota.

Our launch spiked for a day and then died. Plan directories and review sites for the next six weeks.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Launch Planner Agent is one folder in the open Agent Skills format (`skills/launch-planner-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install launch-planner-agent@bhaweshtibrewal` or copy `skills/launch-planner-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/launch-planner-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/launch-planner-agent
mkdir -p ~/.agents/skills && cp -R launch-planner-agent/skills/launch-planner-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Launch Planner Agent?

Launch Planner Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It plans a software launch as a dated ladder and drafts the posts for each place.

### Is Launch Planner Agent a Claude skill?

Yes. Launch Planner Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Launch Planner Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Launch Planner Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/launch-planner-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Launch Planner Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### Does it post for me?

No. It plans and drafts. A person posts, signs up and replies from the product's own accounts.

### Why are Hacker News and Product Hunt on different days?

Each one needs someone answering comments all day. Splitting them lets a small team give each its full attention. Use `--same-day` if two people can staff both.

### Is Launch Planner Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install launch-planner-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/launch-planner-agent
/plugin install launch-planner-agent@launch-planner-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/launch-planner-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/launch-planner-agent
cp -R launch-planner-agent/skills/launch-planner-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/launch-planner-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/launch-planner-agent/SKILL.md          the workflow (Agent Skills format)
skills/launch-planner-agent/scripts/ladder.py builds the dated ladder
skills/launch-planner-agent/scripts/cash_days.py shows the balance by day and the worst day
skills/launch-planner-agent/references/       rungs, platform playbook, launch kit, run of show, worked example
tests/                            offline tests: python3 -I tests/run_all.py
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, tests, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
pip install skills-ref && agentskills validate skills/launch-planner-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

<details>
<summary><b>More</b></summary>

## Does the money last?

`cash_days.py` shows the balance on each day that money moves, the worst day and each payment that goes out before you know what
it hangs on. Give it a table or a few lines. The launch below is invented.

```console
$ python3 ../skills/launch-planner-agent/scripts/cash_days.py cash-days.txt
Cash table, Mon 1 Mar 2027 to Mon 31 May 2027: start money 18,500.00, credit line 5,000.00, running cost a month 1,240.00, reserve 1,500.00.

day              what                                        out / in    balance  without hoped
Fri 5 Mar 2027   Photos                                       -900.00  17,440.00      17,440.00
Fri 12 Mar 2027  Goods second half                          -9,800.00   7,360.00       7,360.00
Fri 19 Mar 2027  Ads                                        -2,500.00   4,580.00       4,580.00
Tue 23 Mar 2027  Safety test result                                 -   4,420.00       4,420.00
Mon 29 Mar 2027  Old invoice paid                           +1,600.00   5,780.00       5,780.00
Tue 6 Apr 2027   Goods in the warehouse + Freight and duty  -2,100.00   3,353.33       3,353.33
Fri 9 Apr 2027   Second order deposit                       -4,500.00  -1,270.67      -1,270.67
Sun 11 Apr 2027  (running cost only)                                -  -1,353.33      -1,353.33  <- worst day
Mon 12 Apr 2027  Sales week 1                               +3,200.00   1,805.33      -1,394.67
Mon 19 Apr 2027  Sales week 2                               +1,900.00   3,416.00      -1,684.00
Fri 7 May 2027   First four weeks of sales                  +2,600.00   5,280.00      -2,420.00
Mon 31 May 2027  (running cost only)                                -   4,320.00      -3,380.00  <- worst without hoped

WORST DAY                                   left  with the credit line
All money as written  Sun 11 Apr 2027  -1,353.33              3,646.67  ON THE CREDIT LINE from 9 Apr 2027
Without hoped money   Mon 31 May 2027  -3,380.00              1,620.00  ON THE CREDIT LINE from 9 Apr 2027

You pay 9,800.00 for Goods second half on Fri 12 Mar 2027, 11 days before you know: Safety test result (Tue 23 Mar 2027).
You pay 4,500.00 for Second order deposit on Fri 9 Apr 2027, 28 days before the money is there: First four weeks of sales (Fri 7 May 2027).
You pay 2,500.00 for Ads on Fri 19 Mar 2027, 18 days before you know: Goods in the warehouse (Tue 6 Apr 2027).

By hand, 11 Apr 2027: 18,500.00 + 1,600.00 in - 19,800.00 out - 1,653.33 running cost of 41 days = -1,353.33.
Running cost is spread over the days. If a month is paid at once at its start, a day can be up to 1,240.00 lower.
Nothing is missing in the input.
It is arithmetic from your list. It cannot know if a sum or a day is true, what is not in the list, interest or the tax you owe.
```

To try a change: `--move "Goods second half=+14"`, `--drop "Second order deposit"` or `--hoped 50` (half of the hoped money
comes). Then the plan as written and the changed one stand side by side.

## What the scripts do not see

`ladder.py`: It does not see a place's rules or price today, or public holidays. Look at each page before the day.
A `--skip` name that is not in its list leaves out nothing. A note says so.

`cash_days.py`: It does not know whether a sum or a day is true, what is not in the list, interest or the tax you owe. It takes one
currency and spreads the running cost over the days.

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/launch-planner-agent/issues/new?template=agent-got-it-wrong.yml&agent=Launch%20Planner%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/launch-planner-agent/edit/main/skills/launch-planner-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`.

Launch Planner Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
