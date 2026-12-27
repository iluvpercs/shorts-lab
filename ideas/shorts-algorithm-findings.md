# Shorts algorithm findings + channel data (27 Dec 2026)

Reference: **Tested for Creators — "Why Your Shorts Get Stuck at 1K Views (I Tested 3,098 Shorts)"**
(<https://youtu.be/mq-lTGn-ykM>, 7 Dec 2026, ~864K views, 8:45).
Method: 3,098 public Shorts from 47 AI-cartoon/animation channels pulled 6 Dec 2026; "normal" = channel median, "hit" = 3x normal.

## What the study found

| # | Finding | Detail |
|---|---|---|
| 1 | **77% of the spread in views = which channel/format posted it** | Winning channels repeat ONE format you understand in one second (a town with one strange rule, a Roblox story, a 3D sketch joke, the hidden story behind something you use every day). Losing channels post random topics, switch style weekly, or retell famous stories "everyone has already heard 100 times". |
| 2 | **The 1K wall is the first second + the idea** | The first frame, sound off, must show what is going on and why it is strange/interesting before a word is spoken. Put the craziest moment in the first second; explain later. A second wall sits at 20–50K views. |
| 3 | **"Tricks" tested — almost none matter** | Posting time (morning/afternoon/evening/night) and day of week: within a few % of normal. 35–60 s length: slightly WORSE than normal; <20 s or >90 s: no difference — make it as long as it needs, not a second longer. Posting 3/day: no harm, no boost. Taking a week off: no punishment. Hashtags in the TITLE: ~5% better (tiny, free — add them). |
| 4 | **Hits come in streaks** | After a Short does 5x normal, the next 5 are ~2x as likely to hit too; after a flop, the next are ~half as likely. When something hits: next 5 Shorts = same format, same kind of idea, new twist. After a row of flops: change the idea, not the posting time. |
| 5 | **When to switch the idea** | Half of channels with a 100K+ Short did it within their first 7 Shorts; only 3 needed >30. One channel posted 174 Shorts and never got close. Rule: don't judge on the first 10; if you're 20–30 in with no real hit, change the idea. |
| 6 | **Make it yours** | A format is a recipe, not a copy; don't mass-produce a template verbatim (doesn't get monetised). |
| 7 | **YPP is changing 1 Feb 2027** (official: <https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/>) | New applicants: 8,000 qualified watch hours (365 d) or **20M qualified Shorts views (90 d)**. Creators already in YPP: need **10M qualified Shorts views (90 d)** to earn Shorts ads/subscription revenue (stay in YPP, long-form unaffected). Fan funding / shopping thresholds unchanged. |

## Our channel's own numbers (public scrape, 27 Dec 2026)

- **3 subscribers**; 113 Shorts with public view counts (001–104, 134–143). Median **10 views**, mean 37, max **913**. 8 Shorts at 0 views, 57 at ≤10, 99 at ≤50, only 8 over 100.
- **Only real hits — all classic whiteboard look (cream paper, robot mascot, bold black title, yellow captions):**
  - 029 Android apps on Windows 11 for free — **913**
  - 028 Ethernet connected but no internet? Fix it — **756**
  - 031 Windows 11 vs XP stickmen — **277**
  - 024 Old Android into a free Stream Deck — **248**
  - 032 Every Windows startup sound — **139**
  - 027 CPU fan error but it's spinning — **130**
  - 030 Move iPhone photos to PC for free — **119**
  - 096 Old router into free Wi-Fi extender (blueprint) — **114**
  - 066 Monitor colors wrong — 99 · 060 Free antivirus already installed — 85 · 020 2.4 vs 5 GHz — 71 · 014 Laptop tips — 67 · 008 Screenshots disappearing — 57 · 062 Old phone webcam — 51 · 007 Drive full — 48
- **Streak:** 17 Dec uploads (024–032) = 248, 130, 756, 913, 119, 277, 139 — the channel's best day by 10x. Everything after the switch to new dark themes (033+) fell back to single digits.
- **Theme medians:** classic (001–032) 20 · blueprint 14 · scrapbook 9.5 · neon 9.5 · terminal 5 · magazine 5.
- **Stories 134–143 (terminal theme, famous DDoS/cyber-attack retellings):** 6, 0, 10, 0, 5, 1, 0, 1, 5, 2 → median **1.5**. The study's "famous story everyone already heard" warning matches exactly. 10 more stories (144–153) were written by the swarm but are parked as backlog.
- **Format that works for us:** practical 25–33 s quick tips with one clear searchable promise — "Turn an old X into a free Y", "X says connected/on but Y fails — fix", "Free built-in tool that replaces paid X" — hook first sentence, numbered steps (One. Two. Three.), classic look, same voice.

## What was implemented (27 Dec 2026)

1. **Format lock — classic look + one voice for every quick tip.** Scripts 108–132 rewritten to `#theme: classic`, `#palette/#photos/#scene/#voice/#rate` removed → paper-whiteboard stickman, default voice (Andrew, +8%). Test render 113: 27.7 s, classic frame verified.
2. **Stories demoted.** `upload.py` queue now sorts stories LAST (`is_story` key flipped) instead of first. Next uploads = 108–113, 114–119, 120–125, 126–131, 132 + 154–158, … Stories 134–153 stay in `scripts-text/` and get rendered, but never jump ahead of quick tips.
3. **Hashtag in title.** `upload.py script_meta()` appends ` #shorts` when the title has no `#` (reserves room so the full title stays ≤100 chars).
4. **New hit follow-ups 154–163** (swarm, classic format, 83–98 words each): 154 old phone dash cam, 155 old router as network switch, 156 USB device not recognized fix, 157 Wi-Fi connected but no internet fix, 158 Bluetooth disappeared fix, 159 laptop plugged in but not charging, 160 PC boots straight to BIOS, 161 phone charging slow, 162 cast phone to TV for free, 163 old Android as music player.
5. **Streak rule (operating rule from now on):** in the daily stats check, baseline = median of the last 20 Shorts; anything ≥3x baseline is a hit → the next 6 scripts must be same sub-format with a new twist. If 20–30 Shorts pass without a hit → change the idea, not the posting time.
6. **Kept** peak-window `publishAt` scheduling (the study says timing is neutral; harmless), NCS music + credit line, and story ≤125-word cap for the parked stories.
7. **Not done / open:** channel is at 3 subs, so YPP thresholds (even the pre-2027 ones) are out of reach right now — the only lever is format + first second; no long-form video made yet (the study notes long-form has no 10M Shorts-view cliff).

## How to re-run the numbers

- `python %TEMP%\opencode\scrape_public_stats.py` → `yt_public_stats.json` (public view counts for every uploaded Short; OAuth token is upload-only so the Data API returns 403).
- `python %TEMP%\opencode\analyze_stats.py` → medians, top 20, by-theme / by-format / by-length tables.
- `python %TEMP%\opencode\cadence.py` → views by upload date + subscriber count.
- YouTube transcript of the reference video: `python %TEMP%\opencode\yt_transcript2.py mq-lTGn-ykM`.
