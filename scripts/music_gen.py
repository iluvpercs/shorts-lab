#!/usr/bin/env python
"""music_gen.py - deterministic, royalty-free background music beds (100% synthesized).

Pure standard library (no numpy / no downloads / no licence text required):
the bed is generated from scratch per video, seeded by the script number so
every Short gets its own variation of an electronic beat (pad + bass + arp +
light drums). Mixed under the voiceover by make_short.py with sidechain
ducking, so speech always stays on top.

Usage:
    python scripts/music_gen.py --demo 25.0 --seed 7 --out bed.wav
"""
from __future__ import annotations

import argparse
import array
import math
import random
import wave
from pathlib import Path

SR = 22050  # plenty for a low-volume bed; ffmpeg resamples to 48 kHz on mix
TWO_PI = 2.0 * math.pi

# minor-key chord progressions as semitone offsets from the root (i - VI - III - VII)
PROGRESSIONS = [
    [(0, 3, 7, 12), (-4, 0, 3, 8), (3, 7, 10, 15), (-2, 2, 5, 10)],      # Am F C G shape
    [(0, 3, 7, 10), (5, 8, 12, 15), (3, 7, 10, 14), (-2, 2, 5, 10)],     # i iv III VII
]
ROOTS_MIDI = [45, 43, 41, 40, 38, 47]   # A2 G2 F2 E2 D2 B2
BPM_CHOICES = [94, 98, 102, 106]


def midi_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


class Buf:
    """Float mono buffer with mix-down helpers."""

    def __init__(self, seconds: float):
        self.n = int(seconds * SR) + 1
        self.a = array.array("f", bytes(4 * self.n))

    def tone(self, start: float, dur: float, freq: float, amp: float,
             kind: str = "sine", attack: float = 0.01, decay: float = 0.0,
             release: float = 0.08, detune: float = 0.0):
        i0 = int(start * SR)
        if i0 >= self.n:
            return
        ns = min(int(dur * SR), self.n - i0)
        if ns <= 0:
            return
        f = freq * (1.0 + detune)
        w = TWO_PI * f / SR
        rel_start = max(0.0, dur - release)
        buf = self.a
        amp_l = amp
        if kind == "saw":
            # band-limited-ish saw from 5 harmonics (cheap, warm)
            harm = [(k, 1.0 / k) for k in range(1, 6)]
        elif kind == "tri":
            harm = [(1, 1.0), (3, -1.0 / 9), (5, 1.0 / 25)]
        elif kind == "softsq":
            harm = [(1, 1.0), (3, 0.33), (5, 0.2), (7, 0.12)]
        else:
            harm = None
        for i in range(ns):
            t = i / SR
            if t < attack:
                env = t / attack if attack > 0 else 1.0
            elif decay > 0:
                env = math.exp(-(t - attack) * decay)
            else:
                env = 1.0
            if t > rel_start:
                r = (dur - t) / release if release > 0 else 0.0
                env *= max(0.0, min(1.0, r))
            if env <= 0.0001:
                continue
            ph = w * i
            if harm is None:
                s = math.sin(ph)
            else:
                s = 0.0
                for k, a in harm:
                    s += a * math.sin(ph * k)
            v = buf[i0 + i] + s * env * amp_l
            buf[i0 + i] = v

    def kick(self, start: float, amp: float = 0.42):
        i0 = int(start * SR)
        if i0 >= self.n:
            return
        ns = min(int(0.22 * SR), self.n - i0)
        buf = self.a
        ph = 0.0
        for i in range(ns):
            t = i / SR
            f = 46.0 + 85.0 * math.exp(-t * 34.0)
            ph += TWO_PI * f / SR
            env = math.exp(-t * 13.0)
            v = buf[i0 + i] + math.sin(ph) * env * amp
            buf[i0 + i] = v

    def hat(self, start: float, amp: float = 0.07, rng: random.Random | None = None):
        i0 = int(start * SR)
        if i0 >= self.n:
            return
        ns = min(int(0.05 * SR), self.n - i0)
        buf = self.a
        r = rng or random
        prev = 0.0
        for i in range(ns):
            t = i / SR
            nz = r.uniform(-1.0, 1.0)
            hp = nz - prev
            prev = nz
            env = math.exp(-t * 95.0)
            v = buf[i0 + i] + hp * env * amp
            buf[i0 + i] = v

    def clap(self, start: float, amp: float = 0.13, rng: random.Random | None = None):
        i0 = int(start * SR)
        if i0 >= self.n:
            return
        ns = min(int(0.16 * SR), self.n - i0)
        buf = self.a
        r = rng or random
        for i in range(ns):
            t = i / SR
            env = math.exp(-t * 26.0)
            if 0.012 < t < 0.02 or 0.03 < t < 0.038:
                env *= 0.35
            nz = r.uniform(-1.0, 1.0)
            v = buf[i0 + i] + nz * env * amp
            buf[i0 + i] = v


