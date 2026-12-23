# CHECKPOINT.md

_Updated 2026-12-23 ~18:00 UTC (23:30 IST Wed)._

## Goal
- Faceless YouTube Shorts channel **Geeky Dork Tech** (PC / Windows / phone / AI quick wins + narrative tech-story Shorts; chalk stickman + curated stock photos + neural TTS + yellow karaoke captions; themes: blueprint, magazine, scrapbook, terminal, neon).
- 6 uploads/day inside the Shorts best-time windows (IST) via YouTube native `publishAt` scheduling, rendered in the cloud (GitHub Actions public repo `iluvpercs/shorts-lab`, master) with the local PC as second renderer.
- Background music: licence-clean modern driving/dark tracks (Kevin MacLeod, CC BY 4.0), highest-energy segment, audible ducked background mix.
- Every published YouTube Short mirrored automatically to Instagram Reels (`@geekydorktech`, `graph.facebook.com` v27.0, quota-aware).
- New expansion: **narrative story Shorts "swarm"** based on famous cyber attacks (Cloudflare "Famous DDoS attacks" page) — scripts 134–143.
- Swarm dashboard `agent-swarm.html` kept honest.

## Requirements (standing)
- Burn fewer tokens; ask before spending money; **free-only** until the 24th.
- Never touch existing renders/uploads for 001–032; 033+ use new themes. Visuals: chalk stickman, blue reference photo panels, yellow karaoke captions fully inside margins (programmatic QA does NOT catch clipping → always eyeball contact sheets).
- Photos: 20 keys, 125 curated photos; licence records in `assets/credits.md` + `assets/photos/manifest.json`.
- **User request 19 Dec: do NOT append photo/music credit blocks to video descriptions or IG captions.** `upload.py script_meta()` writes only script description + hashtag line. Licence records remain in `assets/credits.md`.
- Music: user wants cool/"popular" audio; copyrighted trending songs cannot be embedded (Content ID claims, IG mutes, public repo) → 16 licence-clean modern tracks in `assets/music/`.
- Upload timing (IST): Mon–Thu 6–9, 12–14, 19–22; Fri 6–9, 12–14, 20–23; Sat–Sun 7–10, 12–15, 20–23; 2 per window = 6/day (`upload.py --peak-windows`).
- Instagram: Unified Login token in `.env` (`IG_ACCESS_TOKEN`, `IG_USER_ID=17841442856126225`); quota 100/24h. Temp release upload needs `GITHUB_TOKEN`.
- `CHECKPOINT.md` must exist with goal, requirements, task status, changed files, working commands, errors, exact next step; update after every stage.
- No fake "done"; never print/commit `.env`; never delete originals; one blocked task → note and move on.
- **Pushing `scripts/**.py`, `scripts-text/**.txt` or `.github/workflows/render-shorts.yml` to master triggers a cloud run** (~40 min render + 6 uploads). Safe paths: `CHECKPOINT.md`, `ideas/*.md`, `agent-swarm.html`, `data/*.json`, `assets/**`.
- **Story scripts must fit 59 s**: `make_short.py` hard-caps `dur = min(dur, 59)` (audio is cut, captions keep going). At `rate: +0%` / Ava, spoken length ≈ 2.3–2.4 words/sec → keep total spoken words (footer hashtags included) **≤ ~132 words**.

