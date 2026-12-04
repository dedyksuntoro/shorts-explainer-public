# Shorts Explainer Studio v2.2.1 (Engine v6) — Public Agent Skill & Plugin

Buat video edukasi vertikal **9:16** (`1080×1920` atau 2K `1440×2560`, `30fps`) untuk **YouTube Shorts, Instagram Reels, dan TikTok** secara terprogram dengan **4 Mode Engine Visual** (Blender 4.2 3D X-Ray Anatomi Produk, Photorealistic Hybrid Cinema, Cinema 2D-in-3D Three.js, & Kartun Dialog 2.5D + 3D Backdrop), **Google AI Studio (Gemini API)** *voiceover*, *subtitle* kinetik sinkron akustik per kata, *mastering* audio `-15.0 LUFS`, QA video otomatis per frame, serta *brand outro* yang bisa dikustomisasi.

---

## ✨ Fitur Utama (v2.2.1 / Engine v6)
- **Mode 4 — Blender 4.2 3D X-Ray Product Anatomy *(Baru di v6!)*:**
  - Merender animasi 3D mekanik & *X-Ray cutaway* asli secara *headless* via **Blender 4.2 LTS (`bpy` + EEVEE Next + AgX)** dengan shader cangkang kaca transparan Fresnel (`references/bedah-produk-3d-mode.md`).
  - Dikomposisikan di **Remotion** (`templates/bedah/BedahProdukUI.tsx`) dengan kartu grafik data putih-krem (`EditorialDataCard`, `AnimatedBarRow`), label callout kuning + garis pointer (`AnatomyCallout`), watermark brand utuh + tag `VISUALISASI 3D`, dan subtitle 2-baris pil gelap sorot kuning (`StackedYellowCaptions`).
- **Mode 1 — Photorealistic Cinema + Vox/Apple Studio HUD:**
  - Menggabungkan foto makro DSLR & render *Octane-3D cutaway* fotorealistik 9:16 (bebas teks AI) dan/atau video B-roll HD nyata (`scripts/fetch_broll.py` — Pexels / Pixabay / Wikimedia Commons).
  - Primitif sinema **Remotion** (`templates/cinema/CinemaPrimitives.tsx`): `CinemaShot` (*exponential Ken Burns dolly*, *micro-breathing*, *rack-focus blur*, *vignette scrim*), `GlassCard` (*frosted glassmorphism HUD* ala Apple Keynote / Vox), `TouchReticleHUD` (radar & garis penunjuk presisi ke objek fisik), serta transisi kilat optik `CinemaLightFlash`.
- **Mode 2 — Cinema 2D-in-3D Procedural Engine *(Three.js Kartun 3D)*:**
  - Dunia 3D prosedural berbasis **Three.js + React Three Fiber** dengan *Black Ink Outline Shader* (`ink.ts`), *Two-Pass Thin-Lens DOF* (`lensblur.ts`), *Selective HDR Bloom*, *7-Knot Color Grading* (`grade.ts`), karakter 2.5D *lit billboard* (`toon.ts`, `cardshade.ts`), dan kamera 3D multi-angle (`camera.ts`).
- **Mode 3 — Fast 2.5D Story & Infographic Mode:**
  - Render CPU cepat dengan karakter SVG + *backdrop* 3D + gerak bibir otomatis (*audio-reactive lip-flap*), *cutaway*, dan *split-screen*.
- **100% Sinkronisasi Suara ↔ Subtitle + 2 Gaya Caption:**
  - `gemini-3.8-flash-lite-tts` / `gemini-3.8-flash-tts` (`--single-call` multi-pembicara & `speech_metadata`) + timestamp akustik per kata via `gemini-3.5-transcribe`.
  - Pilih gaya **Comic Pop Stroke** (`Poppins 900` putih + outline hitam `7px` + ekspor *Transparent VP9 WebM* / *Green Screen MP4*) atau **Kinetic Yellow Chip**.
- **Broadcast Audio Mastering (`-15.0 LUFS`) & Automated Frame QA:**
  - `master_audio.py`: 12 efek suara prosedural (*whoosh, kick, flash, gavel, bell, clink, cyber_beep, kaching, pop, alert, success, riser*) + *auto-ducking* BGM + normalisasi siaran **-15.0 LUFS (`<= -1.2 dBTP`)**.
  - `short_qa.py`: Audit otomatis setiap frame MP4 (deteksi *black/white/frozen/pop frame*, loudness `ebur128`, dan *contact sheet* `10×6`).
