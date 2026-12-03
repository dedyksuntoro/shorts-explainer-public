#!/usr/bin/env python3
"""Generate exact word-level captions.json using Gemini 3.5 Transcribe.

Uses Google AI Studio's dedicated speech-to-text model (`gemini-3.5-transcribe`)
with `timestamp_granularities: ["word"]` for real acoustic word timestamps,
reconciles spelling/punctuation against the reference script, and enforces a
STRICT audio-to-text verification gate so displayed subtitles ALWAYS match
what the narrator actually speaks.

Zero external dependencies (Python 3 standard library only).
Reads GEMINI_API_KEY from environment or local .env file.
"""

import argparse
import base64
import difflib
import json
import os
import re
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


def get_wav_duration_ms(path: str) -> int:
    with wave.open(path, "rb") as wf:
        return int(round((wf.getnframes() / float(wf.getframerate())) * 1000))


def parse_google_duration_ms(value: str | int | float | None) -> int:
    if value is None:
        return 0
    if isinstance(value, (int, float)):
        return int(round(value * 1000)) if value < 1000 else int(round(value))
    s = str(value).strip()
    if s.endswith("ms"):
        return int(round(float(s[:-2])))
    if s.endswith("s"):
        return int(round(float(s[:-1]) * 1000))
    return int(round(float(s) * 1000))


def norm_word(w: str) -> str:
    return re.sub(r"[^0-9a-zA-Z\u00C0-\u024F]+", "", w).lower()


def upload_file_resumable(api_key: str, audio_path: str, mime_type: str = "audio/wav") -> str:
    """Upload audio via Gemini Files API and return the file URI."""
    with open(audio_path, "rb") as f:
        audio_bytes = f.read()

    start_url = "https://generativelanguage.googleapis.com/upload/v1beta/files"
    meta = json.dumps({"file": {"display_name": os.path.basename(audio_path)}}).encode("utf-8")
    req1 = urllib.request.Request(
        start_url,
        data=meta,
        headers={
            "x-goog-api-key": api_key,
            "X-Goog-Upload-Protocol": "resumable",
            "X-Goog-Upload-Command": "start",
            "X-Goog-Upload-Header-Content-Length": str(len(audio_bytes)),
            "X-Goog-Upload-Header-Content-Type": mime_type,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req1, timeout=60) as resp1:
        upload_url = resp1.headers.get("X-Goog-Upload-URL") or resp1.headers.get("x-goog-upload-url")
        if not upload_url:
            raise RuntimeError("Files API did not return X-Goog-Upload-URL.")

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
    with urllib.request.urlopen(req2, timeout=120) as resp2:
        info = json.loads(resp2.read().decode("utf-8"))

    file_obj = info.get("file") or info
    uri = file_obj.get("uri")
    if not uri:
        raise RuntimeError(f"Unexpected Files API response: {json.dumps(info)[:500]}")
    return uri


def call_transcribe(api_key: str, audio_path: str, model: str) -> dict:
    """Call /v1beta/interactions with gemini-3.5-transcribe + word timestamps."""
    url = "https://generativelanguage.googleapis.com/v1beta/interactions"
    file_uri = upload_file_resumable(api_key, audio_path, mime_type="audio/wav")

    payload = {
        "model": model,
        "input": [
            {
                "type": "audio",
                "uri": file_uri,
                "mime_type": "audio/wav",
            }
        ],
        "generation_config": {
            "transcription_config": {
                "mode": {
                    "type": "verbatim",
                    "timestamp_granularities": ["word"],
                }
            }
        },
        "store": False,
    }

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
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code == 400 and ("uri" in body.lower() or "audio" in body.lower()):
            with open(audio_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            payload["input"] = [{"type": "audio", "data": b64, "mime_type": "audio/wav"}]
            req_fb = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key,
                },
                method="POST",
            )
            with urllib.request.urlopen(req_fb, timeout=180) as resp2:
                return json.loads(resp2.read().decode("utf-8"))
        raise RuntimeError(f"HTTP Error {e.code}: {body}") from e


def extract_words_from_transcribe(data: dict) -> tuple[str, list[dict]]:
    """Parse transcript text and WordInfo annotations from Interactions JSON."""
    full_text_parts: list[str] = []
    words: list[dict] = []

    steps = data.get("steps") or []
    for step in steps:
        if step.get("type") != "model_output":
            continue
        for item in step.get("content") or []:
            if item.get("type") != "text":
                continue
            txt = item.get("text") or ""
            full_text_parts.append(txt)
            for ann in item.get("annotations") or []:
                word_text = ann.get("text")
                if not word_text and ann.get("start_index") is not None and ann.get("end_index") is not None:
                    raw_b = txt.encode("utf-8")
                    word_text = raw_b[ann["start_index"] : ann["end_index"]].decode(
                        "utf-8", errors="replace"
                    )
                if not word_text or not word_text.strip():
                    continue
                if "start_offset" in ann or "end_offset" in ann:
                    start_ms = parse_google_duration_ms(ann.get("start_offset"))
                    end_ms = parse_google_duration_ms(ann.get("end_offset"))
                    words.append(
                        {
                            "text": word_text.strip(),
                            "startMs": start_ms,
                            "endMs": max(end_ms, start_ms + 60),
                        }
                    )

    return " ".join(full_text_parts).strip(), words


