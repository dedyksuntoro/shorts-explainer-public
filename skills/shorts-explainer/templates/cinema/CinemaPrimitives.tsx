// Cinema Motion & Frosted Glassmorphism HUD Primitives for Shorts Explainer v5.
// Synthesizes best practices from remotion-cinematic-skill, remotion-dev/skills, and short-video-maker:
// - Photorealistic Shot Container (`CinemaShot`): supports real HD MP4 B-roll (<OffthreadVideo>) OR
//   photorealistic DSLR / Octane-3D plates (<Img>) with organic exponential Ken Burns dolly, pan,
//   subtle handheld breathing, rack-focus entry blur, filmic vignette, and light-leak flash transitions.
// - Frosted Apple/Vox `GlassCard` HUD (`backdropFilter: blur(18px)` + crisp specular hairline border)
// - Staggered physics-spring typography (`CinemaTitleCard`, `TelemetryPill`, `TouchTargetReticle`, `SplitCinemaFrame`)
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

export const CINEMA_SAFE = { top: 165, bottom: 365, left: 56, right: 150 } as const;

export interface CinemaShotProps {
  /** Path inside public/ — supports .jpg/.png/.webp plates OR .mp4/.webm real HD B-roll clips */
  src: string;
  /** Starting scale (e.g. 1.04) -> ending scale (e.g. 1.18) for organic exponential dolly */
  zoomFrom?: number;
  zoomTo?: number;
  /** Horizontal pan in px across shot duration */
  panXFrom?: number;
  panXTo?: number;
  /** Vertical pan in px across shot duration */
  panYFrom?: number;
  panYTo?: number;
  /** Subtle camera roll in degrees */
  rollFrom?: number;
  rollTo?: number;
  /** Duration of this shot in frames (for smooth curve pacing) */
  durationInFrames: number;
  /** Optional filmic rack-focus entrance blur in px (settles smoothly to 0 over first 10f) */
  rackFocusPx?: number;
  /** Optional smooth crossfade-in frames at shot start */
  fadeInFrames?: number;
  /** Subtle bottom/top gradient scrim for crystal-clear foreground typography contrast */
  scrimOpacity?: number;
  /** Optional warm/cool cinema color tint overlay (e.g. "rgba(14, 165, 233, 0.08)") */
  tintColor?: string;
  /** Optional foreground HUD / animated SVG overlay children */
  children?: React.ReactNode;
}