def _plan(seed: int):
    rng = random.Random(seed * 7919 + 17)
    root = ROOTS_MIDI[seed % len(ROOTS_MIDI)]
    bpm = BPM_CHOICES[seed % len(BPM_CHOICES)]
    style = seed % 3
    prog = PROGRESSIONS[seed % len(PROGRESSIONS)]
    return rng, root, bpm, style, prog


def generate_bed(out: Path, seconds: float, seed: int = 0, gain: float = 1.0) -> Path:
    """Write a synthesized music bed WAV of `seconds` length."""
    rng, root, bpm, style, prog = _plan(seed)
    seconds = max(1.5, float(seconds))
    buf = Buf(seconds)
    beat = 60.0 / bpm
    bar = beat * 4.0
    nbars = int(math.ceil(seconds / bar))

    for b in range(nbars):
        chord = prog[b % len(prog)]
        t0 = b * bar
        # --- pad: sustained chord tones (saw voice, slow attack)
        for j, semi in enumerate(chord):
            f = midi_hz(root + 12 + semi)
            buf.tone(t0, bar * 1.04, f, 0.12, "saw", attack=0.25, release=0.35)
        # --- bass: 8th-note pulse on root / fifth / octave
        bass_pat = [0, 0, 7, 0, 0, 12, 7, 0] if style != 1 else [0, 0, 0, 7, 0, 0, 12, 7]
        for e in range(8):
            if style == 1 and e % 2 == 1:
                continue
            note = root + bass_pat[e]
            buf.tone(t0 + e * beat * 0.5, beat * 0.46, midi_hz(note), 0.27,
                     "tri", attack=0.006, decay=9.0, release=0.04)
        # --- arp: 16th or 8th note plucks
        tones = [chord[0], chord[2], chord[0] + 12, chord[1], chord[2], chord[0] + 12, chord[1] + 12, chord[2]]
        step = beat * 0.25 if style != 1 else beat * 0.5
        count = int(round(bar / step))
        for k in range(count):
            m = root + 24 + tones[(k + b) % len(tones)]
            amp = 0.13 if style != 2 else 0.10
            buf.tone(t0 + k * step, step * 1.6, midi_hz(m), amp, "sine",
                     attack=0.004, decay=14.0, release=0.05)
        # --- drums
        if style == 0:      # four on the floor
            for q in range(4):
                buf.kick(t0 + q * beat, 0.40)
            for q in range(4):
                buf.hat(t0 + q * beat + beat * 0.5, 0.065, rng)
                buf.hat(t0 + q * beat + beat * 0.75, 0.03, rng)
            buf.clap(t0 + beat, 0.11, rng)
            buf.clap(t0 + beat * 3, 0.11, rng)
        elif style == 1:    # laid-back half-time
            buf.kick(t0, 0.42)
            buf.kick(t0 + beat * 2.5, 0.26)
            buf.clap(t0 + beat * 2, 0.13, rng)
            for q in range(4):
                buf.hat(t0 + q * beat + beat * 0.5, 0.055, rng)
        else:               # driving kick with pickup
            buf.kick(t0, 0.40)
            buf.kick(t0 + beat * 2, 0.38)
            if b % 2 == 1:
                buf.kick(t0 + beat * 3.5, 0.24)
            buf.clap(t0 + beat, 0.10, rng)
            buf.clap(t0 + beat * 3, 0.10, rng)
            for k in range(8):
                buf.hat(t0 + k * beat * 0.5, 0.05 if k % 2 else 0.032, rng)

    a = buf.a
    n = buf.n
    # normalise to a modest bed peak, then fade in/out
    peak = 0.0001
    for v in a:
        av = abs(v)
        if av > peak:
            peak = av
    target = 0.30 * gain
    g = target / peak
    fade_in = int(0.25 * SR)
    fade_out = int(min(0.9, seconds * 0.25) * SR)
    for i in range(n):
        v = a[i] * g
        if i < fade_in:
            v *= i / fade_in
        rem = n - i
        if rem < fade_out:
            v *= rem / fade_out
        a[i] = v

    out.parent.mkdir(parents=True, exist_ok=True)
    pcm = array.array("h", (max(-32767, min(32767, int(v * 32767))) for v in a))
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out


def main():
    ap = argparse.ArgumentParser(description="Synthesize a royalty-free music bed.")
    ap.add_argument("--seconds", type=float, default=25.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--gain", type=float, default=1.0)
    ap.add_argument("--out", default="bed.wav")
    a = ap.parse_args()
    p = generate_bed(Path(a.out), a.seconds, a.seed, a.gain)
    print(f"wrote {p} ({a.seconds:.1f}s, seed {a.seed})")


if __name__ == "__main__":
    main()
