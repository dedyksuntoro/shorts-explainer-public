# Character Story Mode ("Kisah Logis" Style) & Engagement CTA

Blueprint for building narrative-driven educational Shorts featuring expressive
2D cartoon stickman-hybrid characters staged inside rich 3D/2.5D rooms, powered
by multi-speaker Gemini 3.8 TTS, audio-reactive lip-flap, and an interactive
comment CTA.

---

## 1. Modular Character Anatomy (2D SVG Stickman-Hybrid)

Follow the clean, instantly readable proportions of viral Indonesian story
explainers:

- **Head (~42% of height):** Large round/slightly oval head in warm peach/tan
  skin tone (`#F7CBA5` → `#E8AD7E` vertical gradient) with thick dark outline
  (`#0F172A`, `strokeWidth={5}`).
- **Distinct Hair / Accessories per Cast Member:**
  - *Older Brother (e.g., Dimas):* Dark bowl/casual fringe hair (`#1E293B`),
    vibrant blue capsule torso (`#2563EB`).
  - *Younger Sister (e.g., Rani):* Slightly smaller scale (`0.92`), dark bob
    hair with yellow/coral hair clip, vibrant rose/pink capsule torso
    (`#EC4899`).
  - *Mother / Third Character (optional):* Warm layered gold/mustard hijab
    (`#EAB308`), purple capsule torso (`#7C3AED`).
- **Pill/Capsule Torso:** Smooth vertical rounded pill shape with thick dark
  outline and subtle inner highlight/shadow crescent.
- **Articulated Stick Limbs:** Uniform thick dark rounded strokes
  (`strokeWidth={9}`, `strokeLinecap="round"`), simple L-shaped stick feet, and
  expressive modular poses:
  - `idle`, `pointRight`, `pointLeft`, `shocked` (both hands up!), `holdPhone`,
    `thinking` (hand on chin), `confident` (hands on hips), `wave` (great for
    the Comment CTA!).

---

## 2. Facial Sprite-Swapping & Audio-Reactive Lip-Flap

Never leave faces frozen during dialogue! Combine two simple, ultra-effective
mechanisms:

1. **Discrete Expression Swaps (per beat or sub-beat):**
   - **Eyes:** `normal` (`• •`), `happy` (`^ ^`), `shocked` (large white `O O`
     with tiny pupils), `annoyed` (half-lidded + angled thick brows), `squint`
     (`> <`), `skeptical` (one raised brow).
   - **Comic FX Overlays:** Blue anime sweat drop on temple (`sweat`), red
     exclamation mark (`!`), floating question mark (`?`), glowing yellow
     lightbulb (`idea`).
2. **Real-Time Audio-Reactive Mouth (`mouth-energy.json`):**
   - Pass `--mouth-out public/mouth-energy.json` to `generate_vo.py`.
   - For the **currently speaking character** (`activeSpeaker === characterName`):
     - When `energy[frame] > 0.38` → swap mouth to wide open (`openO` / `openD`
       with red interior & tongue/teeth).
     - When `0.15 < energy[frame] <= 0.38` → swap mouth to half-open talking oval.
     - When `energy[frame] <= 0.15` → snap cleanly back to base resting mouth
       (`smile`, `frown`, `wavy`, etc.)!
   - Non-speaking listeners keep their silent reaction expression (wide shocked
     eyes, sweat drop, smirk, nod)!

---

## 3. Cartoon Film Cinematography & Multi-Angle Camera Rig

To make Character Story Shorts feel like a **real animated cartoon film**
rather than a static slideshow, NEVER rely on a single wide camera angle for
the whole video!

1. **Multi-Angle 3D Room Plates (2–3 Matching Camera Angles):**
   - Generate 2–3 matching camera angles of the same empty stylized 3D room
     (using `image-generator` or `generate_asset.py`) with consistent palette
     and lighting:
     - **Angle A (Wide Establishing Shot):** Full room establishing spatial
       layout and multiple characters.
     - **Angle B (Close-Up / Reverse OTS Bokeh Shot):** Tight chest-up framing
       with soft blurred bokeh room background for expressive dialogue,
       reactions, and over-the-shoulder reverse cuts.
     - **Angle C (Prop / Detail Angle):** Close angle looking at the key hero
       prop (e.g., desk with router & smartphone, wall socket) for dramatic
       dolly-ins before diving into the physics cutaway.
