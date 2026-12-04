---
name: shorts-explainer
description: >-
  Creates vertical 9:16 educational explainer videos (YouTube Shorts, Reels,
  TikTok) programmatically using Remotion with 3 visual modes: Photorealistic
  Cinema + Vox/Apple Studio HUD (DSLR/Octane-3D plates & HD B-roll + frosted
  glassmorphism), Procedural 2D-in-3D Three.js Cartoon Engine, or Fast 2.5D
  Story/Infographic. Includes Google AI Studio (Gemini API) multi-speaker
  voiceover, acoustic word-level kinetic subtitles, procedural SFX broadcast
  mastering (-15 LUFS), automated frame QA, and customizable brand outros. Use
  this skill when the user says "start shorts", "mulai shorts", or asks to
  create a realistic educational Short, animated explainer video, or vertical
  documentary clip.
---

# Shorts Explainer Video Skill (v5 — Public Edition)

Build repeatable, broadcast-grade 9:16 vertical educational explainer videos
(`1080×1920` or optional 2K `1440×2560`, `30fps`, ~35–70s) using **Remotion**
with **three production-proven visual engines** + **Google AI Studio (Gemini
Interactions API)** + **Broadcast Audio Mastering (`-15.0 LUFS`)** +
**Automated Frame-by-Frame QA (`short_qa.py`)**.

> **Portable Path Convention:** Whenever commands below reference `<SKILL_DIR>`,
> resolve `<SKILL_DIR>` to the directory containing this `SKILL.md` file (e.g.,
> via relative links `[scripts/generate_vo.py](./scripts/generate_vo.py)`).

---

## Core Quality Guarantees (Non-Negotiable)

1. **100% Audio ↔ Caption ↔ Visual Sync:**
   - NEVER prepend speaking style instructions into TTS narration text (that
     makes TTS read the instructions aloud). Always pass style via structured
     `speech_metadata` annotations using [scripts/generate_vo.py](./scripts/generate_vo.py).
   - NEVER ask a general text LLM to guess millisecond word timestamps over long
     audio. Always use [scripts/align_captions.py](./scripts/align_captions.py)
     (`gemini-3.5-transcribe` with native `timestamp_granularities: ["word"]`)
     and pass its strict Audio-vs-Script Verification Gate before rendering.
2. **4 Golden Rules of Visual Craft (Understandable on Mute):**
   - **Realism & Grounding:** For real-world/tech topics, prefer **Mode 1
     (Photorealistic Cinema)** — real DSLR macro/Octane-3D plates or HD B-roll
     with optical depth-of-field and surface-locked HUD reticles. For stylized
     cartoons, keep grounded contact shadows and zero floating primitives.
   - **Motivated Lighting & Contrast:** High figure-ground contrast driven by
     natural optics (golden hour, studio key lights, OLED glow, bokeh scrims) —
     ban flat plastic blocks or muddy dark-on-dark cards.
   - **Zero Text Baked Into Generated Plates:** Keep all AI-generated plates
     100% clean photography / 3D renders (`no text, no watermark`); render every
     title, telemetry reticle, and caption via Remotion React (`GlassCard`,
     `TouchReticleHUD`, `DualCaptionOverlay`).
   - **Dynamic Multi-Angle Camera:** Zero static holds (`>= 12f` frozen spans
     fail QA). Every shot uses continuous exponential Ken Burns dolly +
     micro-breathing (`CinemaShot`), rack-focus entry blur, optical light-leak
     flashes (`CinemaLightFlash`), or 3D camera glides.
3. **Mandatory Per-Beat Visual QA & Automated Final QA Gate:**
   - Visually inspect **at least 1 still frame per beat (5–9 PNG/JPGs)** via
     `read_file` BEFORE rendering the full video.
   - Run [scripts/short_qa.py](./scripts/short_qa.py) on the final rendered MP4
     to verify zero unexpected black/white/frozen/pop frames and broadcast
     loudness (`-14` to `-16 LUFS`).

