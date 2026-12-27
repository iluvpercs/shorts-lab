# CHECKPOINT.md

_Updated 2026-12-25 ~06:15 UTC (11:45 IST Fri)._

## Goal
- Faceless YouTube Shorts channel **Geeky Dork Tech** (PC / Windows / phone / AI quick wins + narrative tech-story Shorts; chalk stickman + curated stock photos + neural TTS + yellow karaoke captions; themes: blueprint, magazine, scrapbook, terminal, neon).
- 6 uploads/day inside the Shorts best-time windows (IST) via YouTube native `publishAt` scheduling, rendered in the cloud (GitHub Actions public repo `iluvpercs/shorts-lab`, master) with the local PC as second renderer.
- Background music: mellow melodic-house / dance-pop / future-bass tracks by well-known NCS artists (Alan Walker, Cartoon/Jéja, Tobu, Elektronomia, Unknown Brain, Diviners, Culture Code, Janji, JJD, 32Stitches) from ncs.io (NCS Usage Policy: free for creators with credit + `@nocopyrightsounds #ncs` tag), highest-energy segment, soft ducked background mix.
- Every published YouTube Short mirrored automatically to Instagram Reels (`@geekydorktech`, `graph.facebook.com` v27.0, quota-aware).
- New expansion: **narrative story Shorts "swarm"** based on famous cyber attacks (Cloudflare "Famous DDoS attacks" page) — scripts 134–143.
- Swarm dashboard `agent-swarm.html` kept honest.

## Requirements (standing)
- Burn fewer tokens; ask before spending money; **free-only** until the 24th.
- Never touch existing renders/uploads for 001–032; 033+ use new themes. Visuals: chalk stickman, blue reference photo panels, yellow karaoke captions fully inside margins (programmatic QA does NOT catch clipping → always eyeball contact sheets).
- Photos: 20 keys, 125 curated photos; licence records in `assets/credits.md` + `assets/photos/manifest.json`.
- **User request 19 Dec: do NOT append photo/music credit blocks to video descriptions or IG captions.** `upload.py script_meta()` writes only script description + hashtag line. Licence records remain in `assets/credits.md`.
- Music (user 25 Dec: Kevin MacLeod = "slop"; wants pop/trending; rejected trap/EDM as too aggressive → "soothing"; rejected unknown Mixkit composers → "use someone well known"): copyrighted chart pop songs are NOT embedded (Content ID claims/blocks, IG mutes, strikes, public repo). Final library = **18 mellow tracks by well-known NCS artists** (Alan Walker, Cartoon/Jéja, Tobu, Elektronomia, Unknown Brain, Diviners, Culture Code, Janji, JJD, 32Stitches) under NCS Usage Policy, mixed soft at −20 LUFS, duck ratio 6. **NCS licence requires a credit line** → `upload.py script_meta()` now appends `Music: <artist> - <track> [NCS Release] @nocopyrightsounds #ncs` to every new description + IG caption (overrides earlier no-credit rule for music; photos stay credit-free). Real chart pop can only be attached by hand in YouTube Studio Shorts audio picker / IG Reels in-app.
- Upload timing (IST): Mon–Thu 6–9, 12–14, 19–22; Fri 6–9, 12–14, 20–23; Sat–Sun 7–10, 12–15, 20–23; 2 per window = 6/day (`upload.py --peak-windows`).
- Instagram: Unified Login token in `.env` (`IG_ACCESS_TOKEN`, `IG_USER_ID=17841442856126225`); quota 100/24h. Temp release upload needs `GITHUB_TOKEN`.
- `CHECKPOINT.md` must exist with goal, requirements, task status, changed files, working commands, errors, exact next step; update after every stage.
- No fake "done"; never print/commit `.env`; never delete originals; one blocked task → note and move on.
- **Pushing `scripts/**.py`, `scripts-text/**.txt` or `.github/workflows/render-shorts.yml` to master triggers a cloud run** (~40 min render + 6 uploads). Safe paths: `CHECKPOINT.md`, `ideas/*.md`, `agent-swarm.html`, `data/*.json`, `assets/**`.
- **Story scripts must fit 59 s**: `make_short.py` hard-caps `dur = min(dur, 59)` (audio is cut, captions keep going). At `rate: +0%` / Ava, spoken length ≈ 2.3–2.4 words/sec → keep total spoken words (footer hashtags included) **≤ ~132 words**.

