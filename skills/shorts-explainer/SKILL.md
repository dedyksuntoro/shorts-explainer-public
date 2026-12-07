---
name: shorts-explainer
description: Create photorealistic 3D Studio Cutaway educational explainer videos and vertical 9:16 Shorts (YouTube Shorts, Reels, TikTok) or landscape 16:9 explainers using the Motion Educator Studio Cutaway engine (Three.js PBR, GSAP timeline, Playwright CDP, FFmpeg bloom & grain, storyboard-first workflow). Rebuilds real devices, gadgets, machines, and anatomy in 3D with clean cutaway slices, exploded views, pinned glass callouts, one-take narration (Google Gemini TTS or ElevenLabs), composed/library music, measured -14 LUFS mastering, and automated quality review. Use when the user says "start shorts", "mulai shorts", or asks for an educational explainer video, "how does X work", "cara kerja X", or a 3D Studio Cutaway clip.
argument-hint: "[a topic, language (id/en), and optional format (portrait 9:16 default or landscape 16:9)]"
---

# Shorts Explainer — Studio Cutaway Edition

Adopted cleanly from [`zeative/motion-educator`](https://github.com/zeative/motion-educator) (MIT), specialized exclusively for the **Studio Cutaway** photorealistic 3D template.

You make short educational films (20 to 120 seconds, default portrait `1080×1920` Shorts or optional landscape `1920×1080`) that look expensive and teach one thing well. The film is a web page with one paused GSAP timeline: every frame is drawn by seeking it in headless Chromium (WebGL2 + Three.js PBR), so nothing is ever dropped and any 4-second segment can be fixed and re-rendered on its own.

## The Visual Standard: Studio Cutaway

Every film uses the **Studio Cutaway** template (`templates/cutaway/`):
- **Read `templates/cutaway/template.md` before building** and follow every line in every shot.
- **Background & lighting:** Dark graphite studio (`#0b0b0c` to `#19191b`) with subtle perspective floor reflections, upper-side key light, crisp back rim light, soft fill, and moving accent light (`#ffb90e` amber gold / `#3fe0ff` cyan) highlighting the active component.
- **Photoreal 3D replicas:** Real objects rebuilt at true proportions from blueprints, patents, and teardowns with PBR materials (brushed metal, moulded plastic, glass, PCB, coils, fabric) using `kit/engine/stage3d.js` and `kit/engine/parts3d.js` (or real human anatomy via `kit/tools/anatomy.mjs`, `kit/engine/body3d.js`, `kit/engine/tissue3d.js`). Clean cutaway slices and exploded views — never flat icons, cartoon shading, or primitive boxes standing in for real parts.
- **Typography & Captions:** `Sora` metallic headings, `Inter` captions & glass-chip callout labels pinned with thin leader lines, `JetBrains Mono` for numbers. Portrait captions: 2–3 bold words at a time synced to the spoken word, active word lit, key word in accent color, inside mobile safe areas.
- **Finishing pass:** FFmpeg bloom (`0.34`) + per-frame fine film grain (`5`), verified against `templates/cutaway/golden/` with `node kit/tools/lookmatch.mjs films/NAME`.
- **Original branding:** Keep all copywriting and narration 100% original. Never imitate catchphrases from other channels.

Read only the reference your current step needs:

| Step | Read |
| --- | --- |
| Visual standard (Studio Cutaway line-by-line) | `templates/cutaway/template.md` |
| Deciding what to teach and in what order | `references/pedagogy.md` |
| Writing and drawing the storyboard (the gate) | `references/storyboard.md` |
| House look (graphite, glass, metal type, portrait safe area) | `references/look.md` |
| Building real 3D replicas, cutaways, & directing the camera | `references/detail.md` |
| Building the film with the kit & motion craft | `references/engine.md`, then `references/motion.md` |
| Writing natural spoken narration (Indonesian & English) | `references/narration.md` |
| Performing one-take narration & cutting the film to it | `references/voice.md` |
| Music, sound effects, and -14 LUFS mix | `references/sound.md` |
| Checking the render & independent review | `references/review.md` |

## What Never Bends

1. **Storyboard first, and it is drawn.** No film code is written until `storyboard.json` passes `node kit/tools/storyboard.mjs films/NAME --png` with **0 errors** and the user has seen and approved the drawn board (unless they explicitly asked for an unattended run).
2. **True, with sources.** Every number and claim on screen lives in `storyboard.json` `facts` with its source and arithmetic. A bar or meter that represents a number is computed from that number.
3. **It explains itself on mute.** Pictures, cutaway mechanisms, labels, and captions carry the full lesson; voice and sound make it land.
4. **One clock.** Every animated value is a function of the paused GSAP timeline (`window.__timelines.root`). No CSS animations, no `requestAnimationFrame` loops, no `Date.now()`, no unseeded randomness.
5. **The storyboard is the source of time.** Shot starts, ends, captions, and chapter rails are read from `storyboard.json`. When narrated, the recorded one-take performance writes those times (`kit/audio/voice.mjs`).
6. **You do not grade your own work.** Inspect stills of every shot while building (`--stills`), run automated measurements (`check.mjs` & `lookmatch.mjs`), and perform an independent review (`references/review.md`) before delivering.
7. **One-take narration.** Write the full script as natural spoken talk, record it once start-to-finish, and cut the film to the voice — never sentence-by-sentence robotic clips.
8. **Real things are built, not symbolised, and the camera is directed.** Research real proportions and internals from references/teardowns; build real parts in 3D; give every 3D shot a deliberate camera move (orbit, push-in, macro focus, exploded reveal) that tracks the part being named.
9. **Say what was not checked.** State clearly that audio mix loudness was verified by measurement (`-14 LUFS`, `TP < -1 dBFS`), note what a human should listen for, and deliver a `-music-only.mp4` beside the full mix.

## Workflow

### 0. Workspace Setup
The kit is copied into the user's film workspace (never run directly inside the skill folder):

```sh
node <skill>/kit/tools/new.mjs <workspace> <film-name>    # defaults to --template cutaway (portrait 1080x1920); pass --landscape for 16:9
cd <workspace> && npm install                             # installs three, gsap, Sora/Inter/JetBrains Mono/Patrick Hand
bash kit/audio/fetch.sh                                   # downloads Mixkit SFX & music library (not committed due to license)
node kit/tools/doctor.mjs                                 # verifies Node 20+, FFmpeg, Python numpy, Playwright WebGL2
```

### 1. Brief & Research (`storyboard.json`)
- Define the viewer, the single **promise** (one sentence they remember after watching), language (`id` or `en`), and format (`1080x1920` default).
- Populate `facts` with verified sources & arithmetic, and `models` with real-object blueprints/dimensions (`references/detail.md`).

### 2. Spoken Script & Drawn Storyboard (The Gate)
- Follow `references/narration.md` and `references/storyboard.md`.
- Write each speaking shot's `"voice"` line as continuous natural talk (no written stiff Indonesian like `"tidak"`, `"hanya"`, `"hal ini"`, or raw digits in speech text).
- Draw 2–3 key frames per shot in exact pixel coordinates inside `storyboard.json`, then validate and render the board:

```sh
node kit/tools/storyboard.mjs films/NAME --png
```

Show the rendered storyboard pages (`films/NAME/storyboard/*.png`) to the user and get their approval before building.

### 3. One-Take Narration (Gemini TTS OR ElevenLabs)
Perform the entire script as ONE continuous take and cut the storyboard to the spoken word timestamps:
- **Option A — Google AI Studio (`GEMINI_API_KEY`, recommended if configured):**
  ```sh
  python3 kit/audio/gemini_voice.py films/NAME --voice Charon --tempo 1.12
  ```
- **Option B — ElevenLabs (`ELEVENLABS_API_KEY`):**
  ```sh
  node kit/audio/voice.mjs films/NAME --generate
  ```
- **Option C — External voice recording + word timestamps JSON:**
  ```sh
  node kit/audio/voice.mjs films/NAME --take take.mp3 --words words.json
  ```

### 4. Build 3D Models & Shots (Inspect Stills as You Go)
- Build each real 3D object with `kit/engine/stage3d.js` + `kit/engine/parts3d.js` (`references/detail.md`), check turnaround stills until it passes the crop test, then animate each shot `<section class="scene">` in `films/NAME/film.js` between `s.sNN.start` and `s.sNN.end`.
- Inspect finished stills of every shot before full rendering:

```sh
node kit/tools/render.mjs films/NAME --stills 1.5,5.0,10.2
node kit/tools/lookmatch.mjs films/NAME
```

### 5. Render, Mix, Measure & Review
- Render in 4-second cacheable segments (only touched segments re-render after edits), mix audio to `-14 LUFS`, run `check.mjs`, and create a shareable H.264 copy — all in one command:

```sh
node kit/tools/make.mjs films/NAME                  # full 1080p60 pipeline (add --draft for fast 30fps preview)
node kit/tools/render.mjs films/NAME --only 12-16   # re-render only edited 4s segment(s)
```

- Inspect every contact sheet in `films/NAME/out/sheets/`, complete independent review (`references/review.md`), fix any real gaps, and deliver:
  - Master MP4 (`films/NAME/out/NAME.mp4`)
  - Share MP4 (`films/NAME/out/NAME-share.mp4`)
  - Music-only MP4 (`films/NAME/out/NAME-music-only.mp4`)
  - Storyboard PNG pages (`films/NAME/storyboard/*.png`) + concise honest delivery note.