---

## Choose Your Visual Engine Mode

| Mode | Best For | Key Modules |
| :--- | :--- | :--- |
| **1. Photorealistic Cinema + Vox/Apple Studio HUD** *(Real Motion Hybrid)* | Realistic Apple-Keynote / Veritasium / MKBHD vertical explainers combining DSLR macro & Octane-3D cutaway plates (`image-generator`) and real HD B-roll (`fetch_broll.py` — Pixabay/Pexels) with frosted glassmorphism `GlassCard`s, precision `TouchReticleHUD` trackers, exponential Ken Burns dolly, rack-focus blur, and optical light-leak flashes | [references/cinema-photoreal-mode.md](./references/cinema-photoreal-mode.md), [templates/cinema/CinemaPrimitives.tsx](./templates/cinema/CinemaPrimitives.tsx), [scripts/fetch_broll.py](./scripts/fetch_broll.py) |
| **2. Cinema 2D-in-3D Procedural Engine** *(Stylized 3D Cartoon)* | Stylized cartoon stories inside procedural Three.js 3D sets with black ink outlines, thin-lens DOF, lit 2.5D character billboards, and 3D camera choreography | [references/engine-2d-in-3d.md](./references/engine-2d-in-3d.md) & [templates/engine3d/](./templates/engine3d/) |
| **3. Fast 2.5D Story / Studio Explainer** *(Funny Cartoon Dialogue)* | Expressive 2D stickman-hybrid characters with audio-reactive lip-flap over stylized Pixar-3D room backdrops, multi-angle cartoon camera rig, animated cutaways, and split-screen comparisons | [references/character-story-mode.md](./references/character-story-mode.md) & [references/visual-components.md](./references/visual-components.md) |
| **4. Blender 4.2 3D X-Ray Product Anatomy** *(Flagship Engineering Cutaway)* | High-trust consumer-physics & product-anatomy explainers combining headless **Blender 4.2 LTS PBR 3D X-Ray mechanical animations (`bpy`)** with white-cream editorial stacked bar charts (`EditorialDataCard`), yellow technical callouts (`AnatomyCallout`), and 2-line stacked yellow subtitles (`StackedYellowCaptions`). **Always write 100% original brand copywriting & taglines — never imitate catchphrases from reference channels!** | [references/bedah-produk-3d-mode.md](./references/bedah-produk-3d-mode.md) & [templates/bedah/BedahProdukUI.tsx](./templates/bedah/BedahProdukUI.tsx) |

---

## Workflow Overview

0. **Interactive Kickoff & Prerequisite Check (`start` / `mulai`)** — Verify
   the 3 prerequisites (Node.js, Python 3 + FFmpeg, `GEMINI_API_KEY`) and gather
   missing creative & brand inputs before writing code.
1. **Beat-by-Beat Storyboard & Script** — Lock exact spoken script, distinct
   multi-angle visual beats, and Comment CTA.
2. **Voiceover, Acoustic Word Timestamps & Studio Audio Mastering** — Generate
   VO (`--single-call` multi-speaker or beat mode), sync word timestamps via
   `gemini-3.5-transcribe`, synthesize procedural SFX + auto-ducked BGM, and
   master to **-15.0 LUFS (`<= -1.2 dBTP`)** via `scripts/master_audio.py`.
3. **Visual Assembly** — Generate/fetch clean 9:16 photorealistic cinema plates
   / HD B-roll (Mode 1) OR build 3D/2.5D scenes (Mode 2/3), sync `<Sequence>`
   beats to exact word frames, and wire chosen caption style (`comic-stroke` or
   `kinetic-chip`).
4. **Visual Stills QA, Final Render & Automated `short_qa.py` Audit** — Inspect
   every beat still via `read_file`, render final MP4 (`1080×1920` or 2K
   `1440×2560`), and verify via `short_qa.py` + `ffprobe`.