## Task Status
### Done
- ✅ Scripts **001–132** exist/validated; curated photo library; QA 132 videos 0 flagged.
- ✅ Music library rebuilt 25 Dec (3rd pass). History: pass 1 = 18 trap/EDM Mixkit beats (commit `e47c5d8`, push run `51737146593` cancelled at 06:43Z before uploads); pass 2 = 18 soothing Mixkit tracks (commit `cc617be`, push run `51742218035` cancelled 06:48Z before uploads) — user rejected the unknown stock composers ("who the fuck is rahmir, use someone who is well known"). Final = **18 mellow NCS tracks** (`assets/music/`, 128 kbps, ~57 MB, cover art stripped, manifest + README + `assets/credits.md` rebuilt): Alan Walker - Dreamer; Cartoon, Jéja - On & On; Tobu - Back To You (Instr), Lost, Memory Lane, Live Your Life, If I Disappear (Instr); Elektronomia & RUD - Memory, Elektronomia - Summersong 2018, Sky High; Unknown Brain - Dancing On The Moon, Say Goodbye (Instr); Diviners X Riell - Slow, Diviners - Savannah (Instr); Culture Code - Make Me Move (Instr); JJD - A New Adventure (Instr); Janji - Call My Name (Instr); 32Stitches & CHENDA - Freedom (Instr). `make_short.py` soft mix restored (−20 LUFS, duck ratio 6, release 350 ms). NCS credit line appended by `upload.py script_meta()` via `music_credit()`; local test 090: bed "Dreamer by Alan Walker", 29.3 s, desc ends `Music: Alan Walker - Dreamer [NCS Release] @nocopyrightsounds #ncs` + hashtags, mix mean −22.8 dB / peak −5.6 dBFS.
- ✅ Credits removed from descriptions/captions (new uploads clean; existing 001–039 keep old credits/music, upload-only token cannot edit).
- ✅ Cloud runs `50458048649` (040–045), `50477739932` (046–051), `50521756028` (052–057), `50661453753`, `50908971850`, `50990742625` (070–075; state recovered `813c08f`), **`51159622687` (success 22 Dec 20:17Z, 39m15s): uploaded 076–081** (`GF3IHgGToO8` 076, `OiiHoGhpYic` 077, `dhMp_59m-ow` 078, `3OLpW0KAaFg` 079, `SlU3FCdpcXs` 080, 081 = `pc-cleaner-apps`).
- ✅ State verified at origin `12a2648`: **99 uploaded (001–089 + 134–143), 93 IG (001–083 + 134–143)**. Story batch landed:
  - Cloud run `51404889731` (dispatch 23 Dec 18:18Z, success 49m) uploaded **134–139**.
  - Cloud run `51423532887` (schedule 23 Dec 19:50Z, success 45m) uploaded **140–143 + 082–083**.
  - Cloud run `51656332347` (schedule 24 Dec 19:51Z, success 59m50s) uploaded **084–089** and mirrored **134–143** to Instagram (~20:40Z); origin `12a2648` = 99 uploaded, 93 IG.
  - Story IDs: 134 `OKHpuhTLbPk`, 135 `5e4QKrsxLjs`, 136 `rHtyytXCVLI`, 137 `E8qTQt-MeoE`, 138 `Z-VBFdiGFfw`, 139 `PToWtcKRQwI`, 140 `6pBLsIWmYis`, 141 `SzFUxGLwb8M`, 142 `t9xt_HU-knY`, 143 `o2OMnAHpQpU` (all publishAt 24 Dec, live).
- ✅ OAuth fixed 23 Dec: new YouTube refresh token verified, written to `.env` + GitHub secret `YOUTUBE_REFRESH_TOKEN`; OAuth app published to production with GitHub Pages homepage/privacy (`docs/index.html`, `docs/privacy.html`, `d015857`, Pages live `https://iluvpercs.github.io/shorts-lab/`). Local `upload.py` works again.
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

