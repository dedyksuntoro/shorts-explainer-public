# Shorts Explainer Studio — Public Agent Skill & Plugin

Buat video edukasi vertikal **9:16** (`1080×1920`, `30fps`) untuk **YouTube Shorts, Instagram Reels, dan TikTok** secara terprogram menggunakan **Remotion** (React + SVG/2.5D/Three.js) dan **Google AI Studio (Gemini API)** untuk *voiceover* multi-pembicara, *subtitle* kinetik sinkron per kata secara akustik, musik latar belakang (*auto-ducking*), efek suara mikro (SFX), serta *brand outro* yang bisa dikustomisasi.

---

## ✨ Fitur Utama
- **Mode Interaktif (`mulai shorts` / `start shorts`)**: Agen otomatis memandu pemilihan topik, gaya visual, suara narator, dan *outro* sebelum membuat proyek.
- **Mode Story Karakter Kartun 2.5D**: Karakter ekspresif dengan gerak bibir otomatis (*audio-reactive lip-flap*), *multi-angle camera rig* (wide, close-up OTS, macro cutaway, split-screen), dan dialog 2 pembicara dalam **1 panggilan API TTS** (`--single-call`).
- **100% Sinkronisasi Suara ↔ Subtitle**: Menggunakan `gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts` (`speech_metadata`) dan timestamp akustik per kata dari `gemini-3.5-transcribe` lengkap dengan *Sync Verification Gate*.
- **QA Visual Wajib Tiap Adegan**: Agen otomatis merender & memeriksa *still frame* per adegan sebelum render MP4 final.
- **Brand Watermark & Outro Fleksibel**: Bisa diisi logo, website, dan media sosial channel Anda sendiri—atau dilewati untuk memakai kartu CTA komentar generik.

---

## 📋 Prasyarat Instalasi (Wajib Disiapkan Pengguna)

Pastikan 3 syarat berikut sudah tersedia di komputer Anda:

### 1. Node.js (v18 atau lebih baru)
Digunakan oleh **Remotion** untuk merender animasi React/SVG menjadi video MP4.
- Cek versi: `node -v` dan `npx -v`
- Unduh di: https://nodejs.org/

### 2. Python 3 (v3.10+) & FFmpeg
Digunakan untuk skrip generator *voiceover*, transkripsi kata akustik, *micro-SFX*, musik latar belakang, dan verifikasi video (`ffprobe`).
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

### 3. API Key Google AI Studio (`GEMINI_API_KEY`)
Digunakan untuk menghasilkan *voiceover* (TTS) dan sinkronisasi *subtitle* per kata.
1. Ambil API key gratis di https://aistudio.google.com/apikey.
2. Di folder proyek video Anda nanti, salin `.env.example` menjadi `.env` (atau set sebagai *environment variable*):
   ```env
   GEMINI_API_KEY=isi-api-key-google-ai-studio-anda-di-sini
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
  Ekstrak seluruh isi folder plugin ke:
  ```text
  ~/.gemini/config/plugins/shorts-explainer/
  ```
- **Atau pasang langsung sebagai Skill Global:**
  Salin folder `skills/shorts-explainer/` ke:
  ```text
  ~/.gemini/config/skills/shorts-explainer/
  ```
- **Atau khusus 1 proyek saja:**
  Salin folder `skills/shorts-explainer/` ke:
  ```text
  <folder-proyek-anda>/.agents/skills/shorts-explainer/
  ```

---

## 🎨 Kustomisasi Brand, Logo & Outro (Opsional)

Anda punya **2 cara** untuk memasang logo & kontak channel sendiri di akhir video:

1. **Cara Permanen (Isi Sekali untuk Semua Video):**
   - Letakkan file logo Anda (format `.png` atau `.svg`, disarankan rasio 1:1) ke:
     `skills/shorts-explainer/resources/logo.png`
   - Edit file `skills/shorts-explainer/resources/brand-config.json`:
     - Ubah `"enabled": true`
     - Isi `brandName`, `watermarkLabel`, `"logoFile": "logo.png"`, dan daftar `contacts` (Web, Instagram, TikTok, YouTube, Facebook, WhatsApp/Email—hapus baris yang tidak perlu).
2. **Cara Cepat per Video:**
   - Cukup ketik `"mulai shorts"` dan masukkan nama brand/logo saat agen menanyakan konfigurasi di awal sesi. Jika tidak ingin memakai *outro* brand, cukup pilih **lewatkan** (*skip*) untuk memakai kartu ajakan komentar standar.

---

## ▶️ Cara Menggunakan

Buka Antigravity (atau agent coding Anda), lalu kirim prompt seperti:
- `"mulai shorts"` *(agen akan mengecek syarat 1–3 otomatis & memandu langkah demi langkah)*
- `"Buatkan video Shorts kartun 2 karakter tentang mitos: cas HP semalaman bikin baterai rusak"`
- `"Start a vertical explainer Short explaining how Wi-Fi passes through concrete walls"`

---

## 📁 Struktur Paket

```text
shorts-explainer-public/
├── plugin.json                              # Manifest plugin Antigravity
├── README.md                                # Panduan ini
├── .env.example                             # Template API key Google AI Studio
├── .gitignore
├── assets/
│   └── logo.svg                             # Ikon plugin generik
└── skills/
    └── shorts-explainer/
        ├── SKILL.md                         # Instruksi utama alur kerja agen
        ├── references/
        │   ├── brand-outro.md               # Aturan tata letak outro & watermark kustom
        │   ├── character-story-mode.md      # Panduan kartun 2.5D & multi-angle camera rig
        │   ├── google-ai-studio-audio.md    # Referensi Gemini TTS, Transcribe, & BGM
        │   └── visual-components.md         # Standar kontras, cutaway, & subtitle kinetik
        ├── resources/
        │   ├── README.md                    # Panduan penempatan logo channel
        │   └── brand-config.json            # Template konfigurasi brand pengguna
        └── scripts/
            ├── generate_vo.py               # Generator TTS (single-call multi-speaker & beat mode)
            ├── align_captions.py            # Timestamp kata akustik + Sync Gate
            ├── generate_asset.py            # Generator aset gambar (Nano Banana 2.1)
            ├── generate_bgm.py              # Generator BGM (Lyria 3.5 + synth stereo fallback)
            └── generate_sfx.py              # Generator micro-SFX (pop, whoosh, alert, success)
```
