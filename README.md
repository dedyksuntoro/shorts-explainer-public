<div align="center">

<img src="assets/logo.svg" alt="Shorts Explainer Studio Cutaway Logo" width="88" height="88" />

# Shorts Explainer — Studio Cutaway

**Engine & Agent Skill Produksi Video Edukasi 3D Fotorealistik (*Studio Cutaway*) — dari Storyboard hingga MP4 1080p60 Siap Upload.**

[![Version](https://img.shields.io/badge/version-3.0.0-2563EB?style=for-the-badge)](./plugin.json)
[![Template](https://img.shields.io/badge/template-Studio%20Cutaway%203D-FFB90E?style=for-the-badge&logoColor=0B0B0C)](#standar-visual-studio-cutaway)
[![Output](https://img.shields.io/badge/output-1080p60%20%C2%B7%209%3A16%20%2B%2016%3A9-059669?style=for-the-badge)](#alur-produksi-storyboard-first)
[![Engine](https://img.shields.io/badge/Three.js%20%7C%20GSAP%20%7C%20Playwright-0F172A?style=for-the-badge)](#struktur-repositori)
[![License: MIT](https://img.shields.io/badge/license-MIT-10B981?style=for-the-badge)](./LICENSE)

<p>
  <a href="#standar-visual-studio-cutaway">Studio Cutaway</a> •
  <a href="#alur-produksi-storyboard-first">Alur Produksi</a> •
  <a href="#cara-instalasi">Instalasi</a> •
  <a href="#prasyarat">Prasyarat</a> •
  <a href="#narasi-gemini-tts--elevenlabs">Narasi Suara</a> •
  <a href="#struktur-repositori">Struktur Repo</a>
</p>

</div>

---

## Tentang v3.0.0 (Clean Studio Cutaway Adoption)

Versi **3.0.0** membersihkan seluruh mode lama dan mengadopsi secara bersih arsitektur **Studio Cutaway** dari [`zeative/motion-educator`](https://github.com/zeative/motion-educator) (MIT) — terfokus penuh pada satu standar produksi tertinggi: **replika 3D PBR fotorealistik yang dibelah rapi (*cutaway*) dan dieksplorasi kamera secara sinematik**.

### Standar Visual Studio Cutaway
- **Panggung Studio Grafit Gelap (`#0b0b0c` → `#19191b`):** Lantai perspektif dengan refleksi halus, *key light* samping atas, *rim light* belakang tajam, serta lampu aksen dinamis (`#ffb90e` emas / `#3fe0ff` sian) yang menyorot bagian aktif.
- **Replika 3D Nyata (`stage3d.js` + `parts3d.js` + `body3d.js`):** Perangkat, mesin, gadget, hingga anatomi tubuh manusia dibangun di Three.js berdasarkan proporsi nyata (bukan ikon datar atau kotak primitif), lengkap dengan potongan *cutaway* bersih dan *exploded view* sepanjang sumbu asli.
- **Satu Jam Timeline (`GSAP` + Playwright CDP):** Setiap frame dirender deterministik per segmen 4 detik (perbaikan cukup merender ulang segmen 4 detik yang berubah), dilanjutkan *finishing pass* FFmpeg (*bloom* `0.34` + *fine film grain* `5`) dan dicek otomatis terhadap *golden stills* via `lookmatch.mjs`.
- **Tipografi & Label Presisi:** Judul metalik `Sora`, label kaca tertambat (*pinned glass chips*) + garis penunjuk tipis `Inter`, angka presisi `JetBrains Mono`, serta *subtitle* 2–3 kata sinkron per kata di area aman vertikal (`9:16`) maupun lanskap (`16:9`).

---

## Alur Produksi (*Storyboard-First*)

```mermaid
flowchart LR
    A["Brief & Riset Fakta"] --> B["Naskah Lisan\n(1 Take Utuh)"]
    B --> C["Storyboard Bergambar\n(storyboard.mjs --png)"]
    C --> D{"Approval\nUser"}
    D -- revisi --> C
    D -- setuju --> E["Narasi 1 Take\n(Gemini TTS / ElevenLabs)"]
    E --> F["Model 3D & Shot\n(Inspeksi Still + lookmatch)"]
    F --> G["Render 4 dtk/segmen\n+ Mix -14 LUFS + QA"]
    G --> H["MP4 Master + Share\n+ Music-Only"]
```

---

## Cara Instalasi

### Opsi A — Antigravity CLI *(Direkomendasikan)*
```bash
agy plugin install https://github.com/dedyksuntoro/shorts-explainer-public
```

### Opsi B — Lintas-Agent (`npx skills`)
```bash
npx skills add dedyksuntoro/shorts-explainer-public -g
```

### Opsi C — Manual
Salin folder `skills/shorts-explainer/` ke `~/.gemini/config/skills/shorts-explainer/` (atau folder skill agen Anda).

---

## Prasyarat

1. **Node.js `>= 20`** + **Playwright Chromium** (`npm i -D playwright && npx playwright install chromium`)
2. **FFmpeg & ffprobe** (dengan `libx264`)
3. **Python 3 + `numpy`** (untuk *audio mixer* `-14 LUFS`)
4. **GPU WebGL2** atau **Mesa `lavapipe`** di Linux tanpa GPU (`mesa-vulkan-drivers`)

Saat memulai workspace film baru:
```bash
node <skill>/kit/tools/new.mjs ~/films topik-anda   # otomatis memakai template Studio Cutaway (9:16 portrait)
cd ~/films && npm install                           # three, gsap, Sora, Inter, JetBrains Mono, Patrick Hand
bash kit/audio/fetch.sh                             # unduh pustaka SFX & musik Mixkit
node kit/tools/doctor.mjs                           # verifikasi seluruh prasyarat mesin
```

---

## Narasi (Gemini TTS & ElevenLabs)

Salin `.env.example` menjadi `.env` di workspace film Anda, lalu pilih salah satu penyedia suara satu *take* (*one-take narration*):

- **Google AI Studio (`GEMINI_API_KEY`):**
  ```bash
  python3 kit/audio/gemini_voice.py films/topik-anda --voice Charon --tempo 1.12
  ```
- **ElevenLabs (`ELEVENLABS_API_KEY`):**
  ```bash
  node kit/audio/voice.mjs films/topik-anda --generate
  ```
- **Rekaman eksternal + JSON *timestamp* kata:**
  ```bash
  node kit/audio/voice.mjs films/topik-anda --take take.mp3 --words words.json
  ```

---

## Struktur Repositori

```text
shorts-explainer-public/
├── LICENSE                                  # MIT License (dengan kredit zeative/motion-educator & reanimate)
├── plugin.json                              # Manifest plugin Antigravity (v3.0.0)
├── README.md                                # Dokumentasi utama
├── .env.example                             # Template API key Gemini / ElevenLabs
├── assets/logo.svg
└── skills/shorts-explainer/
    ├── SKILL.md                             # Instruksi agen Studio Cutaway (Storyboard-First)
    ├── package.json                         # Dependensi ramping khusus Studio Cutaway (7 paket)
    ├── templates/
    │   ├── catalog.json                     # Katalog tunggal: cutaway (Studio Cutaway)
    │   └── cutaway/                         # template.md, template.json, look.css, golden/*.jpg
    ├── references/                          # pedagogy, storyboard, look, detail, engine, motion, narration, voice, sound, review
    └── kit/
        ├── engine/                          # motion.js, stage.js, stage3d.js, parts3d.js, body3d.js, tissue3d.js, look.js, clock.js
        ├── css/film.css                     # Token studio grafit, kaca, metal type, safe area
        ├── scaffold/                        # Template awal film Studio Cutaway
        ├── audio/                           # voice.mjs, gemini_voice.py, music.mjs, mix.py, screen.py, fetch.sh
        ├── farm/                            # Docker worker untuk render terdistribusi
        └── tools/                           # new.mjs, storyboard.mjs, sketch.mjs, render.mjs, make.mjs, check.mjs, lookmatch.mjs, doctor.mjs, test.mjs
```

---

## Kredit & Lisensi

- Diadopsi secara terbuka dari **[`zeative/motion-educator`](https://github.com/zeative/motion-educator)** (*Studio Cutaway* engine & workflow, Lisensi MIT).
- Komponen virtual clock & alat referensi dari **[`reanimate`](https://github.com/NiazMorshed2007/reanimate)** oleh Niaz Morshed (Lisensi MIT).
- Dirilis di bawah **[Lisensi MIT](./LICENSE)**.
