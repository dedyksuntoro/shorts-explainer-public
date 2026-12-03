# Visual Craft, Lighting & Motion-Graphics Component Guide (v2)

Reference patterns for producing crisp, unmistakable, richly detailed 9:16
educational Shorts that rival top visual explainer channels (*Kita Bedah*,
*Kurzgesagt*, *Vox*).

---

## 1. Visual Craft Rules: Do vs. Don't

| Area | DON'T (Causes Unclear / Amateur Results) | DO (Studio-Grade Clarity & Detail) |
| :--- | :--- | :--- |
| **Lighting & Contrast** | Dark `#0F172A` router/phone sitting on a dark `#1E293B` floor (subjects vanish into mud). | Bright studio lighting! Light matte-white/ceramic or warm-toned hero objects with crisp rims, subtle gradients, and soft drop shadows so every silhouette reads in 0.2s. |
| **3D Geometry** | Bare untextured boxes/cylinders rendered at 50% scale with `antialias: false`. | Full-resolution native `1080×1920` crisp visuals: either studio-lit textured multi-part 3D (`antialias: true`), OR **Hybrid 2.5D + Layered SVG Anatomy + Nano Banana 2.1 Hero Assets** (faster render AND vastly richer detail!). |
| **Camera & Layout** | One static angle for all 45 seconds where only a badge changes. | Distinct visual composition per beat: Hero Close-Up → Isometric/Top-Down Anatomy → Macro Cutaway Proof → **Vertical Split-Screen (Top vs Bottom)** → Before/After + Summary Card. |
| **Physics / Motion** | Drawing concentric circles straight through a solid wall at lower opacity. | Physically clear motion: waves **stop, bounce back (reflection arcs), scatter, or shrink sharply** at the barrier surface using SVG `<clipPath>` / particle trajectories. |
| **Subtitles** | Overlapping `+150ms` highlight windows that turn 2–3 words yellow at once, or awkward 4-word splits across sentence boundaries. | Break chunks cleanly on punctuation (`.`, `?`, `!`, `,`) + max 3–4 words (`<= 24` chars), highlight strictly **one** spoken word at a time (`startMs <= t < endMs`). |

---

## 2. Visual Theme Presets (High-Contrast Tokens)

### A. Studio Anatomy / Desk (Default — *Kita Bedah* Style)
- **Backdrop:** Warm matte oak tabletop (`#E6C59E` → `#CFA270` gradient with
  subtle SVG wood grain & soft vignette) OR bright architectural grid
  (`#F1F5F9` → `#E2E8F0`).
- **Hero Objects:** Bright ceramic white (`#FFFFFF` / `#F8FAFC`), brushed slate
  (`#475569`), warm copper/orange accents (`#F97316`), realistic soft contact
  shadows (`rgba(15, 23, 42, 0.22)`).
- **UI Overlays:** Dark ink pills (`#0F172A`), vibrant yellow callouts
  (`#FACC15`), Emerald `#16A34A` (good/pass), Red `#DC2626` (drop/blocked).

### B. High-Contrast Dark Editorial (Tech / Science / Finance)
- **Backdrop:** Deep indigo-slate (`#0F172A` → `#020617`) with subtle blueprint
  grid (`rgba(148, 163, 184, 0.08)`).
- **Hero Objects (CRITICAL):** NEVER dark-gray! Make hero props **bright
  anodized silver/white (`#E2E8F0` / `#F8FAFC`)** with glowing cyan/amber rim
  strokes (`2–3px`) and backlit radial glow pools underneath them so they POP!

### C. Clean Infographic (Math / History / Step-by-Step)
- **Backdrop:** Warm off-white paper (`#FAF8F4`) with fine dot grid.
- **Hero Objects:** Thick crisp ink strokes (`#0F172A`, `strokeWidth={3.5}`),
  flat vivid fills (`#2563EB`, `#F59E0B`, `#10B981`, `#EF4444`), subtle offset
  hard shadows (`4px 6px 0 rgba(15,23,42,0.12)`).

### D. Hybrid 3D Studio Stage (`@remotion/three` + SVG Cutaways)
- Use bright 3-point lighting: `hemisphereLight(0xffffff, 0x94a3b8, 1.1)` +
  warm key `directionalLight` + cool rim `pointLight`.
- Give meshes bright, distinct materials + procedural `CanvasTexture` (concrete
  speckle, wood planks, printed labels, glowing UI screens) and render at crisp
  native resolution (`antialias: true`).
- Pair 3D establishing beats with **ultra-sharp 2D SVG macro cutaways and
  split-screen comparison scenes** for beats that explain physics, numbers, or
  A-vs-B tradeoffs!

---

