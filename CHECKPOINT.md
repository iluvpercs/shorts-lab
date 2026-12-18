# CHECKPOINT.md

_Updated 2026-12-17 ~07:15 UTC (12:45 IST)._

## Goal
- Faceless YouTube Shorts channel **Geeky Dork Tech** (PC / Windows / phone / AI quick wins; chalk stickman + stock photos + neural TTS + yellow karaoke captions; 5 themes: blueprint, magazine, scrapbook, terminal, neon).
- 6 uploads/day via YouTube native `publishAt` scheduling, rendered in the cloud (GitHub Actions public repo `iluvpercs/shorts-lab`, master) with the local PC as second renderer.
- Research what is hot and feed it back into new scripts (R1 YouTube outliers, R2 Reddit pain points, R3 hooks/formats).
- Swarm dashboard `agent-swarm.html` kept honest (only real subagents/statuses).

## Requirements (standing)
- Burn fewer tokens; ask before spending money; **free-only** until the 24th.
- Never touch existing renders/uploads for 001–032; 033+ use new themes. New visuals must not look like the old whiteboard style or like each other.
- Final visuals: chalk stickman, blue reference photo panels, yellow karaoke captions fully inside margins (no clipped captions).
- Photos: 20 keys × 6 = 120 CC0/PD photos, credited with source + licence. (31 temporary `sample_*.jpg` were deleted earlier with no backup — noted; replacements committed.)
- `CHECKPOINT.md` must exist with goal, requirements, task status, changed files, working commands, errors, exact next step; update after every stage.
- No fake "done"; open files/proof; no deleting originals; one blocked task → note and move on.
- Programmatic QA does NOT detect caption clipping → always eyeball contact sheets.
- Do NOT push changes to `scripts/**.py`, `scripts-text/**.txt` or `.github/workflows/render-shorts.yml` casually — each push starts/cancels cloud runs. `CHECKPOINT.md` / `ideas/*.md` / `agent-swarm.html` / `data/uploaded.json` pushes are safe (no workflow trigger).

## Task Status
### Done
- ✅ Scripts **001–112** all exist and validate (112 scripts): 001–052 original; 053–072 (Scripts-C/D, commit `4c89538`); 073–082 (Scripts-E); 083–092 (Scripts-F); 093–102 (Scripts-G); 103–112 (Scripts-H). `check_ext.py 73 112` → 40/40 clean (only flag: intentional twin format 084 "New Laptop? Change These 4 Settings First" / 090 "New Phone? Change These 4 Settings First"). All 40 bodies read and fact-checked by lead.
- ✅ Research R1/R2/R3 done and committed: `ideas/research-youtube-dec17.md`, `ideas/research-reddit-dec17.md`, `ideas/research-hooks-dec17.md`.
- ✅ Slot tables: `ideas/slots-073-092.md` (from R1+R3), `ideas/slots-093-112.md` (from R2 durable pain points; time-sensitive news skipped on purpose).
- ✅ Caption auto-fit fix in `scripts/make_short.py` `group_cues()`: flush cue BEFORE adding a word that pushes text >16 chars. Verified visually on 065/058/066/059/033/037 contact sheets (e.g. "ANYTHING PRIVATE", "CAPTURES FOLLOW" now inside margins).
- ✅ Caption-fix local re-renders completed + QA OK + eyeballed clean: 033, 037, 053–057, 058, 059, 060–065, 066, 065. Contact sheets in `output/qa/`.
- ✅ Photo library: 120 CC0/PD photos, manifest + credits; brand kit `assets/brand/profile.png` (1024×1024) + `banner.png` (2560×1440).
- ✅ Uploads 001–018 recorded in `data/uploaded.json`:
  - 001–006 live earlier; 007 `Hvmk0CtOlEM`; 008 `RUkzsLcbZOk`; 009 `8VyoAJ2SUfE`; 010 `j4LMdss1hJ8`; 011 `lTMhhbI-7Aw`; 012 `P-IeNI37D7Q`.
  - 013 `6oAO-48GSGA` published 07:08 UTC 17 Dec; 014 `TwiW5qaDwUM` → 09:08 UTC; 015 `T3IVAqWz-Cc` → 12:08 UTC; 016 `4NsXlr3TF5Y` → 16:08 UTC; 017 `Svy_ARY9Td4` → 22:08 UTC; 018 `pfb0nBoRerA` → 2026-12-18 00:08 UTC.
