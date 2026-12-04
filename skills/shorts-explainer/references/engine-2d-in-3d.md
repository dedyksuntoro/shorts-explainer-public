# Cinema 2D-in-3D Procedural Engine Guide (Three.js + Remotion)

This guide defines the **flagship 2D-in-3D Cartoon Film Engine** built with
pure procedural Three.js worlds, real-time black ink outlines, thin-lens Depth
of Field, lit 2.5D supersampled character billboards, cinematic multi-angle 3D
camera choreography, procedural SFX mastering (`-15.0 LUFS`), and automated
frame-level QA.

All reusable MIT-licensed engine modules live in
[../templates/engine3d/](../templates/engine3d/).

---

## 1. The 4 Golden Rules (Mandatory on Every 3D Shot)

1. **Physical Grounding (Zero Floating, Zero Clipping):**
   - Characters and props MUST stand on concrete physical support (wood planks,
     marble tiles, rug, studio desk, concrete floor, sidewalk) — never floating
     in empty void and never clipping through tables, beds, or walls.
   - Every character billboard uses layered multiplicative ground shadows
     (`blobMaterial`: tight contact ellipse under soles + sun-direction tail).
2. **Motivated Lighting & Atmosphere:**
   - Every scene lights from a real physical source (overhead bulb, neon LED
     tube, glowing monitor, daylight window, sunset rim) paired with glowing
     halos on the `NOINK` layer.
   - Use the 4 calibrated lighting presets in `lights.ts` (`day`, `golden`,
     `night`, `space`) so shadows stay rich blue/violet (never muddy brown) and
     character cards blend naturally into the room via `cardShade`.
3. **Physical Character Action & Micro-Motion:**
   - Characters physically hold and interact with 2.5D props (`phone`, `calc`,
     `kopi`, `mic`, `pointer`, `suitcase`, `cert`, `gavel`, `key`, `lever`).
   - Add 4-frame automatic blinks (`lidAt`, timed 2 frames before expression
     swaps), subtle body tilt/head sway, bouncy walk bob (`~4–5%`), and
     parabolic jump arcs (`hopY` with 3-frame crouch anticipation).
   - Never use flat pure-emissive billboards: always light characters with
     `cardShade` and place them on `NOINK = 3` so world ink never outlines their
     rectangular quad edges.
4. **Dynamic Multi-Angle 3D Camera (Zero Static Holds):**
   - Never hold one static camera for a 4–6 second beat. Break each beat into
     **2–3 contrasting sub-angles**: *Wide Establishing ↔ Hard-Cut Macro Prop
     Insert ↔ Low-Angle Dutch Tilt (`4–5°`) ↔ High-Angle Crane*.
   - **Zero Frozen Frames:** Apply `pushK(f, f0, 0.0022..0.0035)` creeping
     push-in on EVERY hold (boosted to `0.0065..0.0085` on emphasis words) so
     no span stays frozen for `>= 12` frames.
   - **Punchline Camera Kicks:** Apply `kickAt()` / `applyKick()` (7-frame
     alternating-sign decaying shake) on punchline words and dramatic cuts.
   - **Dramatic Transitions:** Use a **4-frame White Flash** (`opacity: [1,
     0.75, 0.45, 0.2]`) on major reality pivots (e.g., right after the hook),
     and **6–8 frame crossfades (`XFADE`)** when changing physical rooms/sets.

---

## 2. Modular Engine Stack (`templates/engine3d/`)

Copy these files into `src/videos/<episode>/` (requires `three`,
`@react-three/fiber`, `@remotion/three`, `postprocessing`):

| File | Responsibility |
| :--- | :--- |
| `ink.ts` | World-only silhouette + normal crease black ink pass (`#030303`, `5.1px` near → `3.3px` far at `1080×1920`, resolution-scaled). Exports `NOINK = 3` & `noInkFallback()`. |
| `lensblur.ts` | Deterministic 2-pass thin-lens Depth-of-Field (`LensBlur` pre + main, zero flicker, focus locked on eyes; `cInf 10–15px` on CU/MS/inserts, `0–4.5px` on wides). |
| `grade.ts` | 7-knot monotone cubic Hermite color grading + 3-way split tone + vignette (`day`, `golden`, `night`, `space`). |
| `shade.ts` | Two-tone cel shading (`twoTone()`) + PBR-Neutral tone-map inversion (`untone()`) + `TONE`/`CHAR` uniforms. |
| `cardshade.ts` | Lit 2.5D character billboard shader (`cardShade()`, directional sun falloff, inner-only golden rim) + `blobMaterial()`. |
| `lights.ts` | 4-mood light & 5-stop sky/fog/water/cloud presets (`LIGHTS`, `LOOK`). |
| `paint.ts` | Seamless hand-painted Canvas2D textures (`grass`, `cobble`, `stone`, `planks`, `beam`, `water`, `brick`, `roof`, `facade`, HD painters). |
| `toon.ts` | Supersampled Canvas2D comic `Pen` API (`600×1000` design space, soles at `y=975`, plum ink `#241726`, 14+ expressions, 15+ props, comic FX cards). |
| `camera.ts` | Reusable `runCam`, `glide`, `pushK`, `dolly`, `zoom`, `kickAt`, `applyKick`, `shotAt`, `layersAt`. |
| `helpers3d.ts` | `Batch` static geometry merger, cached `lam()`, `fitText()` auto-fit text loop, `marbleTileTex`, `cyberGridTex`, `rugTex`, `signboardTex`, `createSkyDome`, `SpritePool`, `LitActor`, `FxCard`, `lidAt`, `hopY`. |
| `BridgeTemplate.tsx` | Full post-processing composer (`InkPass → LensBlur pre → LensBlur main → Bloom (thr 1.0) → NEUTRAL ToneMap → Grade`, MSAA 4) + White Flash + Watermark/Caption/Outro slots. |
| `CaptionOverlay.tsx` | Dual-mode captions: `"comic-stroke"` (`Poppins 900` white + `7px` black stroke + `1.12×` pop, supports Transparent WebM & Green Screen MP4) & `"kinetic-chip"` (single-word yellow highlight pill). |

