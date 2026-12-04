// Reusable 3D Set Building, Canvas2D Texture, Sky Dome & Lit 2.5D Actor Pool Helpers.
// Combines procedural Three.js geometry merging (`Batch`), two-tone cached materials (`lam`),
// auto-fit text rendering (`fitText`), 3x-supersampled character billboard pooling (`Pool`, `Actor`, `Fx`),
// automatic 4-frame blinking (`lidAt`), and parabolic hops (`hopY`).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { ctex, rng } from "./paint";
import { twoTone } from "./shade";
import { NOINK } from "./ink";
import { cardShade, blobMaterial, CARD_K } from "./cardshade";
import { Pen } from "./toon";

export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ---------------- Cached Two-Tone Materials ----------------
const matCache = new Map<string, THREE.Material>();
export const lam = (key: string, make: () => THREE.MeshLambertMaterialParameters): THREE.MeshLambertMaterial => {
  let m = matCache.get(key) as THREE.MeshLambertMaterial | undefined;
  if (!m) {
    m = twoTone(new THREE.MeshLambertMaterial(make()));
    matCache.set(key, m);
  }
  return m;
};

// ---------------- Static Geometry Batch Merger (Zero Draw-Call Bloat) ----------------
const f32 = (a: THREE.BufferAttribute | THREE.InterleavedBufferAttribute) => {
  const out = new Float32Array(a.count * a.itemSize);
  for (let i = 0; i < a.count; i++) {
    for (let k = 0; k < a.itemSize; k++) out[i * a.itemSize + k] = a.getComponent(i, k);
  }
  return new THREE.Float32BufferAttribute(out, a.itemSize);
};

export class Batch {
  private g = new Map<THREE.Material, THREE.BufferGeometry[]>();
  add(geo: THREE.BufferGeometry, mat: THREE.Material, m?: THREE.Matrix4) {
    const src = geo.index ? geo.toNonIndexed() : geo;
    const x = new THREE.BufferGeometry();
    x.setAttribute("position", f32(src.attributes.position));
    if (src.attributes.normal) x.setAttribute("normal", f32(src.attributes.normal));
    else x.computeVertexNormals();
    x.setAttribute(
      "uv",
      src.attributes.uv
        ? f32(src.attributes.uv)
        : new THREE.Float32BufferAttribute(new Float32Array(src.attributes.position.count * 2), 2)
    );
    if (m) x.applyMatrix4(m);
    const l = this.g.get(mat);
    if (l) l.push(x);
    else this.g.set(mat, [x]);
  }
  build(parent: THREE.Object3D, cast = true) {
    for (const [mat, list] of this.g) {
      const merged = mergeGeometries(list, false);
      if (!merged) continue;
      const mesh = new THREE.Mesh(merged, mat);
      mesh.castShadow = cast;
      mesh.receiveShadow = true;
      mesh.matrixAutoUpdate = false;
      parent.add(mesh);
    }
    this.g.clear();
  }
}

// ---------------- Auto-Fit Canvas2D Text (Never Clips on 3D Signs / Badges) ----------------
export const fitText = (
  g: CanvasRenderingContext2D,
  text: string,
  cx: number,
  cy: number,
  maxW: number,
  startPx: number,
  weight = "900",
  family = "Inter, 'Segoe UI', Arial, sans-serif"
) => {
  let sz = startPx;
  g.font = `${weight} ${sz}px ${family}`;
  while (g.measureText(text).width > maxW && sz > 14) {
    sz -= 2;
    g.font = `${weight} ${sz}px ${family}`;
  }
  g.fillText(text, cx, cy);
};

// ---------------- Extra Studio Floor & Prop Procedural Textures ----------------
export const marbleTileTex = () =>
  ctex("marbleTileHD", 1024, 1024, (g, r) => {
    const S = 1024, N = 4, T = S / N;
    g.fillStyle = "#b5aa99";
    g.fillRect(0, 0, S, S);
    const cols = ["#f5efe6", "#eee7dc", "#f8f3eb", "#e9e0d2"];
    for (let y = 0; y < N; y++) {
      for (let x = 0; x < N; x++) {
        const px = x * T, py = y * T;
        g.fillStyle = cols[(x + y * 3) % cols.length];
        g.fillRect(px + 5, py + 5, T - 10, T - 10);
        g.strokeStyle = "rgba(180, 160, 130, 0.35)";
        g.lineWidth = 3;
        g.beginPath();
        g.moveTo(px + 20, py + 40 + r() * 80);
        g.quadraticCurveTo(px + 128, py + 120, px + 230, py + 60 + r() * 120);
        g.stroke();
      }
    }
  });

