# Worked example (invented)

Ines Aldo sells a small call-back tool on her own. A dental practice wrote to her: "This saved our lunch breaks, thank you!" She wants a
story for her site. The practice, its people and every number here are invented.

## 1. The questions

She sends the five starred questions from `interview-guide.md`. First answer: "Oh, we missed loads of calls." She asks back: "Can you
open the call log for last month and for the month before you started? How many were not answered?" Now there are two numbers.

## 2. The proof sheet

`scripts/sample-proof.csv`, filled from the answers:

```text
$ python3 S/proof_sheet.py S/sample-proof.csv
READY     2: clinics
READY     calls nobody answered: from 57 to 12 calls (79% less)
          without exact numbers: cut by more than three quarters
          avoid "5x faster" or "375% faster": readers take it in two ways
READY     time to call back: from 20 to 3 hours (85% less)
          without exact numbers: cut by more than three quarters
          avoid "7x faster" or "567% faster": readers take it in two ways
PENDING   no-shows: from 14 to 9% (5 points down)
          avoid "down 5%": the unit is points
          no date of a written yes to this number
READY     front desk staff: from 3 to 3 people
          no change: not a result
PENDING   new patients
          30 days against 90 days: compare per 30 days (18 and 20) or count the same length again
4 of 6 ready to print, 2 to ask about
```

The best-looking row falls: 18 new patients in 30 days and 60 in 90 days are 18 and 20 per 30 days. "Our new patients tripled" would have been
false. The no-shows wait for a yes.

## 3. The first draft

```text
version: v1

# A dental practice stopped losing callers at lunch

A dental practice with two clinics lost patients at lunch time. Nobody was free to pick up.
In 30 days, 57 calls went unanswered. After the switch it was 12, which is 80% less.
Calls are now returned in 3 hours, not 20. No-shows fell from 14% to 9%.
They have doubled their new patients.
```

```text
$ python3 S/story_check.py story-v1.md --never never.txt --proof S/sample-proof.csv --consent consent.json
figure   30: the days counted, calls nobody answered
figure   57: before, calls nobody answered
figure   12: after, calls nobody answered
unproven 80%: not in the proof sheet
figure   3: after, time to call back
figure   20: before, time to call back
unproven 14%: in the sheet but not confirmed: no-shows
unproven 9%: in the sheet but not confirmed: no-shows
unproven doubled: not in the proof sheet
names checked: 2
consent: consent covers version v2, draft is v1
not publishable
```

80% is wrong, the sheet gives 79%. "Doubled" has nothing behind it. The no-shows are not confirmed.

## 4. The version that goes out

```text
version: v2

# A dental practice stopped losing callers at lunch

A dental practice with 2 clinics lost patients at lunch time. Nobody was free to pick up.
In one month, 57 calls went unanswered. In a month after the switch it was 12, which is 79% less.
Calls are now returned in 3 hours, not 20. The same three people sit at the front desk.
```

```text
figure   2: after, clinics
figure   57: before, calls nobody answered
figure   12: after, calls nobody answered
figure   79%: the change, calls nobody answered
figure   3: after, time to call back
figure   20: before, time to call back
names checked: 2
consent: ok
publishable
```

The consent request listed the numbers and where each came from. The practice replied "I agree to version v2 and its numbers". Next to the
story stands: "One customer's result." Ines does not know what her other customers see, so she promises nothing.
