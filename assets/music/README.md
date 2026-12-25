# Music library

Mellow, melodic background music for Geeky Dork Tech Shorts, by well-known NCS artists.

- Source: https://ncs.io (NoCopyrightSounds) - melodic house, dance-pop, future bass, tropical house, futurepop
- Artists: Alan Walker, Cartoon / Jéja, Tobu, Elektronomia, Unknown Brain, Diviners, Culture Code, Janji, JJD, 32Stitches
- License: NCS Usage Policy - https://ncs.io/usage-policy
  Free for independent creators (including AI-voiced videos and monetised YouTube videos). Requires crediting the
  artist + track in the description and, on Shorts / Instagram, tagging `@nocopyrightsounds` and `#ncs`.
  Not allowed: uploading the music on its own, reselling it, remixing it beyond cutting to fit, or using it to train AI.
- Files: 18 MP3 tracks, re-encoded to 128 kbps 44.1 kHz stereo with metadata and cover art stripped.
- Manifest: `manifest.json` (title, file, bpm, length, genre, feel, artist, version, source, license, track_url, credit).
- Credits table: `../credits.md` (Music credits section).
- Usage: `scripts/music_lib.py` picks a track per script (script number % 18), finds the
  loudest/peak-energy window for the video duration, and `scripts/make_short.py` mixes it as a
  soft, ducked background bed under the voiceover. `scripts/upload.py` (`script_meta()`) appends
  the NCS credit line automatically to YouTube descriptions and Instagram captions.