export const cyberGridTex = (lineCol = "#00e5ff", bgCol = "#16192b") =>
  ctex("cyberGrid_" + lineCol + bgCol, 1024, 1024, (g) => {
    g.fillStyle = bgCol;
    g.fillRect(0, 0, 1024, 1024);
    const N = 4, T = 1024 / N;
    for (let y = 0; y < N; y++) {
      for (let x = 0; x < N; x++) {
        const px = x * T, py = y * T;
        g.fillStyle = (x + y) % 2 === 0 ? "#1d2238" : "#181c30";
        g.fillRect(px + 6, py + 6, T - 12, T - 12);
        g.strokeStyle = lineCol;
        g.lineWidth = 4;
        g.strokeRect(px + 4, py + 4, T - 8, T - 8);
      }
    }
  });

export const rugTex = (baseCol = "#8f2d38", trimCol = "#e0a84c") =>
  ctex("studioRug_" + baseCol + trimCol, 512, 512, (g) => {
    g.fillStyle = baseCol;
    g.fillRect(0, 0, 512, 512);
    g.strokeStyle = trimCol;
    g.lineWidth = 18;
    g.strokeRect(28, 28, 456, 456);
    g.strokeStyle = "#fff5dc";
    g.lineWidth = 6;
    g.strokeRect(54, 54, 404, 404);
    g.fillStyle = trimCol;
    g.beginPath();
    g.ellipse(256, 256, 135, 90, 0, 0, Math.PI * 2);
    g.fill();
  });

/** Unlit-safe painted signboard texture (use on MeshBasicMaterial so side-sun never turns text grey-blue) */
export const signboardTex = (title: string, sub: string, bg = "#0f172a", accent = "#facc15") =>
  ctex(`sign_${title}_${sub}_${bg}`, 512, 256, (g) => {
    g.fillStyle = bg;
    g.fillRect(0, 0, 512, 256);
    g.strokeStyle = "#241726";
    g.lineWidth = 14;
    g.strokeRect(8, 8, 496, 240);
    g.fillStyle = accent;
    g.fillRect(22, 22, 468, 12);
    g.textAlign = "center";
    g.fillStyle = "#ffffff";
    fitText(g, title, 256, 132, 440, 62);
    g.fillStyle = accent;
    fitText(g, sub, 256, 200, 430, 34, "800");
  });

