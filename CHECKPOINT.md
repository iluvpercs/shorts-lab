# CHECKPOINT.md

_Updated 2026-12-19 ~07:25 UTC (12:55 IST Sat)._

## Goal
- Faceless YouTube Shorts channel **Geeky Dork Tech** (PC / Windows / phone / AI quick wins; chalk stickman + curated stock photos + neural TTS + yellow karaoke captions; 5 themes: blueprint, magazine, scrapbook, terminal, neon).
- 6 uploads/day inside the Shorts best-time windows (IST) via YouTube native `publishAt` scheduling, rendered in the cloud (GitHub Actions public repo `iluvpercs/shorts-lab`, master) with the local PC as second renderer.
- Background music: licence-clean tracks (Kevin MacLeod, CC BY 4.0), highest-energy ("peak") segment, audible background mix ducked under the voice. Library **swapped 19 Dec** to modern driving/dark tracks (old bouncy/chiptune set removed after user feedback).
- Every published YouTube Short mirrored automatically to Instagram Reels (`@geekydorktech`, `graph.facebook.com` v27.0, quota-aware).
- Research hot topics → new scripts; swarm dashboard `agent-swarm.html` kept honest.

## Requirements (standing)
- Burn fewer tokens; ask before spending money; **free-only** until the 24th.
- Never touch existing renders/uploads for 001–032; 033+ use new themes. Visuals: chalk stickman, blue reference photo panels, yellow karaoke captions fully inside margins (programmatic QA does NOT catch clipping → always eyeball contact sheets).
- Photos: 20 keys, 125 curated photos (CC0 47 / PD 23 / CC BY 19 / CC BY-SA 36); licence records in `assets/credits.md` + `assets/photos/manifest.json`.
- **User request 19 Dec: do NOT append photo/music credit blocks to video descriptions or IG captions.** `upload.py script_meta()` writes only the script description + hashtag line.
- Music: user wants cool/"popular" audio; real copyrighted trending sounds cannot be embedded (YouTube Content ID, IG mutes, public repo) → licence-clean modern driving/dark Kevin MacLeod tracks. Explain trade-off honestly.
- Upload timing (IST, from user screenshot): Mon–Thu 6–9, 12–14, 19–22; Fri 6–9, 12–14, 20–23; Sat–Sun 7–10, 12–15, 20–23; 2 per window = 6/day (`upload.py --peak-windows`).
- Instagram: Unified Login token in `.env` (`IG_ACCESS_TOKEN`, `IG_USER_ID=17841442856126225`); quota 100/24h. Mock test passes; live posts verified (36 Reels). Temp release upload needs `GITHUB_TOKEN`.
- `CHECKPOINT.md` must exist with goal, requirements, task status, changed files, working commands, errors, exact next step; update after every stage.
- No fake "done"; never print/commit `.env`; never delete originals; one blocked task → note and move on.
- Do NOT push changes to `scripts/**.py`, `scripts-text/**.txt` or `.github/workflows/render-shorts.yml` casually — each push to **master** starts a cloud run. Safe paths (no workflow trigger): `CHECKPOINT.md`, `ideas/*.md`, `agent-swarm.html`, `data/uploaded.json`, `data/instagram.json`, `assets/**`.