## 3. Safe Zones (`1080 × 1920`)

```ts
export const SAFE_ZONE = {
  top: 165,    // Clear of top search / status chrome
  bottom: 360, // Clear of channel handle, description, progress bar
  left: 60,
  right: 155,  // Clear of right-hand Like/Comment/Share/Remix column
} as const;
```

---

## 4. High-Clarity Reusable Component Patterns

### 4.1 `SplitCompare` (Vertical Top-vs-Bottom Comparison — Killer for 9:16!)
Instead of cramming A vs B side-by-side in a narrow vertical frame, stack them
**vertically** inside the safe zone (`top: 290` to `bottom: 470`):
- **Top Panel (`height: ~460px`):** Option A (e.g., `5 GHz — Cepat, Gelombang Pendek`)
  with live animated sine wave / particle simulation crashing and bouncing off a
  detailed cutaway wall + red badge `MENTOK`.
- **Divider Pill:** Centered `VS` badge between the panels.
- **Bottom Panel (`height: ~460px`):** Option B (e.g., `2.4 GHz — Gelombang Panjang`)
  with smooth long-wavelength wave passing cleanly through the wall to a glowing
  green phone icon + green badge `TEMBUS TEMBOK`.
- Animate entrance sequentially synced to narration (Top panel pops in when
  narrator introduces A; Bottom panel illuminates when narrator introduces B!).

### 4.2 Physics-Accurate Wave & Barrier Cutaway (SVG `<clipPath>`)
When visualizing signals, light, sound, or fluid hitting a barrier:
1. Draw the **incident waves** clipped strictly to `x <= wallLeftX` so intact
   strong waves NEVER poke through the wall.
2. At `x === wallLeftX`, draw **reflected bounce arcs** moving *backward* toward
   the source + small heat/absorption sparks inside the barrier material!
3. For `x >= wallRightX`, draw a **separate transmitted wave layer** whose
   amplitude, stroke thickness, opacity, and color directly reflect the actual
   remaining strength (e.g., `85%` bright green behind glass/wood vs `30%` thin
   flickering red behind reinforced concrete!).
4. Render the **barrier cross-section** in rich detail:
   - *Wood/Glass:* diagonal wood grain lines or glossy cyan glass sheen reflections.
   - *Reinforced Concrete:* textured gray aggregate speckles + embedded metallic
     vertical & horizontal steel rebar lattice (`Tulangan Besi`) visibly catching
     and reflecting electromagnetic waves!

### 4.3 `CalloutPin` (High-Contrast Yellow Pill + Leader Line + Target Ring)
- Always verify the `(anchorX, anchorY)` pixel coordinate against a rendered
  still frame so the dot lands **directly on** the target feature!
- Add a subtle pulsing halo ring around the anchor dot and a dark outer outline
  around the white leader line (`paintOrder="stroke"`) so the line stays crisp
  over both light and dark backgrounds.

### 4.4 `KineticSubtitles` (Punctuation-Aware, Exact Single-Word Highlight)

```ts
export function chunkCaptions(words: WordCaption[], maxWords = 4, maxChars = 24): WordCaption[][] {
  const chunks: WordCaption[][] = [];
  let current: WordCaption[] = [];
  let charCount = 0;

  for (const w of words) {
    const nextChars = charCount + (current.length ? 1 : 0) + w.text.length;
    if (current.length > 0 && (current.length >= maxWords || nextChars > maxChars)) {
      chunks.push(current);
      current = [];
      charCount = 0;
    }
    current.push(w);
    charCount += (current.length > 1 ? 1 : 0) + w.text.length;
    if (/[.!?,;:]$/.test(w.text)) {
      chunks.push(current);
      current = [];
      charCount = 0;
    }
  }
  if (current.length > 0) chunks.push(current);
  return chunks;
}
```

Active word selection (strictly ONE word active at any frame):
- Find the chunk whose `[chunk[0].startMs, chunk[last].endMs + 120]` contains
  `currentMs` (using the last matching chunk if adjacent).
- Highlight ONLY the word with the highest index where `currentMs >= w.startMs`
  and `currentMs <= w.endMs + 30` (never allow two words to turn yellow at once!).

### 4.5 Micro-SFX Choreography
Place subtle `<Sequence from={frame}><Audio src={staticFile("sfx/pop.wav")} volume={0.22} /></Sequence>`
triggers on:
- Scene transitions → `whoosh.wav` (`volume={0.20}`)
- Callout pins & bullet checkmarks → `pop.wav` (`volume={0.22}`)
- Warning / problem stamps → `alert.wav` (`volume={0.24}`)
- Solution / success reveals → `success.wav` (`volume={0.24}`)
