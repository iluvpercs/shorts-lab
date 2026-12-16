# shorts-lab

A faceless YouTube Shorts operation. No mic, no camera, no editor, no paid research tools.

**Lane:** PC & AI quick wins. 20–40 second screen-recording fixes, tool discoveries, and hardware calls.
**Goal:** 10 Shorts/week for 90 days, then read the data and double down.

---

## One-time setup (10 minutes)

### 1. ffmpeg
```powershell
winget install Gyan.FFmpeg
```
Close and reopen the terminal afterwards. This script also searches the winget folder, so a restart is not always needed.

### 2. Python deps
```powershell
python -m pip install edge-tts pillow requests
```
Already done if you ran the setup with me.

### 3. YouTube API key (free, replaces TubeLab)
1. Go to [console.cloud.google.com](https://console.cloud.google.com) and create a project.
2. **APIs & Services → Library** → search **YouTube Data API v3** → **Enable**.
3. **Credentials → Create credentials → API key** → copy it.
4. `copy .env.example .env` then paste the key into `.env`.

Free tier is 10,000 units a day. A search costs 100, a video lookup costs 1. You will not run out.

---

## Daily use

### Research a niche
```powershell
python scripts/research.py niche "windows tips" --days 30
python scripts/research.py niche "ai tools" "pc build" --days 60 --sort ratio --max-subs 100000
```
Writes a ranked table to `data/research/`. Look for channels under 50K subs pulling 10x their subscriber count — that is an open niche.

### Study a channel
```powershell
python scripts/research.py channel @somechannel
```
Flags every video that beat that channel's average by 2x. Those are the formats to copy.

### Mine the comments
```powershell
python scripts/research.py comments VIDEO_ID
```
Questions become videos. Objections kill bad ideas. Exact phrases become hooks.

### Make a video
```powershell
# write the script in scripts-text/ then:
python scripts/make_short.py scripts-text/004-my-idea.txt

# or render everything at once
python scripts/make_short.py --all

# custom look
python scripts/make_short.py scripts-text/004.txt --voice ava --bg assets/desk.jpg --color "&H0000E5FF"
```

Output goes to `output/` as `.mp4` plus a `.srt`.

**Voices:** `python scripts/make_short.py --voices`

---

## Writing scripts that get watched

A Short is 3 beats, not an essay.

| Beat | Words | Job |
|---|---|---|
| Hook | 6–10 | Name the pain or the promise. No intro, no "hey guys". |
| Payoff | 40–70 | Deliver it in steps. Screen recording shows what the voice says. |
| Loop | 8–12 | Send them back to the start, or ask for a follow. |

**Target 55–80 words total.** That is 21–31 seconds. Shorts under 35 seconds get the best retention.

The three sample scripts in `scripts-text/` are the template. Copy their rhythm.

---

## The rules

1. **Two Shorts a day, five days a week.** Batching beats consistency — record 10 on Sunday, publish through the week.
2. **Never niche-hop before 40 videos.** The first 20 will flop. That is normal and not a signal.
3. **Track retention at 3 seconds.** Under 60% means the hook is broken, not the topic.
4. **Affiliate links from video one.** Ads take months, affiliate takes days.
5. **One format at a time.** Three formats max. Kill anything below the channel median after 5 attempts.
6. **No AI slop.** YouTube demotes mass-produced low-effort content. TTS is fine; a slideshow of AI images with a robot voice is not.

---

## Money math (be realistic)

| Source | When | Realistic |
|---|---|---|
| Affiliate | Week 1 | $0–$50/mo at first, scales with views |
| Fan funding tier | 500 subs + 3M Shorts views/90d | Small, but unlocks Shopping |
| Full YPP ads | 1,000 subs + 10M Shorts views/90d | ~$500–$1,200 per 10M views |
| Long-form ads | 1,000 subs + 4,000 watch hours | 5–15x the Shorts RPM |
| Sponsors | ~10K engaged subs | $150–$800 per integration |

At 10 Shorts/week the honest timeline is **4–8 months to the first tier, 8–14 months to full YPP**. Anyone promising faster is selling a course.

---

### Scheduling uploads (one by one, staggered)

`upload.py` supports spaced publish times using YouTube's native `publishAt` (videos upload now, go public automatically at each slot):

```powershell
# start immediately: slots at now, +2h, +5h, +9h, +15h ... (interval cycle 2,3,4,6)
python scripts/upload.py --all --schedule --intervals 2,3,4,6 --limit 6
# pick a start time
python scripts/upload.py --all --schedule --schedule-start "2026-12-16T18:00"
```

`--dry-run` prints the planned slot for every video without uploading. State (`data/uploaded.json`) records `publishAt` so nothing double-uploads.

**Quota cap:** each upload costs 1,600 API units, daily free quota is 10,000 → **max 6 uploads/day per Google Cloud project**. For more, request a free quota increase in Cloud Console (APIs & Services → YouTube Data API v3 → Quotas) or upload on later days — the scheduler picks up new videos automatically. And yes, no processing/upload limit issue: YouTube's 15-video-per-day per-channel cap only applies to *new channels* (first 24h/30 days), so 6/day is safe.

### Counter that goes up

`#counter: LIE 1/3` (or `TRAP 1/10`) auto-increments with video progress: 1/3 → 2/3 → 3/3. It accepts any `text N/M` or `N of M`.

### Karaoke captions (default in cloud)
`--caps karaoke` highlights each word yellow as it is spoken (`--highlight "&H0000E5FF"` to change). `--caps phrase` gives the old whole-phrase style.

### Cloud rendering (GitHub Actions — nothing runs on your PC)

Push to the repo or click **Actions → render-shorts → Run workflow**. The runner installs ffmpeg, renders all `scripts-text/*.txt` into stickman Shorts, uploads them as the **shorts** artifact, and (if OAuth secrets are set) publishes them to YouTube.

Workflow: `.github/workflows/render-shorts.yml`

### Styles
- **stickman (default)** — paper texture, hand-drawn figure, bold title, counter pill, progress bar. Metadata lines at the top of a script:
  ```
  #title: Your USB Cable Is Lying To You
  #counter: LIE 1/3
  ```
- **gradient** — the older dark gradient look (`--style gradient`).

### One-time YouTube auto-upload setup

1. Google Cloud Console → **APIs & Services → OAuth consent screen**: External, add your Gmail as a test user, then **Publish app** (otherwise the refresh token dies in 7 days).
2. **Credentials → Create credentials → OAuth client ID → Desktop app**. Copy client ID + secret.
3. On your PC run once:
   ```powershell
   python scripts/youtube_auth.py
   ```
   It opens a browser, asks you to approve upload access, and prints three values.
4. Add them to the GitHub repo: **Settings → Secrets and variables → Actions → Secrets**:
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`
   Optional repo **Variable** `YT_PRIVACY` = `public` (default), `unlisted`, or `private`.

Quota note: each upload costs 1,600 of the 10,000 daily API units → about **6 uploads/day**. The workflow uploads what is new and remembers what it already posted in `data/uploaded.json`.

---

## Layout

```
shorts-lab/
├─ scripts/          research.py, make_short.py
├─ scripts-text/     your scripts, one .txt per video
├─ ideas/            idea bank + batch schedule
├─ data/             research reports and cache (gitignored)
├─ assets/           backgrounds
├─ output/           finished .mp4 + .srt (gitignored)
└─ tracking.csv      the only numbers that matter
```