---

## Phase 0: Interactive Kickoff & Prerequisite Check (`start` / `mulai`)

Whenever the user triggers this skill with a short prompt (e.g., `mulai shorts`,
`start shorts`, `buat video shorts`) or starts their first project:

1. **Do NOT scaffold code or guess the topic yet.**
2. **Silently verify the 3 user prerequisites** (never print secret values):
   - **Prasyarat 1 — Node.js (`>= 18`):** Check `node -v` and `npx -v`.
   - **Prasyarat 2 — Python 3 (`>= 3.10`, `numpy`, `Pillow`) & FFmpeg:** Check
     `python3 --version`, `ffmpeg -version`, and `ffprobe -version`.
   - **Prasyarat 3 — `GEMINI_API_KEY`:** Check whether `GEMINI_API_KEY` (and
     optional `PEXELS_API_KEY` / `PIXABAY_API_KEY` for HD stock B-roll) is set
     in the shell environment OR in a local `.env` file (never echo keys).
   - **Brand Outro Config:** Read [resources/brand-config.json](./resources/brand-config.json)
     to check if the user already configured `"enabled": true` with their own
     channel name, logo, and social links.
3. Reply in the user's language:
   - Report briefly which of the **3 prerequisites** are ready vs missing (if
     any is missing, give the exact 1-line install command or offer to create
     `.env` + `.gitignore` so they can paste `GEMINI_API_KEY`).
   - Ask only for missing creative inputs:
     - **Ide / Topik Video:** Tentang apa? (Atau tempel naskah mentah + referensi.)
     - **Mode Visual:**
       1. *Photorealistic Cinema + Vox/Apple Studio HUD (Rekomendasi Paling Real!)* —
          visual foto DSLR makro / render Octane 3D sinematik + B-roll HD nyata
          (`fetch_broll.py`) + gerak kamera *exponential Ken Burns* + *rack-focus*
          + *light-leak flash* + kartu kaca buram (*frosted glassmorphism HUD*) &
          reticle presisi ([references/cinema-photoreal-mode.md](./references/cinema-photoreal-mode.md))
       2. *Cinema 2D-in-3D (Three.js Prosedural)* — dunia kartun 3D prosedural +
          *ink outline shader* + *Depth of Field* + karakter 2.5D *lit billboard*
          ([references/engine-2d-in-3d.md](./references/engine-2d-in-3d.md))
       3. *Story Karakter 2.5D Cepat / Infografis* — karakter 2D *stickman-hybrid*
          di ruangan 3D *backdrop* + *lip-flap* otomatis ([references/character-story-mode.md](./references/character-story-mode.md))
     - **Gaya Subtitle:**
       - *Comic Pop Stroke* (`Poppins 900` putih murni + outline hitam `7px`,
         micro-pop `1.12×`, tanpa kotak hitam — mendukung ekspor *Transparent WebM*
         & *Green Screen MP4*), ATAU
       - *Kinetic Yellow Chip* (pil gelap dengan sorotan kuning 1 kata aktif).
     - **Audio Narasi (Google AI Studio):** Otomatis via `GEMINI_API_KEY`, manual
       `.wav`/`.mp3`, atau tanpa audio dulu.
     - **Branding / Watermark & Outro (opsional):**
       - Jika [resources/brand-config.json](./resources/brand-config.json) sudah
         diaktifkan (`"enabled": true`), konfirmasi apakah tetap memakai preset
         tersebut.
       - Jika belum (`"enabled": false`), tanyakan apakah user ingin mengisi
         **Nama Brand/Channel, file Logo (opsional), Website / Sosmed / Kontak**
         sekarang (bisa disimpan otomatis ke `brand-config.json`), atau cukup
         pakai **Kartu Ajakan Komentar (CTA) Generik** tanpa info kontak.
     - **Bahasa, Resolusi & Target Durasi (opsional):** Default mengikuti bahasa
       user, `1080×1920` (atau 2K `1440×2560`), ~40–60s.
