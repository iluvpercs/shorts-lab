# CHECKPOINT.md

## Goal
- 52 scripts (001-052) validated; 20 new videos (033-052) rendered with 5 distinct themes (blueprint, magazine, scrapbook, terminal, neon), stock photos, chalk stickman, blue reference panels, yellow karaoke captions.
- 20 photo sets (120 photos) downloaded, credited, samples removed.
- Brand kit done (Geeky Dork Tech).
- Schedule 6 uploads/day to YouTube (001-006 live, 007 published, 008-012 scheduled).
- Swarm dashboard (`agent-swarm.html`) showing agent work status.
- Next wave: scripts 053-072 being written by 2 agents; cloud render workflow 49995074442 in progress.

## Task Status
- ✅ Scripts-text 001-052: verified metadata, word counts, themes/palettes/voices, no duplicate topics.
- ✅ Photos: 20/20 keys, 6 CC0/PD photos each = 120 photos, 16.85 MB; manifest + credits; samples removed.
- ✅ Theme renderers: blueprint, magazine, scrapbook, terminal, neon; all compile; blueprint missing `self.c_dim` fixed.
- ✅ Renders 033-052: all 20 done locally; QA programmatic 20/20 PASS; visual QA PASS (minor edge-tight captions on 033/037 frame 4).
- ✅ Uploads: 007 published `Hvmk0CtOlEM`; 008 `RUkzsLcbZOk` (14:12 local), 009 `8VyoAJ2SUfE` (17:12), 010 `j4LMdss1hJ8` (21:12), 011 `lTMhhbI-7Aw` (Fri 03:12), 012 `P-IeNI37D7Q` (Fri 05:12).
- ✅ Brand kit: assets/brand/profile.png + banner.png (Geeky Dork Tech).
- ✅ Swarm dashboard: `agent-swarm.html` opened in browser; 100-agent visual; updated to reflect real statuses.
- ✅ Git commit `671b7b3` pushed to origin/master (164 files: themes, photos, scripts 033-052, brand, QA tools, dashboard).
- ✅ Local renders of new batch so far (2 parallel at a time): 053 (blueprint/cyan, 27.5s, 4.14MB, motion 5.2), 054 (blueprint/amber, 31.2s, 4.47MB, motion 5.4), 062 (scrapbook/sky, 27.0s, 2.72MB, motion 11.3), 064 (scrapbook/gold, 33.8s, 3.43MB, motion 10.2), 065 (terminal/green, 30.0s, 3.53MB, motion 8.9), 067 (terminal/cyan, 33.9s, 3.85MB, motion 6.9) — all QA OK, contact sheets eyeballed clean (captions inside margins, stickman clear, photos in theme frames). In progress: 056, 058. Remaining to render: 055, 057, 059-061, 063, 066, 068-072.
- ✅ Caption auto-fit fix in `scripts/make_short.py` `group_cues()`: flush cue BEFORE adding a word that pushes text over 16 chars (was: flush after adding, producing up to ~24-char cues like "WITH ANYTHING PRIVATE" / "FLAGS ONE SINGLE-CHANNEL" / "EVERY NEIGHBOUR PHONE" that overflowed the caption box, clipped on 065 frame 1 and 056 frame 1). Unit-tested: 41 words -> 19 cues, max 16 chars.
- ✅ Caption fix verified visually: 065 re-render now shows "SINGLE-CHANNEL / AND CONFIRM IT'S / WATTAGE BECAUSE A / GRAPHICS" fully inside margins (was clipped "LAGS ONE SINGLE-CHANNE"); 058 (magazine/teal, 30.7s, 8.8MB, motion 32.3) clean with new cue breaks.
- ⚠️ Re-render queue (with fixed captions): Queue A = 053, 054, 055, 056, 057, 059; Queue B = 060, 061, 062, 063, 064, 066; then Queue C = 067–072 + old-batch 033/037 (edge-tight). Queues A+B running now, ~1.5-2 min each video. QA programmatic does NOT detect caption clipping — must eyeball contact sheets.
- ⏳ Cloud workflow `49995074442` running (push trigger); monitor agent watching; queued run `49995755440` renders all 72 scripts next.
- ✅ Scripts 053-072 (20 new scripts by agents C+D): verified by check_scripts.py — all metadata valid, word counts 75-85, counters, palettes, voices, photos OK; no topic duplicates vs 001-052 (only pre-existing 013/005 overlap). Committed + pushed; triggers next cloud render (queued behind 49995074442).
- ✅ Research-03 (hooks/formats) done → `ideas/research-hooks-dec17.md` (41 KB, ~850 Shorts rows + Google News scan). Top bets: "It's Over For [big name]" replacement verdict (356K/4d on 1.6K-sub channel), "Don't X. Do This Instead.", "Why does [annoyance] happen?", new-device settings (seasonal), episodic "PC Build Mistakes #1/#2/#3"; "what's inside the plug" teardown-by-drawing; plain "How to speed up your…"; price-vs-free anchor. Avoid "tech myths"/"POV:" spam. No renderer changes needed.
- ✅ Research-01 (YouTube outliers) done → `ideas/research-youtube-dec17.md` (17 KB, exact views/subs via YouTube pages). Top fire: 1) Router antenna orientation (Mrrp3D 5.4K subs → 2.2M/9d, 413x), 2) Word & Excel shortcuts (Majoy 5.5K → 2.07M, 375x), 3) "Boss walks by" secret shortcuts (Sofie → 16.7M), 4) Incognito isn't private (6.3K → 428K/7d), 5) "How NOT to build a $4,000 PC" (→ 8.21M/10d). Standout ratio: 4 free AI video generators (382K on ~500 subs, 777x). Avoid: more USB colour/HDMI explainers, generic slow-PC, generic AI tool listicles, iPhone camera settings, charging myths.
- ✅ Research-02 (Reddit pain points) done → `ideas/research-reddit-dec17.md` (Arctic Shift archive, real links/scores; news items flagged Verify). Top 5: ChatGPT Chat+Work merge draining limits (very time-sensitive), iPhone silent alarm (iOS 27.3, verify UI), Task Manager CPU-speed bug (Microsoft-confirmed, sequel to 041, time-sensitive), RAM prices buy-now-or-wait, Windows Mail ads $1.99/mo. Durable backlog for 093+: OneDrive took over Pictures folder (R2-09), Snipping Tool colour picker hex Win+Shift+S (R2-10), fake SSD discount / cost-per-TB method (R2-12), Weather app 1.2GB RAM measured by Windows Latest (R2-13), "No signal" monitor checklist (R2-20), next Windows requires UEFI (R2-06), ViVeTool Disable warning (R2-08), 2016 GPU runs 35B model (R2-18), "Where are the ads" rebuttal (R2-05).
- ✅ Slots 073–092 designed from R1+R3 → `ideas/slots-073-092.md` (5 themes x 4, balanced palettes/voices, R3 experiments: T1 "It's Over For Paid PDF Editors" 079, T2 "Don't X. Do This Instead." 076/081, T3 question 091, T6 new-device 084/090, T7 "PC Build Mistake #1" 075 blueprint/teal family, T4 teardown 087/088, T10 comparison 092; R1 outliers: antennas 073, Word/Excel 074, work shortcuts 080, Incognito 083, $4k PC fail 085, WhatsApp 082, iPhone tricks 086, touchpad 078, Alt+X symbol 077, 400B AI 089).
- ✅ Scripts-F (083–092) done: 10/10 metadata valid via check_ext.py (`C:\Users\Mani\AppData\Local\Temp\opencode\check_ext.py 83 92`); bodies read and fact-checked (Incognito, new laptop, $4k fail, iPhone tricks, USB-C inside, fake 2TB stick, AirLLM, new phone, hot charger, refurb vs new). Only near-dup flag is intentional pair 084/090 (New Laptop? / New Phone? same T6 format). Local renders 083–092 started (queueE).
- ⏳ Scripts-E writing 073–082 still running. Once it reports: verify with check_ext.py, commit 073–092 together, push (triggers one cloud run for 92 scripts), launch renders 073–082.
- ✅ Slots 093–112 designed from R2 durable pain points → `ideas/slots-093-112.md` (PC Build Mistake #2/#3 blueprint/teal, UEFI "next Windows", old router extender, fake SSD discount, RAM prices, OneDrive Pictures, Don't shut down, selling old phone, phone scanner, cold battery, Win+Shift+S colour picker, delivery scam text, old phone security cam, old laptop second screen, Word line tricks, laptop-vs-phone Wi-Fi, offline Google Maps, $320 PC reality check, Don't swipe apps). Deliberately evergreen — time-sensitive news items (ChatGPT merge, iOS alarm, Task Manager bug) skipped since uploads are 6/day and would go stale.
- ⏳ Scripts-G writing 093–102 and Scripts-H writing 103–112 in background.
- ✅ Re-rendered 033/037 with caption fix: QA OK; contact sheets show "ANYTHING PRIVATE" and "CAPTURES FOLLOW" now inside margins. 066, 059 re-renders QA OK + eyeballed clean.
- ⏳ Local render queue C = 067–072 running (069-072 remaining); queue E = 083–092 running.

## Changed Files
- `CHECKPOINT.md`
- `scripts/themes/blueprint.py` (added self.c_dim)
- `agent-swarm.html`
- `scripts/make_short.py` (TTS retry)
- `scripts/fetch_assets.py`, `assets/`, `scripts/qa_frames.py`, `scripts/brand.py`
- `scripts-text/033-052` (committed); `scripts-text/053-072` (20 new scripts, verified + committed)
- `data/uploaded.json` (007-012 added; committed)

## Working Commands (tested)
- Render: `cd shorts-lab; python scripts/make_short.py scripts-text/<file>.txt --caps karaoke`
- QA: `python scripts/qa_frames.py --glob "*.mp4"` (PowerShell may show exit 1 due to Pillow deprecation stderr; results valid)
- Upload: `python scripts/upload.py --schedule --limit 6`
- Photo fetch: `python scripts/fetch_assets.py --only <keys> --count 6`
- GitHub: `gh run list --limit 5` / `gh run view <id> --log-failed`

## Errors / Notes
- PowerShell does not support `&&`; use `;`.
- TTS transient `ConnectionClosedBeforeAudio`; retry logic handles.
- `qa_frames.py` prints Pillow deprecation warnings to stderr.
- GitHub watchdog: workflow triggers on push (scripts/**.py, scripts-text/**.txt) and daily cron 08:30 UTC.
- Quota allowed 6 uploads today (007-012); push-triggered upload step may hit quota and stop gracefully.
- Note: 31 temporary `sample_*.jpg` were deleted by `fetch_assets.py --clean-samples`; no backup copy exists (not in git, temp, or Recycle Bin). The 120 credited CC0/PD photos now committed in git replace them fully. Future temp files: copy to a backup folder before deleting.
- GitHub workflow concurrency group `shorts-render` (cancel-in-progress false): run `49995755440` (72 scripts) is queued behind `49995074442`; both have an upload step (limit 6) so post-08:00 UTC quota could be used by whichever upload step runs first.

## Exact Next Step
1. Receive research reports (R1 YouTube, R2 Reddit, R3 hooks) in `ideas/research-*-dec17.md`; use top-fire topics to steer 073+ and tune titles/hooks of pending batch if needed.
2. Receive cloud monitor report for workflow 49995074442; if failed, pull failed logs and fix theme/import/ffmpeg issue. Next queued run (72 scripts) will render 053-072 after 49995074442 ends.
3. Confirm 008-012 publish at scheduled times; next 6 uploads via 08:30 UTC cron (013-018); quota resets 08:00 UTC.
4. After 053-072 cloud/local render: run QA + visual contact sheet on the new batch, commit, update dashboard/checkpoint.
5. Keep checkpoint updated after every stage.
