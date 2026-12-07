#!/usr/bin/env python3
"""Google AI Studio (Gemini API) one-take voiceover bridge for Studio Cutaway.

Performs the whole film script in ONE continuous take using Gemini TTS
(`gemini-3.8-flash-tts`, with automatic 429 daily-quota fallback to
`gemini-3.8-flash-lite-tts`), extracts exact acoustic word timestamps with
`gemini-3.5-transcribe`, and hands both directly to `kit/audio/voice.mjs --take --words`
so storyboard.json is retimed to the take automatically.

Usage:
  python3 kit/audio/gemini_voice.py films/NAME [--voice Charon] [--style "..."] [--tempo 1.0]

Reads GEMINI_API_KEY from environment or a local .env file (in workspace or film dir).
Zero external Python packages required (stdlib + ffmpeg + node).
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def load_dotenv(paths: list[Path]) -> None:
    for p in paths:
        if not p.is_file():
            continue
        for raw in p.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and v and k not in os.environ:
                os.environ[k] = v


def parse_google_seconds(value) -> float:
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value) / 1000.0 if value > 1000 else float(value)
    s = str(value).strip()
    if s.endswith("ms"):
        return float(s[:-2]) / 1000.0
    if s.endswith("s"):
        return float(s[:-1])
    return float(s)


def extract_audio_from_interaction(data: dict) -> bytes:
    for step in reversed(data.get("steps") or []):
        if step.get("type") == "model_output":
            for item in reversed(step.get("content") or []):
                if item.get("type") == "audio" and item.get("data"):
                    return base64.b64decode(item["data"])
    for item in reversed(data.get("outputs") or []):
        if item.get("type") == "audio" and item.get("data"):
            return base64.b64decode(item["data"])
    raise RuntimeError(f"No audio returned by Gemini TTS: {json.dumps(data)[:500]}")


def synthesize_tts(api_key: str, text: str, voice: str, style: str, model: str = "gemini-3.8-flash-tts") -> bytes:
    url = "https://generativelanguage.googleapis.com/v1beta/interactions"
    block: dict = {"type": "text", "text": text}
    if style:
        block["annotations"] = [{"type": "speech_metadata", "style": style}]
    payload = {
        "model": model,
        "input": [{"type": "user_input", "content": [block]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
        "store": False,
    }
    for attempt in range(5):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                return extract_audio_from_interaction(json.loads(resp.read().decode("utf-8")))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            if e.code == 429:
                if ("per day" in body.lower() or "limit: 0" in body.lower()) and model == "gemini-3.8-flash-tts":
                    print("[gemini_voice] Daily quota reached on flash-tts -> falling back to gemini-3.8-flash-lite-tts", file=sys.stderr)
                    return synthesize_tts(api_key, text, voice, style, "gemini-3.8-flash-lite-tts")
                m = re.search(r"retry in\s+(\d+(?:\.\d+)?)s", body, re.IGNORECASE)
                wait_s = int(float(m.group(1))) + 3 if m else (20 * (attempt + 1))
                print(f"[gemini_voice] 429 rate-limit, waiting {wait_s}s...", file=sys.stderr)
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"Gemini TTS HTTP {e.code}: {body[:400]}") from e
    raise RuntimeError("Gemini TTS failed after retries")


def transcribe_words(api_key: str, wav_path: Path, model: str = "gemini-3.5-transcribe") -> list[dict]:
    audio_bytes = wav_path.read_bytes()
    # Resumable upload via Gemini Files API
    req1 = urllib.request.Request(
        "https://generativelanguage.googleapis.com/upload/v1beta/files",
        data=json.dumps({"file": {"display_name": wav_path.name}}).encode("utf-8"),
        headers={
            "x-goog-api-key": api_key,
            "X-Goog-Upload-Protocol": "resumable",
            "X-Goog-Upload-Command": "start",
            "X-Goog-Upload-Header-Content-Length": str(len(audio_bytes)),
            "X-Goog-Upload-Header-Content-Type": "audio/wav",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req1, timeout=60) as r1:
        upload_url = r1.headers.get("X-Goog-Upload-URL") or r1.headers.get("x-goog-upload-url")
    req2 = urllib.request.Request(
        upload_url,
        data=audio_bytes,
        headers={
            "Content-Length": str(len(audio_bytes)),
            "X-Goog-Upload-Offset": "0",
            "X-Goog-Upload-Command": "upload, finalize",
        },
        method="POST",
    )
    with urllib.request.urlopen(req2, timeout=120) as r2:
        info = json.loads(r2.read().decode("utf-8"))
    uri = (info.get("file") or info)["uri"]

    payload = {
        "model": model,
        "input": [{"type": "audio", "uri": uri, "mime_type": "audio/wav"}],
        "generation_config": {
            "transcription_config": {
                "mode": {"type": "verbatim", "timestamp_granularities": ["word"]}
            }
        },
        "store": False,
    }
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/interactions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    words: list[dict] = []
    for step in data.get("steps") or []:
        if step.get("type") != "model_output":
            continue
        for item in step.get("content") or []:
            if item.get("type") != "text":
                continue
            for ann in item.get("annotations") or []:
                word = (ann.get("word") or ann.get("text") or "").strip()
                if not word:
                    continue
                st = parse_google_seconds(ann.get("start_time") or ann.get("startTime") or ann.get("start"))
                en = parse_google_seconds(ann.get("end_time") or ann.get("endTime") or ann.get("end"))
                words.append({"text": word, "start": round(st, 3), "end": round(max(en, st + 0.05), 3), "type": "word"})
    return words


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate one-take Gemini TTS voiceover and hand it to kit/audio/voice.mjs")
    ap.add_argument("film", help="Path to film folder containing storyboard.json")
    ap.add_argument("--voice", default="Charon", help="Gemini TTS voice (e.g. Charon, Puck, Kore, Fenrir, Aoede)")
    ap.add_argument("--style", default="calm, clear, smart documentary narrator, natural conversational cadence", help="Speaking direction (speech_metadata, never spoken)")
    ap.add_argument("--tempo", type=float, default=1.0, help="Optional pitch-preserved FFmpeg atempo multiplier (e.g. 1.12)")
    args = ap.parse_args()

    film = Path(args.film).resolve()
    kit = Path(__file__).resolve().parent.parent
    workspace = kit.parent
    load_dotenv([film / ".env", workspace / ".env", Path.cwd() / ".env"])

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is missing. Set it in environment or .env")

    # 1. Read the one-take script directly from kit/audio/voice.mjs --script
    voice_mjs = kit / "audio" / "voice.mjs"
    script_json = json.loads(subprocess.check_output(["node", str(voice_mjs), str(film), "--script"], text=True))
    take_text = script_json["take"]
    # Strip bracketed stage directions like [warmly] because Gemini TTS uses speech_metadata instead
    clean_text = re.sub(r"\[[^\]]*\]", " ", take_text)
    clean_text = re.sub(r"\s+", " ", clean_text).strip()

    voice_dir = film / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    raw_wav = voice_dir / "gemini-raw.wav"
    proc_wav = voice_dir / "gemini-take.wav"
    take_mp3 = voice_dir / "gemini-take.mp3"
    words_json = voice_dir / "gemini-words.json"

    print(f"[gemini_voice] Synthesizing {len(clean_text)} chars with voice={args.voice}...")
    audio_bytes = synthesize_tts(api_key, clean_text, args.voice, args.style)
    raw_wav.write_bytes(audio_bytes)

    # Convert / normalize to 48kHz mono WAV (and apply optional tempo tightening) + MP3 for voice.mjs
    af = f"atempo={args.tempo}" if abs(args.tempo - 1.0) > 1e-3 else "anull"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav), "-af", af, "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(proc_wav)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(proc_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(take_mp3)], check=True)

    print("[gemini_voice] Extracting acoustic word timestamps via gemini-3.5-transcribe...")
    words = transcribe_words(api_key, proc_wav)
    words_json.write_text(json.dumps({"words": words}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[gemini_voice] Extracted {len(words)} words -> handing off to kit/audio/voice.mjs --take --words")

    # 2. Hand off to native motion-educator voice.mjs to align & retime storyboard.json!
    subprocess.run(["node", str(voice_mjs), str(film), "--take", str(take_mp3), "--words", str(words_json)], check=True)


if __name__ == "__main__":
    main()