4. Once confirmed, briefly summarize the beat plan and start **Phase 1**.

---

## Phase 1: Beat-by-Beat Storyboard & Narration Script

Draft a 5–7 beat storyboard (~95–155 words, 38–65 seconds) where **every beat
uses a contrasting cinematic shot** (*Macro Detail ↔ Product Reveal ↔ Octane-3D
Cutaway ↔ Extreme Zoom ↔ Night Moody B-Roll ↔ Golden-Hour Commercial Finale*):

| Beat | Timing | Visual Shot / Composition | Purpose |
| :--- | :--- | :--- | :--- |
| **1. Hook** | 0–5s | Real-world paradox macro shot + red/amber reticle HUD → optical flash pivot | Instant curiosity + visual tension |
| **2. Contrast / Proof** | 5–10s | Surprising physical reveal shot + emerald reticle HUD | Visual payoff readable on mute |
| **3. Science Cutaway** | 10–19s | Octane-3D cross-section macro + animated scan sweep & telemetry HUD | Explain invisible physics/tech |
| **4. Deep-Dive A vs B** | 19–29s | Contrasting macro zoom vs live conductor/action plate | Crystal-clear cause & effect |
| **5. Real-World Twist** | 29–37s | Moody night/real-life consequence shot + live coordinate pings | Relatable everyday aha-moment |
| **6. Takeaway + Comment CTA** | 37–48s | Warm golden-hour studio desk + actionable tip card → Comment CTA card | Memorable payoff + viewer comments |
| **7. Brand Outro / CTA End-Card** | Last 4s | Custom user logo + contact cards ([references/brand-outro.md](./references/brand-outro.md)) OR clean Comment CTA End-Card | Channel identity & viewer engagement |

---

## Phase 2: Voiceover, Acoustic Sync & Studio Audio Mastering (`-15 LUFS`)

Read [references/google-ai-studio-audio.md](./references/google-ai-studio-audio.md)
for full API details, voice options, and Free Tier quota optimization.

### Step 2.1 — Generate Exact-Text Voiceover (`scripts/generate_vo.py`)
**1-Call Native Multi-Speaker (Best for 2-character stories & Free Tier):**
```bash
python3 <SKILL_DIR>/scripts/generate_vo.py \
  --beats-json beats.json \
  --single-call \
  --output public/vo.wav \
  --mouth-out public/mouth-energy.json \
  --script-out script.txt
```
*(Or use beat-by-beat `--timeline-out public/beats-timing.json` or single-pass `--text-file script.txt`.)*

### Step 2.2 — Acoustic Word Timestamps & Mandatory Sync Gate (`scripts/align_captions.py`)
```bash
python3 <SKILL_DIR>/scripts/align_captions.py \
  --audio public/vo.wav \
  --script-file script.txt \
  --output public/captions.json
```
Verify exit code `0` (`>= 82%` match), `First word < 1000ms`, `Last word <= WAV
duration`, and check printed `Verbatim transcript:`.

### Step 2.3 — BGM, Procedural SFX & Broadcast Mastering (`scripts/master_audio.py`)
Generate BGM (`generate_bgm.py`), write frame-accurate SFX cues (`audio-cues.json`
with `whoosh`, `kick`, `flash`, `gavel`, `bell`, `clink`, `cyber_beep`,
`kaching`, `pop`, `alert`, `success`, `riser`), and master VO + auto-ducked BGM
+ stereo SFX to **-15.0 LUFS (`<= -1.2 dBTP`)**:
```bash
python3 <SKILL_DIR>/scripts/generate_bgm.py --output public/bgm.wav
python3 <SKILL_DIR>/scripts/master_audio.py \
  --voice public/vo.wav \
  --bgm public/bgm.wav \
  --cues audio-cues.json \
  --outro-pad 4.33 \
  --output public/master-mix.wav
```