## Task Status
### Done
- ✅ Scripts **001–132** exist/validated; curated photo library; QA 132 videos 0 flagged.
- ✅ Music library = 16 modern CC BY 4.0 Kevin MacLeod tracks (`assets/music/manifest.json`, `assets/credits.md`); test 085 "Cut and Run" −20.3 LUFS, peak −2.9 dBFS.
- ✅ Credits removed from descriptions/captions (new uploads clean; existing 001–039 keep old credits/music, upload-only token cannot edit).
- ✅ Cloud runs `50458048649` (040–045), `50477739932` (046–051), `50521756028` (052–057), `50661453753`, `50908971850`, `50990742625` (070–075; state recovered `813c08f`), **`51159622687` (success 22 Dec 20:17Z, 39m15s): uploaded 076–081** (`GF3IHgGToO8` 076, `OiiHoGhpYic` 077, `dhMp_59m-ow` 078, `3OLpW0KAaFg` 079, `SlU3FCdpcXs` 080, 081 = `pc-cleaner-apps`).
- ✅ State verified from origin at `07f50ea`: **81 uploaded (001–081), 72 IG**. Local IG catch-up on 23 Dec posted 11 items (133, 134, 073–081; full log in shell output), then broken 133 + truncated 134 were removed from state → **81 uploaded, 81 IG, every uploaded Short is mirrored (001–081)**. Commit/push pending (see Next).
- ✅ **Story swarm created**: read Cloudflare "Famous DDoS attacks" page and wrote scripts **134–143** (terminal theme, Ava, +0%, ≤132 spoken words each):
  - 134 The Day the Internet Broke - The Dyn DNS Attack (STORY 2/5) — rewritten from 230 → 132 words (old render was cut at 59 s)
  - 135 The $100 Million Phishing Heist (STORY 1/5) — rewritten from 181 → 116 words
  - 136 The 1.3 Tbps DDoS on GitHub (STORY 3/5) — 115 words
  - 137 The 300 Gbps Attack That Almost Broke the Internet (STORY 4/5) — 125 words
  - 138 The 29.7 Tbps Attack - Largest DDoS Ever Recorded (STORY 5/5) — 116 words
  - 139 The 15-Year-Old Who Shut Down Yahoo (STORY 1/5) — 132 words
  - 140 The First Cyber War - Estonia 2007 (STORY 2/5) — 121 words
  - 141 398 Million Requests per Second - HTTP/2 Rapid Reset (STORY 3/5) — 124 words
  - 142 The 3.47 Tbps Attack on Azure (STORY 4/5) — 112 words
  - 143 The 2015 GitHub DDoS - When a Search Engine Got Weaponized (STORY 5/5) — 119 words
- ✅ `upload.py`: added `is_story()` + todo sort so `#counter: STORY` scripts jump the upload queue ahead of the 082+ quick-tip batch (selection verified: next 6 = 134–139; then 140–143 + 082–083).
- ✅ Garbled duplicate `133-the-100-million-phishing-heist.txt` deleted from scripts-text (its broken YT Short `d3hNuwES-yg` and IG post `17880926106587701` were live from 22 Dec).

### In progress / pending (after the push in Next Step)
- ⏳ Push (pending) of `scripts-text/134–143`, `scripts/upload.py`, `data/uploaded.json` (81), `data/instagram.json` (81), `CHECKPOINT.md`, `agent-swarm.html` → triggers cloud run ~40 min rendering 142 scripts and uploading **134–139** to YouTube (peak windows); IG step then mirrors any whose publishAt passed.
- ⏳ Next daily cron (14:00 UTC) should upload **140–143 + 082–083** (story priority), then normal 6/day batch. 082–132 remain at 6/day.
- ⏳ Manual cleanup by user (API tokens lack delete permission): old broken **133** YT Short `d3hNuwES-yg` + IG post `17880926106587701`; old truncated **134** YT Short `WwbPlxYI2Ms` + IG post `18100323569691856` (clean 134 re-upload is in this batch).
- ⏳ Pending user asks not yet done: trending audios (blocked by copyright), hyperframes motion graphics, Blender models from online (free-only until 24th; not started).

