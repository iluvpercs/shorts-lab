# Quality checklist — Geeky Dork Tech Shorts

Used by the QA agents on every new video (033+). Tell me what to add/remove.

## 1. Hook (first 1.5 seconds)
- [ ] Title is readable in a single glance (2 lines max, no tiny text)
- [ ] Spoken first line is a claim, mistake, or surprise — not "hey guys" / "in this video"
- [ ] Something is already moving in frame 0.5s (stickman walks in, photo zooms, cursor blinks)

## 2. Visual variety (the big one)
- [ ] No two consecutive videos share the same background/layout
- [ ] Each video has its own theme (blueprint / magazine / scrapbook / terminal / neon) + palette + photo set
- [ ] Stickman is still recognisable (round head, thick lines, brows, poses, talking mouth)
- [ ] Real stock photo(s) visible, not only drawn shapes
- [ ] No frame looks like a still slide: motion every ~2s (stickman pose/bob, photo drift, particles, cursor, progress)

## 3. Readability / layout
- [ ] Title in top band (y ≈ 70–420), high contrast against background
- [ ] Captions (yellow active word, white upcoming, black outline) never cover the stickman's face or the main prop
- [ ] Nothing important hidden under YouTube UI (right edge icons, bottom ~220 px, bottom-right corner)
- [ ] Active counter goes up: `X 1/3 → 2/3 → 3/3`
- [ ] Progress bar/indicator matches the actual video progress
- [ ] Text fits 1080 wide (no clipped words, no overflow)

## 4. Pacing & audio
- [ ] Length 20–32 s
- [ ] 65–85 spoken words, 3–4 clear beats
- [ ] Neural voice clear, rate not faster than +10%
- [ ] No dead air > 0.4 s at start or end
- [ ] Voice differs across videos (andrew / ava / brian / emma / guy / jenny)

## 5. Accuracy
- [ ] Every tip/step is true and actually works on current Windows 11 / phones
- [ ] No myths (e.g. "never charge overnight", "more RAM always fixes lag")
- [ ] No duplicate topic of an earlier script (001–032)

## 6. YouTube packaging
- [ ] Vertical 1080x1920, H.264 yuv420p, AAC audio, < 60 s
- [ ] Title ≤ 60 chars, description ≤ 300 chars + hashtags added at upload, 10–14 tags
- [ ] File size reasonable (~1.5–4 MB)
- [ ] First frame works as a thumbnail (bold, not blank)

## Fail rules (any one = flag for re-render)
- wrong resolution, missing audio, static/identical frames, flat/blank frame,
  caption overlapping face, unreadable title, counter stuck, topic wrong/duplicated
