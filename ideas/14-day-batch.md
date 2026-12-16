# 14-day batch schedule

20 videos in two weeks. Two publish blocks, four hours of work total.

**Why batch:** recording and editing 20 videos back to back takes about a third of the time of doing them one at a time. You also stop making decisions mid-week, which is where channels die.

---

## Day 0 — Sunday, 3 hours

| Block | Time | What |
|---|---|---|
| Setup | 20 min | Install ffmpeg, get the API key, run one test render |
| Research | 40 min | `research.py niche` on 3 queries, `channel` on 3 competitors, `comments` on the top 3 videos |
| Script | 90 min | Write all 10 scripts for week 1 into `scripts-text/` |
| Render | 20 min | `python scripts/make_short.py --all` |
| Schedule | 10 min | Upload all 10 as scheduled, 2 per day, 7am and 6pm local |

## Day 7 — Sunday, 2 hours

Same loop. Research what week 1 did first — 20 minutes reading retention, then adjust the hooks.

---

## Publish calendar — mapped to the 17 rendered scripts

Formats: **HOW** = Windows how-to · **TIPS** = "tips I wish I knew" · **TOOL** = free-tool listicle · **HW** = hardware explainer · **SERIES** = PC-money story

| Day | 7:00 | 18:00 |
|---|---|---|
| Mon | `001-startup-apps` (HOW) | `007-storage-sense` (HOW) |
| Tue | `008-screenshot-folder` (HOW) | `009-god-mode` (HOW) |
| Wed | `010-clipboard-history` (HOW) | `011-disable-windows-ads` (HOW) |
| Thu | `012-snap-layouts` (HOW) | `005-first-pc-tips` (TIPS) |
| Fri | `013-monitor-tips` (TIPS) | `014-laptop-tips` (TIPS) |
| Sat | `002-free-tool` (TOOL) | `006-everything-search` (TOOL) |
| Sun | *rest — review week 1* | |
| Mon | `015-photopea` (TOOL) | `016-7zip` (TOOL) |
| Tue | `017-five-minute-reset` (HOW) | `004-usb-colors` (HW) |
| Wed | `003-pc-money-day1` (SERIES) | *re-cut best performer* |
| Thu | *re-cut best performer, part 2* | *re-cut best performer, part 3* |
| Fri | *write 10 new scripts from comments* | |
| Sat | *render batch* | |
| Sun | *schedule week 3* | |

**Why this order:** open with the proven cheap formats (HOW), move to TIPS once you have a small audience, drop TOOL on the weekend when people have time to click links, and hold SERIES/HW until you have data on what your audience responds to.

The 7 scripts at the top (`001`–`007`) were written before the research; the 10 below (`008`–`017`) were written to match what the data proved. If you want to be strict, publish `008`–`017` first and hold `001`–`007` for week 3.

**Re-cut the winners.** If a video beats 100K views, make two more in the exact same shape with a different topic. That is where growth actually comes from — not from new ideas.

---

## The weekly review, 20 minutes

Fill this in every Sunday:

| Question | Where |
|---|---|
| Which 3 videos had the highest 3-second retention? | YouTube Studio → Content → Shorts |
| What did those hooks have in common? | Write it down, in words |
| Which format is below channel median 5 times running? | Kill it |
| Did subs grow faster than views? | If yes, the content fits. If no, the hook is baiting. |
| Link clicks and revenue? | Affiliate dashboard + `tracking.csv` |

---

## Reality check

- Videos 1–20 will mostly flop. This is the tuition, not a signal.
- One video in twenty will do 90% of your growth. You cannot predict which. Volume is the only strategy.
- If you miss a week, do not restart the calendar. Just resume at the next slot.