### In progress / pending
- ⏳ Quick-tip batch: **108–132** remain at 6/day. Uploaded so far: 084–089 (25 Dec, old Mixkit bed), **090–107** (NCS bed + credit line). Next cron uploads **108–113**.
- ✅ NCS music live: push run `51743627443` (25 Dec 06:58Z, success 48m37s) uploaded **090–095**; cron `51837723697` (25 Dec 19:38Z, success 51m3s) uploaded **096–101** and IG-mirrored 9; cron `51991493897` (26 Dec 18:41Z, success 58m0s) uploaded **102–107** and IG-mirrored 093–101 (9). State at origin `5e8f990`: **117 uploaded (001–107 + 134–143), 111 IG (001–101 + 134–143)**. Verified via `yt_desc_check.py`: descriptions of 090 (`-mOUpM2dbEQ`), 091, 093, 094 carry `Music: <artist> - <track> [NCS Release] @nocopyrightsounds #ncs`; log `music bed:` lines show NCS tracks (On & On, Back To You, Lost, Memory Lane, Live Your Life, If I Disappear, Memory, Summersong 2018, …).
  - IDs: 090 `-mOUpM2dbEQ`, 091 `AdU2JO17KG8`, 092 `jimiYpTf2O0`, 093 `zxk4YL8Mt9Q`, 094 `Ls1tJSCUKyU`, 095 `rsxVdxnyfJM`, 096 `kKmWaKMrFQY`, 097 `lQhLm8Q3mIE`, 098 `H4fjnWsA3YI`, 099 `jyoChKhwyTs`, 100 `9VaABMpsAlk`, 101 `kS0rUWK8Qio`, 102 `cq-_i-BEdiQ`, 103 `4Tgz24GAxTw`, 104 `TyMkNG3Bthg`, 105 `1KPEDKR9JFU`, 106 `PK4f7xPetxE`, 107 `3zPN-QPWCsQ`.
- ⏳ **IG lag 102–107**: published on YT 27 Dec (02:05–16:45Z), not yet posted to Instagram; today's cron (~18:40Z+) should mirror them (6/day). 084–089 and 134–143 remain on the old bed; cannot audio-swap via API. Runs `51737146593` (trap) and `51742218035` (Mixkit) were cancelled before upload.
- ⏳ Pending user decision (asked 25 Dec, no reply yet): keep NCS set or bias toward more instrumentals/chill picks; manual chart-pop attach / music-free renders only on request.
- ⏳ Manual cleanup by user (API tokens lack delete permission): old broken **133** YT Short `d3hNuwES-yg` (still live) + IG post `17880926106587701`; old truncated **134** IG post `18100323569691856`. Old YT `WwbPlxYI2Ms` confirmed deleted (oEmbed 404).
- ⏳ Known blemish: clean Dyn 134 `OKHpuhTLbPk` is 59.0 s and cuts the final footer ("forget about" + "Follow for more"); story content complete. Optional re-do if user asks.
- ⏳ Pending user asks not yet done: real trending songs (refused — copyright; in-app Studio/IG audio attach only), hyperframes motion graphics, Blender models from online (free-only; not started).

