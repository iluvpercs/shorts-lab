# CHECKPOINT.md

_Updated 2026-12-19 ~07:05 UTC (12:35 IST Sat)._

## Goal
- Faceless YouTube Shorts channel **Geeky Dork Tech** (PC / Windows / phone / AI quick wins; chalk stickman + curated stock photos + neural TTS + yellow karaoke captions; 5 themes: blueprint, magazine, scrapbook, terminal, neon).
- 6 uploads/day inside the Shorts best-time windows (IST) via YouTube native `publishAt` scheduling, rendered in the cloud (GitHub Actions public repo `iluvpercs/shorts-lab`, master) with the local PC as second renderer.
- Background music: licence-clean tracks (Kevin MacLeod, CC BY 4.0), highest-energy ("peak") segment, audible background mix ducked under the voice. Library swapped to modern driving/dark tracks after user called the bouncy/chiptune set "jolly ass music".
- Every published YouTube Short mirrored automatically to Instagram Reels (quota-aware; `@geekydorktech`).
- Research what is hot and feed it back into new scripts; swarm dashboard `agent-swarm.html` kept honest.

## Requirements (standing)
- Burn fewer tokens; ask before spending money; **free-only** until the 24th.
- Never touch existing renders/uploads for 001–032; 033+ use new themes. Visuals: chalk stickman, blue reference photo panels, yellow karaoke captions fully inside margins (programmatic QA does NOT catch clipping → always eyeball contact sheets).
- Photos: 20 keys, 125 curated photos (CC0 47 / PD 23 / CC BY 19 / CC BY-SA 36); licence records in `assets/credits.md` + `assets/photos/manifest.json`.
- **User request 19 Dec: do NOT append photo/music credit blocks to video descriptions or IG captions.** `upload.py script_meta()` now only writes the script description + hashtag line. Credit records remain in `assets/credits.md` (not in descriptions).
- Music uploads: user wants "popular audios" / cool modern tracks; real copyrighted trending songs cannot be embedded (YouTube Content ID claims, IG audio mutes, public repo) → using licence-clean Kevin MacLeod modern/driving/dark tracks instead (16 tracks in `assets/music/`, CC BY 4.0, 128 kbps). Tell user this trade-off clearly.
- Upload timing (IST, from user's screenshot): Mon–Thu 6–9, 12–14, 19–22; Fri 6–9, 12–14, 20–23; Sat–Sun 7–10, 12–15, 20–23; 2 per window = 6/day (`upload.py --peak-windows`).
- Instagram: `graph.facebook.com` v27.0 (override `IG_GRAPH_HOST`), Unified Login token in `.env` (`IG_ACCESS_TOKEN`, `IG_USER_ID=17841442856126225`), mock-tested and now **live-verified** (36 Reels posted). Quota-aware catch-up (`post_instagram.py --limit 50`, `--delay 4`); workflow needs `GITHUB_TOKEN` for temp release asset.
- `CHECKPOINT.md` must exist with goal, requirements, task status, changed files, working commands, errors, exact next step; update after every stage.
- No fake "done"; never print/commit `.env`; never delete originals; one blocked task → note and move on.
- Do NOT push changes to `scripts/**.py`, `scripts-text/**.txt` or `.github/workflows/render-shorts.yml` casually — each push starts a cloud run. Safe paths (no workflow trigger): `CHECKPOINT.md`, `ideas/*.md`, `agent-swarm.html`, `data/uploaded.json`, `data/instagram.json`, `assets/**`.

## Task Status
### Done
- ✅ Scripts **001–132** exist and validate (`check_ext.py 113 132` → 20/20); captions auto-fit fix verified; research R1/R2/R3 committed; slot tables committed.
- ✅ Photo library curated (125 photos / 20 keys), `assets/credits.md`, `assets/photos/manifest.json`, `scripts/themes/__init__.py` `_photo_pool` up to 4 photos/key.
- ✅ **Cloud run `50232170089` (push `8cd5a7a`) — success, completed 2026-12-18 06:29:32 UTC**:
  - Rendered all 132 scripts on Ubuntu runner; uploaded artifact.
  - Uploaded **031–036** to YouTube in peak windows: 031 `i9w0-UWQ1Ng` → 2026-12-18T06:55Z; 032 `BeGKwAmMj0A` → 08:00Z; 033 `Apk7o92eJvU` → 15:05Z; 034 `kDgwNQ5GQRE` → 16:45Z; 035 `ysTfWTDqE0o` → 2026-12-19T02:05Z; 036 `7z6FCoSMtoU` → 03:45Z (all now published).
  - Posted **28 Reels to Instagram** (001–028) over ~06:03–06:29 UTC 18 Dec; state bot commit **`fb61899`** (`chore: record uploaded shorts`) recorded `uploaded.json` = 36 entries, `instagram.json` = 28 entries. State-refresh + botstate merge fix worked; no duplicates uploaded.
- ✅ **Local IG catch-up (19 Dec ~06:47–06:55 UTC)** using `gh auth token` as `GITHUB_TOKEN` (temp releases uploaded + deleted per post):
  - Posted **029–036** (8 more Reels): 029 media `17905795377612038`, 030 `17986447500132658`, 031 `17923951971540159`, 032 `18444511519179483`, 033 `18133037317868432`, 034 `17918482974480884`, 035 `18477721057185445`, 036 `18253629193312504`.
  - `data/instagram.json` now **36 entries = all published Shorts 001–036 mirrored**; API quota reported 6/100 used mid-run (then 8 total for the day).
- ✅ **Music library swapped** (user: "jolly ass music is ass", "use popular audios"):
  - Removed 16 bouncy/chiptune tracks; added **16 modern driving/dark/intense tracks** by Kevin MacLeod (incompetech.com, CC BY 4.0): Basement Floor, Blue Scorpion, Brain Dance, Club Diver, Cut and Dry, Cut and Run, Go Cart - Drop Mix, In a Heartbeat, Latin Industries, Shiny Tech II, The Way Out, Rocket, Overriding Concern, Pyro Flow, Galactic Rap, Jerry Five. All 128 kbps 44.1 kHz stereo, single mp3 audio stream, cover art stripped; 46.6 MB total. `manifest.json` + `assets/credits.md` Music section rebuilt.
  - `scripts/music_lib.py` picks deterministically (seed % 16); `make_short.py` `_lib_bed()` picks highest-energy segment + loudnorm + duck mix.
  - Test render **085** now uses **"Cut and Run"**: `output/085-how-not-to-build-4000-pc.music.json` mode library; mix **-20.3 LUFS**, LRA 1.5, peak **-2.9 dBFS**, AAC 48 kHz stereo.
- ✅ **Credits removed from descriptions/captions** (user request): `scripts/upload.py script_meta()` no longer appends `photo_credits()` or `music_credit()`; clean foot = only `#shorts #tech #pc #stickman #animation`. Verified: 085 desc 229 chars, 033 desc 241 chars, neither contains "Photo credits"/"Music:"; IG caption 241 chars. Note: existing 001–036 YouTube/IG descriptions retain the credits that were uploaded before this change (token is upload-only, cannot edit via API).
- ⚠️ **6 duplicate YouTube Shorts still live** (from stale-state incident run `50001129648`): `_DuuPJfVCrU`, `Q-YC0fjpC0A`, `b1LcB90SEDA`, `mx4GYg8aDrs`, `Omq_y9ZViuk`, `D1mWwA4_ang` — token cannot delete; **user must delete in YouTube Studio**.

### In progress / pending
- ⏳ **Uncommitted batch ready to push**: `scripts/upload.py` (credits removed), `assets/music/**` (16 old removed, 16 new added, manifest), `assets/credits.md`, `data/instagram.json` (36 entries), `agent-swarm.html`, `CHECKPOINT.md`.
- Pushing this batch changes `scripts/upload.py` → **triggers cloud run** that re-renders all 132 with the new music + credit-free descriptions, uploads **037–042** (next 6 scripts) in peak windows, post_instagram refreshes state (all 001–036 already mirrored; 037+ only posted after their publishAt passes), Save state bot commit lands.
- ⏳ Real copyrighted "popular audios" remain impossible to embed legally; told user this trade-off. If user insists on specific copyrighted tracks, the only compliant path is adding audio inside YouTube/IG apps manually (not API-automatable) or accepting copyright claims/mutes.
- ⏳ User action still pending: delete 6 duplicate Shorts in YouTube Studio.

## Changed Files (this stage — to be committed together in ONE push)
- `scripts/upload.py` (`script_meta()` credit blocks removed; `photo_credits`/`music_credit` kept defined but unused)
- `assets/music/*.mp3` (16 old deleted, 16 new added), `assets/music/manifest.json`, `assets/music/README.md` unchanged
- `assets/credits.md` (Music credits section rebuilt for new 16 tracks)
- `data/instagram.json` (28 → 36 Reels)
- `agent-swarm.html`, `CHECKPOINT.md`

## Working Commands (tested)
- Render one: `python scripts/make_short.py scripts-text/<file>.txt --caps karaoke` (uses new library track by default)
- QA: `python scripts/qa_frames.py --glob "*.mp4" 2>$null` (Pillow warning may cause exit 1; read "N videos, 0 flagged")
- Validate scripts: `python "$env:TEMP\opencode\check_ext.py" 113 132`
- Workflow YAML: `python -c "import yaml; yaml.safe_load(open('.github/workflows/render-shorts.yml',encoding='utf-8')); print('YAML OK')"`
- Compile: `python -m py_compile scripts/upload.py scripts/make_short.py scripts/music_lib.py scripts/post_instagram.py`
- Upload dry run: `python scripts/upload.py --all --schedule --peak-windows --limit 6 --dry-run`
- IG local post: `python "$env:TEMP\run_post_02930.py"` (sets IG_USER_ID / IG_ACCESS_TOKEN / IG_GRAPH_HOST + GITHUB_TOKEN from `gh auth token`; real token never printed)
- IG dry run (with token env): `$env:GITHUB_TOKEN='dummy'; python scripts/post_instagram.py --dry-run --limit 50`
- Cloud status: `gh run list --limit 5`; logs `gh run view <id> --log > "$env:TEMP\run<id>.log"`
- Music manifest check: `python -c "import json; m=json.load(open('assets/music/manifest.json')); print(len(m), [e['title'] for e in m])"`

## Errors / Notes
- PowerShell 5: no heredoc (`<<`), no `head`/`tail`; use temp `.py` files; `.env` has BOM (read `utf-8-sig`); never print `.env`.
- Cloud run rendered 132 in ~63 min (05:25:49 → 06:29:32 UTC including upload + 28 IG posts); workflow timeout 180 min is fine.
- IG token is Unified Login → host `https://graph.facebook.com` (NOT graph.instagram.com). Quota 100/24h, 0 used at start; after 8 posts showed 6/100 then +2.
- `post_instagram.py --limit 50` posts up to min(limit, quota remaining) per run in chronological publishAt order; 029/030 were skipped on 18 Dec because publishAt was in future relative to run end; caught up locally 19 Dec after publishAt passed.
- Existing YouTube descriptions for 001–036 still contain the old credit blocks; cannot be edited (upload-only OAuth token, `videos.list` 403).
- Local renders 001–132 on disk still have old synth/old-music mixes except 085 (re-rendered with "Cut and Run"); cloud re-render on push replaces everything with new tracks.
- `run_post_02930.py` reads `gh auth token` via subprocess; running it from a shell where `.env` is not loaded still works because the script sets all env vars explicitly.

## Exact Next Step
1. Stage and commit: `git add -A assets/music assets/credits.md scripts/upload.py data/instagram.json agent-swarm.html CHECKPOINT.md` → verify `.env`/`output/` not staged → commit → `git pull --rebase origin master` → `git push origin master` ONCE (triggers cloud run).
2. Watch the run (`gh run list --limit 3`, then `gh run watch <id>`): expect render 132 with new tracks, Upload to YouTube adds **037–042** with peak-window publishAt, Post to Instagram refreshes/keeps 36 (no duplicates), Save state bot commit lands (`uploaded.json` 42 entries, `instagram.json` 36 entries).
3. After run: `git pull --rebase origin master`; verify counts; update `CHECKPOINT.md` + `agent-swarm.html` (safe commit+push without workflow trigger).
4. Report to user: 36/36 Reels live, new non-jolly music tracks live (explain copyrighted popular songs cannot be embedded), credits removed from new descriptions, next 6 (037–042) scheduled, 6 duplicate Shorts need manual Studio deletion.
