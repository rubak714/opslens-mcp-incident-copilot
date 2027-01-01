# ✍️ My decisions

Code can be written by an AI assistant. Somebody still has to choose, and say why. This page is for that.

> [!IMPORTANT]
> Claude prepared the questions and the numbers. **Only I fill in "My choice" and "My reason".** As long as it says "open", the
> program uses a setting that Claude picked. When I choose something else, the code changes, and the commit is linked here.

## 1. When is an incident "many people"?

Today the number is 50. From there on, blocked work counts as `critical` and not only as `high`.

| Number | What it means |
|---|---|
| 10 | A small team already counts. More alarms at night. |
| 50, used today | About one department. |
| 200 | Only very large problems. A blocked team of 60 would have to wait longer. |

- **My choice:** open
- **My reason:** open
- **Date:** open

## 2. What should happen when the cause does not fit the checks?

The [new rule](05-evaluation.md#-was-the-way-right-too) caught one of three wrong answers and raised no false alarm. Today the
page only shows it.

| Way | Good | Bad |
|---|---|---|
| Only show it, as today | nothing is hidden | a tired person can miss it |
| Change the answer to "unknown" | a wrong cause is stopped | sometimes a good answer is lost |
| Ask the AI again | it may correct itself | one more minute of waiting |

- **My choice:** open
- **My reason:** open
- **Date:** open

## 3. AI or fixed rules?

| | Right cause | Time | Says "unknown" correctly |
|---|---|---|---|
| Agent | 17 of 20 | 76 s | 2 of 4 |
| Fixed rules | 13 of 20 | 0.011 s | 3 of 4 |

**The question behind it:** would I give this to an IT team as it is, run both side by side, or wait?

- **My choice:** open
- **My reason:** open
- **Date:** open