2. **2.5D Multi-Layer Parallax & Dynamic Camera Moves:**
   - Separate the **background plate** (`0.45×` pan/zoom), **midground
     characters** (`1.0×`), and **foreground character/props** (`1.35×`) so
     every camera pan or dolly creates genuine 3D parallax depth!
   - Use classic cartoon film camera grammar across cuts:
     - **Dramatic Snap-Zoom + Micro Camera Shake + Dutch Tilt (`±2.5°`)** on
       shocking hook lines or comic realizations.
     - **Over-the-Shoulder (OTS) Close-Ups** (blurred foreground shoulder edge
       + large chest-up speaker in sharp focus) to break up wide shots.
     - **Smooth Whip-Pan / Tracking Pan** between two speakers reacting to each
       other in the same shot.
     - **Dolly-In to Hero Prop** transitioning seamlessly into the macro science
       cutaway.
3. **Grounding & Depth of Field (DOF):**
   - Render soft dark oval **contact shadows** beneath feet + subtle
     `drop-shadow` + optical rack focus (`blur(2.5px)`) on out-of-focus
     background characters.
4. **Physics Cutaway Interludes:**
   - Cut dynamically from a prop dolly-in straight into a vivid animated macro
     science diagram (e.g., DNA double helix vs electromagnetic spectrum, BMS
     chip cut-off, power surge along wiring), then cut back to expressive
     character reactions & Comment CTA!

---

## 4. Multi-Speaker Voiceover Pipeline (`beats.json`)

Define each character's line in `beats.json`:
```json
[
  {
    "id": "hook_rani",
    "speaker": "Rani",
    "voice": "Aoede",
    "style": "panicked, urgent young Indonesian sister warning her brother, lively fast pace",
    "text": "Kak! Cabut HP-mu sekarang! Dicas semalaman nanti baterainya meledak lho!",
    "gapAfterMs": 140
  },
  {
    "id": "calm_dimas",
    "speaker": "Dimas",
    "voice": "Puck",
    "style": "calm, amused, confident older Indonesian brother",
    "text": "Santai, Ran. HP zaman sekarang nggak bakal meledak cuma gara-gara dicas semalaman.",
    "gapAfterMs": 220
  }
]
```

Run:
```bash
python3 <SKILL_DIR>/scripts/generate_vo.py \
  --beats-json beats.json \
  --output public/vo.wav \
  --timeline-out public/beats-timing.json \
  --mouth-out public/mouth-energy.json \
  --script-out script.txt
```
Then run `align_captions.py` on `public/vo.wav` + `script.txt` to get exact
word-level acoustic timestamps (`public/captions.json`)!

---

## 5. Mandatory Comment CTA (Engagement Trigger)

Every Short should close its spoken narration with a **conversational Comment
CTA** inviting viewers to suggest the next topic, backed by a punchy visual CTA
card/pill:

- **Spoken CTA examples (Indonesian):**
  - *"Menurut kamu, kita bedah mitos apa lagi nih? Tulis idemu di komentar ya!"*
  - *"Pernah ngalamin hal yang sama? Tulis pengalaman atau ide pembahasan berikutnya di kolom komentar!"*
- **Visual CTA Overlay:**
  - Animated speech/comment bubble pill popping in during the CTA line:
    `💬 Mau Bahas Apa Lagi? Tulis di Komentar!`
  - Followed immediately by the configurable **Brand Outro / CTA End-Card**
    (see [brand-outro.md](./brand-outro.md), which also carries an engagement
    pill `💬 Tulis Ide Topik Berikutnya di Komentar!` alongside optional user
    logo & contact cards).
