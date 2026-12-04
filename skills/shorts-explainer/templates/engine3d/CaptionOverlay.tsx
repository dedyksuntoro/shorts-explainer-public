// Dual-Mode Caption Overlay for Vertical 9:16 Shorts:
// - variant="comic-stroke" : Poppins 900 pure white + 7px crisp black stroke + 1.12x micro-pop
//                            (zero heavy black pill box; supports Transparent WebM & Green Screen MP4 export!)
// - variant="kinetic-chip" : Dark navy studio pill with exact single-word #FACC15 yellow highlight
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";

export type WordCaption = { text: string; startMs: number; endMs: number };

export function chunkWords(words: WordCaption[], maxWords = 2, maxChars = 16): WordCaption[][] {
  const chunks: WordCaption[][] = [];
  let cur: WordCaption[] = [];
  let len = 0;
  for (const w of words) {
    const next = len + (cur.length ? 1 : 0) + w.text.length;
    if (cur.length > 0 && (cur.length >= maxWords || next > maxChars)) {
      chunks.push(cur);
      cur = [];
      len = 0;
    }
    cur.push(w);
    len += (cur.length > 1 ? 1 : 0) + w.text.length;
    if (/[.!?,;:]$/.test(w.text)) {
      chunks.push(cur);
      cur = [];
      len = 0;
    }
  }
  if (cur.length > 0) chunks.push(cur);
  return chunks;
}

export const DualCaptionOverlay: React.FC<{
  captions: WordCaption[];
  variant?: "comic-stroke" | "kinetic-chip";
  /** Use "transparent" for VP9 alpha overlay or "#00FF00" for Green Screen MP4 */
  bg?: string;
  bottomOffset?: number;
}> = ({ captions, variant = "comic-stroke", bg = "transparent", bottomOffset }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentMs = (frame / fps) * 1000;

  const isComic = variant === "comic-stroke";
  const chunks = React.useMemo(
    () => chunkWords(captions, isComic ? 2 : 4, isComic ? 16 : 25),
    [captions, isComic]
  );

  let activeChunk: WordCaption[] | undefined;
  for (const chunk of chunks) {
    if (currentMs >= chunk[0].startMs && currentMs <= chunk[chunk.length - 1].endMs + (isComic ? 40 : 140)) {
      activeChunk = chunk;
    }
  }

  if (!activeChunk) {
    return bg !== "transparent" ? <AbsoluteFill style={{ backgroundColor: bg }} /> : null;
  }

  if (isComic) {
    const elapsedSec = Math.max(0, (currentMs - activeChunk[0].startMs) / 1000);
    const popProgress = Math.min(1, elapsedSec / 0.08);
    const popScale = 1 + 0.12 * Math.pow(1 - popProgress, 2);

    return (
      <AbsoluteFill
        style={{
          backgroundColor: bg,
          justifyContent: "flex-end",
          alignItems: "center",
          paddingBottom: bottomOffset ?? 490,
          pointerEvents: "none",
          zIndex: 999,
        }}
      >
        <span
          style={{
            fontFamily: "'Poppins', 'Montserrat', Inter, 'Segoe UI', sans-serif",
            fontWeight: 900,
            fontSize: 66,
            lineHeight: 1.15,
            color: "#ffffff",
            WebkitTextStroke: "7px #000000",
            paintOrder: "stroke fill",
            textShadow: "0 6px 16px rgba(0,0,0,0.65)",
            letterSpacing: "0.5px",
            textAlign: "center",
            maxWidth: "82%",
            transform: `scale(${popScale.toFixed(3)})`,
            display: "inline-block",
          }}
        >
          {activeChunk.map((w) => w.text).join(" ")}
        </span>
      </AbsoluteFill>
    );
  }

  // Classic Kinetic Single-Word Yellow Highlight Chip
  let activeIdx = -1;
  for (let i = 0; i < activeChunk.length; i++) {
    if (currentMs >= activeChunk[i].startMs && currentMs < activeChunk[i].endMs) activeIdx = i;
  }
  if (activeIdx === -1) {
    for (let i = activeChunk.length - 1; i >= 0; i--) {
      if (currentMs >= activeChunk[i].startMs) {
        activeIdx = i;
        break;
      }
    }
  }

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: bottomOffset ?? 365,
        paddingLeft: 60,
        paddingRight: 155,
        pointerEvents: "none",
        zIndex: 999,
      }}
    >
      <div
        style={{
          backgroundColor: "rgba(15, 23, 42, 0.94)",
          borderRadius: 20,
          padding: "13px 22px",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: "6px 10px",
          maxWidth: 820,
          boxShadow: "0 14px 36px rgba(15, 23, 42, 0.35)",
          border: "2px solid rgba(255, 255, 255, 0.14)",
        }}
      >
        {activeChunk.map((w, idx) => {
          const isActive = idx === activeIdx;
          return (
            <span
              key={`${w.startMs}-${idx}`}
              style={{
                fontFamily: "Inter, system-ui, sans-serif",
                fontSize: 40,
                fontWeight: 900,
                lineHeight: 1.2,
                color: isActive ? "#0F172A" : "#F8FAFC",
                backgroundColor: isActive ? "#FACC15" : "transparent",
                padding: isActive ? "3px 12px" : "3px 4px",
                borderRadius: 10,
                transform: isActive ? "scale(1.05)" : "scale(1)",
              }}
            >
              {w.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
