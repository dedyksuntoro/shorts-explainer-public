#!/usr/bin/env python3
"""Generate studio-quality WAV voiceover via Google AI Studio Interactions API.

Uses gemini-3.8-flash-tts with structured `speech_metadata` annotations so
speaking style directions are NEVER spoken aloud — only the exact verbatim
narration/dialogue text is recited.

Supports two modes:
  1. Single-pass script: --text or --text-file
  2. Beat-by-beat / Multi-speaker JSON: --beats-json
     Each beat can specify its own `speaker`, `voice`, `style`, `gapAfterMs`,
     and `text`/`spokenText`. Synthesizes each beat, trims silence, stitches
     into one WAV, writes `beats-timing.json` (exact scene start/end frames),
     AND optionally emits `mouth-energy.json` (per-frame 0..1 amplitude +
     active speaker for real-time audio-reactive character lip-flap!).

Zero external dependencies (Python 3 standard library only).
Reads GEMINI_API_KEY from environment or local .env file.
"""

import argparse
import base64
import hashlib
import io
import json
import os
import re
import struct
import sys
import time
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


def parse_sample_rate(mime_type: str, default: int = 24000) -> int:
    match = re.search(r"rate=(\d+)", mime_type or "")
    return int(match.group(1)) if match else default


def extract_audio_from_interaction(data: dict) -> tuple[bytes, str]:
    """Extract base64 audio bytes and mime_type from Interactions API JSON."""
    steps = data.get("steps") or []
    for step in reversed(steps):
        if step.get("type") == "model_output":
            for item in reversed(step.get("content") or []):
                if item.get("type") == "audio" and item.get("data"):
                    return (
                        base64.b64decode(item["data"]),
                        item.get("mime_type", "audio/wav"),
                    )
    for item in reversed(data.get("outputs") or []):
        if item.get("type") == "audio" and item.get("data"):
            return (
                base64.b64decode(item["data"]),
                item.get("mime_type", "audio/wav"),
            )
    raise ValueError(f"No audio block found in response: {json.dumps(data)[:800]}")


def synthesize_tts(
    api_key: str,
    text: str,
    model: str,
    voice: str,
    style: str,
    cache_dir: str = ".vo_cache",
    max_retries: int = 5,
) -> tuple[bytes, str]:
    """Call /v1beta/interactions with speech_metadata, disk caching & 429 backoff."""
    cache_key = hashlib.sha256(
        json.dumps([model, voice, style, text], ensure_ascii=False).encode("utf-8")
    ).hexdigest()[:16]
    cache_path = os.path.join(cache_dir, f"{cache_key}.wav") if cache_dir else ""
    if cache_path and os.path.isfile(cache_path):
        with open(cache_path, "rb") as f:
            return f.read(), "audio/wav"

    url = "https://generativelanguage.googleapis.com/v1beta/interactions"

    content_block: dict = {"type": "text", "text": text}
    if style:
        content_block["annotations"] = [
            {
                "type": "speech_metadata",
                "style": style,
            }
        ]

    payload = {
        "model": model,
        "input": [
            {
                "type": "user_input",
                "content": [content_block],
            }
        ],
        "response_format": {"type": "audio"},
        "generation_config": {
            "speech_config": [{"voice": voice}],
        },
        "store": False,
    }

    for attempt in range(max_retries):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            audio_bytes, mime_type = extract_audio_from_interaction(data)
            if cache_path:
                os.makedirs(cache_dir, exist_ok=True)
                with open(cache_path, "wb") as f:
                    f.write(audio_bytes)
            return audio_bytes, mime_type
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            if e.code == 429:
                is_daily = "per day" in body.lower() or "limit: 0" in body.lower()
                if is_daily and model == "gemini-3.8-flash-tts":
                    print(
                        "  [Daily quota reached on gemini-3.8-flash-tts] Switching to gemini-3.8-flash-lite-tts...",
                        file=sys.stderr,
                        flush=True,
                    )
                    return synthesize_tts(
                        api_key, text, "gemini-3.8-flash-lite-tts", voice, style, cache_dir, max_retries
                    )
                if attempt < max_retries - 1:
                    m = re.search(r"retry in\s+(\d+(?:\.\d+)?)s", body, re.IGNORECASE)
                    wait_s = int(float(m.group(1))) + 3 if m else (22 * (attempt + 1))
                    print(
                        f"  [Rate limit 429] Waiting {wait_s}s before retry {attempt + 2}/{max_retries}... ({body[:180]})",
                        file=sys.stderr,
                        flush=True,
                    )
                    time.sleep(wait_s)
                    continue
            raise RuntimeError(f"HTTP Error {e.code}: {body}") from e

    raise RuntimeError("Exceeded max retries for TTS request.")


