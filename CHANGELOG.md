# Changelog

All notable changes to Customer Story Writer Agent are listed here. Versions follow semantic versioning.

## v0.5.4

- Fixed: `story_check.py` passed figures it never looked at. These are checked now: a figure after a minus sign ("no-shows: -40%"), the
  second figure of "12-40 calls" and a figure beside a word that only starts like a month ("saved 40 Marketing hours").
- Fixed: "2000 invoices" was taken for a year and passed. A number like a year is checked now when a counted thing follows it. "In 2024
  sales rose" and "the 2024 results" stay years.
- Fixed: "up 15%" passed when the share went from 30% to 45%. That is 15 points.
- Fixed: "40k calls" passed when the sheet said 40. The short forms of thousand, million, lakh and crore count now.
- Fixed: "doubled" passed for a number that was cut in half, "halved" for a number that grew.
- Fixed: a name of two Chinese signs in a list with columns was left out of the search without a word. Cells of one or two letters, such
  as DE, are still not searched, but the script says how many there are.
- Fixed: `proof_sheet.py` rounded the customer's own numbers to two decimals, so 0.125 became 0.12 and 0.004 became 0.
- Fixed: `proof_sheet.py --new` into a folder that does not exist ended in a crash.
- If you checked a draft with an older version, check it again before you publish.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Customer Story Writer: turn happy customers into proof you can publish". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- Fixed: `proof_sheet.py` read a decimal comma with three digits as thousands. "0,250" became 250 and a wrong sentence was marked READY. Such a number is asked about now, also "3,500" beside a number with a decimal comma. If your sheet holds decimal commas, run it again before you print a number.
- Fixed: a percent sign in the cell was thrown away when the unit was empty. 30% to 45% came out as "50% more" and not as 15 points. The sign counts as the unit now.
- Fixed: 1000 to 4 errors came out as "100% less". It says "over 99% less" now, and `story_check.py` does not accept 100% for it.
- Fixed: text from the sheet could carry codes that change your terminal. They are left out now.

## v0.5.0

- New: `references/interview-guide.md`: twelve questions that get a number out of a customer, a follow-up for each vague answer and where
  the number already is.
- New: `scripts/proof_sheet.py` works out the before and after. It stops periods that do not match, says points where points are meant
  and gives no percentage for counts that are too small.
- Changed: `story_check.py` looks at every figure. One that is not in the proof sheet, not confirmed or wrongly worked out makes
  the draft not publishable. Before, "38% less" passed with no proof at all. **A draft with figures now needs `--proof`.**
- New: what the rules in the United States, the United Kingdom and the European Union ask of a testimonial, read on 31 December 2026.
- New: a worked example from a thank-you note to a story that passes.
- Fixed: the text allowed tidying a quote. In quotation marks stand only the customer's exact words now.
- `SKILL.md` gives a first result before it asks anything and is shorter.

## v0.4.1

- Fixed: a name from the never-print list was missed when it wrapped over a line, when it stood in bold or in a quote and when its accent was stored in another form. The draft was called publishable.
- Fixed: a never-print list saved by Windows Notepad or Excel lost its first name, or all of them. A list that is empty or cannot be read stops the check now.
- Fixed: amounts such as `USD 40,000`, `Rs 5,00,000`, `CHF 900` and `40.000 €` were not seen.
- Fixed: a draft was called publishable when no never-print list was given. It now says that names were not checked.
- Fixed: a date such as 2026-01-15 was flagged as a phone number, so the draft could never pass.
- Fixed: `[pending]` in small letters, or without its closing bracket, was not seen.
- The check says how many names it looked for. A missing or empty draft ends with exit code 2.

## v0.4.0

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
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `customer-story-writer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
