// Reusable Dynamic Multi-Angle 3D Camera Engine for 2D-in-3D Shorts.
// Supports:
// - Continuous creeping push-ins (zero static holds >= 12f)
// - Symmetric smootherstep glides (16..40f) & hard cuts for extreme scale contrast
// - 7-frame sign-flipping decaying camera kicks on punchline words
// - Multi-layer crossfades (XFADE) & 4-frame White Flash transitions
import { LightName } from "./lights";

export const FPS = 30;
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => {
  const u = clamp01(x);
  return u * u * (3 - 2 * u);
};
/** Quintic smootherstep for silky-smooth camera glides (18-40 frames) */
export const glide = (u: number) => {
  const x = clamp01(u);
  return x * x * x * (x * (6 * x - 15) + 10);
};
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [
  lerp(a[0], b[0], t),
  lerp(a[1], b[1], t),
  lerp(a[2], b[2], t),
];

export type ShotDef = {
  id: number;
  a: number;
  b: number;
  light: LightName;
  sunAz?: number;
  sunEl?: number;
};

export type CamPose = { pos: V3; look: V3; fov: number; roll: number };
export type CamShot = Partial<CamPose> & { pos: V3; look: V3 };
export type CamKey = { f: number; dur?: number; cut?: boolean; s: (f: number) => CamShot };

const mixPose = (a: CamPose, b: CamPose, k: number): CamPose => ({
  pos: [
    a.pos[0] + (b.pos[0] - a.pos[0]) * k,
    a.pos[1] + (b.pos[1] - a.pos[1]) * k,
    a.pos[2] + (b.pos[2] - a.pos[2]) * k,
  ],
  look: [
    a.look[0] + (b.look[0] - a.look[0]) * k,
    a.look[1] + (b.look[1] - a.look[1]) * k,
    a.look[2] + (b.look[2] - a.look[2]) * k,
  ],
  fov: a.fov + (b.fov - a.fov) * k,
  roll: a.roll + (b.roll - a.roll) * k,
});

const fullPose = (c: CamShot): CamPose => ({ fov: 38, roll: 0, ...c });

/** Evaluate a shot's multi-angle camera keyframe sequence at frame `f` */
export const runCam = (keys: CamKey[], f: number): CamPose => {
  let cur = fullPose(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut
      ? fullPose(k.s(f))
      : mixPose(cur, fullPose(k.s(f)), glide((f - k.f) / (k.dur ?? 22)));
  }
  return cur;
};

/**
 * Exponential push-in factor since frame `f0`.
 * Keeps every hold subtly creeping (~0.0020-0.0035 / frame) so QA never flags frozen frames.
 * Optional `punch` briefly accelerates push-in on emphasis words (0.006-0.0085 / frame).
 */
export const pushK = (f: number, f0: number, rate = 0.0026, punch = 0, n = 24): number => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) {
    for (let i = 0; i < Math.min(x, n); i++) {
      s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 7, (n - i - 0.5) / 7));
    }
  }
  return Math.exp(-s);
};

/** Physical 3D camera dolly toward `look` scaled by factor `k` (from `pushK`) */
export const dolly = (pos: V3, look: V3, k: number, rest: Partial<CamPose> = {}): CamShot => ({
  pos: [
    look[0] + (pos[0] - look[0]) * k,
    look[1] + (pos[1] - look[1]) * k,
    look[2] + (pos[2] - look[2]) * k,
  ],
  look,
  ...rest,
});

/** Optical FOV zoom scaled by factor `k` while keeping camera position stationary */
export const zoom = (
  pos: V3,
  look: V3,
  fov: number,
  k: number,
  rest: Partial<CamPose> = {}
): CamShot => ({
  pos,
  look,
  fov: (360 / Math.PI) * Math.atan(Math.tan((fov * Math.PI) / 360) * k),
  ...rest,
});

/** 7-frame decaying alternating-sign punchline impact shake */
export const kickAt = (tSec: number, kicks: [number, number][], fps = FPS): number => {
  let a = 0;
  for (const [t0, gain] of kicks) {
    const n = Math.floor((tSec - t0) * fps + 1e-6);
    if (n >= 0 && n < 7) {
      a += gain * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
    }
  }
  return a;
};

/** Apply a punchline kick impulse to a camera pose */
export const applyKick = (c: CamPose, kickAmp: number): CamPose => {
  if (!kickAmp) return c;
  const d: V3 = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const L = Math.hypot(...d);
  const h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * kickAmp;
  return {
    ...c,
    look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m],
    roll: c.roll + kickAmp * 0.004,
  };
};

/** Find active shot definition at frame `f` */
export const shotAt = (shots: ShotDef[], f: number): ShotDef =>
  shots.find((s) => f >= s.a && f < s.b) ?? shots[shots.length - 1];

/** Resolve active shot layers (returns 2 layers with linear alpha during XFADE spans) */
export const layersAt = (
  shots: ShotDef[],
  xfade: Record<number, number>,
  f: number
): { id: number; alpha: number }[] => {
  for (const s of shots) {
    const x = xfade[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) {
      return [
        { id: s.id - 1, alpha: 1 },
        { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) },
      ];
    }
  }
  return [{ id: shotAt(shots, f).id, alpha: 1 }];
};