### Critical Post-Processing Order (Never Reorder)
1. `RenderPass`
2. `InkPass` *(MUST run before LensBlur so DOF naturally blurs distant outlines; merging Ink into DOF breaks it)*
3. `EffectPass(lens.pre)` → `EffectPass(lens.main)`
4. `EffectPass(bloom, NEUTRAL ToneMapping, grade)` *(Keep film grain OFF: grain quadruples bitrate and degrades YouTube compression.)*

---

## 3. Disciplined 3-Phase Production Pipeline

When building a full 2D-in-3D episode (especially complex multi-room 3D sets),
use this 3-phase workflow (using high-reasoning model capability for 3D staging
and camera work):

### Phase A — Look-Dev Hero Stills
1. Build 3D sets (`build.ts`), cast (`cast.ts`), timeline (`story.ts`), and
   `world.ts` using `templates/engine3d/`.
2. Render 5–8 Hero Stills in 1 single webpack bundle:
   ```bash
   node <SKILL_DIR>/scripts/render_batch.mjs \
     --mode stills --comp MyShort --frames 35,355,1050,1250,1630 --out-dir out/stills
   ```
3. Visually inspect EVERY still with `read_file` for zero clipping, physical
   grounding, motivated lighting, safe margins, and readable unlit signs.

### Phase B — Short Motion & Beat Previews (Optional on complex 3D sets)
Render fast `0.5x` scale 2–3.5s clips per major beat to check camera glides,
7-frame impact kicks, blinks, and timing before committing to a long full render:
```bash
node <SKILL_DIR>/scripts/render_batch.mjs \
  --mode previews --comp MyShort --ranges 0-90,320-410,985-1080 --scale 0.5 --out-dir out/previews
```

### Phase C — Audio Mastering, Full Render & Automated Frame QA
1. **Master Audio (`-15.0 LUFS`, `<= -1.2 dBTP`):**
   ```bash
   python3 <SKILL_DIR>/scripts/master_audio.py \
     --voice public/vo.wav \
     --bgm public/bgm.wav \
     --cues audio-cues.json \
     --outro-pad 4.33 \
     --output public/master-mix.wav
   ```
2. **Full Render (1080×1920 standard, or `--scale 1.3333` for 2K `1440×2560`):**
   ```bash
   node <SKILL_DIR>/scripts/render_batch.mjs \
     --mode video --comp MyShort --output out/final-short.mp4 --crf 18
   ```
   *(Optional separate caption deliverables: `--mode captions --comp-trans CapTrans --comp-green CapGreen --mux-video out/final-short.mp4` for Transparent VP9 WebM + Green Screen MP4 + burned composite!)*
3. **Automated Frame-by-Frame Video QA (`short_qa.py`):**
   ```bash
   python3 <SKILL_DIR>/scripts/short_qa.py out/final-short.mp4 out/qa shots.json
   ```
   Verify: zero unexpected black/white frames, zero frozen spans `>= 12f`,
   loudness near `-15.0 LUFS`, True Peak `< -1.0 dBTP`, and inspect generated
   contact sheets (`out/qa/sheet_*.jpg`)!

---

## 4. Layout Safe Margins & Readability Traps Checklist

- **Auto-Fit Text Loop (`fitText`):** Every 3D signboard, badge, or screen
  texture drawn on Canvas2D MUST shrink font size in a `ctx.measureText()` loop
  so text never clips outside its box.
- **9:16 Horizontal Width Limit:** Keep centered 3D signs/boards `<= 1.8m` wide
  at `x = 0` (badges within `x ∈ [-0.25, +0.25]`) so portrait framing never
  crops edges.
- **Unlit Painted Signs:** Put painted text signboards on `MeshBasicMaterial`
  (not `twoTone` Lambert), otherwise side-sun angles turn signs dark grey-blue
  and unreadable.
- **Camera Clearance (`>= 2m`):** Never leave foreground props/decorations
  closer than `~2m` to a moving lens (they turn into giant unrecognizable edge
  blobs). Keep railings below chest height (lens `~1.6–2.5m` up).
- **Inner Rim Light Only:** In `golden` lighting, rim highlights stay strictly
  inside head/torso silhouettes (`cardshade.ts`), never as an offset outer
  copy.
- **Dedicated Sets per Mood:** Give contrasting topics/moods distinct 3D rooms,
  textures, and lighting presets (`day` vs `night` vs `golden` vs `space`).
- **Disk Hygiene:** `render_batch.mjs` isolates temporary Remotion bundles in
  `REMOTION_TMP`; clean up old temp folders after finishing large projects.