---

## Phase 3: Visual Assembly (Photorealistic Cinema, 2D-in-3D, or Fast 2.5D)

- **For Mode 1 — Photorealistic Cinema + Studio HUD (Recommended):** Follow
  [references/cinema-photoreal-mode.md](./references/cinema-photoreal-mode.md).
  Copy [templates/cinema/CinemaPrimitives.tsx](./templates/cinema/CinemaPrimitives.tsx)
  (`CinemaShot`, `GlassCard`, `CinemaLightFlash`, `TouchReticleHUD`), generate
  5–6 clean 9:16 DSLR/Octane-3D plates in parallel via `image-generator` (and/or
  fetch real HD vertical B-roll via `scripts/fetch_broll.py`), inspect each
  plate to read exact contact coordinates `(x, y)`, and lock `TouchReticleHUD`
  directly onto the physical subject!
- **For Mode 2 — Cinema 2D-in-3D Procedural Three.js:** Follow
  [references/engine-2d-in-3d.md](./references/engine-2d-in-3d.md) and copy
  starter modules from [templates/engine3d/](./templates/engine3d/).
- **For Mode 3 — Fast 2.5D Story / Infographic Mode:** Follow
  [references/character-story-mode.md](./references/character-story-mode.md) and
  [references/visual-components.md](./references/visual-components.md).
- **Mandatory Safe Zones (`1080 × 1920`):** Top `>= 165px`, Bottom `>= 365px`,
  Right `>= 150px`, Left `>= 56px`.
- **Watermark Contrast Guardrail:** Always place `backgroundColor: "#FFFFFF"`
  behind circular transparent cut-out logos in dark watermark pills.

---

## Phase 4: Visual Stills QA, Render & Automated `short_qa.py` Audit

### Step 4.1 — Look-Dev Hero Stills (Mandatory Before Full Render)
Render 1 still per beat (6–9 stills) via `render_batch.mjs` or `npx remotion still`:
```bash
node <SKILL_DIR>/scripts/render_batch.mjs \
  --mode stills --comp MainShort --frames 95,222,455,620,790,960,1315,1500 --out-dir out/qa-stills
```
Inspect **EVERY** still via `read_file` against the **6-Point Rubric**:
1. **1-Second Clarity (on Mute)** — Concept clear immediately without sound.
2. **Photorealism & Optical Polish** — Real materials, crisp macro DOF, sharp
   watermark logo, zero AI text artifacts or plastic blocks.
3. **Reticle & HUD Spatial Lock** — Every `TouchReticleHUD` dot and leader line
   lands cleanly on the real subject without protruding past its pill.
4. **Typography & Glass Legibility** — High-contrast `GlassCard`s over scrim,
   zero awkward line wraps.
5. **Subtitle Polish** — Crisp `comic-stroke` or single-word `kinetic-chip`
   inside safe zones, matching beat audio.
6. **Zero Overlap** — No collisions between titles, reticles, watermark, speaker
   badge, and captions.

### Step 4.2 — Final Render & Optional Caption Deliverables
```bash
# Standard 1080x1920 MP4 (add --scale 1.3333 for 2K 1440x2560)
npx remotion render MainShort out/final-short.mp4 --codec=h264 --crf=18 --pixel-format=yuv420p --image-format=jpeg --jpeg-quality=92 --concurrency=100%
```

### Step 4.3 — Automated Frame-by-Frame QA (`short_qa.py`) & `ffprobe`
```bash
python3 <SKILL_DIR>/scripts/short_qa.py out/final-short.mp4 out/qa-report shots.json
```
Confirm zero unexpected black/white frames, zero frozen spans `>= 12f`, valid
`1080×1920` (or `1440×2560`) `30fps` H.264 + stereo AAC streams, and broadcast
loudness around `-14` to `-16 LUFS`!
