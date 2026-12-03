---
name: shorts-explainer
description: >-
  Creates vertical 9:16 educational explainer videos (YouTube Shorts, Reels,
  TikTok) programmatically using Remotion (React + Three.js/SVG motion graphics)
  with Google AI Studio (Gemini API) voiceover, acoustic word-level kinetic
  subtitles, and high-detail visual storytelling. Use this skill when the user
  says "start shorts", "mulai shorts", or asks to create an educational Short,
  animated explainer video, motion-graphics vertical video, or video template
  similar to visual explainer channels.
---

# Shorts Explainer Video Skill (Public Edition)

Build repeatable, studio-grade 9:16 vertical educational explainer videos
(`1080×1920`, `30fps`, ~35–55s) using **Remotion** (React + SVG/2.5D/Three.js +
visual assets) and **Google AI Studio (Gemini Interactions API)** for exact-text
voiceover (`gemini-3.8-flash-lite-tts` / `gemini-3.8-flash-tts`) and real
acoustic word-level timestamps (`gemini-3.5-transcribe`).

> **Portable Path Convention:** Whenever commands below reference `<SKILL_DIR>`,
> resolve `<SKILL_DIR>` to the directory containing this `SKILL.md` file (e.g.,
> via relative links `[scripts/generate_vo.py](./scripts/generate_vo.py)`).

## Core Quality Guarantees (Non-Negotiable)

1. **100% Audio ↔ Caption ↔ Visual Sync:**
   - NEVER prepend speaking style instructions into TTS narration text (that
     makes TTS read the instructions aloud). Always pass style via structured
     `speech_metadata` annotations using [scripts/generate_vo.py](./scripts/generate_vo.py).
   - NEVER ask a general text LLM to guess millisecond word timestamps over long
     audio. Always use [scripts/align_captions.py](./scripts/align_captions.py)
     (`gemini-3.5-transcribe` with native `timestamp_granularities: ["word"]`)
     and pass its strict Audio-vs-Script Verification Gate before rendering.
2. **Crystal-Clear, Detailed Visual Storytelling (Understandable on Mute):**
   - Ban muddy dark-on-dark primitive boxes and low-resolution blurry 3D
     canvases.
   - Every visual beat MUST have high figure-ground contrast, rich surface
     detail (multi-part SVG anatomy, generated 3D/studio hero assets, or
     textured studio-lit models at native resolution), distinct camera/layout
     composition per beat, and physically accurate animations (waves/rays must
     visibly bounce, scatter, or attenuate at barriers—never clip blindly
     through solid walls).
3. **Mandatory Per-Beat Visual QA Gate:**
   - Render and visually inspect at least **1 still frame per beat (5–9 PNGs)**
     before running the final MP4 render.

---

## Workflow Overview

0. **Interactive Kickoff & Environment Pre-Flight (`start` / `mulai`)** — Verify
   the 3 prerequisites (Node.js, Python 3 + FFmpeg, `GEMINI_API_KEY`) and gather
   missing creative & brand inputs before writing any code.
1. **Beat-by-Beat Storyboard & Script** — Lock exact spoken script, distinct
   visual mechanism per beat, and camera/layout variety.
2. **Voiceover, Acoustic Word Timestamps, BGM & SFX** — Generate VO via
   `speech_metadata` (including `--single-call` multi-speaker mode), verify
   transcript + acoustic word timestamps via `gemini-3.5-transcribe`, and
   generate UI micro-SFX + background music.
3. **High-Detail Visual Assets & Remotion Assembly** — Generate optional hero
   assets, build detailed beat components, sync every `<Sequence>` to exact
   word/beat frames, and wire single-word-highlight `KineticSubtitles`.
4. **Per-Beat Visual QA & Final Render** — Inspect every beat's still frame
   against the 6-point clarity rubric, fix defects, then render `1080×1920` MP4.

---

## Phase 0: Interactive Kickoff & Prerequisite Check (`start` / `mulai`)

Whenever the user triggers this skill with a short prompt (e.g., `mulai shorts`,
`start shorts`, `buat video shorts`) or starts their first project:

1. **Do NOT scaffold code or guess the topic yet.**
2. **Silently verify the 3 user prerequisites** (never print secret values):
   - **Prasyarat 1 — Node.js (`>= 18`):** Check `node -v` and `npx -v`.
   - **Prasyarat 2 — Python 3 (`>= 3.10`) & FFmpeg:** Check `python3 --version`,
     `ffmpeg -version`, and `ffprobe -version`.
   - **Prasyarat 3 — `GEMINI_API_KEY`:** Check whether `GEMINI_API_KEY` is set
     in the shell environment OR in a local `.env` file (never echo the key).
   - **Brand Outro Config:** Read [resources/brand-config.json](./resources/brand-config.json)
     to check if the user already configured `"enabled": true` with their own
     channel name, logo, and social links.
3. Reply in the user's language:
   - Report briefly which of the **3 prerequisites** are ready vs missing (if
     any is missing, give the exact 1-line install command or offer to create
     `.env` + `.gitignore` so they can paste `GEMINI_API_KEY`).
   - Ask only for missing creative inputs:
     - **Ide / Topik Video:** Tentang apa? (Atau tempel naskah mentah + referensi.)
     - **Tema Visual:**
       1. *Story Karakter Kartun 2.5D* (karakter ekspresif di ruangan 3D/2.5D +
          dialog *multi-speaker* + *lip-flap* otomatis + multi-angle camera rig
          — lihat [references/character-story-mode.md](./references/character-story-mode.md))
       2. *Isometric Desk / Anatomy* (meja terang studio 2.5D/3D + aset detail +
          callout kuning)
       3. *Studio Editorial* (kontras tinggi, diagram cutaway & split-screen presisi)
       4. *Clean Infographic* (latar terang bersih + ilustrasi vektor berlapis)
       5. *3D Studio Stage* (Three.js studio-lit bertekstur + hybrid SVG cutaway)
     - **Audio Narasi (Google AI Studio):**
       - Otomatis via `GEMINI_API_KEY` (rekomendasi).
       - Manual: pakai file `.wav` dari web Google AI Studio / rekaman sendiri.
       - Tanpa audio dulu (visual + subtitle saja).
     - **Branding / Watermark & Outro (opsional):**
       - Jika [resources/brand-config.json](./resources/brand-config.json) sudah
         diaktifkan (`"enabled": true`), konfirmasi apakah tetap memakai preset
         tersebut.
       - Jika belum (`"enabled": false`), tanyakan apakah user ingin mengisi
         **Nama Brand/Channel, file Logo (opsional), Website / Sosmed / Kontak**
         sekarang (bisa disimpan otomatis ke `brand-config.json`), atau cukup
         pakai **Kartu Ajakan Komentar (CTA) Generik** tanpa info kontak.
     - **Bahasa & Target Durasi (opsional):** Default mengikuti bahasa user, ~40–52s.
4. Once confirmed, briefly summarize the beat plan and start **Phase 1**.

---

## Phase 1: Beat-by-Beat Storyboard & Narration Script

Draft a 5-beat (or 6-beat) storyboard (~95–135 words, 38–54 seconds) where
**every beat has a distinct camera framing and unmistakable visual action**:

| Beat | Timing | Visual Shot / Composition | Purpose |
| :--- | :--- | :--- | :--- |
| **1. Hook** | 0–5s | Dramatic problem showcase (wide → snap-zoom or side-by-side contrast) | Instant curiosity + visual tension |
| **2. Mechanism** | 5–13s | Reverse OTS close-up or top-down/isometric cutaway | Establish baseline rules/physics |
| **3. Proof / Cutaway** | 13–25s | Macro dolly-in + animated technical diagram/gauge | Show *why* with hard visual proof |
| **4. Deep-Dive Contrast** | 25–36s | **Vertical Split-Screen (Top vs Bottom)** A vs B comparison | Crystal-clear contrast (myth vs fact, case 1 vs case 2) |
| **5. Summary + Comment CTA** | 34–45s | Actionable takeaway + spoken & visual Comment CTA (`💬 Tulis Ide di Komentar!`) | Memorable takeaway + engagement trigger |
| **6. Brand Outro / CTA End-Card** | Last 4s | Custom user logo + contact cards (from [references/brand-outro.md](./references/brand-outro.md)) OR clean Comment CTA End-Card | Channel identity & viewer engagement |

