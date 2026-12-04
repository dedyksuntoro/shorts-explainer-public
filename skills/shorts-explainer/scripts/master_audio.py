#!/usr/bin/env python3
"""
Universal Studio Audio Mastering & Frame-Accurate Procedural SFX Mixer.

Combines:
1. Voiceover stem (`--voice`, WAV/MP3 -> 48 kHz stereo via ffmpeg)
2. Optional background music (`--bgm`, looped & automatically sidechain-ducked under voice,
   swelling cleanly during the closing outro pad and fading out smoothly)
3. Frame-accurate procedural SFX placed from a JSON cue sheet (`--cues audio-cues.json`):
   Supported SFX types:
     whoosh, kick, flash, gavel, bell, clink, cyber_beep, kaching, pop, alert, success, riser
4. Broadcast loudness normalization to -15.0 LUFS & True Peak <= -1.2 dBTP:
   - Uses `audio_dsp/dsp.py` (BS.1770-4) if `scipy` is installed, OR
   - Automatically uses FFmpeg `loudnorm=I=-15:TP=-1.2:LRA=7` when `scipy` is absent.

Example:
  python3 master_audio.py \
    --voice public/vo.wav \
    --bgm public/bgm.wav \
    --cues audio-cues.json \
    --outro-pad 4.3 \
    --output public/master-mix.wav
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 48000
TAU = 2.0 * np.pi

# Try optional high-order scipy DSP helpers if available
AUDIO_DSP_DIR = Path(__file__).resolve().parent / "audio_dsp"
HAS_SCIPY_DSP = False
try:
    sys.path.insert(0, str(AUDIO_DSP_DIR))
    import dsp as _dsp  # type: ignore
    HAS_SCIPY_DSP = True
except Exception:
    _dsp = None


def ns(sec: float) -> int:
    return max(0, int(round(sec * SR)))


def tt(dur: float) -> np.ndarray:
    return np.arange(ns(dur), dtype=np.float64) / SR


def dbg(db: float) -> float:
    return 10.0 ** (db / 20.0)


def st(mono: np.ndarray) -> np.ndarray:
    return np.vstack([mono, mono])


def pan(mono: np.ndarray, pos: float = 0.0) -> np.ndarray:
    p = max(-1.0, min(1.0, float(pos)))
    angle = (p + 1.0) * (np.pi / 4.0)
    return np.vstack([mono * math.cos(angle), mono * math.sin(angle)])


def simple_bandpass(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    if HAS_SCIPY_DSP:
        return _dsp.bp(x, lo, hi)
    # Zero-dependency FFT brickwall smooth bandpass in pure NumPy
    n = len(x)
    if n < 4:
        return x
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    spec = np.fft.rfft(x)
    mask = np.clip((freqs - lo * 0.7) / max(1.0, lo * 0.5), 0.0, 1.0) * np.clip(
        (hi * 1.3 - freqs) / max(1.0, hi * 0.5), 0.0, 1.0
    )
    return np.fft.irfft(spec * mask, n=n)


def simple_lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    if HAS_SCIPY_DSP:
        return _dsp.lp(x, cutoff)
    n = len(x)
    if n < 4:
        return x
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    spec = np.fft.rfft(x)
    mask = 1.0 / np.sqrt(1.0 + (freqs / max(1.0, cutoff)) ** 4)
    return np.fft.irfft(spec * mask, n=n)


def colored_noise(n: int, rng: np.random.Generator, slope: float = -2.0) -> np.ndarray:
    if HAS_SCIPY_DSP:
        return _dsp.colored(n, rng, slope)
    w = rng.standard_normal(n)
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    freqs[0] = 1.0
    spec = np.fft.rfft(w) * (freqs / 1000.0) ** (slope / 6.0)
    y = np.fft.irfft(spec, n=n)
    peak = np.max(np.abs(y)) + 1e-9
    return y / peak


# ---------------- Procedural SFX Synthesis Palette ----------------
def make_sfx(kind: str, rng: np.random.Generator, cue: dict) -> np.ndarray:
    pan_pos = float(cue.get("pan", 0.0))
    dur = float(cue.get("dur", 0.0))

    if kind == "whoosh":
        d = dur or 0.36
        fc = float(cue.get("freq", 720.0))
        t = tt(d)
        env = np.sin(np.pi * np.clip(t / d, 0.0, 1.0)) ** 2
        w = simple_bandpass(colored_noise(len(t), rng, -2.5), max(80.0, fc * 0.5), min(SR * 0.45, fc * 1.8)) * env
        return pan(w, pan_pos)

    if kind == "kick":
        d = dur or 0.34
        f0 = float(cue.get("f0", 125.0))
        f1 = float(cue.get("f1", 38.0))
        t = tt(d)
        env = np.exp(-t * 14.0)
        f_inst = f1 + (f0 - f1) * np.exp(-t * 28.0)
        phi = TAU * np.cumsum(f_inst) / SR
        hit = np.sin(phi) * env * 0.85 + np.exp(-t * 180.0) * colored_noise(len(t), rng, 2.0) * 0.25
        return pan(hit, pan_pos)

    if kind == "flash":
        d = dur or 0.92
        t = tt(d)
        out = np.zeros(len(t))
        n_rise = min(len(t) - 1, ns(0.42))
        t_rise = t[:n_rise]
        rise_env = (t_rise / max(1e-6, 0.42)) ** 3
        out[:n_rise] += simple_bandpass(colored_noise(n_rise, rng, -2.0), 350.0, 2200.0) * rise_env * 0.7
        n_tail = len(t) - n_rise
        t_tail = np.arange(n_tail) / SR
        tail_env = np.exp(-t_tail * 4.5)
        sub = np.sin(TAU * (55.0 * np.exp(-t_tail * 8.0)) * t_tail) * tail_env * 0.9
        sparkle = simple_lowpass(colored_noise(n_tail, rng, 1.0), 4500.0) * tail_env * 0.2
        out[n_rise:] += sub + sparkle
        return st(out)

    if kind == "gavel":
        d = dur or 0.45
        t = tt(d)
        crack = np.exp(-t * 120.0) * colored_noise(len(t), rng, 4.0) * 0.4
        res = (np.sin(TAU * 380 * t) * 0.5 + np.sin(TAU * 820 * t) * 0.3) * np.exp(-t * 22.0) * 0.4
        thud = np.sin(TAU * 95 * t) * np.exp(-t * 18.0) * 0.6
        return pan(crack + res + thud, pan_pos or 0.2)

    if kind == "bell":
        d = dur or 1.1
        fb = float(cue.get("freq", 1180.0))
        t = tt(d)
        strike = np.exp(-t * 140.0) * colored_noise(len(t), rng, 5.0) * 0.28
        m1 = np.sin(TAU * fb * t) * np.exp(-t * 3.2)
        m2 = np.sin(TAU * (fb * 1.58) * t) * np.exp(-t * 4.5) * 0.45
        m3 = np.sin(TAU * (fb * 2.32) * t) * np.exp(-t * 6.0) * 0.25
        return pan(strike + (m1 + m2 + m3) * 0.65, pan_pos)

    if kind == "clink":
        d = dur or 0.55
        f0 = float(cue.get("freq", 2200.0))
        t = tt(d)
        body = (np.sin(TAU * f0 * t) * 0.6 + np.sin(TAU * (f0 * 1.76) * t) * 0.4) * np.exp(-t * 12.0)
        click = np.exp(-t * 200.0) * colored_noise(len(t), rng, 6.0) * 0.25
        return pan(body + click, pan_pos)

    if kind == "cyber_beep":
        d = dur or 0.32
        f0 = float(cue.get("freq", 1480.0))
        t = tt(d)
        env = np.sin(np.pi * np.clip(t / d, 0.0, 1.0)) ** 1.5
        tone = np.sin(TAU * f0 * t) * env + np.sin(TAU * (f0 * 1.4) * t) * (env ** 2) * 0.3
        return pan(tone, pan_pos)

    if kind == "kaching":
        d = dur or 0.85
        t = tt(d)
        mech = np.exp(-t * 80.0) * colored_noise(len(t), rng, 2.0) * 0.45
        b1 = np.sin(TAU * 1760 * t) * np.exp(-t * 6.5) * 0.5
        b2 = np.sin(TAU * 2640 * t) * np.exp(-t * 8.5) * 0.4
        coins = simple_lowpass(colored_noise(len(t), rng, 4.0), 5500.0) * np.exp(-t * 9.0) * 0.25
        return pan(mech + b1 + b2 + coins, pan_pos)

    if kind == "pop":
        d = dur or 0.14
        t = tt(d)
        f = 340.0 + 460.0 * np.exp(-t * 42.0)
        y = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t * 26.0) * 0.85
        return pan(y, pan_pos)

    if kind == "alert":
        d = dur or 0.34
        t = tt(d)
        half = len(t) // 2
        y = np.zeros(len(t))
        y[:half] = np.sin(TAU * 780 * t[:half]) * np.exp(-t[:half] * 14.0)
        t2 = t[half:] - t[half]
        y[half:] = np.sin(TAU * 540 * t2) * np.exp(-t2 * 12.0)
        return pan(y * 0.75, pan_pos)

    if kind == "success":
        d = dur or 0.55
        t = tt(d)
        y = np.zeros(len(t))
        for idx, freq in enumerate([523.25, 659.25, 783.99, 1046.5]):
            t0 = idx * 0.065
            m = t >= t0
            dt = t[m] - t0
            y[m] += np.sin(TAU * freq * dt) * np.exp(-dt * 7.5) * 0.32
        return pan(y, pan_pos)

    if kind == "riser":
        d = dur or 0.85
        t = tt(d)
        env = (t / max(1e-6, d)) ** 2.2
        f = 220.0 * (4.0 ** (t / max(1e-6, d)))
        y = np.sin(TAU * np.cumsum(f) / SR) * env * 0.45
        w = simple_bandpass(colored_noise(len(t), rng, -1.0), 400.0, 3500.0) * env * 0.35
        return st(y + w)

    raise ValueError(f"Unknown SFX type: {kind}")


# ---------------- Audio File I/O ----------------
def load_audio_48k_stereo(path: str) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp = tf.name
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", path, "-ar", str(SR), "-ac", "2", "-sample_fmt", "s16", tmp],
            check=True,
        )
        with wave.open(tmp, "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
            return data.reshape(-1, 2).T
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def write_wav_16(path: str, audio: np.ndarray):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    clipped = np.clip(audio, -0.9999, 0.9999)
    interleaved = (clipped.T * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())


def main():
    ap = argparse.ArgumentParser(description="Studio Audio Mastering & Procedural SFX Mixer (-15 LUFS)")
    ap.add_argument("--voice", required=True, help="Voiceover WAV/MP3 path")
    ap.add_argument("--bgm", help="Optional background music WAV/MP3 path")
    ap.add_argument("--cues", help="Optional JSON array of SFX cues: [{frame|sec, sfx, gainDb, pan, freq, dur}]")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--duration", type=float, help="Exact total duration in seconds (default: voice + outro-pad)")
    ap.add_argument("--outro-pad", type=float, default=4.33, help="Extra seconds after voice for Brand Outro")
    ap.add_argument("--bgm-duck", type=float, default=0.13, help="BGM linear gain under voice (default 0.13)")
    ap.add_argument("--bgm-outro", type=float, default=0.28, help="BGM linear gain during outro (default 0.28)")
    ap.add_argument("--sfx-gain", type=float, default=0.55, help="Global SFX bus linear multiplier")
    ap.add_argument("--target-lufs", type=float, default=-15.0)
    ap.add_argument("--ceil-dbtp", type=float, default=-1.2)
    ap.add_argument("--output", required=True, help="Output 48kHz stereo mastered WAV")
    args = ap.parse_args()

    voice_raw = load_audio_48k_stereo(args.voice)
    voice_dur = voice_raw.shape[1] / SR
    total_dur = args.duration if args.duration else (voice_dur + args.outro_pad)
    N = ns(total_dur)

    voice = np.zeros((2, N), dtype=np.float64)
    m = min(N, voice_raw.shape[1])
    voice[:, :m] = voice_raw[:, :m]

    # Auto-ducked BGM stem
    bgm = np.zeros((2, N), dtype=np.float64)
    if args.bgm and os.path.exists(args.bgm):
        bgm_raw = load_audio_48k_stereo(args.bgm)
        reps = int(math.ceil(N / max(1, bgm_raw.shape[1])))
        tiled = np.tile(bgm_raw, (1, reps))[:, :N]
        t = np.arange(N) / SR
        fade_in = np.clip(t / 0.6, 0.0, 1.0)
        fade_out = np.clip((total_dur - t) / 1.1, 0.0, 1.0)
        outro_start = max(0.0, voice_dur - 0.2)
        swell = np.clip((t - outro_start) / 0.6, 0.0, 1.0)
        env = fade_in * fade_out * (args.bgm_duck + (args.bgm_outro - args.bgm_duck) * swell)
        bgm = tiled * env

    # Procedural SFX stem
    sfx = np.zeros((2, N), dtype=np.float64)
    if args.cues and os.path.exists(args.cues):
        cues = json.loads(Path(args.cues).read_text(encoding="utf-8"))
        rng = np.random.default_rng(42)
        for cue in cues:
            t_sec = float(cue["sec"]) if "sec" in cue else float(cue.get("frame", 0)) / args.fps
            kind = str(cue["sfx"])
            if kind == "flash" and "sec" not in cue and cue.get("alignPeak", True):
                t_sec = max(0.0, t_sec - 0.42)
            wave_st = make_sfx(kind, rng, cue) * dbg(float(cue.get("gainDb", -4.0)))
            i0 = ns(t_sec)
            i1 = min(N, i0 + wave_st.shape[1])
            if i1 > i0:
                sfx[:, i0:i1] += wave_st[:, : i1 - i0]

    mix = voice * 0.95 + bgm + sfx * args.sfx_gain

    if HAS_SCIPY_DSP:
        lufs = _dsp.integrated(mix)
        gain = dbg(args.target_lufs - lufs)
        norm = mix * gain
        tp_db = 20.0 * math.log10(max(1e-9, _dsp.true_peak(norm)))
        if tp_db > args.ceil_dbtp:
            norm = norm * dbg(args.ceil_dbtp - tp_db)
        write_wav_16(args.output, norm)
        final_tp = 20.0 * math.log10(max(1e-9, _dsp.true_peak(norm)))
        print(f"Mastered via BS.1770-4 DSP: {args.output} ({total_dur:.2f}s, {args.target_lufs:.1f} LUFS, {final_tp:.2f} dBTP)")
    else:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            pre_path = tf.name
        try:
            write_wav_16(pre_path, mix)
            os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", pre_path,
                    "-af", f"loudnorm=I={args.target_lufs}:TP={args.ceil_dbtp}:LRA=7",
                    "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
                    args.output,
                ],
                check=True,
            )
            print(f"Mastered via FFmpeg loudnorm: {args.output} ({total_dur:.2f}s, target {args.target_lufs:.1f} LUFS, TP <= {args.ceil_dbtp:.1f} dBTP)")
        finally:
            if os.path.exists(pre_path):
                os.remove(pre_path)


if __name__ == "__main__":
    main()