## Task Status
### Done
- ✅ Scripts **001–132** exist and validate (`check_ext.py 113 132` → 20/20); captions auto-fit verified; research R1/R2/R3 + slot tables committed.
- ✅ Photo library curated (125 photos / 20 keys) + credits/manifest; `themes/__init__.py` `_photo_pool` up to 4 photos/key.
- ✅ **Cloud run `50232170089` (push `8cd5a7a`) — success 2026-12-18 06:29:32 UTC**: rendered 132; uploaded **031–036** to YouTube in peak windows (031 `i9w0-UWQ1Ng`, 032 `BeGKwAmMj0A`, 033 `Apk7o92eJvU`, 034 `kDgwNQ5GQRE`, 035 `ysTfWTDqE0o`, 036 `7z6FCoSMtoU`; publishAt 18 Dec 06:55/08:00/15:05/16:45 & 19 Dec 02:05/03:45 UTC); posted **001–028 to Instagram**; state bot commit **`fb61899`** (uploaded 36, IG 28). State-refresh + botstate merge dedupe worked.
- ✅ **Local IG catch-up 19 Dec 06:47–06:55 UTC**: posted **029–036** (8 Reels) with `run_post_02930.py` (env vars + `gh auth token`). Media IDs: 029 `17905795377612038`, 030 `17986447500132658`, 031 `17923951971540159`, 032 `18444511519179483`, 033 `18133037317868432`, 034 `17918482974480884`, 035 `18477721057185445`, 036 `18253629193312504`. `data/instagram.json` = **36 entries** (all published Shorts 001–036 mirrored).
- ✅ **Music library replaced**: 16 old bouncy tracks removed; 16 new modern driving/dark Kevin MacLeod CC BY 4.0 tracks added: Basement Floor, Blue Scorpion, Brain Dance, Club Diver, Cut and Dry, Cut and Run, Go Cart - Drop Mix, In a Heartbeat, Latin Industries, Shiny Tech II, The Way Out, Rocket, Overriding Concern, Pyro Flow, Galactic Rap, Jerry Five (128 kbps 44.1 kHz stereo, single mp3 stream, 46.6 MB). `manifest.json` + `assets/credits.md` rebuilt. Test render 085 uses "Cut and Run": -20.3 LUFS, peak -2.9 dBFS, AAC 48 kHz stereo.
- ✅ **Credits removed from descriptions/captions** (user request): `upload.py script_meta()` no longer appends `photo_credits()`/`music_credit()`; verified 085 desc 229 chars, 033 desc 241 chars, no "Photo credits"/"Music:"; IG caption clean.
- ✅ **Recovered 037–039 state**: failed schedule run `50363266728` (18 Dec 19:21 UTC, started from master `8cd5a7a` with old music/credits) uploaded **037 `dZsrLMNWkO8`** (publishAt 2026-12-19T02:05Z), **038 `SvKjW1wy9ZQ`** (03:45Z), **039 `qbrUBXdPExE`** (07:05Z) then failed on 040 and never saved state. Added 037–039 to `data/uploaded.json` → **39 entries**. 037–039 are live on YouTube but have old music/credits baked in (cannot delete/edit with upload-only token).
- ✅ **Fixed 040 upload failure**: cause = `>` in `#desc:` ("Settings > System > Display") → YouTube `400 invalidDescription` (also credits removed now). `upload.py script_meta()` now maps `>`→`→`, `<`→`←`; 040 desc verified `Learn how to fix a monitor stuck at 60Hz: open Settings → System → Display → ...`. Only 040 had angle brackets across scripts-text.
- ✅ **Fixed tag-triggered runs**: local IG posts created `ig-*` git tags via GitHub Releases → tag pushes fired the workflow (runs `50456192167` in progress + `50456276236`…`50457346705` cancelled; `50456192167` and pending push run `50457713349` manually cancelled before uploads). Fixes: workflow `on.push` now has `branches: [master]` (tags excluded); `post_instagram.py delete_release()` now deletes the git tag too; deleted all **36** stale remote `ig-*` tags, releases list empty.
- ⚠️ **6 duplicate YouTube Shorts still live** (stale-state incident 17 Dec): `_DuuPJfVCrU`, `Q-YC0fjpC0A`, `b1LcB90SEDA`, `mx4GYg8aDrs`, `Omq_y9ZViuk`, `D1mWwA4_ang` — token cannot delete; **user must delete in YouTube Studio**.

