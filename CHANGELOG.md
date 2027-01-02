# Changelog

All notable changes to Launch Planner Agent are listed here. Versions follow semantic versioning.

## v0.6.4

- Fixed: a saved answer from `.crew/` won over an option that you typed in its short form. Typing the start of an option now counts the same as typing it in full.

## v0.6.3

Run your plan again when it has a yearly cost, a name with a # in it or a day without a year: these could give a wrong balance.

- Fixed: `cash_days.py` took "15000/yr" as the cost of one month and "-2 mio" as 2.00. Such a short word behind a sum is now refused with the line.
- Fixed: a name such as "Invoice # 12" cut the line there, so its sum was missing from the balance.
- Fixed: "2 October" in a plan that starts in March was taken from the year before and left out. It is now the next one, with a line that says so.
- Fixed: a very long cell could hold `cash_days.py` up for a minute.
- Fixed: `ladder.py` moved Product Hunt one day later to keep it apart from Hacker News, also in a plan without Hacker News.
- Fixed: `ladder.py` stopped with a crash when the folder for the plan is not there. It now says so and prints the plan.

## v0.6.2

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.1

- The page has a new title: "Launch Planner: where to launch, when and what to say". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.

## v0.6.0

- New: "Can I afford it?" has a place of its own. The agent runs `cash_days.py` before it answers. Before, it often did the sum by itself.
- Changed: when the money lasts, the first line says yes, with one date to watch and no list of warnings.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.5.0

- New: `scripts/cash_days.py` shows whether the money lasts until the launch has paid for itself. List the money you have, each payment,
  each income and each answer you wait for. It prints the balance on each day that money moves, the worst day with and without the
  credit line and the same without the money you only hope for.
- New: it names each payment that goes out before the thing it hangs on, such as goods paid before the test result, with the days between.
- New: it tries a change before you make it: a payment dropped or moved, or only a part of the hoped money.
- What is not given is named and never guessed. Two example files are in `examples/`, a run is in the README.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.4.2

Fixes to `ladder.py`.

- Fixed: `--csv` and `--md` wrote over a file with that name without a word, so a second run wiped the status people had filled in. It now stops and asks for a new name. If a script of yours writes the plan to the same name each time, change that.

## v0.4.1

- Fixed: `--skip HN` left Hacker News in the plan without a word. A name that is not in the list is now said in a note, with the names that are. Extra spaces in a name no longer matter.
- `SKILL.md` and the README now say what the script does not see.

## v0.4.0

- `scripts/ladder.py` takes the days left (`--days 14`, even `--days 5`), plans for one person (`--solo`) and leaves out paid places (`--no-budget`). No row lands in the past: a short run-up is squeezed and the plan says so.
- Each row says who owns it. It says free or paid only where the place's own site said so in December 2026, and "check the price on the site" for the others.
- The worked example says ten days of forum help, which is what its dates show.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `launch-planner-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
- Upgraded after the crew review: new workflow steps, references, a worked example and named hand-offs.
