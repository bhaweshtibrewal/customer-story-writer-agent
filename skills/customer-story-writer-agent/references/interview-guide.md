# Get a number out of a happy customer

A kind message is not a story yet. A story needs one number from before, one from today and where both come from. Twenty minutes
on the phone or the five starred questions by message are enough. Record only when they say yes.

## Twelve questions in this order

Column = where the answer goes in the proof sheet (`python3 S/proof_sheet.py --new proof.csv`).

| # | Ask | When the answer is vague, ask | Goes to |
|---|---|---|---|
| 1 * | What happened in the week you started looking for something? | "It was a mess": "Which day was the worst? What did you do that evening?" | the opening line |
| 2 | How did you do it before? Walk me through the last time. | "By hand": "Who did it, with which tool, how long did that one take?" | problem |
| 3 * | How often did that happen in a normal month? | "All the time": "Yesterday, how many? Is there a log or an inbox we can count?" | before |
| 4 | What did it cost you when it went wrong? | "A lot": "What did you do for the customer you lost or the evening you worked?" | problem |
| 5 | What else did you try and why did it not stay? | "Nothing worked": "What was the last one? What made you stop?" | challenge |
| 6 * | What nearly stopped you from buying? | "Nothing": "What did you ask me before you paid?" or "Who else had to agree?" | challenge |
| 7 | What was the first thing that went right and on which day? | "It just worked": "What did you do that day that you could not do the day before?" | solution |
| 8 * | What is the same number today? | "Much better": "Open the same report. What does it say for last month?" | after |
| 9 * | How do you know? | "I feel it": "Where would you look it up?" No place: leave the number out | how_known |
| 10 | What did you change yourselves at the same time? | "Nothing": "New people, new prices, a quiet season?" | credit and honesty |
| 11 | What does it still not do for you? | "All fine": "What do you still do by hand?" | believable |
| 12 | Who would you tell about it and what would you say? | "Everybody": "Name one kind of business. What is the first sentence?" | the quote |

Question 10 decides whether the number is yours. If they also hired two people, the story says so or the number goes.

## Where the number already is

The customer often says "we never measured that". They did, somewhere. It takes them two minutes.

| The claim | Where to look | Count it like this |
|---|---|---|
| fewer missed calls | the phone provider's call log | unanswered calls, the same 30 days before and after |
| faster replies | the help desk report, or 20 threads in the sent folder | hours from question to first answer, the middle one of the 20 |
| hours saved | the calendar, or one task timed twice | minutes per task x tasks per month. Never "hours saved" as a feeling |
| paid sooner | the invoice tool | days from sent to paid, 20 invoices each time |
| fewer no-shows | the booking tool | no-shows divided by all bookings |
| more orders | the shop report | orders for the same weeks of the year, since seasons lie |
| fewer mistakes | refunds, corrections, "sorry" in the sent folder | count per 100 orders, not in total |
| less stress | nowhere | no number. Use their words as a quote |

## Before and after must match

- The same length of time, the same place to look, the same way to count. `proof_sheet.py` stops a row where the periods differ.
- Fewer than 10 on both sides: say "from 3 to 1", not "67% less" (our rule of thumb).
- A share that moves from 14% to 9% went down 5 points, not 5%.
- One good month right after the start is news, not a result. Say the date.

## The five starred questions as a message

> Your note made my day. May I write a short story about it? Five questions, two lines each is plenty. I will show you every word
> before anybody else sees it and your name stays out unless you want it in.
> 1. What happened in the week you started looking for something?
> 2. How often did that happen in a normal month before?
> 3. What nearly stopped you from buying?
> 4. What is that number today?
> 5. Where did you read the two numbers (a log, a report, a guess)?