### In progress / pending
- ⏳ **Uncommitted fixes ready to push**: `upload.py` (desc sanitizer + credits removed), `post_instagram.py` (tag delete), `.github/workflows/render-shorts.yml` (branches master), `data/uploaded.json` (39), `assets/music/**` (16 new + 16 deleted + manifest), `assets/credits.md`, `data/instagram.json` (36), `agent-swarm.html`, `CHECKPOINT.md`.
- Pushing this batch (master branch) triggers **one cloud run**: re-renders all 132 with new music + clean descriptions; refreshes state (39 uploaded → uploads **040–045** in next peak windows with sanitized descriptions); post_instagram copies 037–039 to IG (published) and any 040+ whose publishAt passed; state bot commit lands.
- ⏳ Remaining after that: all 132 scripts uploaded over ~16 more runs/days (6/day, 14:00 UTC cron); new uploads auto-mirror to IG once publishAt passes.
- ⏳ User actions: delete 6 duplicate Shorts (019–024) in YouTube Studio; optionally delete 037–039 if they want them re-made with new music (not required; they're live).

## Changed Files (uncommitted — commit together in ONE push)
- `scripts/upload.py` (no credit blocks in descriptions; `>`/`<` → arrows)
- `scripts/post_instagram.py` (`delete_release()` also deletes the git tag)
- `.github/workflows/render-shorts.yml` (`on.push.branches: [master]`)
- `data/uploaded.json` (39 entries; 037–039 recovered)
- `data/instagram.json` (36 entries)
- `assets/music/*.mp3` (16 old deleted, 16 new added), `assets/music/manifest.json`
- `assets/credits.md` (music credits section rebuilt)
- `agent-swarm.html`, `CHECKPOINT.md`

## Working Commands (tested)
- Render one: `python scripts/make_short.py scripts-text/<file>.txt --caps karaoke`
- QA: `python scripts/qa_frames.py --glob "*.mp4" 2>$null` (Pillow warning may cause exit 1; read "N videos, 0 flagged")
- Validate scripts: `python "$env:TEMP\opencode\check_ext.py" 113 132`
- Workflow YAML: `python -c "import yaml; yaml.safe_load(open('.github/workflows/render-shorts.yml',encoding='utf-8')); print('YAML OK')"`
- Compile: `python -m py_compile scripts/upload.py scripts/make_short.py scripts/music_lib.py scripts/post_instagram.py`
- Upload dry run: `python scripts/upload.py --all --schedule --peak-windows --limit 6 --dry-run`
- IG local post: `python "$env:TEMP\run_post_02930.py"` (explicit env vars + GITHUB_TOKEN from `gh auth token`)
- IG mock test: `python "$env:TEMP\opencode\test_ig_mock.py"` → ALL MOCK TESTS PASSED
- Cloud status: `gh run list --limit 5`; logs `gh run view <id> --log > "$env:TEMP\run<id>.log"`
- Delete stale IG tags: loop `gh api -X DELETE repos/iluvpercs/shorts-lab/git/refs/tags/<tag>` over `git ls-remote --tags origin | Select-String ig-`
- State recovery script: `python "$env:TEMP\opencode\fix_state_037_039.py"`

## Errors / Notes
- PowerShell 5: no heredocs, no `head`/`tail`; use temp `.py` files; `.env` has UTF-8 BOM (`utf-8-sig`); never print `.env`.
- YouTube rejects `<`/`>` in snippet.description with HTTP 400 `invalidDescription` → sanitized to arrows in `upload.py`.
- Failed upload step means "Save upload state" is skipped (`-e` shell / step failure) → must recover uploaded IDs from run log into `data/uploaded.json` manually (done for 037–039).
- GitHub Release creation makes a `git tag`; `on.push.paths` without `branches` fires on tag pushes too → fixed with `branches: [master]` and tag deletion in `post_instagram.py`.
- Concurrency group `shorts-render`, `cancel-in-progress: false`: only 1 running + 1 pending; a newly queued run cancels the older pending one. Tag runs got cancelled by queued runs; explicitly cancelled `50456192167` + `50457713349` to prevent stale-asset run and duplicate uploads.
- IG token Unified Login → host `https://graph.facebook.com` (v27.0), not graph.instagram.com; quota 100/24h (showed 6/100 then +2 after 8 local posts).
- Existing YouTube descriptions for 001–036 still have old credit blocks; 037–039 too (uploaded by old-code schedule run) — cannot edit via upload-only token.
- Local renders are stale relative to committed music/code; cloud run re-renders everything.

## Exact Next Step
1. Stage + commit: `git add -A scripts/upload.py scripts/post_instagram.py .github/workflows/render-shorts.yml data/uploaded.json data/instagram.json assets/music assets/credits.md agent-swarm.html CHECKPOINT.md` → verify `.env`/`output/` not staged → commit → `git pull --rebase origin master` → `git push origin master`.
2. Watch the triggered cloud run (`gh run list --limit 3`, `gh run watch <id>`): expect 1 run only (no tag runs), Render 132 with new tracks, Refresh state loads 39 uploaded, Upload to YouTube adds **040–045** (040 description with arrows succeeds), Post to Instagram posts 037–039 (+ any newly published), Save state bot commit (`uploaded` 45, `instagram` 39+).
3. After success: `git pull --rebase origin master`; verify counts/media IDs; update `CHECKPOINT.md` + `agent-swarm.html` (safe commit + push).
4. Report to user: 36→39+ Reels on IG, new modern music live, credits removed going forward, 037–039 old-music caveat, 6 duplicate Shorts need manual deletion.
