// Editorial Product Anatomy & 3D X-Ray UI Primitives (Mode 4 — Reusable Template)
// Composite seamlessly over headless Blender 4.2 3D X-Ray PBR animations (<OffthreadVideo>).
import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export interface WordCaption {
  text: string;
  startMs: number;
  endMs: number;
}

export const BEDAH_SAFE = { top: 155, bottom: 350, left: 54, right: 145 } as const;

/** Smooth slow-orbit Blender 3D X-Ray video layer with subtle editorial vignette */
export const Blender3DLayer: React.FC<{
  src: string;
  playbackRate?: number;
  fadeInFrames?: number;
  zoomFrom?: number;
  zoomTo?: number;
  durationInFrames: number;
  topScrimOpacity?: number;
}> = ({
  src,
  playbackRate = 0.5,
  fadeInFrames = 8,
  zoomFrom = 1.0,
  zoomTo = 1.04,
  durationInFrames,
  topScrimOpacity = 0.42,
}) => {
  const frame = useCurrentFrame();
  const opacity =
    fadeInFrames > 0
      ? interpolate(frame, [0, fadeInFrames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : 1;
  const scale = interpolate(frame, [0, Math.max(1, durationInFrames)], [zoomFrom, zoomTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.sin),
  });

  return (
    <AbsoluteFill style={{ opacity, overflow: "hidden", backgroundColor: "#525252" }}>
      <AbsoluteFill style={{ transform: `scale(${scale.toFixed(4)})` }}>
        <OffthreadVideo
          src={staticFile(src)}
          muted
          playbackRate={playbackRate}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          pointerEvents: "none",
          background: `linear-gradient(180deg, rgba(15,23,42,${topScrimOpacity}) 0%, rgba(15,23,42,0.04) 28%, rgba(15,23,42,0.04) 72%, rgba(15,23,42,0.44) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};

/** Editorial Channel Watermark + Optional VISUALISASI 3D tag */
export const BedahWatermark: React.FC<{
  logoSrc?: string;
  label?: string;
  illustrationTag?: string;
  showIllustrationTag?: boolean;
}> = ({
  logoSrc,
  label = "Your Channel Name",
  illustrationTag = "VISUALISASI 3D",
  showIllustrationTag = true,
}) => (
  <div
    style={{
      position: "absolute",
      top: 162,
      right: 54,
      display: "flex",
      flexDirection: "column",
      alignItems: "flex-end",
      gap: 10,
      pointerEvents: "none",
      zIndex: 960,
      fontFamily: "'Poppins', Inter, system-ui, sans-serif",
    }}
  >
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 10,
        backgroundColor: "rgba(15, 23, 42, 0.88)",
        border: "2px solid rgba(250, 204, 21, 0.72)",
        borderRadius: 999,
        padding: "7px 18px 7px 10px",
        boxShadow: "0 8px 24px rgba(0,0,0,0.32)",
      }}
    >
      {logoSrc && (
        <Img
          src={staticFile(logoSrc)}
          style={{
            width: 30,
            height: 30,
            borderRadius: "50%",
            objectFit: "cover",
            backgroundColor: "#FFFFFF",
          }}
        />
      )}
      <span style={{ color: "#FFFFFF", fontSize: 21, fontWeight: 800, letterSpacing: -0.2 }}>
        {label}
      </span>
    </div>
    {showIllustrationTag && (
      <div
        style={{
          backgroundColor: "#FACC15",
          color: "#0F172A",
          fontSize: 16,
          fontWeight: 900,
          letterSpacing: 1.2,
          padding: "4px 12px",
          borderRadius: 8,
          boxShadow: "0 4px 12px rgba(0,0,0,0.22)",
        }}
      >
        {illustrationTag}
      </div>
    )}
  </div>
);

/** Tracked Uppercase Metadata Eyebrow + Crisp Headline */
export const EyebrowHeadline: React.FC<{
  eyebrow: string;
  title: string;
  badgeText?: string;
  badgeBg?: string;
  badgeColor?: string;
  delayFrames?: number;
}> = ({ eyebrow, title, badgeText, badgeBg = "#EF4444", badgeColor = "#FFFFFF", delayFrames = 2 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame: Math.max(0, frame - delayFrames), fps, config: { damping: 16, stiffness: 190 } });

  return (
    <div
      style={{
        position: "absolute",
        top: 232,
        left: BEDAH_SAFE.left,
        right: 260,
        opacity: enter,
        transform: `translateY(${interpolate(enter, [0, 1], [18, 0])}px)`,
        fontFamily: "'Poppins', Inter, system-ui, sans-serif",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          color: "#E2E8F0",
          fontSize: 18,
          fontWeight: 800,
          letterSpacing: 2.2,
          textTransform: "uppercase",
          textShadow: "0 2px 10px rgba(0,0,0,0.65)",
        }}
      >
        {eyebrow}
      </div>
      <div
        style={{
          color: "#FFFFFF",
          fontSize: 40,
          fontWeight: 900,
          lineHeight: 1.15,
          marginTop: 6,
          textShadow: "0 4px 18px rgba(0,0,0,0.68)",
        }}
      >
        {title}
      </div>
      {badgeText && (
        <div
          style={{
            display: "inline-block",
            marginTop: 10,
            backgroundColor: badgeBg,
            color: badgeColor,
            fontSize: 20,
            fontWeight: 900,
            padding: "5px 14px",
            borderRadius: 10,
            boxShadow: "0 6px 18px rgba(0,0,0,0.32)",
          }}
        >
          {badgeText}
        </div>
      )}
    </div>
  );
};

/** Signature White-Cream Rounded Editorial Infographic Card (#FAF9F6) */
export const EditorialDataCard: React.FC<{
  title: string;
  children: React.ReactNode;
  footnote?: string;
  top?: number;
  delayFrames?: number;
}> = ({ title, children, footnote, top = 365, delayFrames = 6 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame: Math.max(0, frame - delayFrames), fps, config: { damping: 15, stiffness: 185 } });

  return (
    <div
      style={{
        position: "absolute",
        top,
        left: BEDAH_SAFE.left,
        right: BEDAH_SAFE.right,
        backgroundColor: "#FAF9F6",
        borderRadius: 26,
        padding: "24px 28px 20px 28px",
        boxShadow: "0 22px 54px rgba(15, 23, 42, 0.38)",
        border: "2px solid rgba(15, 23, 42, 0.08)",
        opacity: enter,
        transform: `translateY(${interpolate(enter, [0, 1], [28, 0])}px) scale(${interpolate(enter, [0, 1], [0.95, 1])})`,
        fontFamily: "'Poppins', Inter, system-ui, sans-serif",
      }}
    >
      <div style={{ color: "#0F172A", fontSize: 28, fontWeight: 900, letterSpacing: 0.4, marginBottom: 16 }}>
        {title}
      </div>
      {children}
      {footnote && (
        <div
          style={{
            marginTop: 14,
            paddingTop: 10,
            borderTop: "1.5px solid #E2E8F0",
            color: "#475569",
            fontSize: 16,
            fontWeight: 600,
            lineHeight: 1.35,
          }}
        >
          {footnote}
        </div>
      )}
    </div>
  );
};

/** Animated Horizontal Comparison Bar Row inside EditorialDataCard */
export const AnimatedBarRow: React.FC<{
  dotColor: string;
  label: string;
  barText: string;
  fillPercent: number;
  barColor: string;
  rightValue: string;
  rightPillBg?: string;
  rightPillColor?: string;
  delayFrames?: number;
}> = ({
  dotColor,
  label,
  barText,
  fillPercent,
  barColor,
  rightValue,
  rightPillBg,
  rightPillColor = "#0F172A",
  delayFrames = 14,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const grow = spring({ frame: Math.max(0, frame - delayFrames), fps, config: { damping: 16, stiffness: 130 } });

  return (
    <div style={{ marginBottom: 16 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
        <div style={{ width: 14, height: 14, borderRadius: 4, backgroundColor: dotColor }} />
        <span style={{ color: "#0F172A", fontSize: 21, fontWeight: 800 }}>{label}</span>
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <div
          style={{
            flex: 1,
            height: 44,
            backgroundColor: "#E2E8F0",
            borderRadius: 10,
            overflow: "hidden",
            position: "relative",
            display: "flex",
            alignItems: "center",
          }}
        >
          <div
            style={{
              width: `${Math.max(8, fillPercent * grow)}%`,
              height: "100%",
              backgroundColor: barColor,
              borderRadius: 10,
              display: "flex",
              alignItems: "center",
              paddingLeft: fillPercent >= 38 ? 14 : 0,
              whiteSpace: "nowrap",
              flexShrink: 0,
            }}
          >
            {fillPercent >= 38 && (
              <span style={{ color: "#FFFFFF", fontSize: 18, fontWeight: 800 }}>{barText}</span>
            )}
          </div>
          {fillPercent < 38 && (
            <span style={{ color: "#334155", fontSize: 17, fontWeight: 800, marginLeft: 12, whiteSpace: "nowrap" }}>
              {barText}
            </span>
          )}
        </div>
        <div
          style={{
            backgroundColor: rightPillBg || "transparent",
            color: rightPillColor,
            fontSize: 22,
            fontWeight: 900,
            padding: rightPillBg ? "6px 12px" : "0 4px",
            borderRadius: 10,
            whiteSpace: "nowrap",
          }}
        >
          {rightValue}
        </div>
      </div>
    </div>
  );
};

/** Technical 3D Anatomy Pointer Callout */
export const AnatomyCallout: React.FC<{
  targetX: number;
  targetY: number;
  labelX: number;
  labelY: number;
  label: string;
  sublabel?: string;
  tone?: "yellow" | "dark" | "red";
  delayFrames?: number;
}> = ({ targetX, targetY, labelX, labelY, label, sublabel, tone = "yellow", delayFrames = 18 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: Math.max(0, frame - delayFrames), fps, config: { damping: 14, stiffness: 205 } });

  const bg = tone === "yellow" ? "#FACC15" : tone === "red" ? "#DC2626" : "rgba(15, 23, 42, 0.92)";
  const fg = tone === "yellow" ? "#0F172A" : "#FFFFFF";
  const lineCol = tone === "red" ? "#F87171" : "#FACC15";

  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <line x1={targetX} y1={targetY} x2={labelX + 80} y2={labelY + 26} stroke={lineCol} strokeWidth={3.5} opacity={pop} />
        <circle cx={targetX} cy={targetY} r={14 * pop} fill="none" stroke={lineCol} strokeWidth={3} opacity={0.75} />
        <circle cx={targetX} cy={targetY} r={7 * pop} fill={lineCol} stroke="#FFFFFF" strokeWidth={2.5} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: labelX,
          top: labelY,
          backgroundColor: bg,
          color: fg,
          borderRadius: 12,
          padding: "8px 16px",
          opacity: pop,
          transform: `scale(${interpolate(pop, [0, 1], [0.86, 1])})`,
          boxShadow: "0 10px 26px rgba(0,0,0,0.34)",
          border: tone === "dark" ? "2px solid rgba(255,255,255,0.22)" : "2px solid rgba(15,23,42,0.18)",
          fontFamily: "'Poppins', Inter, system-ui, sans-serif",
        }}
      >
        <div style={{ fontSize: 21, fontWeight: 900, letterSpacing: 0.3 }}>{label}</div>
        {sublabel && <div style={{ fontSize: 16, fontWeight: 700, opacity: 0.88, marginTop: 1 }}>{sublabel}</div>}
      </div>
    </div>
  );
};

/** 2-Line Stacked Dark-Pill Captions with Vivid Yellow Active Word Highlight */
export const StackedYellowCaptions: React.FC<{
  captions: WordCaption[];
  bottomOffset?: number;
}> = ({ captions, bottomOffset = 375 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowMs = (frame / fps) * 1000;

  const chunks: WordCaption[][] = [];
  let cur: WordCaption[] = [];
  for (let i = 0; i < captions.length; i++) {
    const w = captions[i];
    cur.push(w);
    const endsPunct = /[.!?,;:]$/.test(w.text);
    const nextGap = i + 1 < captions.length ? captions[i + 1].startMs - w.endMs : 9999;
    if (cur.length >= 6 || (cur.length >= 3 && (endsPunct || nextGap > 340))) {
      chunks.push(cur);
      cur = [];
    }
  }
  if (cur.length > 0) chunks.push(cur);

  const activeChunk = chunks.find(
    (c) => nowMs >= c[0].startMs - 40 && nowMs <= c[c.length - 1].endMs + 220
  );
  if (!activeChunk) return null;

  const mid = activeChunk.length > 3 ? Math.ceil(activeChunk.length / 2) : activeChunk.length;
  const rows = activeChunk.length > 3 ? [activeChunk.slice(0, mid), activeChunk.slice(mid)] : [activeChunk];

  return (
    <div
      style={{
        position: "absolute",
        bottom: bottomOffset,
        left: 60,
        right: 120,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 8,
        pointerEvents: "none",
        zIndex: 980,
        fontFamily: "'Poppins', Inter, system-ui, sans-serif",
      }}
    >
      {rows.map((row, rIdx) => (
        <div
          key={rIdx}
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 10,
            backgroundColor: "rgba(15, 23, 42, 0.90)",
            padding: "8px 18px",
            borderRadius: 16,
            boxShadow: "0 10px 28px rgba(0,0,0,0.42)",
          }}
        >
          {row.map((w, wIdx) => {
            const isActive = nowMs >= w.startMs - 30 && nowMs <= w.endMs + 70;
            return (
              <span
                key={`${rIdx}-${wIdx}`}
                style={{
                  backgroundColor: isActive ? "#FACC15" : "transparent",
                  color: isActive ? "#0F172A" : "#FFFFFF",
                  fontSize: 38,
                  fontWeight: 900,
                  padding: isActive ? "1px 11px" : "1px 2px",
                  borderRadius: 10,
                  lineHeight: 1.15,
                  transform: isActive ? "scale(1.06)" : "scale(1)",
                  display: "inline-block",
                }}
              >
                {w.text}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};
