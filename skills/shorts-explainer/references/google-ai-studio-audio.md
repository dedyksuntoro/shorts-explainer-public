# Google AI Studio (Gemini Interactions API) Audio & Asset Pipeline (v2)

Official Interactions API (`/v1beta/interactions`) workflow for exact-text
voiceover, acoustic word-level captions, studio visual assets, and micro-SFX.

---

## 1. Environment Setup

Store your Google AI Studio API key in a project-local `.env` file (always
listed in `.gitignore`) or export it in your shell:

```env
GEMINI_API_KEY=your-google-ai-studio-api-key
```

All helper scripts in `scripts/` use Python 3's standard library only (zero pip
installs needed) and automatically load `.env` from the current working
directory.

---

## 2. Exact-Text Voiceover (`generate_vo.py`)

### Why We Use `/v1beta/interactions` + `speech_metadata`
Concatenating a style prompt directly onto the text input causes Gemini TTS to
**speak the style instructions aloud**, breaking audio-to-subtitle sync!
`generate_vo.py` sends style directions strictly inside a structured
`speech_metadata` annotation:

```json
{
  "model": "gemini-3.8-flash-tts",
  "input": [{
    "type": "user_input",
    "content": [{
      "type": "text",
      "text": "ONLY THE EXACT SPOKEN NARRATION",
      "annotations": [{
        "type": "speech_metadata",
        "style": "energetic, crisp Indonesian educational Shorts narrator, brisk pacing"
      }]
    }]
  }],
  "response_format": { "type": "audio" },
  "generation_config": {
    "speech_config": [{ "voice": "Kore" }]
  }
}
```

### Recommended TTS Models & Voices
- **Flagship expressive voice:** `gemini-3.8-flash-tts`
- **Fast / high-throughput:** `gemini-3.8-flash-lite-tts`
- **Voices:**
  - `Kore` — Clear, balanced, confident narrator (great default for Indonesian).
  - `Puck` — Upbeat, energetic, punchy hooks.
  - `Charon` — Calm, authoritative, documentary.
  - `Aoede` — Warm, friendly, crisp articulation.
  - `Fenrir` — Deeper, impactful hook delivery.

### Beat-by-Beat Mode (`--beats-json`) — Best for Guaranteed Scene Sync
Create a `beats.json` file:
```json
[
  {
    "id": "hook",
    "text": "Kenapa sinyal Wi-Fi langsung drop begitu masuk kamar?",
    "style": "curious, punchy hook, brisk pacing"
  },
  {
    "id": "mechanism",
    "text": "Wi-Fi itu gelombang radio yang menyebar ke segala arah.",
    "style": "clear, informative explainer tone"
  }
]
```
Run:
```bash
python3 <SKILL_DIR>/scripts/generate_vo.py \
  --beats-json beats.json \
  --output public/vo.wav \
  --timeline-out public/beats-timing.json \
  --voice Kore
```
This trims dead air on every beat, stitches them with a crisp `180ms` gap into
`public/vo.wav`, and outputs exact `startMs`, `endMs`, `startFrame`, and
`endFrame` for every scene in `public/beats-timing.json`.

*(Tip: If a beat contains symbols like `2.4 GHz` or `70%`, add a `"spokenText"`
field alongside `"text"`, e.g. `"spokenText": "dua koma empat gigahertz"`, so
pronunciation is 100% controlled while display captions stay clean!)*

---

## 3. Acoustic Word-Level Timestamps (`align_captions.py`)

Uses Google's dedicated speech-to-text model **`gemini-3.5-transcribe`** with
`mode: { type: "verbatim", timestamp_granularities: ["word"] }`, which returns
native `WordInfo` acoustic timestamps (`start_offset`, `end_offset`) instead of
LLM-guessed numbers!

```bash
python3 <SKILL_DIR>/scripts/align_captions.py \
  --audio public/vo.wav \
  --script-file script.txt \
  --output public/captions.json
```

### Built-In Sync Verification Gate
- Restores punctuation/capitalization from `--script-file` ONLY on matched
  spoken words (never hides spoken words or fabricates unspoken ones).
- Clamps timestamps monotonically inside `[0, wavDurationMs]`.
- Prints the verbatim ASR transcript and `Audio-vs-Script match: XX.X%`.
- **Exits with code `2` if similarity drops below `82%`**, preventing out-of-sync
  renders from ever shipping!

---

## 4. High-Detail Visual Assets (`generate_asset.py`) & Micro-SFX (`generate_sfx.py`)

Generate detailed 3D/clay/editorial studio hero illustrations via **Nano Banana
2.1 (`gemini-nano-banana-2.1`)**:

```bash
python3 <SKILL_DIR>/scripts/generate_asset.py \
  --prompt "Isometric studio 3D cutaway of a thick reinforced concrete wall showing gray cement texture and copper steel rebar mesh inside, bright studio daylight, clean isolated white background, no text" \
  --aspect-ratio 1:1 \
  --size 1K \
  --output public/assets/concrete-wall.png
```

Generate royalty-free UI micro-SFX (`pop.wav`, `whoosh.wav`, `alert.wav`,
`success.wav`) and instrumental BGM via **Lyria 3.5 (`lyria-3.5`)**:

```bash
python3 <SKILL_DIR>/scripts/generate_sfx.py \
  --out-dir public/sfx
python3 <SKILL_DIR>/scripts/generate_bgm.py \
  --prompt "Clean upbeat tech-explainer instrumental background music, no vocals, 112 BPM" \
  --output public/bgm.mp3
```

In Remotion, duck BGM under narration (`0.11–0.13`) and swell smoothly during the
non-VO Brand Outro (`0.24–0.30`) with a clean 1-second fade-out at the end.

---

## 5. Broadcast Audio Mastering & Procedural SFX (`master_audio.py`)

For cinema-grade sound design, create a frame-accurate JSON cue sheet
(`audio-cues.json`) locked to your camera cuts, kicks, and punchline words:

```json
[
  { "frame": 18, "sfx": "whoosh", "gainDb": -5.0, "pan": -0.3 },
  { "frame": 36, "sfx": "kick", "gainDb": -3.0 },
  { "frame": 97, "sfx": "flash", "gainDb": -2.5 },
  { "frame": 360, "sfx": "gavel", "gainDb": -4.0, "pan": 0.2 }
]
```

Supported procedural SFX types: `whoosh`, `kick`, `flash`, `gavel`, `bell`,
`clink`, `cyber_beep`, `kaching`, `pop`, `alert`, `success`, `riser`.

Then mix VO + auto-ducked BGM + stereo SFX and normalize to broadcast
**-15.0 LUFS** (`True Peak <= -1.2 dBTP`):

```bash
python3 <SKILL_DIR>/scripts/master_audio.py \
  --voice public/vo.wav \
  --bgm public/bgm.wav \
  --cues audio-cues.json \
  --outro-pad 4.33 \
  --output public/master-mix.wav
```

Uses `scripts/audio_dsp/dsp.py` (BS.1770-4) when `scipy` is installed, and
automatically falls back to FFmpeg `loudnorm=I=-15:TP=-1.2:LRA=7` + pure-NumPy
synthesis when `scipy` is not installed.

---

## 6. Manual Web Fallback (No API Key)

If the user prefers using the web UI (`aistudio.google.com`) without an API key:
1. Generate speech in **Google AI Studio → Generate Speech**, download `.wav`,
   and save to `public/vo.wav`.
2. If `GEMINI_API_KEY` is unavailable for `align_captions.py`, run local Whisper
   (`faster-whisper` / `whisper-timestamped`) or verify segment timings manually
   against `ffprobe` duration before rendering.
