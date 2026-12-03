#!/usr/bin/env python3
"""Generate instrumental background music (BGM) for Remotion Shorts.

Primary engine: Google AI Studio Lyria 3.5 (`lyria-3.5`) via Interactions API
(`/v1beta/interactions`). Automatically falls back to a clean procedural warm
electronic-marimba groove (`--fallback-synth` or on API quota error) so BGM
generation never blocks a video render.

Zero external dependencies (Python 3 standard library only).
Reads GEMINI_API_KEY from environment or local .env file.
"""

import argparse
import base64
import json
import math
import os
import random
import struct
import sys
import urllib.error
import urllib.request
import wave


def load_dotenv(path: str = ".env") -> None:
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and val and key not in os.environ:
                os.environ[key] = val


def call_lyria(api_key: str, prompt: str, model: str) -> tuple[bytes, str]:
    url = "https://generativelanguage.googleapis.com/v1beta/interactions"
    payload = {
        "model": model,
        "input": prompt,
        "response_format": {"type": "audio"},
        "store": False,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
            "Api-Revision": "2026-05-20",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    for step in reversed(data.get("steps") or []):
        if step.get("type") == "model_output":
            for item in reversed(step.get("content") or []):
                if item.get("type") == "audio" and item.get("data"):
                    return (
                        base64.b64decode(item["data"]),
                        item.get("mime_type", "audio/mpeg"),
                    )
    raise RuntimeError(f"No audio block returned by {model}: {json.dumps(data)[:600]}")


def synth_fallback_bgm(output_wav: str, duration_sec: float = 48.0, bpm: float = 110.0) -> None:
    """Synthesize a lush, studio-warm stereo instrumental explainer bed (WAV 44.1kHz).

    Combines warm Rhodes electric-piano chords (subtle stereo width), a friendly
    syncopated marimba melody motif, warm rounded bassline, soft lo-fi kick,
    gentle rimshot, and crisp off-beat shaker — 100% royalty-free for YouTube Shorts.
    """
    rate = 44100
    n = int(rate * duration_sec)
    beat_sec = 60.0 / bpm
    step_sec = beat_sec / 4.0  # 16th-note grid

    # Uplifting modern explainer progression: Fmaj7 -> G6 -> Em7 -> Am9
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
        [164.81, 196.00, 246.94, 293.66],  # Em7
        [220.00, 261.63, 329.63, 493.88],  # Am9
    ]
    bass_notes = [87.31, 98.00, 82.41, 110.00]
    # 16-step marimba melody indices (-1 = rest)
    melody_steps = [
        [3, -1, 2, -1, 1, -1, 3, -1, 2, -1, 1, 2, 3, -1, 2, -1],
        [3, -1, 1, -1, 2, -1, 3, -1, 1, -1, 2, 3, 2, -1, 1, -1],
        [2, -1, 3, -1, 1, -1, 2, -1, 3, -1, 2, 1, 2, -1, 0, -1],
        [3, -1, 2, -1, 1, -1, 2, -1, 3, -1, 2, -1, 1, -1, -1, -1],
    ]
    kick_steps = {0, 6, 8, 14}
    rim_steps = {4, 12}

    rng = random.Random(2026)
    lp_shaker = 0.0
    pcm = bytearray(n * 4)  # stereo 16-bit LE

    two_pi = 2.0 * math.pi
    for i in range(n):
        t = i / rate
        bar_idx = int(t / (beat_sec * 4.0)) % len(chords)
        chord = chords[bar_idx]
        bass_f = bass_notes[bar_idx]

        bar_t = t % (beat_sec * 4.0)
        step_total = int(t / step_sec)
        step_in_bar = step_total % 16
        step_t = t - step_total * step_sec

        # 1. Warm Rhodes Electric-Piano Pad with gentle stereo detune + bar swell
        bar_env = min(1.0, bar_t / 0.06) * math.exp(-bar_t * 0.42)
        pad_l = 0.0
        pad_r = 0.0
        for idx, f in enumerate(chord):
            detune = 1.0 + (0.0022 if idx % 2 == 0 else -0.0022)
            base_l = math.sin(two_pi * f * t) + 0.16 * math.sin(two_pi * f * 2.0 * t) * math.exp(-bar_t * 2.5)
            base_r = math.sin(two_pi * f * detune * t) + 0.16 * math.sin(two_pi * f * detune * 2.0 * t) * math.exp(-bar_t * 2.5)
            pad_l += base_l * 0.075 * bar_env
            pad_r += base_r * 0.075 * bar_env

        # 2. Friendly Syncopated Marimba Pluck (alternating subtle pan)
        mel_idx = melody_steps[bar_idx][step_in_bar]
        pluck_l = 0.0
        pluck_r = 0.0
        if mel_idx >= 0:
            mf = chord[mel_idx] * 2.0
            m_env = min(1.0, step_t / 0.005) * math.exp(-step_t * 14.0)
            m_sig = (
                math.sin(two_pi * mf * step_t)
                + 0.28 * math.sin(two_pi * mf * 4.0 * step_t) * math.exp(-step_t * 45.0)
            ) * m_env * 0.17
            pan = 0.62 if (step_in_bar % 4 < 2) else 0.38
            pluck_l = m_sig * pan
            pluck_r = m_sig * (1.0 - pan)

        # 3. Warm Sub-Bass Groove
        beat_idx = int(t / beat_sec)
        beat_t = t - beat_idx * beat_sec
        bass_env = min(1.0, beat_t / 0.012) * math.exp(-beat_t * 3.8)
        bass = (math.sin(two_pi * bass_f * t) + 0.25 * math.sin(two_pi * bass_f * 2.0 * t)) * bass_env * 0.19

        # 4. Soft Lo-Fi Kick Drum
        kick = 0.0
        if step_in_bar in kick_steps and step_t < 0.14:
            k_freq = 48.0 + 95.0 * math.exp(-step_t * 38.0)
            k_env = math.exp(-step_t * 22.0) * min(1.0, step_t / 0.003)
            kick = math.sin(two_pi * k_freq * step_t) * k_env * 0.24

        # 5. Gentle Wooden Rimshot on 2 & 4
        rim = 0.0
        if step_in_bar in rim_steps and step_t < 0.06:
            r_env = math.exp(-step_t * 58.0)
            rim = (math.sin(two_pi * 820.0 * step_t) + 0.5 * math.sin(two_pi * 1540.0 * step_t)) * r_env * 0.11

        # 6. Soft Crisp Shaker on 8th notes
        noise = rng.uniform(-1.0, 1.0)
        lp_shaker = lp_shaker + 0.38 * (noise - lp_shaker)
        hp = noise - lp_shaker
        sh_amp = 0.055 if step_in_bar % 4 == 2 else (0.025 if step_in_bar % 2 == 0 else 0.01)
        shaker = hp * math.exp(-step_t * 45.0) * sh_amp

        left = max(-0.92, min(0.92, pad_l + pluck_l + bass + kick + rim * 0.9 + shaker * 0.7))
        right = max(-0.92, min(0.92, pad_r + pluck_r + bass + kick + rim * 1.1 + shaker * 1.2))
        struct.pack_into("<hh", pcm, i * 4, int(left * 32767), int(right * 32767))

    os.makedirs(os.path.dirname(os.path.abspath(output_wav)), exist_ok=True)
    with wave.open(output_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(pcm)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate instrumental background music via Lyria 3.5 (with synth fallback)."
    )
    parser.add_argument(
        "--prompt",
        default=(
            "Clean, upbeat modern tech-explainer background music, strictly instrumental, "
            "no vocals, warm marimba plucks, soft modern synth chords, light subtle rhythm "
            "at 112 BPM, crisp friendly YouTube Shorts educational background underscore"
        ),
        help="Music style prompt for Lyria 3.5.",
    )
    parser.add_argument("--output", required=True, help="Output audio path (e.g. public/bgm.mp3 or public/bgm.wav).")
    parser.add_argument("--model", default="lyria-3.5", help="Lyria model (default: lyria-3.5).")
    parser.add_argument(
        "--duration",
        type=float,
        default=48.0,
        help="Duration in seconds for fallback synth if used (default: 48).",
    )
    parser.add_argument(
        "--fallback-synth",
        action="store_true",
        help="Skip Lyria API and synthesize local procedural BGM directly.",
    )
    parser.add_argument(
        "--strict-api",
        action="store_true",
        help="Exit non-zero instead of falling back to synth if Lyria API cannot be reached.",
    )
    args = parser.parse_args()

    load_dotenv(".env")
    api_key = os.environ.get("GEMINI_API_KEY")

    if not args.fallback_synth and api_key:
        try:
            audio_bytes, mime_type = call_lyria(api_key, args.prompt, args.model)
            os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
            with open(args.output, "wb") as f:
                f.write(audio_bytes)
            print(f"Saved Lyria BGM: {args.output} ({mime_type}, {len(audio_bytes) // 1024} KB)")
            return 0
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            print(f"Lyria API HTTP {e.code} ({body[:300]}).", file=sys.stderr)
            if args.strict_api:
                return 1
            print("Falling back to procedural synth...", file=sys.stderr)
        except Exception as e:
            print(f"Lyria API failed ({e}).", file=sys.stderr)
            if args.strict_api:
                return 1
            print("Falling back to procedural synth...", file=sys.stderr)

    wav_out = args.output if args.output.lower().endswith(".wav") else os.path.splitext(args.output)[0] + ".wav"
    synth_fallback_bgm(wav_out, duration_sec=args.duration)
    print(f"Saved fallback procedural BGM: {wav_out} ({args.duration:.1f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
