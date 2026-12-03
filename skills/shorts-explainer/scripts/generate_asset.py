#!/usr/bin/env python3
"""Generate detailed high-resolution visual assets via Gemini Nano Banana 2.1.

Calls /v1beta/interactions with `gemini-nano-banana-2.1` to generate crisp
3D-style illustrations, studio props, or custom scene textures so Shorts visuals
look detailed and cohesive rather than bare primitive boxes.

Zero external dependencies (Python 3 standard library only).
Reads GEMINI_API_KEY from environment or local .env file.
"""

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request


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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate studio visual assets via Gemini Nano Banana 2.1."
    )
    parser.add_argument("--prompt", required=True, help="Detailed visual generation prompt.")
    parser.add_argument("--output", required=True, help="Output image path (.png or .jpg).")
    parser.add_argument(
        "--model",
        default="gemini-nano-banana-2.1",
        help="Gemini image model (default: gemini-nano-banana-2.1).",
    )
    parser.add_argument(
        "--aspect-ratio",
        default="1:1",
        help="Aspect ratio: 1:1, 9:16, 4:5, 3:4, 16:9, etc. (default: 1:1).",
    )
    parser.add_argument(
        "--size",
        default="1K",
        choices=["1K", "2K", "4K"],
        help="Output image resolution tier (default: 1K).",
    )
    args = parser.parse_args()

    load_dotenv(".env")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set in environment or .env.", file=sys.stderr)
        return 1

    url = "https://generativelanguage.googleapis.com/v1beta/interactions"
    payload = {
        "model": args.model,
        "input": args.prompt,
        "response_format": {
            "type": "image",
            "aspect_ratio": args.aspect_ratio,
            "image_size": args.size,
        },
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

    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP Error {e.code}: {body}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Request failed: {e}", file=sys.stderr)
        return 1

    img_bytes = None
    mime_type = "image/png"
    for step in reversed(data.get("steps") or []):
        if step.get("type") == "model_output":
            for item in reversed(step.get("content") or []):
                if item.get("type") == "image" and item.get("data"):
                    img_bytes = base64.b64decode(item["data"])
                    mime_type = item.get("mime_type", mime_type)
                    break
        if img_bytes:
            break

    if not img_bytes:
        print(
            f"Error: No image returned in response: {json.dumps(data)[:800]}",
            file=sys.stderr,
        )
        return 1

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "wb") as f:
        f.write(img_bytes)

    print(f"Saved asset: {args.output} ({mime_type}, {len(img_bytes) // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
