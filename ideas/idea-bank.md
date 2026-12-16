# Idea bank

Every idea below is a **format**, not a one-off. The format is what repeats; the topic rotates.

Status key: `⬜ idea` · `✍️ scripted` · `🎬 rendered` · `📤 posted` · `💀 killed`

---

## ✅ Validated by real data (2026-12-16)

Three live scans. Full evidence in [`../data/findings.md`](../data/findings.md).

| Format | Best proof | Why it wins |
|---|---|---|
| **Windows how-to tutorial** | [Nhat Minh IT, 4.0K subs → 149.9K views](https://youtube.com/shorts/CzFb_X2CJ5I) | 37x outlier on a tiny channel. Zero assets. |
| **"Tips I wish I knew"** | [Seattle Built PCs, 37.8K → 768.3K](https://youtube.com/shorts/pgIsCyTvLec) | 20x outlier. Emotional framing, not technical. |
| **Free-tool listicle** | [App Specs, 2.0K → 160.8K](https://youtube.com/shorts/Ja1fouiaNTM) | 79x outlier. Where the affiliate money is. |
| **Hardware explainer** | [LTT "USB Colors Actually Matter"](https://youtube.com/shorts/rBmcemHrqB4) | Biggest ceiling, but needs hardware and beats LTT. |

**Run tutorials and "tips I wish I knew" first. Add free-tool listicles by video 10. Save hardware explainers until you have the PC.**

**Query lesson:** name the object, not the category. `windows 11 settings` works, `windows tips` returns house windows.

---

## Cluster A — PC quick fixes
Highest retention, easiest to batch, evergreen for years. Screen recording only.

| # | Idea | Format | Hook | Affiliate | Status |
|---|---|---|---|---|---|
| 1 | Your PC is slow because of this one Windows setting | quick fix | "Your PC feels slow for one reason." | — | 🎬 |
| 2 | This free tool deleted 40GB in 2 minutes | quick fix | "Your drive is full and it's not your files." | — | ⬜ |
| 3 | Stop closing apps like this — do this instead | myth fix | "Closing apps doesn't save memory. This does." | — | ⬜ |
| 4 | 3 things to do the second you buy a new laptop | checklist | "New laptop? Do these three things first." | — | ⬜ |
| 5 | Why your laptop overheats (30-second fix) | quick fix | "Your laptop isn't broken. It's choked." | cooling pad | ⬜ |
| 6 | You're using the Windows search bar wrong | quick fix | "Stop clicking through menus." | — | ⬜ |
| 7 | This hidden setting doubles your Wi-Fi speed | quick fix | "Your Wi-Fi is faster than you're letting it be." | — | ⬜ |

## Cluster B — AI / tool discoveries
Best affiliate money. Software programs pay 20–30% recurring, versus 1–3% on Amazon.

| # | Idea | Format | Hook | Affiliate | Status |
|---|---|---|---|---|---|
| 8 | This free AI tool replaced a $200/month subscription | reveal | "Stop paying for this." | tool link | ⬜ |
| 9 | 5 AI tools that feel illegal to know | listicle | "These five tools shouldn't be free." | multi | ⬜ |
| 10 | I automated my whole morning with 3 free tools | build | "My morning runs itself now." | multi | ⬜ |
| 11 | This AI reads PDFs so you don't have to | reveal | "Stop reading forty-page PDFs." | tool link | ⬜ |
| 12 | The AI tool nobody's using yet (it's free) | reveal | "Everyone's using the wrong one." | tool link | ⬜ |
| 13 | Stop paying for this — here's the free version | comparison | "You're paying for something free." | free tool | ⬜ |
| 14 | PowerToys: the free Microsoft tool nobody installs | reveal | "Microsoft made this and hid it." | — | 🎬 |

## Cluster C — The PC-money series
The narrative thread. Transparency content overperforms because almost nobody does it.

| # | Idea | Format | Hook | Affiliate | Status |
|---|---|---|---|---|---|
| 15 | Building a $1,500 PC with Shorts money — Day 1 | series | "I'm building a PC with YouTube money." | — | 🎬 |
| 16 | I made $0.47 from 100,000 Shorts views | transparency | "Here's what 100K views actually pays." | — | ⬜ |
| 17 | Week 3: my Shorts paid for this part | series | "Week three. This is what it bought." | parts | ⬜ |
| 18 | What I'd buy first with a $500 budget | opinion | "Five hundred dollars. Here's the order." | Amazon | ⬜ |
| 19 | The $180 GPU that embarrasses $400 ones | comparison | "This card costs half and wins." | Amazon | ⬜ |
| 20 | Rate my planned build | engagement | "Roast this build. I'll take the notes." | parts | ⬜ |

---

## How to use this

1. Pick **one** cluster for the first 30 videos. Do not mix.
2. Turn an idea into a script in `scripts-text/` using the 3-beat structure in the README.
3. Render with `python scripts/make_short.py --all`.
4. Log every video in `tracking.csv`.
5. After 20 videos, sort by retention. Kill the bottom half of formats, not the bottom half of topics.

## Where new ideas come from

- `python scripts/research.py comments VIDEO_ID` → questions are videos, verbatim phrases are hooks
- `python scripts/research.py niche "your topic" --days 14` → what broke out this fortnight
- Your own comment section after 10 videos → the only source that gets better over time
