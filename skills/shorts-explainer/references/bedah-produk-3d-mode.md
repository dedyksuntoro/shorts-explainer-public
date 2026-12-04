# Mode 4 — Blender 4.2 3D X-Ray Product Anatomy & Editorial Data Cards

Build high-trust consumer-physics & product-anatomy explainers combining
**genuine headless Blender 4.2 LTS PBR 3D X-Ray mechanical animations (`bpy`)**
with **Remotion white-cream editorial infographic cards, yellow pointer
callouts, and stacked 2-line yellow subtitles**.

> **Brand Originality Rule (Mandatory):** Always use the user's own full brand
> name on the watermark and write 100% original headlines, eyebrow metadata,
> badges (`VISUALISASI 3D`), and CTAs — never copy catchphrases or naming
> formulas from third-party reference channels!

---

## 1. Portable Headless Blender 4.2 LTS Setup (Zero `sudo`!)
- Install official **Blender 4.2 LTS** portable Linux x64 binary directly inside
  your local workspace or `~/.local/opt/blender` (or via OS package manager /
  `blender.org`).
- Headless rendering works out-of-the-box with **`BLENDER_EEVEE_NEXT`**
  (`--background --python scene.py -- --mode preview|render`):
  - **AgX Color Management** (`view_transform = 'AgX'`, `look = 'AgX - Punchy'`,
    `exposure = -0.18`).
  - **Infinite Matte Neutral Cyclorama** (`StudioFloor` 180m midtone warm-gray
    `#60605E` matched to studio world) so **white-cream `#FAF9F6` data cards and
    yellow `#FACC15` callouts pop effortlessly**.
  - **Fresnel Translucent X-Ray Shell Shader (`make_xray_shell_mat`)**:
    `LayerWeight(Facing) -> ColorRamp(0.14 center -> 0.58 rim) -> Math(Multiply) -> BSDF Alpha`
    with `surface_render_method = 'BLENDED'` — smoothly animates solid metal
    housings into frosted X-Ray glass shells!
  - **Fast Parallel Multi-Shot Rendering:** Always run `--mode preview` first
    (5 hero stills in ~12 seconds) and visually inspect via `read_file` to fix
    framing, metallic contrast, or part clearances BEFORE full animation render.
    Then launch 3–4 parallel `--threads 3` Blender workers (`--samples 6
    --res-scale 75` = `810×1440` → Lanczos upscale to `1080×1920` H.264 MP4).

---

## 2. Signature Editorial Framing & Composition Rules
1. **Reserve Clean Upper Half for Data Charts (`shift_y = +0.18`):**
   - On comparison/cost-breakdown shots, shift the Blender camera upward so the
     translucent 3D products sit cleanly in the **lower-middle third**
     (`y ≈ 56%–82%`), leaving a calm soft-focus gray upper canvas for the
     **White-Cream `#FAF9F6` `EditorialDataCard`**.
2. **White-Cream Data Cards (`templates/bedah/BedahProdukUI.tsx`):**
   - Use `<EditorialDataCard>` with `<AnimatedBarRow>`, real Indonesian consumer
     numbers (`Rp`, `TBW`, `RPM`, `tahun`), winner/warning pills (`#DCFCE7` /
     `#FEE2E2`), and a small data-source footnote at the bottom for maximum
     credibility & comment engagement.
3. **Technical Callouts & 2-Tone Watermark:**
   - Use `<EyebrowHeadline>` (tracked uppercase monospace eyebrow + bold title +
     status pill), `<AnatomyCallout>` (thin leader line + circular target dot +
     yellow `#FACC15` or charcoal pill), and `<BedahWatermark>` + `ILUSTRASI 3D`
     tag.
4. **2-Line Stacked Yellow Captions (`<StackedYellowCaptions>`):**
   - Tight dark rounded pill per line (`rgba(15,23,42,0.90)`), 3–6 words per
     chunk split cleanly into 2 balanced rows, with the spoken word highlighted
     in bright `#FACC15` yellow with dark `#0F172A` text.
5. **Calm Documentary Audio (`Charon` / `Kore` + `-15.0 LUFS`):**
   - Steady, authoritative pacing (~65–80s Shorts), subtle restrained SFX
     (`whoosh`, `cyber_beep`, `pop`, `alert`, `success`), auto-ducked BGM, and
     mandatory `short_qa.py` verification.
