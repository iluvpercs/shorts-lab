# CHECKPOINT.md

_Updated 2026-12-19 ~08:00 UTC (13:30 IST Sat)._

## Goal
- Faceless YouTube Shorts channel **Geeky Dork Tech** (PC / Windows / phone / AI quick wins; chalk stickman + curated stock photos + neural TTS + yellow karaoke captions; 5 themes: blueprint, magazine, scrapbook, terminal, neon).
- 6 uploads/day inside the Shorts best-time windows (IST) via YouTube native `publishAt` scheduling, rendered in the cloud (GitHub Actions public repo `iluvpercs/shorts-lab`, master) with the local PC as second renderer.
- Background music: licence-clean modern driving/dark tracks (Kevin MacLeod, CC BY 4.0), highest-energy segment, audible ducked background mix.
- Every published YouTube Short mirrored automatically to Instagram Reels (`@geekydorktech`, `graph.facebook.com` v27.0, quota-aware).
- Research hot topics → new scripts; swarm dashboard `agent-swarm.html` kept honest.

## Requirements (standing)
- Burn fewer tokens; ask before spending money; **free-only** until the 24th.
- Never touch existing renders/uploads for 001–032; 033+ use new themes. Visuals: chalk stickman, blue reference photo panels, yellow karaoke captions fully inside margins (programmatic QA does NOT catch clipping → always eyeball contact sheets).
- Photos: 20 keys, 125 curated photos; licence records in `assets/credits.md` + `assets/photos/manifest.json`.
- **User request 19 Dec: do NOT append photo/music credit blocks to video descriptions or IG captions.** `upload.py script_meta()` writes only script description + hashtag line. Licence records remain in `assets/credits.md`.
- Music: user wants cool/"popular" audio; copyrighted trending sounds cannot be embedded (Content ID claims, IG mutes, public repo) → 16 licence-clean modern tracks in `assets/music/`. Explain trade-off honestly.
- Upload timing (IST): Mon–Thu 6–9, 12–14, 19–22; Fri 6–9, 12–14, 20–23; Sat–Sun 7–10, 12–15, 20–23; 2 per window = 6/day (`upload.py --peak-windows`).
- Instagram: Unified Login token in `.env` (`IG_ACCESS_TOKEN`, `IG_USER_ID=17841442856126225`); quota 100/24h. Temp release upload needs `GITHUB_TOKEN`.
- `CHECKPOINT.md` must exist with goal, requirements, task status, changed files, working commands, errors, exact next step; update after every stage.
- No fake "done"; never print/commit `.env`; never delete originals; one blocked task → note and move on.
- Do NOT push changes to `scripts/**.py`, `scripts-text/**.txt` or `.github/workflows/render-shorts.yml` casually — each push to **master** starts a cloud run. Safe paths (no workflow trigger): `CHECKPOINT.md`, `ideas/*.md`, `agent-swarm.html`, `data/uploaded.json`, `data/instagram.json`, `assets/**`.

## Task Status
### Done
- ✅ Scripts **001–132** exist and validate; captions auto-fit verified; research/slot tables committed; photo library curated (125 photos / 20 keys).
- ✅ **Music library replaced**: 16 old bouncy tracks removed; 16 modern driving/dark Kevin MacLeod CC BY 4.0 tracks in `assets/music/`: Basement Floor, Blue Scorpion, Brain Dance, Club Diver, Cut and Dry, Cut and Run, Go Cart - Drop Mix, In a Heartbeat, Latin Industries, Shiny Tech II, The Way Out, Rocket, Overriding Concern, Pyro Flow, Galactic Rap, Jerry Five (128 kbps 44.1 kHz stereo, single mp3 stream, 46.6 MB; `manifest.json` + credits rebuilt). Test 085 "Cut and Run": −20.3 LUFS, peak −2.9 dBFS.
- ✅ **Credits removed from descriptions/captions**: `upload.py script_meta()` appends only hashtags; 085 desc 229 chars, 033 desc 241 chars, no "Photo credits"/"Music:".
- ✅ **Cloud run `50458048649` (commit `1ba3c5d`) — success 2026-12-19 07:55:00 UTC, 47m17s** (no tag-triggered duplicate runs):
  - Rendered all 132 scripts with new modern music + clean descriptions; artifact uploaded.
  - Uploaded **040–045** to YouTube in peak windows: 040 `B2WHfJyOzeg` → 2026-12-19T08:45Z; 041 `R-6zZK_UW6I` → 15:05Z; 042 `hLpbtyotU9U` → 16:45Z; 043 `tVFd5fpHMds` → 2026-12-20T02:05Z; 044 `625F5qQyxN8` → 03:45Z; 045 `EWH7ib3laV4` → 07:05Z. 040 sanitized description (`→` arrows) uploaded without error.
  - Posted **037–039 to Instagram** (quota 8/100 used, 92 left): 037 media `18142940977640947`, 038 `18114827576528332`, 039 `18507710113104724` → `data/instagram.json` = **39 entries**.
  - State bot commit **`f1bb4c1`** (`chore: record uploaded shorts`): `data/uploaded.json` = **45 entries**, `data/instagram.json` = **39 entries**.
