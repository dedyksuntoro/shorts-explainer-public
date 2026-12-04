#!/usr/bin/env node
/**
 * Cross-Platform 3-Phase Remotion Batch Production Runner (Linux / macOS / Windows).
 *
 * Modes:
 *   --mode stills    Phase 1: Look-Dev Hero Stills (1 single webpack bundle -> multiple frames)
 *   --mode previews  Phase 2: Short Motion & Beat Preview MP4 clips (0.5x fast scale)
 *   --mode video     Phase 3: Full Final Render (1080x1920 default, or --scale 1.3333 for 2K 1440x2560)
 *   --mode captions  Optional Transparent VP9 WebM + Green Screen MP4 + FFmpeg chroma-key composite
 *
 * Usage examples:
 *   node render_batch.mjs --mode stills --comp MyShort --frames 35,355,1050 --out-dir out/stills
 *   node render_batch.mjs --mode previews --comp MyShort --ranges 0-90,320-410 --out-dir out/previews
 *   node render_batch.mjs --mode video --comp MyShort --output out/final.mp4 --crf 18
 *   node render_batch.mjs --mode captions --comp-trans CapTrans --comp-green CapGreen --out-dir out/cap --mux-video out/final.mp4
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execSync } from "node:child_process";
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";

const args = process.argv.slice(2);
const getArg = (flag, fallback = undefined) => {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : fallback;
};

const mode = getArg("--mode", "stills");
const entryPoint = path.resolve(getArg("--entry", "src/index.ts"));
const publicDir = path.resolve(getArg("--public", "public"));
const compId = getArg("--comp");
const crf = Number(getArg("--crf", "18"));
const scale = Number(getArg("--scale", mode === "previews" ? "0.5" : "1"));
const concurrency = Number(getArg("--concurrency", mode === "video" ? "4" : "2"));

// Keep webpack temp bundles isolated cleanly across platforms
const remTmp = process.env.REMOTION_TMP || path.join(os.tmpdir(), "remotion-shorts-tmp");
fs.mkdirSync(remTmp, { recursive: true });
process.env.TEMP = process.env.TMP = process.env.REMOTION_TMP = remTmp;

const browserExecutable = process.env.CHROME_PATH || undefined;
const chromiumOptions = process.platform === "win32" ? { gl: "angle" } : {};

console.log(`[render_batch] Bundling ${entryPoint}...`);
const serveUrl = await bundle({ entryPoint, publicDir });

if (mode === "stills") {
  if (!compId) throw new Error("--comp is required for stills mode");
  const outDir = path.resolve(getArg("--out-dir", "out/stills"));
  const format = getArg("--format", "png");
  fs.mkdirSync(outDir, { recursive: true });
  const frames = (getArg("--frames", "30,150,450") || "")
    .split(",")
    .map((s) => Number(s.trim()))
    .filter((n) => !Number.isNaN(n));

  const composition = await selectComposition({ serveUrl, id: compId, browserExecutable, chromiumOptions });
  for (const frame of frames) {
    const out = path.join(outDir, `still_f${String(frame).padStart(4, "0")}.${format}`);
    console.log(`[stills] Frame ${frame} -> ${out}`);
    await renderStill({
      composition,
      serveUrl,
      output: out,
      frame,
      scale,
      imageFormat: format === "jpg" || format === "jpeg" ? "jpeg" : "png",
      jpegQuality: 95,
      browserExecutable,
      chromiumOptions,
    });
  }
  console.log("[stills] Done!");
} else if (mode === "previews") {
  if (!compId) throw new Error("--comp is required for previews mode");
  const outDir = path.resolve(getArg("--out-dir", "out/previews"));
  fs.mkdirSync(outDir, { recursive: true });
  const ranges = (getArg("--ranges", "0-90") || "")
    .split(",")
    .map((pair) => pair.trim().split("-").map(Number))
    .filter(([a, b]) => !Number.isNaN(a) && !Number.isNaN(b));

  const composition = await selectComposition({ serveUrl, id: compId, browserExecutable, chromiumOptions });
  for (let i = 0; i < ranges.length; i++) {
    const [a, b] = ranges[i];
    const out = path.join(outDir, `preview_${i + 1}_f${a}-${b}.mp4`);
    const t0 = Date.now();
    console.log(`[previews] Clip ${i + 1} (${a}..${b}, scale=${scale}) -> ${out}`);
    await renderMedia({
      composition,
      serveUrl,
      codec: "h264",
      outputLocation: out,
      frameRange: [a, b],
      scale,
      crf: 20,
      concurrency,
      browserExecutable,
      chromiumOptions,
      timeoutInMilliseconds: 180000,
    });
    console.log(`[previews] Finished in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  }
  console.log("[previews] Done!");
} else if (mode === "video") {
  if (!compId) throw new Error("--comp is required for video mode");
  const outputLocation = path.resolve(getArg("--output", `out/${compId}.mp4`));
  fs.mkdirSync(path.dirname(outputLocation), { recursive: true });
  const composition = await selectComposition({ serveUrl, id: compId, browserExecutable, chromiumOptions });
  const t0 = Date.now();
  console.log(`[video] Rendering ${compId} (${composition.durationInFrames}f, scale=${scale}) -> ${outputLocation}`);
  await renderMedia({
    composition,
    serveUrl,
    codec: "h264",
    pixelFormat: "yuv420p",
    outputLocation,
    scale,
    crf,
    concurrency,
    browserExecutable,
    chromiumOptions,
    timeoutInMilliseconds: 600000,
    onProgress: ({ renderedFrames, progress }) => {
      if (renderedFrames % 150 === 0 || progress === 1) {
        console.log(`[video] ${(progress * 100).toFixed(1)}% (${renderedFrames}/${composition.durationInFrames})`);
      }
    },
  });
  console.log(`[video] Completed in ${((Date.now() - t0) / 1000).toFixed(1)}s -> ${outputLocation}`);
} else if (mode === "captions") {
  const outDir = path.resolve(getArg("--out-dir", "out/captions"));
  fs.mkdirSync(outDir, { recursive: true });
  const compTransId = getArg("--comp-trans");
  const compGreenId = getArg("--comp-green");
  const muxVideo = getArg("--mux-video");

  if (compTransId) {
    const compTrans = await selectComposition({ serveUrl, id: compTransId, browserExecutable, chromiumOptions });
    const webmOut = path.join(outDir, `${compTransId}_Transparent.webm`);
    console.log(`[captions] Rendering Transparent VP9 WebM -> ${webmOut}`);
    await renderMedia({
      composition: compTrans,
      serveUrl,
      codec: "vp9",
      outputLocation: webmOut,
      concurrency,
      browserExecutable,
      chromiumOptions,
      timeoutInMilliseconds: 300000,
    });
  }

  if (compGreenId) {
    const compGreen = await selectComposition({ serveUrl, id: compGreenId, browserExecutable, chromiumOptions });
    const greenOut = path.join(outDir, `${compGreenId}_GreenScreen.mp4`);
    console.log(`[captions] Rendering Green Screen MP4 -> ${greenOut}`);
    await renderMedia({
      composition: compGreen,
      serveUrl,
      codec: "h264",
      pixelFormat: "yuv420p",
      outputLocation: greenOut,
      crf: 18,
      concurrency,
      browserExecutable,
      chromiumOptions,
      timeoutInMilliseconds: 300000,
    });

    if (muxVideo && fs.existsSync(path.resolve(muxVideo))) {
      const compOut = path.join(outDir, "Final_With_Captions.mp4");
      console.log(`[captions] Compositing captions onto ${muxVideo} -> ${compOut}`);
      execSync(
        `ffmpeg -y -i "${path.resolve(muxVideo)}" -i "${greenOut}" -filter_complex "[1:v]colorkey=0x00FF00:0.3:0.1[ck];[0:v][ck]overlay=0:0[v]" -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset fast -c:a copy "${compOut}"`,
        { stdio: "inherit" }
      );
    }
  }
  console.log("[captions] Done!");
} else {
  throw new Error(`Unknown --mode "${mode}". Expected stills | previews | video | captions.`);
}