## Changed Files
- Modified (this push): `scripts/music_lib.py` (NCS defaults/docstring, `credit()` returns NCS credit line), `scripts/make_short.py` (soft bed restored: −20 LUFS, duck ratio 6, release 350 ms; Mixkit fallback label), `scripts/upload.py` (`script_meta()` appends `music_credit()` to description → also IG caption via `post_instagram.py`), `assets/music/manifest.json`, `assets/music/README.md`, `assets/credits.md` (music section), `CHECKPOINT.md`, `agent-swarm.html`.
- Music files: deleted MacLeod/trap/Mixkit MP3s; added 18 NCS MP3s (`Dreamer.mp3`, `On & On.mp3`, `Back To You.mp3`, `Lost.mp3`, `Memory Lane.mp3`, `Live Your Life.mp3`, `If I Disappear.mp3`, `Elektronomia Memory.mp3`, `Summersong 2018.mp3`, `Sky High.mp3`, `Dancing On The Moon.mp3`, `Say Goodbye.mp3`, `Slow.mp3`, `Savannah.mp3`, `Make Me Move.mp3`, `A New Adventure.mp3`, `Call My Name.mp3`, `Freedom.mp3`).
- Temp helpers (not in repo): `%TEMP%\opencode\build_ncs_lib.py`, `ncs_audio\` (raw 320k downloads), `ncs_artists_scan.py`, `ncs_track_detail.py`, `ncs_search.py`, `update_music_credits.py`, `mixkit_chill\`, `mixkit_candidates\`, `ig_runner.py`, `count_words.py`, `yt_live.py`.

## Working Commands (tested)
- Render one: `python scripts/make_short.py scripts-text/<file>.txt --caps karaoke` (check printed duration ≤59.0s; verify SRT end time vs mp4 duration)
- Word count all stories: `python "$env:TEMP\opencode\count_words.py"`
- Selection dry-run: `python scripts/upload.py --all --schedule --peak-windows --limit 6 --dry-run` (needs `output/*.mp4`; cloud renders them)
- Compile: `python -m py_compile scripts/upload.py scripts/make_short.py scripts/music_lib.py scripts/post_instagram.py`
- IG local post (works): `python "$env:TEMP\opencode\ig_runner.py" --limit 50` (env from `.env`, `GITHUB_TOKEN` from `gh auth token`)
- Cloud status/logs: `gh run list --limit 6`; `gh run view <id> --log > "$env:TEMP\opencode\run<id>.log"`
- YouTube API delete attempt: blocked (token scope/permission); IG DELETE media returned `(#10) Insufficient permissions`.

## Errors / Notes
- YouTube OAuth fixed 23 Dec (new refresh token in `.env` + GitHub secret; OAuth app now In production → tokens no longer expire after 7 days). Do not print `.env`.
- NCS Usage Policy verified from https://ncs.io/usage-policy: free for independent creators in their own videos/streams, monetisation allowed, AI voices/scripts/visuals allowed, sponsored sections allowed; **credit required** — long videos: description credit; TikTok/Instagram/YouTube Shorts: tag `@nocopyrightsounds` and add `#ncs`. Not allowed: uploading music on its own, reselling, remixing beyond cutting to fit, training AI. NCS credit line format on track pages: `Song: <artist> - <track> [NCS Release] Music provided by NoCopyrightSounds Free Download/Stream: https://ncs.io/<slug>`. Raw NCS MP3s are 320 kbps (some carry big embedded PNG covers → always encode with `-vn`; `liveyourlife.mp3` had a ~24 MB cover). Photos with CC BY 4.0 in `assets/photos/manifest.json` are photos only, unrelated.
- **59 s truncation bug**: `make_short.py` line 518 `dur = min(dur, args.max_seconds)` cuts audio but not SRT; 230-word 134 had SRT ending 01:36 vs mp4 59.0 s; 181-word 135 ended 01:21. Keep stories ≤ ~132 spoken words.
- Broken 133 came from PowerShell double-quoted heredoc eating `$100` and writing `\`; never write `$`-containing scripts via shell strings — use the write tool.
- 133/134 old broken YT/IG posts cannot be deleted by current tokens; user must delete manually (links above).
- PowerShell 5: no `&&`, heredoc, `head`/`tail`; use temp `.py` files; `.env` is UTF-8 BOM (`utf-8-sig`), never print it.
- `script_meta()` maps `>`/`<` to arrows (YouTube rejects `>` in descriptions).
- Failed upload step skips "Save upload state" → recover IDs from log manually if needed.
- Concurrency `shorts-render`, `cancel-in-progress: false`: 1 running + 1 pending max.
- `data/uploaded.json` + `data/instagram.json` at origin `07f50ea` had 81/72; local worktree now has 81/81 (073–081 + 134 posted then 134 removed for clean re-upload).

## Exact Next Step
1. NCS library is live (push `70f402a`, state origin `5e8f990` = 117 uploaded / 111 IG); nothing to push for music. Only safe-path edits (CHECKPOINT/docs/ideas/data) should be pushed until the user gives the next direction — do not touch `scripts/**.py`, `scripts-text/**.txt` or the workflow unless a new render is intended.
2. Wait for today's cron (`0 14 * * *` UTC, starts ~18:40–19:40Z): should upload **108–113** (NCS bed + credit) and IG-mirror **102–107**; then verify state (expect ~123 uploaded / 117 IG) and update CHECKPOINT. Check `gh run list --limit 3` after ~20:00Z.
3. If user asks for music tweaks: edit TRACKS in `%TEMP%\opencode\build_ncs_lib.py`, rebuild `assets/music/`, update README/credits/CHECKPOINT/agent-swarm, push (triggers cloud run; renders all 132, ~50 min; must not be cancelled mid-upload — upload happens near the end ~45+ min in).
4. Still pending user asks: keep-NCS vs more-instrumental/chill picks; manual chart-pop audio attach; hyperframes motion graphics; Blender models (free-only).