### Script Hygiene Rules for Exact VO ↔ Subtitle Sync
- Write clean, natural spoken sentences (`beats.json` or `script.txt`).
- Avoid ambiguous raw abbreviations that TTS may pronounce differently from how
  they appear (or provide both `text` for display and `spokenText` for TTS in
  `beats.json`).

---

## Phase 2: Voiceover, Acoustic Word Timestamps, SFX & BGM

Read [references/google-ai-studio-audio.md](./references/google-ai-studio-audio.md)
for full API details, voice options, Free Tier quota tips, and manual fallback.

### Step 2.1 — Generate Exact-Text Voiceover (`scripts/generate_vo.py`)

Uses `/v1beta/interactions` + `speech_metadata` annotations so the style prompt
is **NEVER** spoken aloud.

**Option A — 1-Call Native Multi-Speaker Mode (Recommended for 2-character stories & Free Tier quota):**
```bash
python3 <SKILL_DIR>/scripts/generate_vo.py \
  --beats-json beats.json \
  --single-call \
  --output public/vo.wav \
  --mouth-out public/mouth-energy.json \
  --script-out script.txt
```

**Option B — Beat-by-Beat Mode (0ms deterministic scene boundaries):**
```bash
python3 <SKILL_DIR>/scripts/generate_vo.py \
  --beats-json beats.json \
  --output public/vo.wav \
  --timeline-out public/beats-timing.json \
  --mouth-out public/mouth-energy.json \
  --voice Kore \
  --style "energetic, crisp, friendly educational YouTube Shorts narrator, brisk natural pacing"
```

**Option C — Single-Pass Narrator Mode:**
```bash
python3 <SKILL_DIR>/scripts/generate_vo.py \
  --text-file script.txt \
  --output public/vo.wav \
  --voice Kore \
  --style "energetic, crisp, friendly educational YouTube Shorts narrator, brisk natural pacing"
```

### Step 2.2 — Acoustic Word Timestamps & Mandatory Sync Gate (`scripts/align_captions.py`)

```bash
python3 <SKILL_DIR>/scripts/align_captions.py \
  --audio public/vo.wav \
  --script-file script.txt \
  --output public/captions.json
```

**Mandatory Sync Gate Checks (verify terminal output before Phase 3):**
- Exit code MUST be `0` (Audio-vs-Script match `>= 82%`, ideally `>= 90%`).
- `First word` starts promptly (`< 1000ms`, zero leaked style prompt).
- `Last word <= WAV duration`.
- Read the printed `Verbatim transcript:` line to confirm what the narrator
  actually spoke matches the intended meaning. If TTS misread or skipped a
  crucial word, adjust the script and regenerate `vo.wav`.

### Step 2.3 — Generate Micro-SFX & Background Music (`scripts/generate_sfx.py` & `scripts/generate_bgm.py`)

```bash
python3 <SKILL_DIR>/scripts/generate_sfx.py \
  --out-dir public/sfx
python3 <SKILL_DIR>/scripts/generate_bgm.py \
  --output public/bgm.wav
```
Creates UI micro-SFX (`pop.wav`, `whoosh.wav`, `alert.wav`, `success.wav`) and
an instrumental background music track via **Lyria 3.5** (with automatic lush
stereo procedural synth fallback on Free Tier). Always duck BGM smoothly under
voiceover (`volume ~ 0.11–0.13`), swell gently during the closing Outro
(`volume ~ 0.24–0.30`), and fade out smoothly at the end.

---

## Phase 3: High-Detail Visual Assets & Remotion Assembly

Read [references/visual-components.md](./references/visual-components.md) and
[references/brand-outro.md](./references/brand-outro.md) for complete component
recipes, lighting/contrast rules, and customizable outro patterns.

### Optional Hero Asset Generation (`scripts/generate_asset.py`)
When a topic benefits from rich hero illustrations, isometric tabletop props, or
3D room backdrops:

