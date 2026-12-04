# Photorealistic Cinema & Vox/Apple Studio HUD Mode (v5 — Viral Hybrid Real Motion)

When the user wants **truly realistic, viral commercial-grade visual quality**
(Apple Keynote, Vox, Veritasium, MKBHD, Zack D. Films documentary aesthetic —
rather than boxy 3D primitives or flat cartoons), use **Photorealistic Cinema
Mode** (and ideally the **Hybrid Real Motion** variant combining live HD B-roll
video clips + bespoke DSLR/Octane-3D hero plates).

Synthesizes proven production patterns from `remotion-cinematic-skill`,
`remotion-dev/skills`, and `short-video-maker`:

1. **Viral Hybrid Visual Formula — Real Moving HD Video + Bespoke DSLR / Octane-3D Plates:**
   - **Option A (Highest Viral Retention) — Real Moving HD Stock Video B-Roll (`scripts/fetch_broll.py`):**
     - **Pixabay Video API (`PIXABAY_API_KEY`, recommended #1):** Instant free key
       at `https://pixabay.com/api/docs/` (no approval wait, 100 req/min,
       commercial-safe HD/2.5K footage). *(Pexels paused new key issuance, though
       existing `PEXELS_API_KEY` keys still work automatically as fallback.)*
     - Preview candidates first (`--list`), download top matches (`--index N`),
       extract 9:16 center-crop preview JPGs via `ffmpeg`, and **visually inspect
       every clip via `read_file`** (reject clips with top/bottom black letterbox
       bars or off-topic framing!).
     - **Fast `<OffthreadVideo>` Pre-Normalization:** Pre-crop & normalize chosen
       clips to `1080×1920` `30fps` muted H.264 (`-g 15`) before rendering:
       ```bash
       ffmpeg -y -ss 0.5 -t 8.0 -i input.mp4 -an \
         -vf "crop=ih*9/16:ih,scale=1080:1920:flags=lanczos,fps=30,format=yuv420p" \
         -c:v libx264 -preset fast -crf 17 -g 15 -movflags +faststart public/broll/norm-clip.mp4
       ```
   - **Option B — Bespoke Photorealistic DSLR Macro & Octane-3D Cutaway Plates:**
     - Generate 4–6 zero-text 9:16 hero plates (surreal visual hooks, macro
       product photography, 85mm f/1.8 shallow DOF, and Octane/UE5 scientific 3D
       cutaways) via `image-generator` or `generate_asset.py`.
     - **Zero Text Baked Into Plates:** Never ask the image generator to render
       typography; overlay all text, gauges, and reticles crisply in React/SVG so
       every word is razor sharp and animates in sync with voiceover.
   - **Viral Pacing:** Aim for **10–12 visual cuts** per 45–55s Short (2.0–5.5s
     per shot, with a sub-3s cut in the opening Hook!), alternating live moving
     B-roll video (`<OffthreadVideo>`) with bespoke DSLR/Octane hero plates.

2. **Organic Cinema Camera Motion (`templates/cinema/CinemaPrimitives.tsx`):**
   - Wrap every shot in `<CinemaShot>` (automatically chooses `<OffthreadVideo>`
     for `.mp4`/`.webm` or `<Img>` for `.jpg`/`.png`) with **exponential Ken
     Burns dolly** (`zoomFrom -> zoomTo`; keep subtle `1.02 -> 1.08` on live
     video, `1.04 -> 1.18` on static plates), gentle pan, subtle roll (`±1°`),
     and continuous micro-breathing so **0 frozen frames** ever occur.
   - Use **Rack-Focus Entrance Blur** (`rackFocusPx={6..9}` settling smoothly to
     `0` over 10 frames) and **Optical Light-Leak Exposure Flashes**
     (`<CinemaLightFlash atFrame={...} />`) on major narrative pivots.
   - Always pair photorealistic backgrounds with a clean top/bottom cinema
     gradient scrim (`scrimOpacity={0.46..0.55}`) so white/cyan HUD typography
     pops with effortless legibility.

3. **Frosted Glassmorphism HUDs & Precision Tech Trackers:**
   - Use `<GlassCard>` (`backdropFilter: blur(18px)`, hairline specular border,
     soft drop shadow) for Hook → Mechanism → Contrast → Tip → Comment CTA cards.
   - Use `<TouchReticleHUD>` (expanding radar ripples + dashed crosshair +
     anchored leader line + frosted telemetry pill) to lock directly onto real
     physical contact points on screens, nails, circuits, or objects.
   - Animate entrances across 2–3 simultaneous properties (opacity + scale +
     translateY) with physics `spring({ damping: 16, stiffness: 195 })`.

4. **Fast ~90-Second Full 1080×1920 Render + `-15.0 LUFS` Audio + `short_qa.py`:**
   - Renders ~9–10× faster than procedural Three.js shaders while achieving true
     broadcast realism!
   - Pair with `master_audio.py` (`-15.0 LUFS` broadcast mix), `Comic Pop
     Stroke` subtitles (`DualCaptionOverlay`), customizable Brand Outro, and
     automated `short_qa.py` verification.
