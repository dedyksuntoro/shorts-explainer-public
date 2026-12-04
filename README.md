<div align="center">

<img src="assets/logo.svg" alt="Shorts Explainer Studio Logo" width="88" height="88" />

# Shorts Explainer Studio

**Studio Produksi Video Edukasi Vertikal `9:16` Berbasis AI & Kode — dari Ide hingga MP4 Siap Upload.**

[![Version](https://img.shields.io/badge/version-2.2.1-2563EB?style=for-the-badge)](./plugin.json)
[![Engine](https://img.shields.io/badge/engine-v6%20%E2%80%A2%204%20Modes-7C3AED?style=for-the-badge)](#-4-mode-engine-visual)
[![Audio](https://img.shields.io/badge/audio--15.0%20LUFS-059669?style=for-the-badge)](#-pipeline-produksi-otomatis)
[![Stack](https://img.shields.io/badge/Remotion%20%7C%20Blender%204.2%20%7C%20Three.js-0F172A?style=for-the-badge)](#-struktur-repositori)
[![AI](https://img.shields.io/badge/Gemini%20API-FACC15?style=for-the-badge&logo=google&logoColor=0F172A)](#-prasyarat-instalasi)
[![License: MIT](https://img.shields.io/badge/license-MIT-10B981?style=for-the-badge)](./LICENSE)

<p>
  <a href="#-4-mode-engine-visual">4 Mode Visual</a> •
  <a href="#-pipeline-produksi-otomatis">Arsitektur Pipeline</a> •
  <a href="#-cara-instalasi">Instalasi</a> •
  <a href="#-prasyarat-instalasi">Prasyarat</a> •
  <a href="#-contoh-prompt">Contoh Prompt</a> •
  <a href="#-kustomisasi-brand--outro">Branding</a>
</p>

</div>

---

## Mengapa Shorts Explainer Studio?

Sebagian besar generator video AI menghasilkan *slideshow* kaku, *subtitle* meleset dari suara, dan volume audio tidak konsisten. **Shorts Explainer Studio** menyatukan kekuatan **Remotion**, **Blender 4.2 LTS**, **Three.js**, dan **Google Gemini API** dalam satu alur kerja agen terstruktur dengan standar produksi siaran:

| Standar Kualitas | Bagaimana Sistem Ini Menjaminnya |
| :--- | :--- |
| **100% Sinkronisasi Suara ↔ Subtitle** | Gaya bicara dikirim terpisah lewat `speech_metadata` (tak pernah dibacakan TTS), lalu *timestamp* tiap kata diekstrak secara akustik lewat `gemini-3.5-transcribe` dengan gerbang validasi otomatis. |
| **Mastering Audio Siaran (`-15.0 LUFS`)** | `master_audio.py` meramu narasi, 12 efek suara prosedural (*whoosh, cyber_beep, pop, alert, success, kaching*, dll.), serta BGM *auto-ducked* sesuai standar loudness YouTube Shorts, Reels, & TikTok (`TP <= -1.2 dBTP`). |
| **Visual QA Berlapis** | Agen wajib memeriksa *still* setiap *beat* sebelum render penuh, lalu `short_qa.py` mengaudit setiap frame MP4 (deteksi frame hitam/putih tak terencana, *frozen span*, *loudness* `ebur128`, & *contact sheet* per 2 detik). |
| **100% Orisinal & Brand-Ready** | Mendukung kustomisasi nama channel, logo, kontak, & outro lewat `brand-config.json` (atau kartu CTA komentar generik tanpa info kontak). |

---

## 🎨 4 Mode Engine Visual

Pilih gaya visual paling cocok dengan karakter channel dan topik video Anda — semuanya mendukung resolusi **`1080×1920`** (Full HD) maupun **`1440×2560`** (2K) `30fps`:

| Mode | Gaya Visual & Keunggulan | Cocok Untuk | Estimasi Render |
| :--- | :--- | :--- | :---: |
| **Mode 1 — Photorealistic Hybrid Cinema + Studio HUD** | Memadukan **klip video HD B-roll nyata** (Pixabay / Pexels via `fetch_broll.py`) + *plate* foto DSLR makro / Octane-3D, *exponential Ken Burns dolly*, *rack-focus blur*, kartu kaca buram (*frosted glassmorphism* `GlassCard`), & radar presisi (`TouchReticleHUD`). | Fakta sains, teknologi harian, dokumenter singkat bergaya modern. | ~1,5 menit |
| **Mode 2 — Cinema 2D-in-3D Procedural Three.js** | Dunia 3D prosedural penuh di Three.js dengan *Black Ink Outline Shader*, *Two-Pass Thin-Lens Depth of Field*, *Selective HDR Bloom*, *7-Knot Color Grading*, karakter komik 2.5D *lit billboard*, & kamera 3D multi-angle. | Cerita kartun 3D independen & edukasi bergaya komik sinematik. | ~10–14 menit |
| **Mode 3 — Kartun Dialog 2.5D + 3D Backdrop** | Karakter 2D ekspresif dengan gerak bibir otomatis (*audio-reactive lip-flap*), dialog cepat 2 pembicara, kamera multi-angle (*snap-zoom, Reverse OTS, whip-pan*) di atas *3D backdrop* cerah, cutaway animasi, & *split-screen*. | Debunk mitos, komedi edukasi, storytelling ringan & *relatable*. | ~1 menit |
| **Mode 4 — Blender 4.2 3D X-Ray Product Anatomy** | Animasi mekanik & **cangkang X-Ray transparan (Fresnel PBR)** asli yang dirender *headless* di **Blender 4.2 LTS (`bpy` + EEVEE Next + AgX)**, dikomposisikan dengan kartu grafik data putih-krem (`EditorialDataCard`), callout kuning, & subtitle 2-baris. | Ulasan anatomi produk, simulasi hitungan biaya/umur pakai, perbandingan hardware & fisika terapan. | ~3 menit *(Remotion)* + Blender 3D |

---

## ⚙️ Pipeline Produksi Otomatis

```mermaid
flowchart LR
    A["Phase 0\nKickoff & Cek Prasyarat"] --> B["Phase 1\nStoryboard & Naskah Orisinal"]
    B --> C["Phase 2\nGemini TTS + Transcribe\n+ Master -15.0 LUFS"]
    C --> D["Phase 3\nVisual Engine (Mode 1–4)\n+ Inspeksi Still per Beat"]
    D --> E["Phase 4\nRender MP4 1080×1920\n+ Audit short_qa.py"]
    E --> F["Final 9:16 MP4\nSiap Upload"]
```

---

## 🚀 Cara Instalasi

Pilih metode instalasi sesuai agen coding yang Anda gunakan:

### Opsi A — Antigravity CLI *(Direkomendasikan)*
```bash
agy plugin install https://github.com/dedyksuntoro/shorts-explainer-public
```

### Opsi B — Lintas-Agent *(Antigravity, Claude Code, Cursor, Codex)*
```bash
npx skills add dedyksuntoro/shorts-explainer-public -g
```

### Opsi C — Instalasi Manual (Clone / ZIP)
- **Plugin Global Antigravity:** ekstrak isi repositori ini ke `~/.gemini/config/plugins/shorts-explainer/`
- **Skill Global:** salin folder `skills/shorts-explainer/` ke `~/.gemini/config/skills/shorts-explainer/`
- **Khusus 1 Proyek:** salin folder `skills/shorts-explainer/` ke `<proyek-anda>/.agents/skills/shorts-explainer/`

---

## 📋 Prasyarat Instalasi

Saat Anda mengetik `"mulai shorts"`, agen akan otomatis memeriksa kesiapan prasyarat berikut di komputer Anda:

1. **Node.js `>= 18`** *(Wajib — mesin render Remotion)*
   - Cek: `node -v && npx -v` · Unduh: [nodejs.org](https://nodejs.org/)
2. **Python `>= 3.10` & FFmpeg** *(Wajib — VO, transkripsi, mastering `-15 LUFS`, & QA)*
   - Paket Python: `pip install numpy pillow` *(opsional `scipy`; tanpa `scipy` otomatis memakai fallback NumPy + FFmpeg `loudnorm`)*
   - Instal FFmpeg:
     - **Arch Linux:** `sudo pacman -S ffmpeg`
     - **Ubuntu / Debian:** `sudo apt install ffmpeg`
     - **macOS:** `brew install ffmpeg`
     - **Windows:** `winget install Gyan.FFmpeg`
3. **API Key Google AI Studio (`GEMINI_API_KEY`)** *(Wajib untuk TTS & sinkronisasi subtitle)*
   - Ambil gratis di [aistudio.google.com/apikey](https://aistudio.google.com/apikey), lalu salin `.env.example` menjadi `.env` di folder proyek video Anda:
     ```env
     GEMINI_API_KEY=isi-api-key-google-ai-studio-anda

     # Opsional (Gratis & Instan) — untuk klip video HD B-roll nyata di Mode 1:
     # Login di pixabay.com lalu buka https://pixabay.com/api/docs/
     # PIXABAY_API_KEY=isi-api-key-pixabay-anda
     ```
4. **Blender 4.2 LTS** *(Opsional — hanya diperlukan jika memakai **Mode 4: 3D X-Ray Product Anatomy**)*
   - Bisa dipasang langsung lewat *package manager* OS atau versi *portable* dari [blender.org](https://www.blender.org/download/lts/4-2/).

> **Keamanan:** Jangan pernah meng-commit atau membagikan file `.env` Anda ke repositori publik.

---

## 💬 Contoh Prompt

Setelah terpasang, cukup buka agen Anda dan kirim salah satu prompt berikut:

```text
mulai shorts
```
> Agen akan mengecek prasyarat secara otomatis dan memandu pilihan topik, mode visual (1–4), gaya subtitle, serta branding.

**Atau langsung spesifik sesuai Mode Visual:**
- **Mode 4 (Blender 3D X-Ray + Grafik Data):**
  > *"Buatkan video Shorts 9:16 Mode 4 Blender 3D X-Ray tentang perbandingan SSD vs HDD 1 TB lengkap dengan simulasi umur pakai dan kartu grafik data."*
- **Mode 3 (Kartun Dialog Lucu + 3D Backdrop):**
  > *"Buat video Shorts Mode 3 kartun dialog 2 pembicara lucu debunk mitos charger HP semalaman dengan audio -15 LUFS."*
- **Mode 1 (Photorealistic Hybrid Cinema):**
  > *"Start a vertical 9:16 Photorealistic Cinema Short using Pixabay B-roll + frosted glass HUD about how fiber optic internet works."*

---

## 🎯 Kustomisasi Brand & Outro

1. **Konfigurasi Permanen (Isi Sekali untuk Semua Video):**
   - Simpan logo channel Anda (`1:1`, PNG/SVG) ke `skills/shorts-explainer/resources/logo.png`
   - Edit `skills/shorts-explainer/resources/brand-config.json`: ubah `"enabled": true`, lalu isi `brandName`, `watermarkLabel`, `"logoFile": "logo.png"`, dan tautan kontak/media sosial Anda.
2. **Tanpa Branding / Cepat per Video:**
   - Biarkan `"enabled": false` — video otomatis ditutup dengan **Kartu CTA Komentar Generik** yang bersih tanpa informasi kontak pribadi.

---

## 📁 Struktur Repositori

<details>
<summary><strong>Klik untuk melihat daftar lengkap modul, skrip, & template (43 file)</strong></summary>

```text
shorts-explainer-public/
├── LICENSE                                  # Lisensi Open-Source MIT
├── plugin.json                              # Manifest plugin Antigravity (v2.2.1)
├── README.md                                # Dokumentasi utama
├── .env.example                             # Template API key Gemini (+ opsional Pixabay/Pexels)
├── .gitignore
├── assets/
│   └── logo.svg                             # Ikon plugin
└── skills/
    └── shorts-explainer/
        ├── SKILL.md                         # Instruksi utama alur kerja agen (Engine v6)
        ├── references/
        │   ├── bedah-produk-3d-mode.md      # Panduan Mode 4: Blender 4.2 3D X-Ray + Editorial Data Cards
        │   ├── cinema-photoreal-mode.md     # Panduan Mode 1: Photorealistic Hybrid Cinema + Studio HUD
        │   ├── engine-2d-in-3d.md           # Panduan Mode 2: Three.js 2D-in-3D, Shader & Camera Grammar
        │   ├── character-story-mode.md      # Panduan Mode 3: Kartun 2.5D Dialog & Multi-Angle Camera Rig
        │   ├── google-ai-studio-audio.md    # Referensi Gemini TTS, Transcribe, BGM & -15 LUFS Mastering
        │   ├── visual-components.md         # Standar kontras, cutaway, & subtitle kinetik
        │   └── brand-outro.md               # Tata letak outro & watermark kustom
        ├── resources/
        │   ├── README.md
        │   └── brand-config.json            # Template konfigurasi brand pengguna
        ├── templates/
        │   ├── bedah/                       # Mode 4: Blender 4.2 X-Ray & Remotion Editorial UI
        │   │   ├── BedahProdukUI.tsx        # EditorialDataCard, AnimatedBarRow, AnatomyCallout, StackedYellowCaptions
        │   │   └── blender_xray_starter.py  # Skrip Blender 4.2 bpy 3D X-Ray starter (EEVEE Next + AgX)
        │   ├── cinema/                      # Mode 1: Photorealistic Motion & Glass HUD
        │   │   └── CinemaPrimitives.tsx     # CinemaShot, GlassCard, CinemaLightFlash, TouchReticleHUD
        │   └── engine3d/                    # Mode 2: Modul Three.js 2D-in-3D siap pakai (MIT)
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
            ├── fetch_broll.py               # Pengunduh HD B-Roll (Pixabay / Pexels / Wikimedia)
            ├── generate_vo.py               # Gemini TTS (--single-call multi-speaker + mouth energy)
            ├── align_captions.py            # gemini-3.5-transcribe word timestamps + Sync Gate
            ├── master_audio.py              # Procedural SFX + auto-ducked BGM -> -15.0 LUFS WAV
            ├── short_qa.py                  # Audit otomatis per frame + ebur128 + contact sheets
            ├── render_batch.mjs             # Runner Remotion 3-Phase lintas OS
            ├── generate_asset.py            # Generator hero asset
            ├── generate_bgm.py              # Generator BGM
            ├── generate_sfx.py              # Generator micro-SFX WAV
            └── audio_dsp/                   # Pustaka DSP audio prosedural (MIT)
```

</details>

---

<div align="center">
  <sub>Dibangun dengan <strong>Remotion</strong>, <strong>Blender 4.2 LTS</strong>, <strong>Three.js</strong>, dan <strong>Google Gemini API</strong> • <a href="./LICENSE">Lisensi MIT</a></sub>
</div>