```bash
python3 <SKILL_DIR>/scripts/generate_asset.py \
  --prompt "Clean isometric 3D clay-style studio illustration of a modern white dual-band Wi-Fi router on a warm light oak desk, soft daylight shadows, crisp product anatomy style, no text" \
  --aspect-ratio 1:1 \
  --size 1K \
  --output public/assets/router.png
```
*(If the user's Gemini API key is on Free Tier where image models return 429,
use the agent's built-in image generator tool or layered high-detail SVG.)*

### Mandatory Visual Craft Standards
1. **High Figure-Ground Contrast:** Every hero subject must pop clearly off its
   backdrop (bright studio lighting, warm wood/light surface, or illuminated
   matte-ceramic objects with contact shadows and rim strokes—NEVER dark boxes on
   dark floors).
2. **Full Native Resolution:** Render at full crisp `1080×1920` resolution
   (prefer layered 2.5D/SVG + 3D backdrop plates for ultra-fast, razor-sharp
   rendering).
3. **Physics & Visual Detail:**
   - Show internal anatomy/cutaways, surface-locked HUD overlays, and labeled
     parts.
   - Animate real physical behavior (waves reflecting, data packets bypassing
     cache, progress bars interrupting, etc.).
4. **Beat-to-Beat Layout Variety:** Change framing/composition between beats
   (Wide Establishing → Reverse OTS Close-Up → Macro Dolly-In → Technical Lab →
   Vertical Top/Bottom Split Compare → Pull-Back Finale + CTA).
5. **Strict Safe Zones (`1080 × 1920`):**
   - Top `>= 165px`, Bottom `>= 365px`, Right `>= 155px`, Left `>= 60px`.
6. **Exact Single-Word Highlight Subtitles:**
   - Chunk `captions.json` cleanly at sentence punctuation and max 3–4 words
     (`<= 25` chars) so captions stay **1–2 crisp balanced lines**.
   - Highlight ONLY the single active word (`currentMs >= w.startMs && currentMs < w.endMs`)
     with zero overlapping highlight bleed onto neighboring words.

---

## Phase 4: Mandatory Per-Beat Visual QA & Final Render

Before rendering the full video, render **at least 1 still frame for EVERY
beat** (minimum 5–9 stills):

```bash
npx remotion still MainShort out/qa-beat1-hook.png --frame=<beat1_mid>
npx remotion still MainShort out/qa-beat2-mech.png --frame=<beat2_mid>
npx remotion still MainShort out/qa-beat3-proof.png --frame=<beat3_mid>
npx remotion still MainShort out/qa-beat4-compare.png --frame=<beat4_mid>
npx remotion still MainShort out/qa-beat5-summary.png --frame=<beat5_mid>
npx remotion still MainShort out/qa-beat6-outro.png --frame=<outro_mid>
```

Inspect **EVERY** PNG using `read_file` and score against the **6-Point Visual
Clarity & Detail Rubric**:
1. **1-Second Clarity (on Mute):** Does the frame immediately explain the beat's
   concept without sound?
2. **Detail & Contrast:** Are objects brightly lit, sharply detailed, and
   clearly separated from the background (and is any circular watermark logo
   backed by a contrasting fill so transparent cut-out marks stay crisp)?
3. **Physical Accuracy:** Do waves, arrows, meters, USB/device props, and
   barriers align accurately with zero awkward clipping or black frame edges?
4. **Pointer Precision:** Does every `CalloutPin` anchor dot touch its exact
   target feature without obscuring text?
5. **Subtitle Polish:** Short chunk, single yellow-highlighted spoken word, high
   contrast, inside safe zones, matching the beat's narration.
6. **Zero Overlap:** No collision between titles, stamps, callouts, watermark,
   cards, and subtitles.

If ANY still fails a point, fix the component and re-check that still BEFORE
rendering the final MP4:

```bash
npx remotion render MainShort out/final-short.mp4 --codec=h264 --crf=18 --pixel-format=yuv420p --concurrency=100%
```

Finally, verify video (`1080x1920`, `30fps`, `h264`) and audio (`aac`, stereo)
streams with `ffprobe`.