- ✅ Cloud run `49995074442` (52 scripts, commit `671b7b3`) finished: render + artifact (104 files, 182 MB) + YouTube upload (013–018) all succeeded; only `Save upload state` failed because `git push` was rejected (remote had newer checkpoint commits). **Fix applied**: workflow now does `git pull --rebase origin "${GITHUB_REF_NAME:-master}"` before `git push origin "HEAD:${GITHUB_REF_NAME:-master}"` (`.github/workflows/render-shorts.yml`). State `data/uploaded.json` repaired locally from run logs (013–018 added).
- ✅ Old queued run `49996467155` (72 scripts, would have re-uploaded 013–018 from stale state) cancelled before its upload step.
- ✅ **Uploads 019–030 recorded (state pulled to 30 entries, 18 Dec 03:16 UTC)**:
  - Run `49998563985` (6a6dceb, success) uploaded 019–024 at 07:53 UTC 17 Dec: 019 `q23lrYEbKzM` (published), 020 `h17ICK2yf4E` → 09:53, 021 `0hSGUCfyVT0` → 12:53, 022 `OfVWeWhsPIg` → 16:53, 023 `O4e9DO2xVTg` → 22:53, 024 `_EX5d3_gFI4` → 18 Dec 00:53 UTC. State committed by bot as `e8a1015`.
  - Run `50086068022` (schedule event 15:16 UTC 17 Dec, checkout e8a1015) uploaded 025–030 at 15:48–15:49 UTC: 025 `egK0T-spSgU` (published), 026 `MHzBVswpsvo` → 17:48, 027 `GO7nU0kn3tM` → 20:48, 028 `kdIRGRIziuk` → 18 Dec 00:48, 029 `lTXemFgN8To` → 18 Dec 06:48, 030 `PwTkwFdDUWg` → 18 Dec 08:48 UTC. State committed as `aed0c6b`.