- **Brand Watermark & Outro Fleksibel:**
  - Isi logo & kontak channel Anda sendiri sekali di `brand-config.json`, atau lewati untuk memakai kartu CTA komentar generik.

---

## 📋 Prasyarat Instalasi (Wajib Disiapkan Pengguna)

Pastikan 3 syarat berikut sudah tersedia di komputer Anda:

### 1. Node.js (v18 atau lebih baru)
Digunakan oleh **Remotion** (+ Three.js / `postprocessing` jika memakai mode 2D-in-3D) untuk merender video MP4.
- Cek versi: `node -v` dan `npx -v`
- Unduh di: https://nodejs.org/

### 2. Python 3 (v3.10+) & FFmpeg
Digunakan untuk skrip *voiceover*, transkripsi kata akustik, pengunduh B-roll, *mastering* audio `-15 LUFS`, dan QA video otomatis (`short_qa.py`).
- Paket Python yang disarankan: `pip install numpy pillow` *(opsional `scipy` untuk filter DSP lanjutan; tanpa `scipy` otomatis memakai fallback NumPy + FFmpeg `loudnorm`)*.
- Cek versi:
  ```bash
  python3 --version
  ffmpeg -version
  ffprobe -version
  ```
- Instalasi FFmpeg:
  - **Ubuntu / Debian:** `sudo apt install ffmpeg`
  - **macOS (Homebrew):** `brew install ffmpeg`
  - **Windows (Winget):** `winget install Gyan.FFmpeg`

### 3. API Key Google AI Studio (`GEMINI_API_KEY`) *(+ Opsional Pixabay B-Roll API)*
Digunakan untuk *voiceover* (TTS) dan sinkronisasi *subtitle* akustik per kata.
1. Ambil API key gratis di https://aistudio.google.com/apikey.
2. Di folder proyek video Anda nanti, salin `.env.example` menjadi `.env` (atau set sebagai *environment variable*):
   ```env
   GEMINI_API_KEY=isi-api-key-google-ai-studio-anda-di-sini
   # Rekomendasi untuk klip video HD B-roll nyata (gratis & instan di pixabay.com/api/docs/):
   # PIXABAY_API_KEY=isi-api-key-pixabay-anda
   # Opsional fallback jika sudah punya key Pexels lama:
   # PEXELS_API_KEY=isi-api-key-pexels-anda
   ```
   > **Keamanan:** Jangan pernah meng-commit atau membagikan file `.env` Anda ke publik.

---

## 🚀 Cara Instalasi

Pilih salah satu cara sesuai tools yang Anda gunakan:

### Opsi A — Instal dari GitHub (Antigravity CLI)
```bash
agy plugin install https://github.com/<username>/<nama-repo>
```

### Opsi B — Instal Lintas-Agent (Antigravity, Claude Code, Cursor, Codex)
```bash
npx skills add <username>/<nama-repo> -g
```

### Opsi C — Ekstrak Manual (dari file `.zip`)
- **Pasang sebagai Plugin Global (Antigravity):**
  Ekstrak seluruh isi folder plugin ke `~/.gemini/config/plugins/shorts-explainer/`
- **Atau pasang langsung sebagai Skill Global:**
  Salin folder `skills/shorts-explainer/` ke `~/.gemini/config/skills/shorts-explainer/`
- **Atau khusus 1 proyek saja:**
  Salin folder `skills/shorts-explainer/` ke `<folder-proyek-anda>/.agents/skills/shorts-explainer/`

---

## 🎨 Kustomisasi Brand, Logo & Outro (Opsional)

1. **Cara Permanen (Isi Sekali untuk Semua Video):**
   - Taruh file logo Anda (`logo.png` atau `logo.svg`, 1:1) ke `skills/shorts-explainer/resources/logo.png`
   - Edit `skills/shorts-explainer/resources/brand-config.json`: ubah `"enabled": true`, isi `brandName`, `watermarkLabel`, `"logoFile": "logo.png"`, dan daftar `contacts`.
