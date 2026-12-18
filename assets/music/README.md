# Music library

Curated non-copyrighted background music for Geeky Dork Tech Shorts.

- Source: https://incompetech.com (Kevin MacLeod)
- License: CC BY 4.0 - https://creativecommons.org/licenses/by/4.0/
- Files: 16 MP3 tracks, re-encoded to 128 kbps 44.1 kHz stereo with cover-art streams stripped.
- Manifest: `manifest.json` (title, file, bpm, length, feel, creator, source, license).
- Credits table: `../credits.md` (Music credits section).
- Usage: `scripts/music_lib.py` picks a track per script, finds the loudest/peak-energy window for the
  video duration, and `scripts/make_short.py` mixes it as an audible, ducked background bed.
  `scripts/upload.py` adds the CC BY attribution line to every video description.