- 🚨 **DUPLICATE UPLOAD INCIDENT (run `50001129648`, aad444c, failed at Save upload state)**: that run checked out the stale 18-entry state (aad444c) while `49998563985` was recording its uploads, so at 08:28:55 UTC 17 Dec it re-uploaded 019–024 as DUPLICATES (its state commit then hit a rebase conflict and was dropped): 019 `_DuuPJfVCrU` (published), 020 `Q-YC0fjpC0A`, 021 `b1LcB90SEDA`, 022 `mx4GYg8aDrs`, 023 `Omq_y9ZViuk`, 024 `D1mWwA4_ang` (scheduled every ~3h from 10:28 UTC 17 Dec → 01:28 UTC 18 Dec). OAuth token has no delete scope → **user must delete these 6 in YouTube Studio** (links: https://youtube.com/shorts/_DuuPJfVCrU , Q-YC0fjpC0A , b1LcB90SEDA , mx4GYg8aDrs , Omq_y9ZViuk , D1mWwA4_ang). Root-cause fix written in `.github/workflows/render-shorts.yml` (uncommitted until photo work done): new "Refresh upload state from master" step before upload (pulls origin state so stale checkouts never re-upload) + "Save upload state" now merges remote+local state on a clean botstate branch with 3 retries instead of plain pull --rebase.

### In progress / watching
- ✅ Local render queue C done: 067–072 QA OK + eyeballed clean (contact sheets). Photos on 072/090 are a bit generic (phone key shows camera price-tag / scooter stock photos) — acceptable but a note for future photo curation (also 089 & 092 share the same "laptop guy" photo).
- ✅ Local render queue E done: 083–092 QA OK + eyeballed clean (captions inside margins, themes distinct, terminal green/amber/cyan/red + neon magenta/cyan/violet/lime).
- ✅ Local render queue F done: 073–082 QA OK + eyeballed clean (blueprint 073 cyan / 074 amber / 075 teal / 076 lime; magazine 077 crimson / 078 sky / 079 indigo / 080 violet; scrapbook 081 mint / 082 coral). Photo-curation note (non-blocking): some 'tools'/'cpu' key stock photos are odd/tangential (reversed "M for S" logo sign in 076 & 081, typography "3D" in 075 frames 2–3, camera price-tag & scooter in 072/090/082) — consider curating/replacing those photos in a later pass, not during the cloud run.
- ✅ Local render queue G done: 093–102 QA OK + eyeballed clean (blueprint 093–096, magazine 097 crimson/098 orange/099 sky/100 violet, scrapbook 101 rose/102 mint). Photo-curation note reinforced: the reversed "M for S" logo photo appears in 093, 095, 098; "3D" typography in 094 — these come from weak stock photos in some keys (likely `tools`/`cpu`/`desktop`); plan a targeted photo replacement + re-render of affected scripts after the current cloud runs settle (do not change assets mid-run).
- ✅ Local render queue H done: 103–112 QA OK + eyeballed clean (scrapbook 103–104, terminal 105–108, neon 109–112).
- ⚠️ Photo-variety issue confirmed (priority quality fix after cloud runs): the 6-photo `phone` / `android` keys repeat heavily — same €3.20 camera price-tag and scooter photos in 072/082/090/101/102/103/109/110/111/112; weak photos in `tools`/`cpu`/`desktop` (reversed "M for S" logo in 093/095/098/111, "3D" typography in 075/094, reversed neon sign in 098, random cafe crowd in 098/111). Plan: fetch 6+ better photos for `phone`, `android`, `tools`, `cpu`, `desktop` (credits update), re-render affected scripts locally, then let the next cloud run pick them up. Do NOT change assets while a cloud run is mid-render/pending.
- ✅ Local render queue I done: 113–122 QA OK + eyeballed clean (blueprint 113–116, magazine 117–120, scrapbook 121–122).
- ✅ Local render queue J done: 123–132 QA OK + eyeballed clean (scrapbook 123–124, terminal 125–128, neon 129–132). Counters correct (KIOSK/VAULT 1/4, RECORD/UPDATE/TOOL/SCAM/LEAK/HEALTH/POPUP 1/3, FIND 1/4); captions inside margins everywhere.
- ✅ **All 132 scripts rendered locally + eyeballed**: full QA `python scripts/qa_frames.py --glob "*.mp4"` → 132 videos, 0 flagged. Only remaining visual defect is repeated/weak stock photos (see photo-variety item above), not captions.
- ✅ Research R4 done → `ideas/slots-113-132-draft.md` (20 next topics, 5 from R2 backlog + 15 new research, evidence + accuracy notes per row; fresh outliers: Gmail storage 124K/4wk, Samsung battery 220K/2d, build order 95K/9d, 931GB SSD 358K/2wk, iPhone 99% battery 98K/2wk; duplicate check + Top 5 picks). Draft cut Win+H (037) and powercfg (038).
- ✅ Scripts 113–132 all done + validated (`check_ext.py 113 132` → ALL OK, 20/20; bodies read/fact-checked by lead). Scripts-I wrote 113–122 (dropped unverifiable "Qwen4 35B-A3B" model name in 116 → "a 35B mixture-of-experts model"; 117 avoids `older_than:1y` underscore because read_script strips underscores); Scripts-J wrote 123–132 (127 attributed to "a Reddit user"; 129 keeps body URL-free; 124 keeps "removing Secure Folder deletes what is inside"). Committed + pushed `aad444c` → triggers cloud run `50001129648` (pending behind `49998563985`, will render 132 scripts).
- ⏳ Duplicate-risk analysis for cloud runs: `49998563985` render started 07:12:55 UTC, ETA done ~07:55; if its upload step runs before 08:00 UTC quota reset it stops gracefully (old quota nearly exhausted), then pending `50001129648` starts, renders 132 scripts (~50 min), uploads 019–024 after reset and commits state. If `49998563985` slips past 08:00 UTC it uploads 019–024 using the new day's 9600 units; `50001129648` (checked out `aad444c` at start) might have stale state and retry 019–024 at ~08:47, but quota is exhausted so it stops gracefully — no duplicates either way. Watch after 08:50 UTC and confirm 019–024 appear exactly once in `data/uploaded.json` via the bot commit.
- ⏳ **Cloud run `49998563985`** (push `6a6dceb`, 112 scripts) in progress since ~07:13 UTC; ETA render done ~07:55 UTC — right at the 08:00 UTC quota reset. If its upload step runs before reset it will hit quotaExceeded and stop gracefully (no state change, no dupes); the 08:30 UTC cron run then renders and uploads 019–024. If it slips past 08:00 UTC it uploads 019–024 itself. Confirm which and that `data/uploaded.json` bot commit lands.
- ⏳ Check 014–018 publish on schedule (09:08, 12:08, 16:08, 22:08, 00:08 UTC).
- ⏳ Research R4 (subagent `ses_d7d2765acffe0zQ9u2Z6KeSTW4`) drafting `ideas/slots-113-132-draft.md` (20 next topics with evidence/accuracy notes).

## Changed Files (this stage, to be committed together)
- `scripts-text/073-*.txt` … `scripts-text/112-*.txt` (40 new scripts)
- `data/uploaded.json` (013–018 entries added)
- `.github/workflows/render-shorts.yml` (Save upload state: `git pull --rebase` before push)
- `ideas/slots-073-092.md`, `ideas/slots-093-112.md`, `ideas/research-reddit-dec17.md` (already committed partly; new slots file)
- `agent-swarm.html`, `CHECKPOINT.md`

## Working Commands (tested)
- Validate scripts: `cd shorts-lab; python "C:\Users\Mani\AppData\Local\Temp\opencode\check_ext.py" 73 112`
- Render: `python scripts/make_short.py scripts-text/<file>.txt --caps karaoke`
- Background queue: `powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Mani\AppData\Local\Temp\opencode\render_queue.ps1" -List "a.txt,b.txt,..." -Log "<logfile>"`
- QA single: `python scripts/qa_frames.py --glob "066-*.mp4"` (exit 1 may only be Pillow DeprecationWarning); full: `python scripts/qa_frames.py --glob "*.mp4"`
- Cloud status: `gh run list --limit 5`; logs: `gh run view <id> --log | Select-String "Upload to YouTube"`; cancel: `gh run cancel <id>`

## Errors / Notes
- PowerShell does not support `&&`; use `;`. Prefer writing a temp `.py` file instead of long `python -c` with quotes.
- TTS transient `ConnectionClosedBeforeAudio` → retry logic in make_short.py handles it.
- `qa_frames.py` prints Pillow deprecation warnings to stderr; results still valid.
- Cloud `Save upload state` used to fail on non-fast-forward push whenever checkpoint commits were pushed during a run → fixed with `git pull --rebase`.
- OAuth token has upload-only scope (`videos.list` returns 403 insufficient scope). Publish times for state repair were taken from the run log labels (runner tz = UTC).
- Local time IST (UTC+5:30). YouTube quota resets 08:00 UTC (midnight Pacific).
- Sample backup gap: 31 `sample_*.jpg` deleted with no backup (not in git/temp/Recycle Bin); 120 CC0/PD replacements are committed.

## Exact Next Step
1. Commit + push scripts 073–112, `data/uploaded.json`, workflow fix, dashboard, CHECKPOINT → confirm new cloud run starts and renders 112 scripts.
2. As local queues C/E finish: launch local queues for 073–082 and 093–112; QA + eyeball contact sheets for 067–072, 083–092, 073–082, 093–112; full QA `--glob "*.mp4"`.
3. Verify cloud run uploads 019–024 after 08:00 UTC and its `chore: record uploaded shorts` commit lands (pull-rebase fix); confirm no duplicate uploads and 014–018 publish on time.
4. Update CHECKPOINT + dashboard with real numbers after each stage; optional next wave 113+ from R2 backlog (Weather app RAM, "no signal" checklist, ViVeTool warning, old GPU 35B AI, "Where are the ads" rebuttal) + fresh research.