def synthesize_multispeaker_single_call(
    api_key: str,
    beats: list[dict],
    model: str,
    default_voice: str,
    default_style: str,
    cache_dir: str = ".vo_cache",
    max_retries: int = 4,
) -> tuple[bytes, str]:
    """Synthesize an entire multi-speaker dialogue in ONE single Interactions API call."""
    speakers_map: dict[str, str] = {}
    content_items: list[dict] = []
    for beat in beats:
        txt = (beat.get("spokenText") or beat.get("text") or "").strip()
        if not txt:
            continue
        spk = beat.get("speaker") or "Narrator"
        voice = beat.get("voice") or default_voice
        style = beat.get("style") or default_style
        if spk not in speakers_map:
            speakers_map[spk] = voice
        ann: dict = {"type": "speech_metadata", "speaker": spk}
        if style:
            ann["style"] = style
        content_items.append({"type": "text", "text": txt, "annotations": [ann]})

    cache_key = hashlib.sha256(
        json.dumps([model, speakers_map, content_items], ensure_ascii=False).encode("utf-8")
    ).hexdigest()[:16]
    cache_path = os.path.join(cache_dir, f"ms_{cache_key}.wav") if cache_dir else ""
    if cache_path and os.path.isfile(cache_path):
        with open(cache_path, "rb") as f:
            return f.read(), "audio/wav"

    speech_cfg = (
        {"speakers": [{"speaker": s, "voice": v} for s, v in speakers_map.items()]}
        if len(speakers_map) >= 2
        else [{"voice": next(iter(speakers_map.values()), default_voice)}]
    )

    fallback_models = [model]
    for cand in ("gemini-3.8-flash-lite-tts", "gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview"):
        if cand not in fallback_models:
            fallback_models.append(cand)

    url = "https://generativelanguage.googleapis.com/v1beta/interactions"
    last_err = ""
    for m_name in fallback_models:
        if m_name.startswith("gemini-3.1"):
            # gemini-3.1-flash-tts-preview does not accept speech_metadata annotations;
            # pass clean "Speaker: text" lines directly with speech_config.speakers.
            plain_lines = []
            for item in content_items:
                spk = (item.get("annotations") or [{}])[0].get("speaker")
                if len(speakers_map) >= 2 and spk:
                    plain_lines.append(f"{spk}: {item['text']}")
                else:
                    plain_lines.append(item["text"])
            input_payload = "\n".join(plain_lines)
        else:
            input_payload = [{"type": "user_input", "content": content_items}]

        payload = {
            "model": m_name,
            "input": input_payload,
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": speech_cfg},
            "store": False,
        }
        for attempt in range(max_retries):
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key,
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=240) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                audio_bytes, mime_type = extract_audio_from_interaction(data)
                if cache_path:
                    os.makedirs(cache_dir, exist_ok=True)
                    with open(cache_path, "wb") as f:
                        f.write(audio_bytes)
                print(f"  [1-Call Multi-Speaker OK via {m_name}] ({len(speakers_map)} speakers)")
                return audio_bytes, mime_type
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", errors="replace")
                last_err = f"{m_name} HTTP {e.code}: {body[:260]}"
                if e.code == 429:
                    if "per day" in body.lower() or "limit: 0" in body.lower():
                        print(f"  [{m_name} daily quota reached] Trying next TTS model...", file=sys.stderr, flush=True)
                        break
                    if attempt < max_retries - 1:
                        m_wait = re.search(r"retry in\s+(\d+(?:\.\d+)?)s", body, re.IGNORECASE)
                        wait_s = int(float(m_wait.group(1))) + 3 if m_wait else 22
                        print(f"  [{m_name} 429] Waiting {wait_s}s...", file=sys.stderr, flush=True)
                        time.sleep(wait_s)
                        continue
                break

    raise RuntimeError(f"All TTS models failed. Last error: {last_err}")