## Changed Files
- Local modified: `scripts/upload.py` (story queue priority), `data/uploaded.json` (81), `data/instagram.json` (81), `CHECKPOINT.md`, `agent-swarm.html`.
- New scripts: `scripts-text/134-the-dyn-ddos-attack.txt` (rewritten), `135-the-100-million-phishing-heist.txt` (rewritten), `136-github-memcached-ddos.txt`, `137-spamhaus-ddos.txt`, `138-aisuru-29-tbps-attack.txt`, `139-mafiaboy-ddos.txt`, `140-estonia-cyber-war.txt`, `141-google-398m-rps-rapid-reset.txt`, `142-azure-3-47-tbps-attack.txt`, `143-github-2015-ddos.txt`.
- Deleted: `scripts-text/133-the-100-million-phishing-heist.txt` (broken word-escape duplicate; never committed).
- Temp helpers (not in repo): `%TEMP%\opencode\ig_runner.py`, `ig_delete_old.py`, `count_words.py`, `fix_states_134.py`, `clean_133.py`, `check_133_134.py`, `inspect_ig.py`.

## Working Commands (tested)
- Render one: `python scripts/make_short.py scripts-text/<file>.txt --caps karaoke` (check printed duration ≤59.0s; verify SRT end time vs mp4 duration)
- Word count all stories: `python "$env:TEMP\opencode\count_words.py"`
- Selection dry-run: `python scripts/upload.py --all --schedule --peak-windows --limit 6 --dry-run` (needs `output/*.mp4`; cloud renders them)
- Compile: `python -m py_compile scripts/upload.py scripts/make_short.py scripts/music_lib.py scripts/post_instagram.py`
- IG local post (works): `python "$env:TEMP\opencode\ig_runner.py" --limit 50` (env from `.env`, `GITHUB_TOKEN` from `gh auth token`)
- Cloud status/logs: `gh run list --limit 6`; `gh run view <id> --log > "$env:TEMP\opencode\run<id>.log"`
- YouTube API delete attempt: blocked (token scope/permission); IG DELETE media returned `(#10) Insufficient permissions`.

## Errors / Notes
- **Local YouTube refresh token is dead**: `Token refresh failed (400): invalid_grant — Token has been expired or revoked`. Local `upload.py` cannot upload; cloud run still uploads (secrets in GitHub Actions worked 22 Dec 20:51Z). If cloud later fails too, re-run `scripts/youtube_auth.py` (interactive browser) and update `.env` + GitHub secret `YOUTUBE_REFRESH_TOKEN`.
- **59 s truncation bug**: `make_short.py` line 518 `dur = min(dur, args.max_seconds)` cuts audio but not SRT; 230-word 134 had SRT ending 01:36 vs mp4 59.0 s; 181-word 135 ended 01:21. Keep stories ≤ ~132 spoken words.
- Broken 133 came from PowerShell double-quoted heredoc eating `$100` and writing `\`; never write `$`-containing scripts via shell strings — use the write tool.
- 133/134 old broken YT/IG posts cannot be deleted by current tokens; user must delete manually (links above).
- PowerShell 5: no `&&`, heredoc, `head`/`tail`; use temp `.py` files; `.env` is UTF-8 BOM (`utf-8-sig`), never print it.
- `script_meta()` maps `>`/`<` to arrows (YouTube rejects `>` in descriptions).
- Failed upload step skips "Save upload state" → recover IDs from log manually if needed.
- Concurrency `shorts-render`, `cancel-in-progress: false`: 1 running + 1 pending max.
- `data/uploaded.json` + `data/instagram.json` at origin `07f50ea` had 81/72; local worktree now has 81/81 (073–081 + 134 posted then 134 removed for clean re-upload).

## Exact Next Step
1. `git add` + commit + push to master: `scripts-text/134–143`, `scripts/upload.py`, `data/uploaded.json`, `data/instagram.json`, `CHECKPOINT.md`, `agent-swarm.html` (this triggers a cloud run by design).
2. Watch `gh run list --limit 5`; when push run finishes, verify upload log shows **134–139** uploaded to YouTube and state commit updated `uploaded.json` (~87 entries); `git fetch` + check origin state; `gh run view <id> --log` for any TTS/render error.
3. Verify 135–139 speech not truncated (log durations ≤59 s), then update CHECKPOINT/agent-swarm (safe paths) and report to user: 10-script DDoS story swarm, 6 going live via cloud run, 4 queued for next run, manual deletion links for old broken 133/134.
