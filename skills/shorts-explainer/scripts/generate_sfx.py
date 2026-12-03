#!/usr/bin/env python3
"""Generate crisp royalty-free UI micro-SFX WAV files for Remotion Shorts.

Synthesizes clean pop, whoosh, alert, and success chime WAV files using Python
stdlib only so callouts, stamps, and scene transitions feel punchy and alive.
"""

import argparse
import math
import os
import random
import struct
import wave

RATE = 44100


def write_wav(path: str, samples: list[float]) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        clamped = [max(-32767, min(32767, int(s * 32767))) for s in samples]
        wf.writeframes(struct.pack(f"<{len(clamped)}h", *clamped))


def synth_pop() -> list[float]:
    dur = 0.14
    n = int(RATE * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / RATE
        freq = 320 + 680 * math.exp(-t * 28)
        phase += 2 * math.pi * freq / RATE
        env = math.sin(min(1.0, t / 0.008) * math.pi / 2) * math.exp(-t * 26)
        out.append(math.sin(phase) * env * 0.55)
    return out


def synth_whoosh() -> list[float]:
    dur = 0.28
    n = int(RATE * dur)
    rng = random.Random(42)
    out = []
    prev = 0.0
    for i in range(n):
        t = i / RATE
        p = t / dur
        env = math.sin(p * math.pi) ** 1.6
        alpha = 0.06 + 0.28 * math.sin(p * math.pi)
        noise = rng.uniform(-1.0, 1.0)
        prev = prev + alpha * (noise - prev)
        out.append(prev * env * 0.45)
    return out


def synth_alert() -> list[float]:
    dur = 0.26
    n = int(RATE * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / RATE
        freq = 210 * (1.0 - 0.35 * (t / dur))
        phase += 2 * math.pi * freq / RATE
        env = math.sin(min(1.0, t / 0.01) * math.pi / 2) * math.exp(-t * 11)
        val = (0.7 * math.sin(phase) + 0.3 * math.sin(phase * 2.02)) * env * 0.5
        out.append(val)
    return out


def synth_success() -> list[float]:
    dur = 0.34
    n = int(RATE * dur)
    out = []
    for i in range(n):
        t = i / RATE
        note1 = math.sin(2 * math.pi * 587.33 * t) * math.exp(-t * 14)
        note2 = (
            math.sin(2 * math.pi * 880.0 * (t - 0.07)) * math.exp(-(t - 0.07) * 10)
            if t >= 0.07
            else 0.0
        )
        out.append((note1 + note2) * 0.36)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate micro-SFX WAV pack for Remotion.")
    parser.add_argument("--out-dir", required=True, help="Target folder (e.g. public/sfx).")
    args = parser.parse_args()

    pack = {
        "pop.wav": synth_pop(),
        "whoosh.wav": synth_whoosh(),
        "alert.wav": synth_alert(),
        "success.wav": synth_success(),
    }
    for name, samples in pack.items():
        path = os.path.join(args.out_dir, name)
        write_wav(path, samples)
        print(f"Generated SFX: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
