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

### In progress / watching
- ⏳ **Local render queue C** (`queueC.log`): 067–072 (067–071 done, 072 rendering). Deadline ~12:42 IST.
- ⏳ **Local render queue E** (`queueE.log`): 083–092 (083, 084 done; 085 next).
- ⏳ Local renders still needed: 073–082 (10) and 093–112 (20) — launch after C/E finish (2 parallel queues of ~10/6/4). Scripts 112 total; rendered locally so far 75 mp4 in `output/`.
- ⏳ **Cloud run triggered by push of 073–112** (commit to be created now): renders 112 scripts from scratch (~45 min → finishes ~08:10 UTC, after 08:00 UTC quota reset), then uploads next 6 not in `uploaded.json` (019–024). The 08:30 UTC cron run will queue behind it and will see fresh `uploaded.json` (checkout at job start) so no duplicates; quota likely near zero so its upload step should stop gracefully.
- ⏳ Check 014–018 publish on schedule and that `data/uploaded.json` bot commit lands after the cloud run (new pull-rebase fix).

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