- ✅ Earlier: cloud run `50232170089` uploaded 031–036 & mirrored 001–028; local IG catch-up posted 029–036; failed schedule run `50363266728` had uploaded 037–039 (recovered into state, IDs `dZsrLMNWkO8`, `SvKjW1wy9ZQ`, `qbrUBXdPExE`).
- ✅ **Bug fixes live**: `>`/`<` → arrows in descriptions (040 `invalidDescription` root cause); `on.push.branches: [master]` in workflow (tags no longer trigger runs); `post_instagram.py delete_release()` deletes the git tag; 36 stale `ig-*` tags deleted; stale tag run `50456192167` and pending run `50457713349` cancelled.
- ✅ **6 duplicate YouTube Shorts deleted by user 2026-12-19** (stale-state incident 17 Dec): `_DuuPJfVCrU` (019), `Q-YC0fjpC0A` (020), `b1LcB90SEDA` (021), `mx4GYg8aDrs` (022), `Omq_y9ZViuk` (023), `D1mWwA4_ang` (024) removed in YouTube Studio. Originals kept: `q23lrYEbKzM`, `h17ICK2yf4E`, `0hSGUCfyVT0`, `OfVWeWhsPIg`, `O4e9DO2xVTg`, `_EX5d3_gFI4`.
- ⚠️ 037–039 on YouTube were uploaded by the old-code schedule run before the music/credits swap (old jolly track + credit blocks in their descriptions); they are live and mirrored on IG. 001–036 descriptions also retain old credit blocks (cannot edit via upload-only token).

### In progress / pending
- ⏳ Remaining uploads: **046–132** (87 scripts) at 6/day. Next scheduled cloud cron: **14:00 UTC daily** (19:30 IST) → will re-render 132, upload next 6 (**046–051**) in peak windows, and post any newly published Shorts to IG.
- ⏳ IG lag: cloud runs only post Shorts whose YouTube `publishAt` has already passed; e.g. 040 (08:45Z today) will post on the next run/day; 041–045 follow once live. 39/39 currently published are mirrored.
- ⏳ User action (optional): delete 037–039 if wanting them redone with new music (not required; they're live and mirrored).

## Changed Files
- Committed & pushed: `efdcafa` (modern music swap, credits removed, IG 029–036), `1ba3c5d` (desc sanitizer, 037–039 state recovery, tag trigger fix, music/credits), bot state `f1bb4c1` (uploaded 45, IG 39).
- This update: `CHECKPOINT.md`, `agent-swarm.html` only (safe push, no workflow trigger).

## Working Commands (tested)
- Render one: `python scripts/make_short.py scripts-text/<file>.txt --caps karaoke`
- QA: `python scripts/qa_frames.py --glob "*.mp4" 2>$null` (read "N videos, 0 flagged"; Pillow warning may exit 1)
- Validate scripts: `python "$env:TEMP\opencode\check_ext.py" 113 132`
- Workflow YAML: `python -c "import yaml; yaml.safe_load(open('.github/workflows/render-shorts.yml',encoding='utf-8')); print('YAML OK')"`
- Compile: `python -m py_compile scripts/upload.py scripts/make_short.py scripts/music_lib.py scripts/post_instagram.py`
- Upload dry run: `python scripts/upload.py --all --schedule --peak-windows --limit 6 --dry-run`
- IG local post: `python "$env:TEMP\run_post_02930.py"` (env vars + GITHUB_TOKEN from `gh auth token`)
- IG mock test: `python "$env:TEMP\opencode\test_ig_mock.py"` → ALL MOCK TESTS PASSED
- Cloud status: `gh run list --limit 5`; logs `gh run view <id> --log > "$env:TEMP\run<id>.log"`
- IG list: `python "$env:TEMP\opencode\list_ig.py"`

## Errors / Notes
- PowerShell 5: no heredocs, no `head`/`tail`; use temp `.py` files; `.env` has UTF-8 BOM; never print `.env`.
- YouTube rejects `<`/`>` in descriptions (`400 invalidDescription`) → mapped to arrows in `upload.py`.
- GitHub Release creation makes a `git tag`; `on.push.paths` without `branches` fired workflow on tag pushes → fixed (`branches: [master]`) + deletes tag in `post_instagram.py`.
- Failed upload step skips "Save upload state" → recover uploaded IDs from log manually if ever needed (done for 037–039).
- Concurrency `shorts-render`, `cancel-in-progress: false`: 1 running + 1 pending max.
- Local renders are stale relative to cloud; cloud re-renders all 132 each run (~47 min).
- New music files: `Shiny Tech2.mp3` is the actual incompetech filename for title "Shiny Tech II" — manifest matches disk.
- `run_post_02930.py` remains in `%TEMP%\opencode` (not in repo).

## Exact Next Step
1. Commit + push this checkpoint/swarm doc update only (safe paths, no workflow trigger).
2. Optionally wait for the **14:00 UTC cron** (or push another intended cloud run) and verify it uploads 046–051, posts 040+ to IG when published, and saves state; pull `master` and update checkpoint.
3. Report to user: 45/132 uploaded, 39/39 published mirrored on IG, new modern music live, credits removed for 040+, duplicate Shorts 019–024 deleted (confirmed 19 Dec).