export const CinemaShot: React.FC<CinemaShotProps> = ({
  src,
  zoomFrom = 1.03,
  zoomTo = 1.15,
  panXFrom = 0,
  panXTo = 0,
  panYFrom = 0,
  panYTo = 0,
  rollFrom = 0,
  rollTo = 0,
  durationInFrames,
  rackFocusPx = 0,
  fadeInFrames = 8,
  scrimOpacity = 0.52,
  tintColor,
  children,
}) => {
  const frame = useCurrentFrame();
  const isVideo = /\.(mp4|webm|mov)$/i.test(src);

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.sin),
  });

  // Subtle organic micro-breathing camera feel (never static/frozen!)
  const breatheX = Math.sin(frame * 0.045) * 3.5;
  const breatheY = Math.cos(frame * 0.038) * 2.5;

  const scale = zoomFrom * Math.pow(zoomTo / zoomFrom, progress);
  const tx = interpolate(progress, [0, 1], [panXFrom, panXTo]) + breatheX;
  const ty = interpolate(progress, [0, 1], [panYFrom, panYTo]) + breatheY;
  const rot = interpolate(progress, [0, 1], [rollFrom, rollTo]);

  const opacity =
    fadeInFrames > 0
      ? interpolate(frame, [0, fadeInFrames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : 1;

  const blurPx =
    rackFocusPx > 0
      ? interpolate(frame, [0, 10], [rackFocusPx, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.out(Easing.cubic),
        })
      : 0;

  const mediaStyle: React.CSSProperties = {
    width: "100%",
    height: "100%",
    objectFit: "cover",
    transform: `translate(${tx.toFixed(2)}px, ${ty.toFixed(2)}px) scale(${scale.toFixed(4)}) rotate(${rot.toFixed(2)}deg)`,
    filter: blurPx > 0.15 ? `blur(${blurPx.toFixed(1)}px)` : undefined,
  };

  return (
    <AbsoluteFill style={{ opacity, overflow: "hidden", backgroundColor: "#060a14" }}>
      {/* Photorealistic Video B-Roll or DSLR / Octane-3D Plate */}
      <AbsoluteFill style={{ inset: -24 }}>
        {isVideo ? (
          <OffthreadVideo src={staticFile(src)} muted style={mediaStyle} />
        ) : (
          <Img src={staticFile(src)} style={mediaStyle} />
        )}
      </AbsoluteFill>

      {/* Optional Film Color Grade Tint */}
      {tintColor && (
        <AbsoluteFill style={{ backgroundColor: tintColor, mixBlendMode: "screen", pointerEvents: "none" }} />
      )}

      {/* Cinema Vignette + Top/Bottom Contrast Scrim for Crisp Typography */}
      <AbsoluteFill
        style={{
          pointerEvents: "none",
          background: `linear-gradient(180deg, rgba(6,10,20,${(scrimOpacity * 0.85).toFixed(2)}) 0%, rgba(6,10,20,0.06) 28%, rgba(6,10,20,0.08) 64%, rgba(6,10,20,${(scrimOpacity * 1.15).toFixed(2)}) 100%)`,
        }}
      />

      {children}
    </AbsoluteFill>
  );
};

/** Frosted Glassmorphism HUD Card (Apple Keynote / Vox Tech Style) */
export const GlassCard: React.FC<{
  children: React.ReactNode;
  accent?: string;
  delayFrames?: number;
  style?: React.CSSProperties;
}> = ({ children, accent = "rgba(56, 189, 248, 0.55)", delayFrames = 0, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({
    frame: Math.max(0, frame - delayFrames),
    fps,
    config: { damping: 16, stiffness: 195 },
  });

  return (
    <div
      style={{
        backgroundColor: "rgba(9, 14, 28, 0.72)",
        backdropFilter: "blur(18px)",
        WebkitBackdropFilter: "blur(18px)",
        border: `2px solid ${accent}`,
        boxShadow: `0 20px 50px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.16)`,
        borderRadius: 24,
        padding: "20px 26px",
        opacity: enter,
        transform: `translateY(${interpolate(enter, [0, 1], [24, 0])}px) scale(${interpolate(enter, [0, 1], [0.95, 1])})`,
        fontFamily: "'Poppins', Inter, system-ui, sans-serif",
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** Animated Optical Light-Leak / Exposure Flash Transition (4-6 frames) */
export const CinemaLightFlash: React.FC<{
  atFrame: number;
  color?: string;
  duration?: number;
}> = ({ atFrame, color = "#fff7ed", duration = 6 }) => {
  const frame = useCurrentFrame();
  const dt = frame - atFrame;
  if (dt < 0 || dt >= duration) return null;
  const opacity = interpolate(dt, [0, 1, duration - 1], [0.92, 0.85, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 45%, #ffffff 0%, ${color} 55%, rgba(56,189,248,0.4) 100%)`,
        opacity,
        pointerEvents: "none",
        zIndex: 950,
      }}
    />
  );
};

/** Animated Sci-Fi / Tech Target Reticle + Coordinate Tracker over Photorealistic Surfaces */
export const TouchReticleHUD: React.FC<{
  x: number;
  y: number;
  label: string;
  sublabel?: string;
  color?: string;
  delayFrames?: number;
}> = ({ x, y, label, sublabel, color = "#38bdf8", delayFrames = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f = Math.max(0, frame - delayFrames);
  const pop = spring({ frame: f, fps, config: { damping: 14, stiffness: 210 } });
  const pulse = (f * 0.045) % 1;

  const pillLeft = Math.min(x + 66, 560);
  const kneeX = Math.max(x + 38, pillLeft + 16);

  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        {/* Expanding Ripple Wave */}
        <circle
          cx={x}
          cy={y}
          r={24 + pulse * 110}
          fill="none"
          stroke={color}
          strokeWidth={4}
          opacity={(1 - pulse) * 0.85 * pop}
        />
        <circle
          cx={x}
          cy={y}
          r={24 + ((pulse + 0.5) % 1) * 110}
          fill="none"
          stroke={color}
          strokeWidth={3}
          opacity={(1 - ((pulse + 0.5) % 1)) * 0.65 * pop}
        />
        {/* Precision Tech Crosshair */}
        <circle cx={x} cy={y} r={22 * pop} fill="none" stroke={color} strokeWidth={3.5} strokeDasharray="8 6" />
        <circle cx={x} cy={y} r={8 * pop} fill={color} stroke="#ffffff" strokeWidth={2.5} />
        {/* Crisp Angled Leader Line anchored directly into the HUD pill */}
        <polyline
          points={`${x + 16},${y - 16} ${kneeX},${y - 76} ${kneeX + 26},${y - 76}`}
          fill="none"
          stroke={color}
          strokeWidth={3.5}
          strokeLinecap="round"
          strokeLinejoin="round"
          opacity={pop}
        />
      </svg>
      <div
        style={{
          position: "absolute",
          left: pillLeft,
          top: y - 144,
          backgroundColor: "rgba(9, 14, 28, 0.84)",
          backdropFilter: "blur(12px)",
          border: `2px solid ${color}`,
          borderRadius: 14,
          padding: "8px 16px",
          opacity: pop,
          transform: `scale(${interpolate(pop, [0, 1], [0.85, 1])})`,
          fontFamily: "'Poppins', Inter, system-ui, sans-serif",
          boxShadow: "0 10px 28px rgba(0,0,0,0.45)",
        }}
      >
        <div style={{ color, fontSize: 22, fontWeight: 900, letterSpacing: 0.6 }}>{label}</div>
        {sublabel && (
          <div style={{ color: "#f8fafc", fontSize: 18, fontWeight: 700, marginTop: 2 }}>{sublabel}</div>
        )}
      </div>
    </div>
  );
};