2. **Cara Cepat per Video:**
   - Cukup ketik `"mulai shorts"` dan isi atau lewati branding saat sesi interaktif di Phase 0.

---

## ▶️ Cara Menggunakan

Buka Antigravity (atau agent coding Anda), lalu kirim prompt seperti:
- `"mulai shorts"` *(agen otomatis mengecek prasyarat 1–3 & memandu pilihan Mode Photorealistic Cinema / 2D-in-3D / 2.5D, gaya subtitle, dan branding)*
- `"Buatkan video Shorts fotorealistik ala Veritasium/Apple tentang kenapa layar HP bisa disentuh pakai sosis dengan audio -15 LUFS"`
- `"Start a vertical Photorealistic Cinema explainer Short with frosted glass HUD and Comic Stroke subtitles"`

---

## 📁 Struktur Paket

```text
shorts-explainer-public/
├── plugin.json                              # Manifest plugin Antigravity (v2.1.0)
├── README.md                                # Panduan lengkap ini
├── .env.example                             # Template API key Google AI Studio (+ opsional Pexels/Pixabay)
├── .gitignore
├── assets/
│   └── logo.svg                             # Ikon plugin generik
└── skills/
    └── shorts-explainer/
        ├── SKILL.md                         # Instruksi utama alur kerja agen (v5)
        ├── references/
        │   ├── bedah-produk-3d-mode.md      # Panduan Mode 4 Blender 4.2 3D X-Ray & Kartu Grafik Data
        │   ├── cinema-photoreal-mode.md     # Panduan Mode 1 Photorealistic Cinema + Vox/Apple HUD
        │   ├── engine-2d-in-3d.md           # Panduan Mode 2 Three.js 2D-in-3D, Shader & Camera Grammar
        │   ├── brand-outro.md               # Aturan tata letak outro & watermark kustom
        │   ├── character-story-mode.md      # Panduan Mode 3 kartun 2.5D & multi-angle camera rig
        │   ├── google-ai-studio-audio.md    # Referensi Gemini TTS, Transcribe, BGM & -15 LUFS Mastering
        │   └── visual-components.md         # Standar kontras, cutaway, & subtitle kinetik
        ├── resources/
        │   ├── README.md
        │   └── brand-config.json            # Template konfigurasi brand pengguna
        ├── templates/
        │   ├── bedah/
        │   │   ├── BedahProdukUI.tsx        # EditorialDataCard, AnimatedBarRow, AnatomyCallout, StackedYellowCaptions
        │   │   └── blender_xray_starter.py  # Skrip Blender 4.2 bpy 3D X-Ray starter (EEVEE Next + AgX)
        │   ├── cinema/
        │   │   └── CinemaPrimitives.tsx     # CinemaShot, GlassCard, CinemaLightFlash, TouchReticleHUD
        │   └── engine3d/                    # Modul Three.js 2D-in-3D siap pakai (MIT)
        │       ├── BridgeTemplate.tsx
        │       ├── CaptionOverlay.tsx
        │       ├── camera.ts
        │       ├── cardshade.ts
        │       ├── grade.ts
        │       ├── helpers3d.ts
        │       ├── ink.ts
        │       ├── lensblur.ts
        │       ├── lights.ts
        │       ├── paint.ts
        │       ├── shade.ts
        │       └── toon.ts
        └── scripts/
            ├── fetch_broll.py               # Pengunduh HD B-Roll (Pexels / Pixabay / Wikimedia Commons)
            ├── generate_vo.py               # Gemini TTS (--single-call multi-speaker + mouth energy)
            ├── align_captions.py            # gemini-3.5-transcribe word timestamps + Sync Gate
            ├── master_audio.py              # Procedural SFX + auto-ducked BGM -> -15 LUFS master WAV
            ├── short_qa.py                  # Automated frame-by-frame QA + ebur128 + 2s contact sheets
            ├── render_batch.mjs             # Cross-platform 3-Phase Remotion runner (stills/previews/video/captions)
            ├── generate_asset.py            # Nano Banana 2.1 hero asset generator
            ├── generate_bgm.py              # Lyria 3.5 + stereo synth BGM generator
            ├── generate_sfx.py              # Standalone micro-SFX WAV generator
            └── audio_dsp/                   # MIT DSP library (dsp.py, sfx_gen.py, instruments.py)
```
