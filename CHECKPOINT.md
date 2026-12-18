# CHECKPOINT.md

_Updated 2026-12-18 ~05:30 UTC (11:00 IST)._

## Goal
- Faceless YouTube Shorts channel **Geeky Dork Tech** (PC / Windows / phone / AI quick wins; chalk stickman + curated stock photos + neural TTS + yellow karaoke captions; 5 themes: blueprint, magazine, scrapbook, terminal, neon).
- 6 uploads/day inside the Shorts best-time windows (IST) via YouTube native `publishAt` scheduling, rendered in the cloud (GitHub Actions public repo `iluvpercs/shorts-lab`, master) with the local PC as second renderer.
- Background music: real licensed tracks (Kevin MacLeod, CC BY 4.0), highest-energy ("peak") segment used, mixed at an audible background level under the voice with ducking + automatic attribution.
- Every published YouTube Short mirrored automatically to Instagram Reels (quota-aware catch-up).
- Research what is hot and feed it back into new scripts (R1 YouTube outliers, R2 Reddit pain points, R3 hooks/formats).
- Swarm dashboard `agent-swarm.html` kept honest (only real subagents/statuses).

## Requirements (standing)
- Burn fewer tokens; ask before spending money; **free-only** until the 24th.
- Never touch existing renders/uploads for 001–032; 033+ use new themes. New visuals must not look like the old whiteboard style or like each other.
- Final visuals: chalk stickman, blue reference photo panels, yellow karaoke captions fully inside margins (no clipped captions).
- Photos: 20 keys, curated library of 125 photos (CC0 47 / Public Domain 23 / CC BY 19 / CC BY-SA 36), credited with source + licence (`assets/credits.md`, `assets/photos/manifest.json`); CC BY / BY-SA attribution parsed from `# photos:` and appended automatically to each description by `scripts/upload.py` (`photo_credits`).
- Music: only licence-clean background music in the public repo. Tracks live in `assets/music/` (16 Kevin MacLeod MP3s, CC BY 4.0, `manifest.json`, `README.md`, credits in `assets/credits.md`); `scripts/upload.py` (`music_credit`) appends the CC BY line automatically. User's `E:\` music is copyrighted mainstream rap → **not** used or committed. Procedural synth (`scripts/music_gen.py`) kept as fallback.
- Upload timing (from user's schedule screenshot, local IST): Mon–Thu 6–9, 12–14, 19–22; Fri 6–9, 12–14, 20–23; Sat–Sun 7–10, 12–15, 20–23; 2 uploads per window = 6/day (`upload.py --peak-windows --schedule-tz Asia/Kolkata`).
- Instagram: mirror all published YouTube Shorts to `@geekydorktech` Reels via Instagram API with Unified Login (host `https://graph.facebook.com`, v27.0; override `IG_GRAPH_HOST`); quota-aware catch-up (`post_instagram.py --limit 50`).
- `CHECKPOINT.md` must exist with goal, requirements, task status, changed files, working commands, errors, exact next step; update after every stage.
- No fake "done"; open files/proof; never print or commit `.env`; never delete originals; one blocked task → note and move on.
- Programmatic QA does NOT detect caption clipping → always eyeball contact sheets.
- Do NOT push changes to `scripts/**.py`, `scripts-text/**.txt` or `.github/workflows/render-shorts.yml` casually — each push starts/cancels cloud runs. `CHECKPOINT.md` / `ideas/*.md` / `agent-swarm.html` / `data/uploaded.json` / `data/instagram.json` / `assets/**` pushes are safe (no workflow trigger).

## Task Status
### Done
- ✅ Scripts **001–132** all exist and validate: 001–052 original; 053–072 (`4c89538`); 073–082; 083–092; 093–102; 103–112; 113–132 (`aad444c`). `check_ext.py 113 132` → 20/20 clean; bodies read/fact-checked.
- ✅ Research R1/R2/R3 committed (`ideas/research-youtube-dec17.md`, `ideas/research-reddit-dec17.md`, `ideas/research-hooks-dec17.md`).
- ✅ Caption auto-fit fix in `make_short.py` `group_cues()`; verified visually on 065/058/066/059/033/037 sheets.
- ✅ Photo library curated: 125 photos / 20 keys (CC0 47, PD 23, CC BY 19, CC BY-SA 36); 86 off-topic originals moved out to `%TEMP%\opencode\photo_archive`; 91 additions; `scripts/themes/__init__.py` `_photo_pool` now up to 4 photos/key; manifest/credits rebuilt. `photo_credits()` verified on 033 and 050.
- ✅ Uploads **001–030** recorded in `data/uploaded.json` (30 entries):
  - 001–018 live/scheduled earlier; 019–024 run `49998563985`; 025–030 run `50086068022` (025 `egK0T-spSgU`; 026 `MHzBVswpsvo` → 17:48 UTC; 027 `GO7nU0kn3tM` → 20:48; 028 `kdIRGRIziuk` → 18 Dec 00:48; 029 `lTXemFgN8To` → **18 Dec 06:48 UTC**; 030 `PwTkwFdDUWg` → **18 Dec 08:48 UTC**).
- 🚨 **Duplicate upload incident** (run `50001129648`, stale checkout re-uploaded 019–024 as duplicates at 08:28 UTC 17 Dec): duplicates `_DuuPJfVCrU`, `Q-YC0fjpC0A`, `b1LcB90SEDA`, `mx4GYg8aDrs`, `Omq_y9ZViuk`, `D1mWwA4_ang`; originals `q23lrYEbKzM`, `h17ICK2yf4E`, `0hSGUCfyVT0`, `OfVWeWhsPIg`, `O4e9DO2xVTg`, `_EX5d3_gFI4`. Token is upload-only (no delete scope) → **user must delete the 6 duplicates in YouTube Studio**; not confirmed yet.
  - Root-cause fix written (uncommitted, ready to push): workflow "Refresh upload state from master" re-reads origin `data/uploaded.json` + `data/instagram.json` right before upload; "Save upload state" copies local state, checks out `botstate` from origin, merges remote+local JSON, commits, pushes `HEAD:$BRANCH` with 3 retries. `data/instagram.json` initialized as `{}` so `git add` never fails.
- ✅ Music library downloaded + packaged: 16 tracks by Kevin MacLeod (incompetech.com) in `assets/music/` (`Aitech`, `Basic Implosion`, `Blipotron`, `Cruising for Goblins`, `Cyborg Ninja`, `Delightful D`, `Digital Lemonade`, `Electrodoodle`, `How it Begins`, `Itty Bitty 8 Bit`, `Laser Groove`, `Laserpack`, `Loopster`, `MTA`, `rock hybrid`, `Werq`), re-encoded 128 kbps 44.1 kHz stereo, cover art streams stripped (all single audio stream verified), 43.8 MB total; `manifest.json` + `README.md` + credits section in `assets/credits.md`.
- ✅ `scripts/music_lib.py`: deterministic pick by script number, `peak_start()` decodes 8 kHz PCM and finds the highest-energy contiguous window for the video duration, `credit()` formats attribution. `make_short.py`: `_lib_bed()` cuts peak segment with highpass/compressor/loudnorm I=-20 TP=-1.5; `mix_music()` ducks it under voice (`sidechaincompress threshold=0.03 ratio=6 attack=15 release=350`), mix `amix normalize=0` + `alimiter limit=0.97:level=false`; `--music auto|track|synth|off` default **auto** (library track if present, else synth fallback); writes `output/<stem>.music.json` sidecar. `upload.py music_credit()` reads sidecar (fallback: deterministic pick for 033+ without sidecar) and adds `Music: "<title>" by Kevin MacLeod (incompetech.com) - CC BY 4.0 (...)`. Verified: 085 rendered with "Delightful D", bed -21.1 dB mean / -19.9 LUFS, mix -21.9 dB mean / -20.2 LUFS, peak -7.2 dBFS, AAC 48 kHz stereo, desc credit line present; sidecar written. 033 desc len 2225 with both photo + music credits; IG caption 2109 chars ending with hashtags.
- ✅ Local re-render of 033–132 with curated photos + synth music completed earlier (queues A/B 100/100 DONE, 0 failures). NOTE: those local mp4s use old synth mix; **085 was then re-rendered with the library track**; cloud push run re-renders all 132 with final code + library tracks.
- ✅ QA after re-render: `python scripts/qa_frames.py --glob "*.mp4"` → **132 videos, 0 flagged**; `output/qa/<stem>.jpg` + `_overview.jpg` rebuilt; spot-eyeballed 033, 085 (library music version), 042, 093, 089, 090, overview reviewed.
- ✅ Instagram credentials live and verified against real API: `.env` holds `IG_ACCESS_TOKEN` (len 259) and `IG_USER_ID=17841442856126225`; GitHub secrets `IG_USER_ID` + `IG_ACCESS_TOKEN` set on `iluvpercs/shorts-lab`; `GET /me` → `geekydorktech`; permissions include `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_messages`; `content_publishing_limit?fields=quota_usage,config` → **quota_total 100, quota_usage 0**. Host `graph.facebook.com` works; `graph.instagram.com` returns 401 (token is Unified Login). `post_instagram.py` defaults to `graph.facebook.com`, honors `IG_GRAPH_HOST`, quota-aware limit (`min(--limit, total-used)`), `--delay 4`, caption trim keeps hashtags, mock test `%TEMP%\opencode\test_ig_mock.py` passes.
- ✅ Upload peak windows implemented in `upload.py`: `--peak-windows [--schedule-tz Asia/Kolkata]`; 2 slots per window at 20% and 75% of each window (e.g. 6–9 → 6:35, 8:15; 12–14 → 12:25, 13:30), skips slots < now+15 min, rolls to next days. Dry-run at 10:45 IST: 031 Fri 12:25, 032 Fri 13:30, 033 Fri 20:35, 034 Fri 22:15, 035 Sat 07:35, 036 Sat 09:15.
- ✅ Workflow updated (uncommitted): `Upload to YouTube` runs `python scripts/upload.py --all --schedule --peak-windows --limit 6`; `Post to Instagram` runs `python scripts/post_instagram.py --limit 50` with `GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}`, `continue-on-error: true`; env passes `IG_USER_ID`, `IG_ACCESS_TOKEN`, `IG_GRAPH_HOST: ${{ vars.IG_GRAPH_HOST }}`; cron `0 14 * * *` (14:00 UTC = 19:30 IST evening peak); timeout 180 min. YAML validated with pyyaml; `py_compile` clean; IG mock test passing.

### In progress / watching
- ⏳ **Everything above is uncommitted/unpushed** → push once (commit below includes assets/music + scripts + workflow + docs). Push triggers cloud run that re-renders all 132 with library music, refreshes state, uploads **031–036 only** with peak-window publishAt, posts IG catch-up (28 published Shorts candidates; 029/030 still future at run time), then bot state commit lands. Not yet verified.
- ⏳ User actions pending: delete the 6 duplicate Shorts in YouTube Studio; answer whether they want anything else from `E:\` music (can't use copyrighted tracks).
- ⏳ Launch cron at 14:00 UTC will auto-render+upload up to 6/day and post published videos to IG; max IG quota 100/24h.

## Changed Files (this stage — committed in ONE push, verified before push)
- `.github/workflows/render-shorts.yml` (peak-window upload, IG env/step `--limit 50`, state refresh + merge retry, cron 14:00 UTC, timeout 180)
- `scripts/make_short.py` (music library bed + peak segment + audible ducked mix, sidecar, `--music auto|track|synth|off`)
- `scripts/music_lib.py` (new: pick/peak_start/credit), `scripts/music_gen.py` (new: synth fallback)
- `scripts/upload.py` (`music_credit()`, `--peak-windows`/`--schedule-tz`, `peak_slots()`, `get_tz()`)
- `scripts/post_instagram.py` (new: IG Reels mirror, quota-aware, Facebook Graph host)
- `scripts/themes/__init__.py` (`_photo_pool` up to 4 photos/key)
- `assets/photos/**` (curated library: 85 deleted, 1 modified manifest, 90 added), `assets/credits.md` (photos + music credits), `data/photo_sheet.jpg`
- `assets/music/**` (16 MP3s + `manifest.json` + `README.md`)
- `data/instagram.json` (new: `{}`)
- `agent-swarm.html`, `CHECKPOINT.md`

## Working Commands (tested)
- Render one: `python scripts/make_short.py scripts-text/<file>.txt --caps karaoke` (uses library track by default; `--music synth|off` overrides)
- Render all locally: background queues `powershell -NoProfile -ExecutionPolicy Bypass -File "$env:TEMP\opencode\render_queue.ps1" -List "a.txt,b.txt" -Log "<log>"`
- QA: `python scripts/qa_frames.py --glob "*.mp4" 2>$null` (Pillow warning may cause exit 1; read "N videos, 0 flagged")
- Validate scripts: `python "$env:TEMP\opencode\check_ext.py" 113 132`
- Workflow YAML: `python -c "import yaml; yaml.safe_load(open('.github/workflows/render-shorts.yml',encoding='utf-8')); print('YAML OK')"`
- Compile: `python -m py_compile scripts/make_short.py scripts/music_lib.py scripts/music_gen.py scripts/upload.py scripts/post_instagram.py`
- Upload dry run: `python scripts/upload.py --all --schedule --peak-windows --limit 6 --dry-run`
- IG dry run: `$env:GITHUB_TOKEN='x'; python scripts/post_instagram.py --dry-run --limit 50`; mock test `python "$env:TEMP\opencode\test_ig_mock.py"`
- Music library: `python scripts/music_lib.py` / `python scripts/music_lib.py <ffmpeg> 85`
- Cloud status: `gh run list --limit 5`; logs `gh run view <id> --log > "$env:TEMP\run<id>.log"`
- Clean duplicate mp3 streams: re-encode/strip cover art with `-map 0:a:0 -map_metadata -1 -c:a copy`

## Errors / Notes
- PowerShell 5: no `&&`; use `;`; BOM at start of `.env` first line (fine for loaders); never print `.env`.
- `Laserpack.mp3` originally had a 311 kbps bitrate + embedded PNG; re-encoded to 128 kbps, and `Aitech`/`Blipotron`/`How it Begins`/`rock hybrid` had cover-art streams stripped with `-map 0:a:0 -c:a copy`; all 16 now single mp3 audio stream.
- `post_instagram.py --dry-run` still reports missing `GITHUB_TOKEN` locally unless env set (workflow provides it); local `.env` has no GitHub token.
- `graph.instagram.com` returns 401 for this token; use `https://graph.facebook.com` (default since fix). `account_type` field is invalid on this API version; `GET /me?fields=id,username` works.
- IG quota response needs `?fields=quota_usage,config` to include `config.quota_total`; returns 100 total, 0 used currently.
- `pyyaml` installed on local dev machine only for workflow validation (not a repo dependency).
- Local renders 033–132 (except 085) still have old synth mix; ignore for publish — cloud run re-renders everything from committed final code and tracks.
- Cloud render 132 scripts took ~50–60 min in prior runs (run `50001129648` 59m43s including upload); timeout raised to 180 min. Upload step starts after render, so first peak slot Auto-skips if already passed.
- YouTube OAuth token is upload-only (`videos.list` 403) → 6 duplicates need user deletion in Studio.
- User is on Genshin / waiting; keep heavy work in cloud, local PC free after push.

## Exact Next Step
1. Verify git status/staged list excludes `.env`, `output/`, temp/log files; commit all Changed Files with a clear message; `git pull --rebase origin master`; `git push origin master` ONCE → this triggers the `render-shorts` cloud run.
2. Watch: `gh run list --limit 3` → `gh run watch <id>` / `gh run view <id> --log`; confirm steps: Render (132) → artifact → Refresh state → Upload to YouTube (031–036 only, publishAt inside peak windows) → Post to Instagram (quota-aware, 28 candidates → `data/instagram.json` populated) → Save upload state (bot commit lands, uploaded.json 36 entries + instagram.json).
3. Pull local master, verify `data/uploaded.json` = 36 entries with 031–036 publishAt, `data/instagram.json` has real media ids, no duplicates; inspect any IG failures in log (container processing/API error → adapt and re-run IG catch-up).
4. Update `CHECKPOINT.md` + `agent-swarm.html` with verified cloud results (numbers, IG media ids/links, bot commit SHA) → safe-path commit + push (does NOT trigger workflow).
5. Report to user: cloud render/upload/schedule results, IG mirror results, music note (real CC BY 4.0 Kevin MacLeod tracks w/ auto credits, copyrighted `E:\` tracks excluded), peak-window timings applied, duplicate Shorts deletion reminder.
