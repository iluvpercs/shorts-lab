# Music library

Soothing, modern background music for Geeky Dork Tech Shorts (mellow pop / dream pop / indie-pop / lo-fi / chillout).

- Source: https://mixkit.co/free-stock-music/ (chillout, dream-pop, indie-pop, pop, lo-fi-beats, downtempo, electronica tags)
- License: Mixkit Stock Music Free License - https://mixkit.co/license/#musicFree
  (free for commercial and non-commercial use on YouTube / social media, no attribution required;
  no CDs/DVDs, TV/radio or video games; no standalone redistribution or remixing)
- Files: 18 MP3 tracks, re-encoded to 128 kbps 44.1 kHz stereo with metadata stripped.
- Manifest: `manifest.json` (title, file, bpm, length, genre, feel, creator, source, license).
- Credits table: `../credits.md` (Music credits section).
- Usage: `scripts/music_lib.py` picks a track per script (script number % 18), finds the
  loudest/peak-energy window for the video duration, and `scripts/make_short.py` mixes it as a
  soft, ducked background bed under the voiceover. No attribution line is required, so
  `scripts/upload.py` does not add music credits to descriptions.
