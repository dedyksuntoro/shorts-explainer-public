// Reusable Cinema 2D-in-3D Remotion + Three.js Post-Processing Composition Shell.
// Full post chain: InkPass -> LensBlur (pre + main) -> [Selective Bloom + NEUTRAL ToneMap + Color Grade], MSAA 4.
// Supports crossfades (layersAt), 4-frame White Flash transitions, audio master mix, captions, and optional Brand Outro.
import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, getInputProps, Sequence, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useFrame, useThree } from "@react-three/fiber";
import {
  BlendFunction,
  BloomEffect,
  Effect,
  EffectComposer as PostEffectComposer,
  EffectPass,
  RenderPass,
  ToneMappingEffect,
  ToneMappingMode,
} from "postprocessing";
import { InkPass, noInkFallback } from "./ink";
import { LensBlur, GrainEffect } from "./lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "./grade";
import { layersAt, ShotDef, V3 } from "./camera";

export interface SceneWorld {
  root: THREE.Group;
  /** Update world, lights, camera, and 2D cast for shot `id` at frame `frame`; return camera look target */
  update(id: number, frame: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene): THREE.Vector3;
}

export type DofSample = { cInf: number; focus?: (frame: number) => V3 };

type PostToggles = { ink: boolean; lens: boolean; pre: boolean; bloom: boolean; grade: boolean; grain: boolean };
const getPostToggles = (): PostToggles => ({
  ink: true,
  lens: true,
  pre: true,
  bloom: true,
  grade: true,
  grain: false, // Film grain OFF by default (keeps YouTube compression crisp and file size compact)
  ...((getInputProps() as { post?: Partial<PostToggles> }).post ?? {}),
});

const makeBloom = () => {
  const b = new BloomEffect({
    blendFunction: BlendFunction.ADD,
    intensity: 0.5,
    luminanceThreshold: 1.0, // Selective HDR bloom only (lamps, neon, sun disc)
    luminanceSmoothing: 0.2,
    mipmapBlur: true,
    levels: 6,
    radius: 0.6,
  });
  const mip = b.mipmapBlurPass;
  const setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};

const fwd = new THREE.Vector3();
const fpt = new THREE.Vector3();
const glSize = new THREE.Vector2();

const InnerStage: React.FC<{
  id: number;
  shots: ShotDef[];
  createWorld: () => SceneWorld;
  dofAt: (frame: number) => DofSample;
}> = ({ id, shots, createWorld, dofAt }) => {
  const f = useCurrentFrame();
  const { gl, camera, scene } = useThree();
  const world = useMemo(() => createWorld(), [createWorld]);
  const target = useMemo(() => new THREE.Vector3(), []);
  const on = useMemo(getPostToggles, []);

  const fx = useMemo(
    () => ({
      ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
      lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
      bloom: makeBloom(),
      tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
      grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
      grain: new GrainEffect({ amount: 0.025, cellPx: 1.5 }),
    }),
    [camera, scene]
  );

  const composer = useMemo(() => {
    gl.toneMapping = THREE.NoToneMapping;
    const c = new PostEffectComposer(gl, { multisampling: 4, frameBufferType: THREE.HalfFloatType });
    c.addPass(new RenderPass(scene, camera));
    // InkPass MUST run before LensBlur so DOF blurs world outlines naturally with background
    if (on.ink) c.addPass(fx.ink);
    if (on.lens && on.pre) c.addPass(new EffectPass(camera, fx.lens.pre));
    if (on.lens) c.addPass(new EffectPass(camera, fx.lens.main));
    const tail: Effect[] = [];
    if (on.bloom) tail.push(fx.bloom);
    tail.push(fx.tone);
    if (on.grade) tail.push(fx.grade);
    if (on.grain) tail.push(fx.grain);
    c.addPass(new EffectPass(camera, ...tail));
    return c;
  }, [gl, scene, camera, fx, on]);

  useEffect(
    () => () => {
      composer.dispose();
      fx.ink.dispose();
      fx.lens.dispose();
    },
    [composer, fx]
  );

  const syncFrame = (frame: number) => {
    const cam = camera as THREE.PerspectiveCamera;
    target.copy(world.update(id, frame, cam, scene));
    noInkFallback(world.root);
    const d = dofAt(frame);
    cam.getWorldDirection(fwd);
    if (d.focus) fpt.set(...d.focus(frame));
    else fpt.copy(target);
    fx.lens.focus = Math.max(0.3, fpt.sub(cam.position).dot(fwd));
    fx.lens.cInf = d.cInf;
    gradeFor(fx.grade, shots[id - 1].light);
    fx.grain.seed = frame;
  };

  syncFrame(f);

  useFrame((_, delta) => {
    syncFrame(f);
    gl.getSize(glSize);
    composer.setSize(glSize.width, glSize.height);
    gl.autoClear = true;
    composer.render(delta || 1 / 30);
  }, 1);

  return <primitive object={world.root} dispose={null} />;
};

export interface BridgeShortProps {
  shots: ShotDef[];
  xfade?: Record<number, number>;
  flashAtFrames?: number[];
  createWorld: () => SceneWorld;
  dofAt: (frame: number) => DofSample;
  audioSrc?: string;
  outroStartFrame?: number;
  outroDurationFrames?: number;
  watermark?: React.ReactNode;
  captions?: React.ReactNode;
  outro?: React.ReactNode;
  bgColor?: string;
}

export const BridgeShortShell: React.FC<BridgeShortProps> = ({
  shots,
  xfade = {},
  flashAtFrames = [],
  createWorld,
  dofAt,
  audioSrc,
  outroStartFrame,
  outroDurationFrames = 130,
  watermark,
  captions,
  outro,
  bgColor = "#0f172a",
}) => {
  const f = useCurrentFrame();
  const dpr = (getInputProps() as { post?: { dpr?: number } }).post?.dpr;
  const inOutro = outro && outroStartFrame !== undefined && f >= outroStartFrame;

  const activeFlash = flashAtFrames.find((t0) => f >= t0 && f < t0 + 4);
  const flashOpacity = activeFlash !== undefined ? [1, 0.75, 0.45, 0.2][f - activeFlash] : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: bgColor }}>
      {!inOutro &&
        layersAt(shots, xfade, f).map((l) => (
          <AbsoluteFill key={l.id} style={{ opacity: l.alpha }}>
            <ThreeCanvas
              width={1080}
              height={1920}
              {...(dpr ? { dpr } : {})}
              shadows
              gl={{
                antialias: false,
                stencil: false,
                powerPreference: "high-performance",
                toneMappingExposure: 1.0,
              }}
              camera={{ fov: 38, near: 0.2, far: 1500 }}
            >
              <InnerStage id={l.id} shots={shots} createWorld={createWorld} dofAt={dofAt} />
            </ThreeCanvas>
          </AbsoluteFill>
        ))}

      {/* 4-Frame White Flash Transition */}
      {flashOpacity > 0 && (
        <AbsoluteFill style={{ backgroundColor: "#ffffff", opacity: flashOpacity, pointerEvents: "none" }} />
      )}

      {/* Optional Persistent Watermark & Captions (hidden during dedicated Brand Outro) */}
      {!inOutro && watermark}
      {!inOutro && captions}

      {/* Optional Dedicated Brand Outro / CTA End-Card */}
      {outro && outroStartFrame !== undefined && (
        <Sequence from={outroStartFrame} durationInFrames={outroDurationFrames}>
          {outro}
        </Sequence>
      )}

      {/* Master Mixed Audio (-15.0 LUFS) */}
      {audioSrc && <Audio src={staticFile(audioSrc)} />}
    </AbsoluteFill>
  );
};