def decode_to_pcm16_mono(audio_bytes: bytes, mime_type: str) -> tuple[bytes, int]:
    """Return raw 16-bit signed LE mono PCM bytes and sample rate."""
    if audio_bytes[:4] == b"RIFF":
        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
            rate = wf.getframerate()
            ch = wf.getnchannels()
            sw = wf.getsampwidth()
            frames = wf.readframes(wf.getnframes())
            if ch == 1 and sw == 2:
                return frames, rate
            if ch == 2 and sw == 2:
                samples = struct.unpack(f"<{len(frames)//2}h", frames)
                mono = [
                    (samples[i] + samples[i + 1]) // 2
                    for i in range(0, len(samples), 2)
                ]
                return struct.pack(f"<{len(mono)}h", *mono), rate
            raise ValueError(f"Unsupported WAV format: channels={ch}, sampwidth={sw}")
    return audio_bytes, parse_sample_rate(mime_type, default=24000)


def trim_silence_pcm16(
    pcm: bytes,
    sample_rate: int,
    threshold: int = 260,
    pad_ms: int = 45,
) -> bytes:
    """Trim leading and trailing silence while preserving natural breath padding."""
    n = len(pcm) // 2
    if n == 0:
        return pcm
    samples = struct.unpack(f"<{n}h", pcm)
    win = max(1, sample_rate // 100)  # 10ms window

    start_idx = 0
    for i in range(0, n, win):
        chunk = samples[i : i + win]
        rms = (sum(s * s for s in chunk) / len(chunk)) ** 0.5
        if rms >= threshold:
            start_idx = i
            break

    end_idx = n
    for i in range(n - win, -1, -win):
        chunk = samples[i : i + win]
        rms = (sum(s * s for s in chunk) / len(chunk)) ** 0.5
        if rms >= threshold:
            end_idx = min(n, i + win)
            break

    pad = int(sample_rate * pad_ms / 1000)
    s0 = max(0, start_idx - pad)
    s1 = min(n, end_idx + pad)
    if s1 <= s0:
        return pcm
    return pcm[s0 * 2 : s1 * 2]


def write_pcm16_wav(output_path: str, pcm: bytes, sample_rate: int) -> float:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with wave.open(output_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm)
    return (len(pcm) // 2) / float(sample_rate)


def compute_mouth_energy(pcm: bytes, sample_rate: int, fps: int) -> list[float]:
    """Compute normalized per-frame (0..1) speech loudness for real-time lip-flap."""
    n = len(pcm) // 2
    if n == 0:
        return []
    samples = struct.unpack(f"<{n}h", pcm)
    spf = max(1, int(round(sample_rate / float(fps))))
    raw_rms = []
    for i in range(0, n, spf):
        chunk = samples[i : i + spf]
        val = (sum(s * s for s in chunk) / max(1, len(chunk))) ** 0.5
        raw_rms.append(val)
    peak = max(raw_rms) if raw_rms else 1.0
    norm_ref = max(2500.0, peak * 0.72)
    return [round(min(1.0, max(0.0, (v - 280.0) / norm_ref)), 3) for v in raw_rms]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate exact-text WAV voiceover via Gemini 3.8 TTS (single or multi-speaker beats)."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="Verbatim narration text directly on CLI.")
    src.add_argument("--text-file", help="Path to UTF-8 verbatim narration text file.")
    src.add_argument(
        "--beats-json",
        help=(
            "Path to JSON list of beats: "
            '[{"id": "hook", "speaker": "Rani", "voice": "Aoede", "text": "...", "style": "..."}] '
            "for multi-speaker dialogue & exact per-scene sync."
        ),
    )
    parser.add_argument("--output", required=True, help="Output .wav file path.")
    parser.add_argument(
        "--timeline-out",
        default="",
        help="Optional JSON output path for beat startMs/endMs/frame/speaker timings.",
    )
    parser.add_argument(
        "--mouth-out",
        default="",
        help="Optional JSON output path for per-frame 0..1 audio energy (real-time character lip-flap).",
    )
    parser.add_argument(
        "--script-out",
        default="",
        help="Optional combined plain-text script output path (handy for align_captions.py).",
    )
    parser.add_argument(
        "--model",
        default="gemini-3.8-flash-tts",
        help="Gemini TTS model (default: gemini-3.8-flash-tts).",
    )
    parser.add_argument(
        "--voice",
        default="Kore",
        help="Default prebuilt voice name (e.g., Kore, Puck, Charon, Aoede, Fenrir).",
    )
    parser.add_argument(
        "--style",
        default="clear, engaging, brisk educational YouTube Shorts narrator",
        help="Default speaking style passed via speech_metadata (NEVER spoken aloud).",
    )
    parser.add_argument(
        "--gap-ms",
        type=int,
        default=180,
        help="Default pause in ms between beats in --beats-json mode (default: 180).",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="Target video FPS for frame & mouth-energy calculations (default: 30).",
    )
    parser.add_argument(
        "--no-trim",
        action="store_true",
        help="Disable leading/trailing silence trimming.",
    )
    parser.add_argument(
        "--single-call",
        action="store_true",
        help="Synthesize all beats in ONE native multi-speaker API call (saves 6x Free Tier quota!).",
    )
    args = parser.parse_args()

    load_dotenv(".env")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set in environment or .env.", file=sys.stderr)
        return 1

    try:
        if args.beats_json:
            with open(args.beats_json, "r", encoding="utf-8") as f:
                beats = json.load(f)
            if not isinstance(beats, list) or not beats:
                print("Error: --beats-json must be a non-empty JSON array.", file=sys.stderr)
                return 1

            if args.single_call:
                raw_audio, mime_type = synthesize_multispeaker_single_call(
                    api_key, beats, args.model, args.voice, args.style
                )
                pcm, sample_rate = decode_to_pcm16_mono(raw_audio, mime_type)
                if not args.no_trim:
                    pcm = trim_silence_pcm16(pcm, sample_rate, pad_ms=70)
                final_pcm = pcm
                duration = write_pcm16_wav(args.output, final_pcm, sample_rate)
                if args.script_out:
                    combined_lines = [
                        (b.get("text") or b.get("spokenText") or "").strip()
                        for b in beats
                        if (b.get("text") or b.get("spokenText") or "").strip()
                    ]
                    os.makedirs(os.path.dirname(os.path.abspath(args.script_out)), exist_ok=True)
                    with open(args.script_out, "w", encoding="utf-8") as f:
                        f.write("\n\n".join(combined_lines) + "\n")
                    print(f"Saved combined script: {args.script_out}")
            else:
                combined_pcm = bytearray()
                sample_rate = 24000
                timeline = []
                combined_lines = []
                cursor_ms = 0

                for idx, beat in enumerate(beats):
                    beat_id = beat.get("id") or f"beat_{idx+1}"
                    beat_speaker = beat.get("speaker") or "Narrator"
                    beat_voice = beat.get("voice") or args.voice
                    beat_text = (beat.get("spokenText") or beat.get("text") or "").strip()
                    beat_style = beat.get("style") or args.style
                    gap_after = int(beat.get("gapAfterMs", args.gap_ms))
                    if not beat_text:
                        continue

                    raw_audio, mime_type = synthesize_tts(
                        api_key, beat_text, args.model, beat_voice, beat_style
                    )
                    pcm, rate = decode_to_pcm16_mono(raw_audio, mime_type)
                    if idx == 0:
                        sample_rate = rate
                    elif rate != sample_rate:
                        raise RuntimeError(
                            f"Sample rate mismatch on beat '{beat_id}': {rate} vs {sample_rate}"
                        )

                    if not args.no_trim:
                        pcm = trim_silence_pcm16(pcm, sample_rate)

                    dur_ms = int(round((len(pcm) // 2) / float(sample_rate) * 1000))
                    start_ms = cursor_ms
                    end_ms = cursor_ms + dur_ms

                    combined_pcm.extend(pcm)
                    if idx < len(beats) - 1 and gap_after > 0:
                        combined_pcm.extend(b"\x00\x00" * int(sample_rate * gap_after / 1000))
                        cursor_ms = end_ms + gap_after
                    else:
                        cursor_ms = end_ms

                    display_text = (beat.get("text") or beat_text).strip()
                    combined_lines.append(display_text)
                    entry = {
                        "id": beat_id,
                        "speaker": beat_speaker,
                        "voice": beat_voice,
                        "text": display_text,
                        "spokenText": beat_text,
                        "startMs": start_ms,
                        "endMs": end_ms,
                        "startFrame": int(round(start_ms / 1000.0 * args.fps)),
                        "endFrame": int(round(end_ms / 1000.0 * args.fps)),
                    }
                    timeline.append(entry)
                    print(
                        f"  Beat [{beat_id}] ({beat_speaker}/{beat_voice}): "
                        f"{start_ms}ms -> {end_ms}ms (frames {entry['startFrame']}..{entry['endFrame']})"
                    )

                final_pcm = bytes(combined_pcm)
                duration = write_pcm16_wav(args.output, final_pcm, sample_rate)

                if args.timeline_out:
                    os.makedirs(os.path.dirname(os.path.abspath(args.timeline_out)), exist_ok=True)
                    with open(args.timeline_out, "w", encoding="utf-8") as f:
                        json.dump(timeline, f, ensure_ascii=False, indent=2)
                    print(f"Saved beat timeline: {args.timeline_out}")

                if args.script_out:
                    os.makedirs(os.path.dirname(os.path.abspath(args.script_out)), exist_ok=True)
                    with open(args.script_out, "w", encoding="utf-8") as f:
                        f.write("\n\n".join(combined_lines) + "\n")
                    print(f"Saved combined script: {args.script_out}")
        else:
            if args.text_file:
                with open(args.text_file, "r", encoding="utf-8") as f:
                    narration = f.read().strip()
            else:
                narration = args.text.strip()

            if not narration:
                print("Error: Narration text is empty.", file=sys.stderr)
                return 1

            raw_audio, mime_type = synthesize_tts(
                api_key, narration, args.model, args.voice, args.style
            )
            pcm, sample_rate = decode_to_pcm16_mono(raw_audio, mime_type)
            if not args.no_trim:
                pcm = trim_silence_pcm16(pcm, sample_rate, pad_ms=80)
            final_pcm = pcm
            duration = write_pcm16_wav(args.output, final_pcm, sample_rate)

        if args.mouth_out:
            energy = compute_mouth_energy(final_pcm, sample_rate, args.fps)
            os.makedirs(os.path.dirname(os.path.abspath(args.mouth_out)), exist_ok=True)
            with open(args.mouth_out, "w", encoding="utf-8") as f:
                json.dump(energy, f)
            print(f"Saved {len(energy)} per-frame mouth energy samples -> {args.mouth_out}")

    except Exception as e:
        print(f"Error generating voiceover: {e}", file=sys.stderr)
        return 1

    frames_outro = int((duration + 4.3) * args.fps + 0.999)
    print(f"Saved: {args.output}")
    print(f"Sample rate: {sample_rate} Hz (mono 16-bit WAV)")
    print(f"Duration: {duration:.2f}s (recommended {args.fps}fps frames w/ 4.3s outro: {frames_outro})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