def reconcile_with_script(
    asr_words: list[dict], script_text: str
) -> tuple[list[dict], float, list[str]]:
    """Map exact spelling/punctuation from script onto actually spoken ASR words.

    NEVER drops spoken words or invents unspoken words — only restores clean
    punctuation/casing on 1-to-1 matched tokens and flags real mismatches.
    """
    ref_tokens = [t for t in script_text.split() if t.strip()]
    asr_norm = [norm_word(w["text"]) for w in asr_words]
    ref_norm = [norm_word(t) for t in ref_tokens]

    sm = difflib.SequenceMatcher(None, asr_norm, ref_norm)
    similarity = sm.ratio()
    reconciled = [dict(w) for w in asr_words]
    warnings: list[str] = []

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for a_idx, r_idx in zip(range(i1, i2), range(j1, j2)):
                reconciled[a_idx]["text"] = ref_tokens[r_idx]
        elif tag == "replace" and (i2 - i1) == (j2 - j1):
            for a_idx, r_idx in zip(range(i1, i2), range(j1, j2)):
                char_sim = difflib.SequenceMatcher(
                    None, asr_norm[a_idx], ref_norm[r_idx]
                ).ratio()
                if char_sim >= 0.65:
                    reconciled[a_idx]["text"] = ref_tokens[r_idx]
                else:
                    warnings.append(
                        f"Spoken '{asr_words[a_idx]['text']}' vs script '{ref_tokens[r_idx]}'"
                    )
        elif tag == "delete":
            extra = " ".join(w["text"] for w in asr_words[i1:i2])
            warnings.append(f"Extra spoken audio not in script: '{extra}'")
        elif tag == "insert":
            missing = " ".join(ref_tokens[j1:j2])
            warnings.append(f"Script words missing from audio: '{missing}'")

    return reconciled, similarity, warnings


def sanitize_timestamps(words: list[dict], duration_ms: int) -> list[dict]:
    """Ensure strictly monotonic, non-overlapping timestamps inside [0, duration_ms]."""
    out = []
    prev_end = 0
    for w in words:
        s = max(prev_end, min(int(w["startMs"]), max(0, duration_ms - 40)))
        e = max(s + 40, min(int(w["endMs"]), duration_ms))
        out.append({"text": w["text"], "startMs": s, "endMs": e})
        prev_end = e
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Transcribe WAV to exact word-level captions.json via Gemini 3.5 Transcribe."
    )
    parser.add_argument("--audio", required=True, help="Input .wav audio file.")
    parser.add_argument(
        "--script-file",
        default="",
        help="Optional reference narration script for punctuation restoration & sync verification.",
    )
    parser.add_argument("--output", required=True, help="Output captions.json path.")
    parser.add_argument(
        "--model",
        default="gemini-3.5-transcribe",
        help="Gemini transcription model (default: gemini-3.5-transcribe).",
    )
    parser.add_argument(
        "--min-similarity",
        type=float,
        default=0.82,
        help="Minimum required spoken-vs-script similarity (0..1) before failing gate (default: 0.82).",
    )
    parser.add_argument(
        "--raw-out",
        default="",
        help="Optional path to dump raw Transcribe JSON response for debugging.",
    )
    args = parser.parse_args()

    load_dotenv(".env")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set in environment or .env.", file=sys.stderr)
        return 1

    duration_ms = get_wav_duration_ms(args.audio)
    try:
        raw_resp = call_transcribe(api_key, args.audio, args.model)
    except Exception as e:
        print(f"Transcription failed: {e}", file=sys.stderr)
        return 1

    if args.raw_out:
        with open(args.raw_out, "w", encoding="utf-8") as f:
            json.dump(raw_resp, f, ensure_ascii=False, indent=2)

    transcript_text, words = extract_words_from_transcribe(raw_resp)
    if not words:
        print(
            "Error: No word-level timestamp annotations returned by Transcribe.\n"
            f"Raw snippet: {json.dumps(raw_resp)[:1000]}",
            file=sys.stderr,
        )
        return 1

    words = sanitize_timestamps(words, duration_ms)

    similarity = 1.0
    warnings: list[str] = []
    if args.script_file:
        with open(args.script_file, "r", encoding="utf-8") as f:
            script_text = f.read().strip()
        words, similarity, warnings = reconcile_with_script(words, script_text)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(words)} acoustic word timestamps -> {args.output}")
    print(f"WAV duration: {duration_ms}ms | First word: {words[0]['startMs']}ms | Last word: {words[-1]['endMs']}ms")
    print(f"Verbatim transcript: {transcript_text}")

    if args.script_file:
        print(f"Audio-vs-Script match: {similarity * 100:.1f}%")
        for warn in warnings[:8]:
            print(f"  [!] {warn}")
        if similarity < args.min_similarity:
            print(
                f"SYNC GATE FAILED: Audio transcript diverged from script "
                f"({similarity * 100:.1f}% < {args.min_similarity * 100:.1f}%). "
                "Re-generate VO or inspect script/audio mismatch before rendering!",
                file=sys.stderr,
            )
            return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