// ---------------- Procedural Sky Dome & Motivated Light Halos (NOINK) ----------------
export const createSkyDome = () => {
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      c0: { value: new THREE.Color() },
      c1: { value: new THREE.Color() },
      c2: { value: new THREE.Color() },
      c3: { value: new THREE.Color() },
      c4: { value: new THREE.Color() },
      e: { value: new THREE.Vector4() },
    },
    vertexShader:
      "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
      void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
        vec3 c = mix(c0, c1, smoothstep(-0.15, e.x, el));
        c = mix(c, c2, smoothstep(e.x, e.y, el));
        c = mix(c, c3, smoothstep(e.y, e.z, el));
        c = mix(c, c4, smoothstep(e.z, e.w, el));
        gl_FragColor = vec4(c, 1.0); }`,
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), mat);
  mesh.renderOrder = -2;
  mesh.frustumCulled = false;
  mesh.layers.set(NOINK);
  return { mesh, mat };
};

export const createGlowHaloTex = () =>
  ctex("engineGlowHalo", 256, 256, (g) => {
    const im = g.createImageData(256, 256);
    for (let y = 0; y < 256; y++) {
      for (let x = 0; x < 256; x++) {
        const u = Math.hypot(x - 127.5, y - 127.5) / 128;
        const a =
          (0.55 * Math.exp(-((u / 0.25) ** 2)) + 0.35 * Math.exp(-((u / 0.6) ** 2))) *
          (1 - Math.min(1, Math.max(0, (u - 0.8) / 0.2)));
        const i = (y * 256 + x) * 4;
        im.data[i] = im.data[i + 1] = im.data[i + 2] = 255;
        im.data[i + 3] = Math.round(255 * Math.min(1, a));
      }
    }
    g.putImageData(im, 0, 0);
  });

// ---------------- Supersampled 2.5D Lit Character Pool & Micro-Motion Helpers ----------------
type PoolEntry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type DrawReq = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };

const makePoolEntry = (w: number, h: number): PoolEntry => {
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return { cv, tex, w, h };
};

export class SpritePool {
  private live = new Map<string, PoolEntry>();
  private free: PoolEntry[] = [];
  private reqs: DrawReq[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) {
    const r: DrawReq = { key: `${w}x${h}|${key}`, w, h, k, draw };
    this.reqs.push(r);
    return r;
  }
  flush() {
    const want = new Map<string, DrawReq[]>();
    for (const r of this.reqs) {
      const l = want.get(r.key);
      if (l) l.push(r);
      else want.set(r.key, [r]);
    }
    for (const [key, e] of this.live) {
      if (!want.has(key)) {
        this.live.delete(key);
        this.free.push(e);
      }
    }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0];
        const idx = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        e = idx >= 0 ? this.free.splice(idx, 1)[0] : makePoolEntry(r.w, r.h);
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0);
        g.clearRect(0, 0, e.w, e.h);
        g.setTransform(r.k, 0, 0, r.k, 0, 0);
        r.draw(new Pen(g));
        e.tex.needsUpdate = true;
        this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

const blankTex = (() => {
  const c = document.createElement("canvas");
  c.width = c.height = 2;
  return new THREE.CanvasTexture(c);
})();
export const DESIGN_UNIT_M = 0.00216; // 1000 design units = 2.16 m; soles anchored at y = 975
const ACTOR_GEO = (() => {
  const g = new THREE.PlaneGeometry(600 * DESIGN_UNIT_M, 1000 * DESIGN_UNIT_M);
  g.translate(0, (975 - 500) * DESIGN_UNIT_M, 0);
  return g;
})();
const FX_GEO = new THREE.PlaneGeometry(1, 1);

export class LitActor {
  mesh: THREE.Mesh;
  mat: THREE.MeshLambertMaterial;
  dmat: THREE.MeshDepthMaterial;
  r: DrawReq | null = null;
  constructor(parent: THREE.Object3D, geo: THREE.BufferGeometry = ACTOR_GEO) {
    this.mat = cardShade(new THREE.MeshLambertMaterial({ map: blankTex, alphaTest: 0.5, side: THREE.DoubleSide }));
    this.mat.alphaToCoverage = false;
    this.dmat = new THREE.MeshDepthMaterial({
      depthPacking: THREE.RGBADepthPacking,
      map: blankTex,
      alphaTest: 0.5,
      side: THREE.DoubleSide,
    });
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.customDepthMaterial = this.dmat;
    this.mesh.onBeforeRender = (renderer) => {
      const rt = renderer.getRenderTarget();
      CARD_K.uPx.value = (rt ? rt.height : renderer.domElement.height) / 1920;
    };
    this.mesh.castShadow = false;
    this.mesh.receiveShadow = true;
    this.mesh.visible = false;
    this.mesh.rotation.order = "YXZ";
    this.mesh.renderOrder = 1;
    this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  bind() {
    const t = this.r?.tex;
    if (t) {
      this.mat.map = t;
      this.dmat.map = t;
    }
  }
}

export class FxCard {
  mesh: THREE.Mesh;
  mat: THREE.MeshBasicMaterial;
  soft: THREE.MeshBasicMaterial;
  blob: THREE.MeshBasicMaterial;
  r: DrawReq | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = new THREE.MeshBasicMaterial({ map: blankTex, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mat.alphaToCoverage = false;
    this.soft = new THREE.MeshBasicMaterial({ map: blankTex, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.blob = blobMaterial(blankTex);
    this.mesh = new THREE.Mesh(FX_GEO, this.mat);
    this.mesh.visible = false;
    this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  bind() {
    const t = this.r?.tex;
    if (!t) return;
    if (this.r!.key.includes("|blob|")) {
      if (t.generateMipmaps) {
        t.generateMipmaps = false;
        t.minFilter = THREE.LinearFilter;
        t.needsUpdate = true;
      }
      this.blob.map = t;
      this.mesh.material = this.blob;
      this.mesh.renderOrder = 0.5;
    } else {
      this.mat.map = t;
      this.soft.map = t;
      this.mesh.renderOrder = 0;
    }
  }
}

/** 3x supersampled resolution tier based on camera distance (1800x3000 close-up -> 480x800 far) */
export const spriteTier = (distM: number): [number, number, number] =>
  distM < 8.5 ? [1800, 3000, 3.0] : distM < 14 ? [1080, 1800, 1.8] : [480, 800, 0.8];

/** Deterministic 4-frame half/shut/shut/half blink timed 2 frames before expression swaps */
const LID_CURVE = [0.5, 1, 1, 0.5];
export const lidAt = (tSec: number, actorIdx: number, swapTimesSec: number[] = [], fps = 30): number => {
  const f = Math.round(tSec * fps);
  const lead = 2 / fps;
  for (const ts of swapTimesSec) {
    const k = f - Math.round((ts - lead) * fps) + 1;
    if (k >= 0 && k < 4) return LID_CURVE[k];
  }
  const r = rng(actorIdx * 31 + 9);
  let s = Math.round(-60 * r());
  for (let n = 0; s <= f && n < 400; n++) {
    const k = f - s;
    if (k >= 0 && k < 4) return LID_CURVE[k];
    s += Math.round(15 + 48 * r());
  }
  return 0;
};

/** Parabolic hop/jump arc with 3-frame crouch anticipation */
export const hopY = (tSec: number, t0Sec: number, dur = 0.42, height = 0.16): number => {
  const dt = tSec - t0Sec;
  if (dt < -0.08 || dt > dur) return 0;
  if (dt < 0) return -0.025 * Math.sin(((dt + 0.08) / 0.08) * Math.PI);
  const u = dt / dur;
  return height * 4 * u * (1 - u);
};
