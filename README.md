<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Customer Story Writer Agent: Turn a kind message into a customer story with a number you can stand behind. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Customer Story Writer: turn happy customers into proof you can publish

AI case study writer: an AI agent skill for any AI assistant or agent.

<h3>Turn a kind message into a customer story with a number you can stand behind.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.3" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/customer-story-writer-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of proof_sheet.py: each before and after with the honest sentence, a number without a yes and two periods that cannot be compared." width="100%"></picture></p>

</div>

**Customer Story Writer Agent** is a free, open-source AI agent skill. It gets a number out of a happy customer, works out the before and after honestly, writes an anonymised case study or testimonial and treats nothing as publishable before the customer's written yes to the exact version and its figures. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>A wrong figure stops the draft</h3>

<img align="right" src="assets/row-1.svg" alt="A wrong figure stops the draft: a captured run" width="470">

Every figure is looked up in the proof sheet. A sum that is off or a number nobody confirmed is named.

<br clear="all">

<h3>Names are caught and not printed</h3>

<img align="right" src="assets/row-2.svg" alt="Names are caught and not printed: a captured run" width="470">

A name from your never-print list is flagged but masked in the report, so the check does not leak it.

<br clear="all">

<h3>A yes covers one version</h3>

<img align="right" src="assets/row-3.svg" alt="A yes covers one version: a captured run" width="470">

If you reword the story after the customer agreed, it goes back to not publishable.

<br clear="all">

<h3>A consent request that says what happens</h3>

<img align="right" src="assets/row-4.svg" alt="A consent request that says what happens: quoted from the worked example" width="470">

It lists the places, the period and how to withdraw, so the customer knows what they agree to.

<br clear="all">

**What it won't do:** the wording of a launch note (use the [Communications Manager Agent](https://github.com/bhaweshtibrewal/communications-manager-agent)) or checking a claim against its source (use the [Fact Checker Agent](https://github.com/bhaweshtibrewal/fact-checker-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

1. Gets the number. Twelve interview questions, a follow-up for each vague answer and a table of where the number already is (a call log,
   the calendar, the booking tool). Five of them as a ready message.
2. Works out the before and after (`scripts/proof_sheet.py`): percent or points, periods that do not match, counts too small for a
   percentage, a sentence without exact numbers and phrases to avoid.
3. Drafts in a fixed shape, anonymised by default, with every open figure marked `[PENDING]`.
4. Checks the draft (`scripts/story_check.py`) for names from a private list, contact details, exact amounts, pending markers and
   every figure the customer has not confirmed. "80% less" is refused when the two numbers give 79%. Without a list or without proof
   for a figure it never says publishable. It does not see a name that is not on the list, a nickname, text inside images, one to twelve
   written as words or whether a figure stands next to the right noun.
5. Refuses to call it publishable until a written consent record names the exact version.
6. Says what the rules of the United States, the United Kingdom and the European Union ask, with links. General information.

The scripts use only the Python standard library. It drafts and checks. A person sends the consent request and publishes. Run the tests with `python3 tests/run_all.py`.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/customer-story-writer-agent
cd customer-story-writer-agent/examples
python3 ../skills/customer-story-writer-agent/scripts/proof_sheet.py ../skills/customer-story-writer-agent/scripts/sample-proof.csv
python3 ../skills/customer-story-writer-agent/scripts/story_check.py story-v1.md --never never.txt --proof ../skills/customer-story-writer-agent/scripts/sample-proof.csv --consent consent-v2.json | grep unproven
python3 ../skills/customer-story-writer-agent/scripts/story_check.py draft.md --never never.txt --consent consent-v1.json
python3 ../skills/customer-story-writer-agent/scripts/story_check.py final.md --never never.txt --consent consent-v1.json
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/customer-story-writer-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only customer-story-writer-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

Install it and ask for a task. The first time, it looks for `.crew/profile.md` (facts every crew member shares) and
`.crew/customer-story-writer-agent.md` (this role's answers). If they are missing it detects what it can from your
project, asks at most 3 short questions with a default for each and shows what it will save before saving it. Say
"skip" to use the defaults and get the task done now, or "reconfigure" later to change the answers. It never stores a
secret (only the name of an environment variable) and never overwrites a line you edited.

## How it works

1. The skill is one folder: `skills/customer-story-writer-agent/SKILL.md`.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is plain Markdown: no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Never invent facts, numbers or quotes. A figure without a source and a yes stays `[PENDING: what, from whom]`.
- Nothing goes public before the customer's written yes to the exact version.
- Anonymise by default. Name a customer only when their written yes says so.
- Same period, same place to look, same way to count. Otherwise it is no before and after.
- In quotation marks only the customer's exact words.
- Never let one customer's result read as a promise to the next. See the rules with their sources in `references/consent-kit.md`.
- Contact details never appear in a story. Laws and guarantees: general information, a professional checks it.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "A customer wrote something kind. How do I get a number out of them?"
- "Turn this customer questionnaire into a case study."
- "A customer sent us kind words in chat. Make it a testimonial we can use."
- "Anonymise this story so nobody can tell who the customer is."
- "Is this case study ready to publish?"
- "Draft the consent email for this testimonial."

## Example prompts

```text
A customer wrote: "This saved our lunch breaks, thank you!" Write the message that gets me a before and an after number.

They had 57 missed calls in the month before and 12 in the month after. What may I write and what should I avoid?

Here are a customer's questionnaire answers. Write an anonymised case study and list every figure we still need to confirm.

A customer praised us in a chat message. Turn it into a testimonial and draft the consent email.
```

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Customer Story Writer Agent is one folder in the open Agent Skills format (`skills/customer-story-writer-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/customer-story-writer-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install customer-story-writer-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/customer-story-writer-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only customer-story-writer-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/customer-story-writer-agent
mkdir -p ~/.agents/skills && cp -R customer-story-writer-agent/skills/customer-story-writer-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Customer Story Writer Agent?

Customer Story Writer Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It gets a number out of a happy customer, works out the before and after honestly, writes an anonymised case study or testimonial and treats nothing as publishable before the customer's written yes to the exact version and its figures.

### Does Customer Story Writer Agent work with my AI assistant?

Yes. Customer Story Writer Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Customer Story Writer Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Customer Story Writer Agent installed?

Run `npx skills add bhaweshtibrewal/customer-story-writer-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Customer Story Writer Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install customer-story-writer-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/customer-story-writer-agent
/plugin install customer-story-writer-agent@customer-story-writer-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/customer-story-writer-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/customer-story-writer-agent
cp -R customer-story-writer-agent/skills/customer-story-writer-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/customer-story-writer-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/customer-story-writer-agent/SKILL.mdthe workflow (Agent Skills format)
skills/customer-story-writer-agent/scripts/story_check.py and proof_sheet.py
skills/customer-story-writer-agent/references/story shapes, anonymisation, consent kit
tests/                            offline tests: python3 tests/run_all.py
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
pip install skills-ref && agentskills validate skills/customer-story-writer-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/customer-story-writer-agent/issues/new?template=agent-got-it-wrong.yml&agent=Customer%20Story%20Writer%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/customer-story-writer-agent/edit/main/skills/customer-story-writer-agent/SKILL.md), change it and press the green button. GitHub makes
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

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Customer Story Writer Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
