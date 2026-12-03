# Customizable Brand Outro & Watermark Guide

Every Short ends with a dedicated **3.5–4.5 second closing beat** immediately
after the spoken narration & Comment CTA finishes.

This public skill does **not** hardcode any personal logo or contact details.
Instead, it reads user configuration from
[../resources/brand-config.json](../resources/brand-config.json) (or asks the
user during Phase 0 Interactive Kickoff).

---

## Mode 1: Custom Brand Outro (`brand-config.json` -> `"enabled": true`)

Users can configure their own channel identity once in
`resources/brand-config.json` (and optionally drop their logo image into
`resources/logo.png` or `resources/logo.svg`):

```json
{
  "enabled": true,
  "brandName": "Your Channel Name",
  "watermarkLabel": "yourchannel",
  "logoFile": "logo.png",
  "tagline": "FOLLOW & CONTACT US",
  "contacts": [
    { "type": "web", "label": "Website", "value": "yourdomain.com" },
    { "type": "instagram", "label": "Instagram", "value": "@yourhandle" },
    { "type": "youtube", "label": "YouTube", "value": "@yourchannel" },
    { "type": "whatsapp", "label": "WhatsApp", "value": "+62xxxxxxxxxxx" }
  ],
  "defaultCtaTitle": "💬 Have Another Topic Idea?",
  "defaultCtaSub": "Drop it in the comments below! 👇"
}
```

### Supported Contact Icon Types
Map each `type` to a crisp vector SVG icon:
- `web` — Globe icon (`#38BDF8`)
- `instagram` — Camera/rounded-square icon (`#F472B6`)
- `facebook` — Facebook `f` icon (`#60A5FA`)
- `tiktok` — Music note icon (`#2DD4BF`)
- `youtube` — Play button icon (`#F87171`)
- `whatsapp` — Chat bubble icon (`#4ADE80`)
- `email` — Envelope icon (`#FACC15`)

### Logo Handling & Contrast Guardrail
- If `logoFile` is provided, copy it into `public/assets/` of the Remotion
  project and render it inside a circular frame with `backgroundColor: "#FFFFFF"`
  (important: transparent cut-out PNG logos become invisible on dark pills if
  `backgroundColor` is omitted!).
- If `logoFile` is empty, automatically render a crisp circular monogram badge
  using the first letter(s) of `brandName` so it still looks studio-grade.

---

## Mode 2: Generic Comment CTA End-Card (`"enabled": false`)

If the user skips custom branding, render a sleek **3.5-second Comment CTA
End-Card** (no watermark pill or contact list):
- Centered animated speech-bubble / lightning badge.
- Bold topic-specific engagement prompt (e.g., *"💬 Punya Mitos Teknologi Lain
  yang Mau Dibongkar?"* / *"💬 What Topic Should We Break Down Next?"*).
- Clear action subtitle (*"Tulis ide kamu di kolom komentar! 👇"*).
- Subtle Follow / Subscribe reminder pill.

---

## Outro Visual Layout Rules (`1080 × 1920`)

- Keep all logo, title, contact cards, and CTA banners comfortably inside the
  Shorts safe zone (`top >= 180px`, `bottom >= 340px`, `left >= 64px`,
  `right >= 155px` — centered nicely with `paddingLeft: 100, paddingRight: 100`).
- Animate the logo/badge with a crisp `spring` pop + subtle glowing pulse ring
  and a gentle `sfx/success.wav` chime (`volume={0.22–0.26}`).
- Stagger contact cards 5–6 frames apart with smooth horizontal slide-in.
- Swell the background music (`bgm.wav`) gently during the outro and fade it to
  `0` over the final 1 second.
- Do **not** render spoken subtitles over the closing outro card.
