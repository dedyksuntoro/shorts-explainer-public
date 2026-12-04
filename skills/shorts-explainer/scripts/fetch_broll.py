#!/usr/bin/env python3
"""
Real-World HD Vertical/Cinema B-Roll Video & Photo Fetcher for Shorts Explainer v5.

Supports 3 free sources (automatically uses whichever API key is set, preferring Pixabay
since Pexels paused new API keys, or falls back to key-free Wikimedia Commons):
  1. Pixabay Video API  (set PIXABAY_API_KEY in .env — free, instant key, 100 req/min!)
  2. Pexels Video API   (set PEXELS_API_KEY in .env — if you already have an existing key)
  3. Wikimedia Commons  (NO API key required — Creative Commons photos fallback)

Usage:
  python3 fetch_broll.py --query "rain drops glass night" --list
  python3 fetch_broll.py --query "rain drops glass night" --output public/broll/rain.mp4
  python3 fetch_broll.py --query "smartphone hand screen" --index 2 --output public/broll/phone.mp4
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path


def load_dotenv():
    for candidate in [Path.cwd() / ".env", Path.cwd().parent / ".env"]:
        if candidate.exists():
            for line in candidate.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def download_file(url: str, dest: Path, headers: dict | None = None):
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "ShortsExplainerStudio/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        dest.write_bytes(resp.read())


def _pick_pixabay_stream(hit: dict) -> dict | None:
    vids = hit.get("videos") or {}
    # Prefer crisp HD (~1080p/720p) without gigantic 4K downloads that slow Remotion OffthreadVideo decoding
    for tier in ("medium", "large", "small"):
        cand = vids.get(tier)
        if cand and cand.get("url") and (cand.get("width") or 0) >= 640:
            return cand
    for tier in ("large", "medium", "small", "tiny"):
        cand = vids.get(tier)
        if cand and cand.get("url"):
            return cand
    return None


def fetch_pixabay(
    query: str,
    orientation: str,
    api_key: str,
    output: Path | None,
    index: int = 0,
    list_only: bool = False,
) -> bool:
    params = urllib.parse.urlencode({
        "key": api_key,
        "q": query,
        "per_page": 20,
        "safesearch": "true",
        "video_type": "film",
    })
    url = f"https://pixabay.com/api/videos/?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "ShortsExplainerStudio/5.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    hits = data.get("hits") or []
    if not hits:
        # Retry without video_type filter (includes animation / cgi clips)
        params2 = urllib.parse.urlencode({"key": api_key, "q": query, "per_page": 20, "safesearch": "true"})
        req2 = urllib.request.Request(f"https://pixabay.com/api/videos/?{params2}", headers={"User-Agent": "ShortsExplainerStudio/5.0"})
        with urllib.request.urlopen(req2, timeout=25) as resp2:
            data = json.loads(resp2.read().decode("utf-8"))
        hits = data.get("hits") or []
    if not hits:
        return False

    ranked = []
    for hit in hits:
        stream = _pick_pixabay_stream(hit)
        if not stream:
            continue
        w = int(stream.get("width") or 0)
        h = int(stream.get("height") or 0)
        dur = int(hit.get("duration") or 0)
        is_portrait = h > w
        # Score: prefer matching orientation + >=5s duration + HD sharpness
        score = 0
        if orientation == "portrait" and is_portrait:
            score += 50
        elif orientation == "landscape" and w >= h:
            score += 50
        if 5 <= dur <= 30:
            score += 20
        elif dur >= 4:
            score += 10
        if max(w, h) >= 1280:
            score += 10
        ranked.append((score, hit, stream))

    ranked.sort(key=lambda item: item[0], reverse=True)
    if not ranked:
        return False

    if list_only:
        for idx, (score, hit, stream) in enumerate(ranked[:10]):
            w, h = stream.get("width"), stream.get("height")
            dur = hit.get("duration")
            tags = hit.get("tags", "")
            print(f"[{idx}] id={hit.get('id')} {w}x{h} {dur}s score={score} | {tags}")
        return True

    chosen_idx = min(max(0, index), len(ranked) - 1)
    _, hit, stream = ranked[chosen_idx]
    assert output is not None
    download_file(stream["url"], output)
    print(
        f"[Pixabay OK] #{chosen_idx} id={hit.get('id')} {stream.get('width')}x{stream.get('height')} "
        f"({hit.get('duration')}s) [{hit.get('tags', '')}] -> {output}"
    )
    return True


def fetch_pexels(
    query: str,
    orientation: str,
    api_key: str,
    output: Path | None,
    index: int = 0,
    list_only: bool = False,
) -> bool:
    params = urllib.parse.urlencode({"query": query, "orientation": orientation, "per_page": 10})
    url = f"https://api.pexels.com/videos/search?{params}"
    req = urllib.request.Request(url, headers={"Authorization": api_key, "User-Agent": "ShortsExplainerStudio/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    videos = data.get("videos") or []
    if not videos:
        return False
    if list_only:
        for idx, vid in enumerate(videos[:10]):
            print(f"[{idx}] id={vid.get('id')} {vid.get('width')}x{vid.get('height')} {vid.get('duration')}s | {vid.get('url')}")
        return True
    vid = videos[min(max(0, index), len(videos) - 1)]
    files = sorted(
        [f for f in vid.get("video_files", []) if f.get("file_type") == "video/mp4"],
        key=lambda f: abs((f.get("width") or 0) - 1080),
    )
    if not files:
        return False
    chosen = files[0]
    assert output is not None
    download_file(chosen["link"], output)
    print(f"[Pexels OK] Saved {chosen.get('width')}x{chosen.get('height')} -> {output}")
    return True


def fetch_wikimedia_image(query: str, output: Path) -> bool:
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": 6,
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrlimit": 5,
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": 1280,
    })
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "ShortsExplainerStudio/5.0 (educational)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    pages = (data.get("query") or {}).get("pages") or {}
    for page in pages.values():
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        dl_url = info.get("thumburl") or info.get("url")
        if dl_url and info.get("mime", "").startswith("image/"):
            download_file(dl_url, output)
            print(f"[Wikimedia OK] Saved open-license image -> {output}")
            return True
    return False


def main():
    load_dotenv()
    ap = argparse.ArgumentParser(description="Fetch real-world HD B-roll video/photos (Pixabay / Pexels / Wikimedia)")
    ap.add_argument("--query", required=True, help="Search keywords (English works best for stock libraries)")
    ap.add_argument("--orientation", default="portrait", choices=["portrait", "landscape", "square"])
    ap.add_argument("--output", help="Destination .mp4 or .jpg path (required unless --list)")
    ap.add_argument("--index", type=int, default=0, help="Candidate index to download (default: 0 = top ranked)")
    ap.add_argument("--list", action="store_true", help="List top ranked candidates without downloading")
    args = ap.parse_args()

    if not args.list and not args.output:
        ap.error("--output is required unless --list is set")

    out = Path(args.output) if args.output else None
    pixabay_key = os.environ.get("PIXABAY_API_KEY", "").strip()
    pexels_key = os.environ.get("PEXELS_API_KEY", "").strip()

    if pixabay_key:
        try:
            if fetch_pixabay(args.query, args.orientation, pixabay_key, out, args.index, args.list):
                return
        except Exception as e:
            print(f"[Pixabay warning] {e}", file=sys.stderr)

    if pexels_key:
        try:
            if fetch_pexels(args.query, args.orientation, pexels_key, out, args.index, args.list):
                return
        except Exception as e:
            print(f"[Pexels warning] {e}", file=sys.stderr)

    if out and out.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
        if fetch_wikimedia_image(args.query, out):
            return

    print(
        "No B-roll downloaded. Set PIXABAY_API_KEY (free instant key at pixabay.com/api/docs/) "
        "or PEXELS_API_KEY in .env for HD video clips.",
        file=sys.stderr,
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
