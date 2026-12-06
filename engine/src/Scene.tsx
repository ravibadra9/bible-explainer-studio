import React from "react";
import { AbsoluteFill, Easing, Img, random, spring, staticFile, useCurrentFrame } from "remotion";
import { interpolate } from "./safe";
import type { Layer, SceneT } from "./types";
import { TextLayer } from "./Text";
import { ConnectorLayer } from "./Connector";
import { Builtin, FxLayer } from "./Builtin";
import { GeoMap } from "./GeoMap";
import { GeoCaptions } from "./GeoTemplates";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const WORLD_TINT: Record<string, string | null> = {
  EDEN: null, EXILE: "rgba(125,140,106,0.10)", PAPER: null, DESERT: "rgba(255,190,110,0.07)",
  CURSE: "rgba(142,47,39,0.25)", COSMOS: "rgba(11,16,32,0.28)", GLORY: "rgba(255,244,214,0.12)",
};
// far things move less with the camera than near things (parallax depth)
const DEPTH: Record<string, number> = { bg: 0.55, mid: 0.85, support: 0.9, ambient: 0.9, hero: 1.0, fg: 1.45, fx: 1.0 };

function camera(move: string, amount: number, f: number, dur: number, depth: number) {
  const t = interpolate(f, [0, Math.max(1, dur)], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const a = (amount || 1.05) - 1;
  const dx = Math.sin(f / 70) * 0.25 * depth, dy = Math.cos(f / 90) * 0.18 * depth; // never fully still
  let s = 1, tx = dx, ty = dy;
  switch (move) {
    case "push_in": s = 1 + a * t * depth; break;
    case "pull_out": s = 1 + a * (1 - t) * depth; break;
    case "pan_lr": s = 1.06; tx += (2.6 - 5.2 * t) * depth; break;
    case "pan_rl": s = 1.06; tx += (-2.6 + 5.2 * t) * depth; break;
    case "tilt_up": s = 1.06; ty += (-2.6 + 5.2 * t) * depth; break;
    case "drift": s = 1.03; tx += Math.sin(f / 45) * 0.6 * depth; break;
    case "shake": s = 1.04; tx += Math.sin(f * 2.3) * 0.5; ty += Math.cos(f * 2.9) * 0.4; break;
    default: s = 1.01;
  }
  return `translate(${tx}%, ${ty}%) scale(${s})`;
}

function entrance(L: Layer, f: number, fps: number, W: number, H: number): { tf: string; op: number; blur: number; clip?: string } | null {
  const g = f - L.enterFrame;
  if (L.enter === "cut" || L.role === "bg") return { tf: "", op: 1, blur: 0 };
  if (g < 0) return null;
  const cfg = { damping: 13, stiffness: 110, mass: 0.9 };
  const sp = spring({ frame: g, fps, config: cfg });
  // motion blur on fast moves (reference: every fast entrance is blurred for 2–4 frames, then sharp)
  const mb = Math.min(18, Math.abs(spring({ frame: g + 1, fps, config: cfg }) - sp) * 160);
  switch (L.enter) {
    case "rise": return { tf: `translateY(${(1 - sp) * H * 0.75}px) rotate(${(1 - sp) * -5}deg)`, op: 1, blur: mb };
    case "drop": {
      const b = spring({ frame: g, fps, config: { damping: 8, stiffness: 170 } });
      const sq = g > 4 && g < 14 ? 1 - Math.sin(((g - 4) / 10) * Math.PI) * 0.06 : 1;
      return { tf: `translateY(${(b - 1) * H * 0.7}px) scale(${2 - sq}, ${sq})`, op: 1, blur: mb };
    }
    case "slide_l": return { tf: `translateX(${(sp - 1) * W * 0.7}px) rotate(${(1 - sp) * 4}deg)`, op: 1, blur: mb };
    case "slide_r": return { tf: `translateX(${(1 - sp) * W * 0.7}px) rotate(${(1 - sp) * -4}deg)`, op: 1, blur: mb };
    case "slide_up": return { tf: `translateY(${(1 - sp) * H * 0.9}px) rotate(${(1 - sp) * 6}deg)`, op: 1, blur: mb };
    case "peek": return { tf: `translateY(${(1 - sp) * H * 0.35}px)`, op: 1, blur: 0 };
    case "pop": {
      const s = interpolate(g, [0, 5, 9, 13], [0.4, 1.12, 0.97, 1.0], clamp);
      return { tf: `scale(${s}) rotate(${interpolate(g, [0, 9], [-8, 0], clamp)}deg)`, op: interpolate(g, [0, 3], [0, 1], clamp), blur: interpolate(g, [0, 4], [9, 0], clamp) };
    }
    case "fade": return { tf: "", op: interpolate(g, [0, 10], [0, 1], clamp), blur: interpolate(g, [0, 10], [6, 0], clamp) };
    case "ghost": return { tf: `translateY(${(1 - interpolate(g, [0, 24], [0, 1], clamp)) * 4}%)`, op: interpolate(g, [0, 24], [0, 1], clamp), blur: interpolate(g, [0, 24], [12, 0], clamp) };
    case "draw": return { tf: "", op: 1, blur: 0, clip: `inset(0 ${100 - interpolate(g, [0, 18], [0, 100], clamp)}% 0 0)` };
    case "grow": { // grows up from the bottom like a plant
      const k = interpolate(g, [0, 30], [0, 100], { ...clamp, easing: Easing.out(Easing.cubic) });
      return { tf: `scale(${0.85 + 0.15 * k / 100})`, op: 1, blur: 0, clip: `inset(${100 - k}% -10% 0 -10%)` };
    }
    default: return { tf: "", op: 1, blur: 0 };
  }
}

function life(L: Layer, f: number, dur: number) {
  const ph = (L.label.length * 17) % 60;
  let tf = "";
  if (L.kind === "ch" && !L.silhouette) {
    const br = 1 + 0.012 * Math.sin(((f + ph) / 96) * 2 * Math.PI);
    tf += `scale(${2 - br}, ${br}) rotate(${Math.sin((f + ph) / 70) * 0.7}deg)`;
    if (L.talk?.length) {
      const near = L.talk.reduce((m, w) => (f >= w && f - w < m ? f - w : m), 99);
      const b = near < 8 ? Math.sin((near / 8) * Math.PI) : 0;
      tf += ` translateY(${-b * 0.9}%) scale(${1 + b * 0.008}, ${1 - b * 0.012})`;
    }
  }
  switch (L.motion) {
    case "idle_bob": tf += ` translateY(${Math.sin(((f + ph) / 54) * 2 * Math.PI) * 0.5}%)`; break;
    case "sway": tf += ` rotate(${Math.sin(((f + ph) / 60) * 2 * Math.PI) * 1.6}deg)`; break;
    case "float": tf += ` translateY(${Math.sin(((f + ph) / 50) * 2 * Math.PI) * 1.4}%) rotate(${Math.sin(((f + ph) / 66) * 2 * Math.PI) * 2.2}deg)`; break;
    case "pulse": tf += ` scale(${1 + 0.04 * Math.sin(((f + ph) / 30) * 2 * Math.PI)})`; break;
    case "drift": tf += ` translate(${Math.sin(f / 60) * 1.2}%, ${Math.cos(f / 75) * 0.8}%)`; break;
    case "shake": tf += ` translate(${Math.sin(f * 2.7) * 0.5}%, ${Math.cos(f * 3.1) * 0.5}%)`; break;
    case "spin": tf += ` rotate(${f * 6}deg)`; break;
    case "boat": // bob + rock with the waves (Ref 5): ±1.6 % up/down, ±4° tilt, slightly different periods
      tf += ` translateY(${Math.sin(f / 22 + ph) * 1.6}%) rotate(${Math.sin(f / 30 + ph) * 4}deg)`; break;
    case "boat_storm":
      tf += ` translateY(${Math.sin(f / 9 + ph) * 3.2}%) rotate(${Math.sin(f / 12 + ph) * 9}deg)`; break;
    case "walk_r": case "walk_l": { // travel across with a step bounce (3.4 % of width per second)
      const dir = L.motion === "walk_r" ? 1 : -1;
      tf += ` translateX(${dir * f * 0.113 * (1 / Math.max(0.2, L.h))}%) translateY(${-Math.abs(Math.sin(f / 7)) * 1.4}%) rotate(${Math.sin(f / 7) * 1.5}deg)`; break;
    }
    case "cloud": tf += ` translateX(${f * 0.04}%)`; break;
    case "spin_away": { // the reference's "travel": tumble and shrink into the centre
      const k = interpolate(f, [0, Math.max(10, dur)], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
      tf += ` rotate(${k * 540}deg) scale(${1 - 0.95 * k})`; break;
    }
  }
  return tf;
}

const LayerView: React.FC<{ L: Layer; f: number; fps: number; W: number; H: number; scene: SceneT; focusAmt: number }> =
  ({ L, f, fps, W, H, scene, focusAmt }) => {
    const en = entrance(L, f, fps, W, H);
    if (!en) return null;
    let op = en.op * (L.alpha ?? 1);
    if (L.exitFrame != null && f >= L.exitFrame) {
      const k = interpolate(f - L.exitFrame, [0, 8], [1, 0], clamp);
      if (k <= 0) return null;
      op *= k;
    }
    const fo = scene.focus;
    const isBg = L.role === "bg";
    const soft = isBg ? 1 : ["support", "ambient", "mid"].includes(L.role) ? 0.6 : 0;
    const blurPx = (L.blur + (fo ? fo.blur * soft * focusAmt : 0) + en.blur) * (W / 1920);
    const grey = fo ? fo.grey * soft * focusAmt : 0;
    let filter = `blur(${blurPx}px) grayscale(${grey}) brightness(${1 - grey * 0.18})`;
    // silhouette; with fillFrame the black/white shape fills in with the real drawing (flash → silhouette → colour)
    const fillK = L.fillFrame != null ? interpolate(f - L.fillFrame, [0, 10], [0, 1], clamp) : 0;
    if (L.silhouette && fillK < 1) filter += ` brightness(${fillK}) opacity(${0.85 + 0.15 * fillK})`;
    if (L.ghost) filter += " sepia(1) hue-rotate(140deg) saturate(2.5) brightness(1.15)";
    const cam = camera(scene.camera.move, scene.camera.amount, f, scene.dur, DEPTH[L.role] ?? 1);
    // clip = [x0, x1] panel; with skew (fraction of width) the panel edges slant like the reference's 3-strip triptych (C6)
    const sk = L.skew || 0;
    const ex = (x: number, d: number) => (x <= 0.001 ? -0.1 : x >= 0.999 ? 1.1 : x + d) * 100; // frame edges stay straight and full
    const clip = L.clip ? (sk ? `polygon(${ex(L.clip[0], sk)}% 0, ${ex(L.clip[1], sk)}% 0, ${ex(L.clip[1], -sk)}% 100%, ${ex(L.clip[0], -sk)}% 100%)`
      : `inset(0 ${(1 - L.clip[1]) * 100}% 0 ${L.clip[0] * 100}%)`) : undefined;
    if (L.pixelate) filter += ` url(#px${Math.round(L.pixelate)})`;
    if (L.role === "fx" && L.builtin) {
      return <AbsoluteFill style={{ opacity: op, clipPath: clip }}><FxLayer kind={L.builtin} f={f} W={W} H={H} x={L.x} y={L.feetY} h={L.h} color={L.color} /></AbsoluteFill>;
    }
    if (isBg) {
      let bsrc = L.src;
      for (const p of L.poses || []) if (f >= p.frame) bsrc = p.src;
      return (
        <>
        <AbsoluteFill style={{ transform: cam, filter, clipPath: clip, opacity: op }}>
          {L.builtin ? <Builtin kind={L.builtin} f={f} W={W} H={H} /> :
            bsrc ? <Img src={staticFile(bsrc)} style={{ width: "104%", height: "104%", marginLeft: "-2%", marginTop: "-2%", objectFit: "cover" }} />
              : <Missing label={L.label} />}
        </AbsoluteFill>
        {L.clip && sk ? ( // white divider lines along the slanted edges
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, opacity: op }}>
            {[L.clip[0], L.clip[1]].filter((x) => x > 0.001 && x < 0.999).map((x, i) => (
              <line key={i} x1={(x + sk) * W} y1={0} x2={(x - sk) * W} y2={H} stroke="white" strokeWidth={10 * (W / 1920)} />))}
          </svg>) : null}
        </>
      );
    }
    // stop-motion poses: the same character swaps to another drawing on its cue words (with a tiny hop)
    let src = L.src, aspect = L.aspect, hop = 0;
    if (L.poses?.length) {
      for (const p of L.poses) if (f >= p.frame) { src = p.src; aspect = p.aspect; hop = f - p.frame; }
    }
    // J25 card flip: turns edge-on, the other side shows a new picture
    let flipTf = "";
    if (L.flipTo && f >= L.flipTo.frame) {
      const ang = interpolate(f - L.flipTo.frame, [0, 14], [0, 180], { ...clamp, easing: Easing.inOut(Easing.cubic) });
      if (ang >= 90) { src = L.flipTo.src; aspect = L.flipTo.aspect; }
      flipTf = `perspective(${1400}px) rotateY(${ang >= 90 ? ang - 180 : ang}deg)`;
    }
    const tiltTf = L.tilt3d ? `perspective(${1800}px) rotateY(${L.tilt3d[0] + Math.sin(f / 80) * 1.5}deg) rotateX(${L.tilt3d[1]}deg)` : "";
    const hopTf = L.poses?.length && hop < 4 ? `translateY(${-(4 - hop) * 0.4}%) scale(${1 + (4 - hop) * 0.006})` : "";
    const h = L.h * H, w = h * aspect;
    const grounded = (L.kind === "ch" || L.role === "hero" || L.role === "mid") && L.feetY > 0.7 && L.feetY < 1.05 && L.style !== "photo" && !L.ghost && !L.silhouette;
    const photo = L.style === "photo";
    const parch = L.style === "parchment";
    const aura = L.aura ? `drop-shadow(0 0 ${h * 0.012}px #fff) drop-shadow(0 0 ${h * 0.03}px rgba(255,240,190,0.95)) drop-shadow(0 0 ${h * 0.07}px rgba(255,220,140,0.7))` : `drop-shadow(0 ${h * 0.012}px ${h * 0.012}px rgba(0,0,0,0.28))`;
    return (
      <AbsoluteFill style={{ transform: cam, pointerEvents: "none", clipPath: clip }}>
        <div style={{ position: "absolute", left: L.x * W - w / 2, top: L.feetY * H - h, width: w, height: h,
          transform: `${en.tf} ${hopTf} ${tiltTf} ${flipTf} rotate(${L.rot || 0}deg)`, opacity: op, transformOrigin: L.motion === "spin" || L.motion === "spin_away" ? "50% 50%" : "50% 100%",
          clipPath: en.clip }}>
          {L.cross != null && f >= L.cross ? (
            <div style={{ position: "absolute", left: "-6%", top: "46%", width: `${112 * interpolate(f - L.cross, [0, 6], [0, 1], clamp)}%`, height: h * 0.05,
              background: "#E0261A", borderRadius: h * 0.03, transform: "rotate(-28deg)", transformOrigin: "0 50%", zIndex: 5, boxShadow: "0 3px 0 rgba(0,0,0,0.4)" }} />
          ) : null}
          {grounded ? <div style={{ position: "absolute", left: "12%", right: "12%", bottom: -h * 0.018, height: h * 0.05,
            borderRadius: "50%", background: "radial-gradient(ellipse at center, rgba(0,0,0,0.38), rgba(0,0,0,0) 70%)" }} /> : null}
          {L.echo && src ? [10, 5].map((lag, i) => ( // J30 echo / afterimage
            <div key={`e${i}`} style={{ position: "absolute", inset: 0, transform: `translate(${-(i ? 8 : 16) * (1 + Math.sin(f / 9) * 0.35)}%, ${(i ? -1 : -2)}%) scale(${i ? 1.04 : 1.08}) ${life(L, f - lag, scene.dur)} ${L.flip ? "scaleX(-1)" : ""}`,
              transformOrigin: "50% 100%", opacity: i ? 0.7 : 0.45, filter: "brightness(0.42) saturate(1.5)" }}>
              <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "contain" }} />
            </div>)) : null}
          <div style={{ width: "100%", height: "100%", transform: `${life(L, f, scene.dur)} ${L.flip ? "scaleX(-1)" : ""}`,
            transformOrigin: L.motion === "spin" || L.motion === "spin_away" ? "50% 50%" : "50% 100%", filter }}>
            {src ? <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "contain",
              ...(parch ? { objectFit: "cover", border: `${h * 0.035}px solid #E9D3A4`, boxSizing: "border-box", filter: "sepia(0.35) saturate(0.9)",
                    clipPath: "polygon(1% 3%, 12% 0%, 30% 2%, 52% 0%, 70% 3%, 88% 0%, 99% 2%, 100% 30%, 98% 55%, 100% 80%, 99% 98%, 80% 100%, 60% 97%, 40% 100%, 20% 98%, 2% 100%, 0% 75%, 2% 50%, 0% 25%)" }
                : photo ? { background: "white", padding: h * 0.04, boxSizing: "border-box", boxShadow: `0 ${h * 0.03}px ${h * 0.05}px rgba(0,0,0,0.45)` }
                : { filter: aura }) }} /> : <Missing label={L.label} />}
            {src && L.tintColor && L.tintFrame != null && f >= L.tintFrame ? (
              // colour state change at a word (white figure turns red/orange): colour masked by the drawing itself
              <div style={{ position: "absolute", inset: 0, background: L.tintColor, mixBlendMode: "multiply",
                opacity: interpolate(f - L.tintFrame, [0, 8], [0, 0.9], clamp),
                WebkitMaskImage: `url(${staticFile(src)})`, maskImage: `url(${staticFile(src)})`,
                WebkitMaskSize: "contain", maskSize: "contain", WebkitMaskRepeat: "no-repeat", maskRepeat: "no-repeat",
                WebkitMaskPosition: "center", maskPosition: "center" }} />
            ) : null}
          </div>
        </div>
      </AbsoluteFill>
    );
  };

const Missing: React.FC<{ label: string }> = ({ label }) => (
  <div style={{ width: "100%", height: "100%", border: "6px dashed #F85149", display: "flex", alignItems: "center",
    justifyContent: "center", color: "#F85149", fontSize: 28, background: "rgba(0,0,0,0.25)" }}>missing: {label}</div>
);

const Particles: React.FC<{ id: string; f: number; W: number; H: number; world: string }> = ({ id, f, W, H, world }) => {
  if (world === "PAPER") return null;
  const n = world === "COSMOS" ? 60 : 26;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }, (_, i) => {
        const x0 = random(`${id}x${i}`), y0 = random(`${id}y${i}`), s = 2 + random(`${id}s${i}`) * 5;
        const sp = 0.15 + random(`${id}v${i}`) * 0.35;
        const x = ((x0 * W + Math.sin((f + i * 13) / 80) * 30) % W + W) % W;
        const y = (((y0 * H - f * sp) % H) + H) % H;
        const o = world === "COSMOS" ? 0.4 + 0.5 * Math.abs(Math.sin((f + i * 7) / 25)) : 0.18 + 0.2 * Math.abs(Math.sin((f + i * 11) / 40));
        return <div key={i} style={{ position: "absolute", left: x, top: y, width: s * (W / 1920), height: s * (W / 1920),
          borderRadius: "50%", background: world === "COSMOS" ? "white" : "rgba(255,244,214,1)", opacity: o,
          filter: `blur(${s > 5 ? 1.5 : 0.5}px)` }} />;
      })}
    </AbsoluteFill>
  );
};

const FilmLook: React.FC<{ f: number; W: number; H: number; strong: boolean }> = ({ f, W, H, strong }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <svg width={W} height={H} style={{ position: "absolute", opacity: 0.07, mixBlendMode: "overlay" }}>
      <filter id={`grain${f % 6}`}><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={f % 6} /></filter>
      <rect width="100%" height="100%" filter={`url(#grain${f % 6})`} />
    </svg>
    <AbsoluteFill style={{ boxShadow: `inset 0 0 ${H * (strong ? 0.22 : 0.14)}px rgba(0,0,0,${strong ? 0.5 : 0.32})` }} />
  </AbsoluteFill>
);

/** The picture of one scene at scene-frame f (also used to show a frozen copy of the previous scene). */
export const SceneBody: React.FC<{ scene: SceneT; f: number; W: number; H: number; fps: number; withText?: boolean; clear?: boolean }> =
  ({ scene, f, W, H, fps, withText = true, clear = false }) => {
    const fo = scene.focus;
    const focusAmt = fo ? interpolate(f, [fo.frame, fo.frame + 12], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) }) : 0;
    const tint = WORLD_TINT[scene.world] ?? null;
    const g = scene.grade;
    const gradeFilter = g === "bw" ? "grayscale(1) contrast(1.12)" : g === "dark" ? "brightness(0.6) saturate(0.85)"
      : g === "night" ? "brightness(0.55) saturate(0.7) hue-rotate(195deg)" : g === "sepia" ? "sepia(0.75) saturate(0.7) brightness(0.8) contrast(1.05)"
        : "saturate(1.06) contrast(1.03)";
    const heroIdx = scene.layers.findIndex((l) => l.role === "hero" || l.kind === "ch");
    const behind = withText ? scene.texts.filter((t) => t.behind) : [];
    const front = withText ? scene.texts.filter((t) => !t.behind) : [];
    const layers = scene.layers.map((L, i) => <LayerView key={`l${i}`} L={L} f={f} fps={fps} W={W} H={H} scene={scene} focusAmt={focusAmt} />);
    const at = heroIdx > 0 ? heroIdx : scene.layers.length;
    const fr = scene.camera.frame;
    // camera.frame = a crop of the same painting: zoom towards a point (one painting, many shots)
    const frameTf = fr ? `scale(${fr.zoom})` : "";
    const frameOrigin = fr ? `${fr.x * 100}% ${fr.y * 100}%` : "50% 50%";
    return (
      <AbsoluteFill style={{ overflow: "hidden", background: clear ? "transparent" : "#000" }}>
        {scene.map ? <GeoMap spec={scene.map} f={f} dur={scene.dur} fps={fps} W={W} H={H} /> : null}
        <AbsoluteFill style={{ filter: gradeFilter, transform: frameTf, transformOrigin: frameOrigin }}>
          {layers.slice(0, at)}
          {behind.map((t, i) => <TextLayer key={`b${i}`} t={t} f={f} fps={fps} W={W} H={H} scene={scene} />)}
          {layers.slice(at)}
          {tint ? <AbsoluteFill style={{ background: tint, mixBlendMode: "multiply" }} /> : null}
          {g === "red" ? <AbsoluteFill style={{ background: "rgba(180,20,10,0.38)", mixBlendMode: "multiply" }} /> : null}
          {g === "fire" ? <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(255,120,30,0.55), rgba(200,40,10,0.65))", mixBlendMode: "multiply" }} /> : null}
          {g === "glow" || scene.world === "GLORY" ? <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 35%, rgba(255,243,205,0.65), rgba(255,243,205,0) 55%)", mixBlendMode: "screen" }} /> : null}
          {g === "spot" ? <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 55%, rgba(0,0,0,0) 22%, rgba(0,0,0,0.85) 48%)" }} /> : null}
          {scene.map ? null : <Particles id={scene.id} f={f} W={W} H={H} world={scene.world} />}
        </AbsoluteFill>
        {withText ? <ConnectorLayer conns={scene.connectors} f={f} W={W} H={H} /> : null}
        {front.map((t, i) => <TextLayer key={`t${i}`} t={t} f={f} fps={fps} W={W} H={H} scene={scene} />)}
        {withText && scene.captions ? <GeoCaptions scene={scene} f={f} W={W} H={H} /> : null}
      </AbsoluteFill>
    );
  };

export const Scene: React.FC<{ scene: SceneT; prev?: SceneT | null; W: number; H: number; fps: number; pre: number }> =
  ({ scene, prev, W, H, fps, pre }) => {
    const raw = useCurrentFrame();
    const f = Math.max(0, raw - pre);
    const fadeIn = pre ? interpolate(raw, [0, pre], [0, 1], clamp) : 1;
    // transitions in
    let mask: string | undefined;
    const iris = (r: number) => `circle(${r}% at 50% 50%)`;
    // iris opens from a 30 % circle, never from black (2026-12-05: frame 0 of a video was completely black)
    if (scene.transitionIn === "iris") mask = iris(interpolate(f, [0, 16], [30, 75], { ...clamp, easing: Easing.out(Easing.cubic) }));
    if (scene.mask === "circle") mask = iris(scene.transitionIn === "iris" ? Math.min(42, interpolate(f, [0, 16], [30, 75], clamp)) : 42);
    if (scene.exitTransition === "iris_out") {
      const k = interpolate(f, [scene.dur - 18, scene.dur], [75, 0], { ...clamp, easing: Easing.in(Easing.cubic) });
      mask = iris(Math.min(k, scene.mask === "circle" ? 42 : 75));
    }
    const flash = scene.transitionIn === "flash" ? interpolate(f, [0, 10], [1, 0], clamp) : 0;
    // defocus (reference: blur out ~12 f → cut → blur in ~10 f) and dip to black, in and out
    const ti = scene.transitionIn, te = scene.exitTransition;
    let defocus = ti === "defocus" ? interpolate(f, [0, 10], [22, 0], { ...clamp, easing: Easing.out(Easing.quad) }) : 0;
    if (te === "defocus_out") defocus = Math.max(defocus, interpolate(f, [scene.dur - 12, scene.dur], [0, 22], { ...clamp, easing: Easing.in(Easing.quad) }));
    let black = ti === "dip_black" ? interpolate(f, [0, 9], [1, 0], clamp) : 0;
    if (te === "dip_out") black = Math.max(black, interpolate(f, [scene.dur - 9, scene.dur], [0, 1], clamp));
    // slide down: the new scene slides over the old one from the top in `pre` frames, blurred while it moves
    const slide = ti === "slide_down" && pre > 0;
    const sk = slide ? interpolate(raw, [0, pre], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) }) : 1;
    const outer: React.CSSProperties = slide
      ? { transform: `translateY(${(sk - 1) * 100}%)`, filter: sk < 1 ? `blur(${(1 - sk) * 14 * (W / 1920)}px)` : undefined, background: "#000" }
      : { opacity: fadeIn, background: "#000", filter: defocus > 0.2 ? `blur(${defocus * (W / 1920)}px)` : undefined };
    return (
      <AbsoluteFill style={outer}>
        {scene.freezePrev && prev ? (
          // presenter interrupt: the last shot freezes, blurs and greys; this scene's layers play in front of it
          <AbsoluteFill style={{ filter: `blur(${8 * (W / 1920)}px) grayscale(0.85) brightness(0.62)` }}>
            <SceneBody scene={prev} f={Math.max(0, prev.dur - 1)} W={W} H={H} fps={fps} withText={false} />
          </AbsoluteFill>
        ) : null}
        <AbsoluteFill style={{ clipPath: mask }}>
          {scene.freezePrev && prev
            ? <SceneBody scene={{ ...scene, layers: scene.layers.filter((l) => l.role !== "bg") }} f={f} W={W} H={H} fps={fps} clear />
            : <SceneBody scene={scene} f={f} W={W} H={H} fps={fps} />}
        </AbsoluteFill>
        {scene.mask === "circle" ? <AbsoluteFill style={{ boxShadow: `inset 0 0 0 ${W}px rgba(0,0,0,0)` }} /> : null}
        {flash > 0 ? <AbsoluteFill style={{ background: "white", opacity: flash }} /> : null}
        {black > 0 ? <AbsoluteFill style={{ background: "black", opacity: black }} /> : null}
        {scene.lens && f >= scene.lens.frame && f < scene.lens.frame + scene.lens.dur ? <Lens scene={scene} f={f} W={W} H={H} fps={fps} /> : null}
        {scene.layers.some((l) => l.pixelate) ? <PxDefs sizes={scene.layers.filter((l) => l.pixelate).map((l) => Math.round(l.pixelate!))} W={W} /> : null}
        <FilmLook f={raw} W={W} H={H} strong={scene.world === "PAPER" || ["dark", "bw", "sepia", "spot"].includes(scene.grade || "")} />
      </AbsoluteFill>
    );
  };

/** E15 magnifier: a round lens travels from `from` to `to`, showing the same scene zoomed inside, with a ring and handle. */
const Lens: React.FC<{ scene: SceneT; f: number; W: number; H: number; fps: number }> = ({ scene, f, W, H, fps }) => {
  const L = scene.lens!, k = interpolate(f - L.frame, [0, L.dur], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const x = (L.from[0] + (L.to[0] - L.from[0]) * k) * W, y = (L.from[1] + (L.to[1] - L.from[1]) * k) * H, r = L.r * H;
  const pop = interpolate(f - L.frame, [0, 8], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
  const rr = r * pop, u = H / 1080;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ clipPath: `circle(${rr}px at ${x}px ${y}px)` }}>
        <AbsoluteFill style={{ transform: `scale(${L.zoom})`, transformOrigin: `${x}px ${y}px` }}>
          <SceneBody scene={scene} f={f} W={W} H={H} fps={fps} withText={false} />
        </AbsoluteFill>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: x - rr, top: y - rr, width: rr * 2, height: rr * 2, borderRadius: "50%",
        border: `${14 * u}px solid #1A1A1A`, boxSizing: "border-box", boxShadow: `inset 0 0 ${30 * u}px rgba(255,255,255,0.35), 0 ${10 * u}px ${20 * u}px rgba(0,0,0,0.4)` }} />
      <div style={{ position: "absolute", left: x + rr * 0.68, top: y + rr * 0.68, width: 26 * u * pop, height: r * 0.9 * pop, background: "#1A1A1A",
        borderRadius: 13 * u, transform: "rotate(-45deg)", transformOrigin: "50% 0" }} />
    </AbsoluteFill>
  );
};

/** E19 pixelate (censor / mosaic): SVG filter, block size in px at 1920 wide. */
const PxDefs: React.FC<{ sizes: number[]; W: number }> = ({ sizes, W }) => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    {Array.from(new Set(sizes)).map((n) => {
      const b = Math.max(2, Math.round(n * (W / 1920)));
      return (
        <filter key={n} id={`px${n}`} x="0" y="0" width="100%" height="100%">
          <feFlood x={b / 2} y={b / 2} height="1" width="1" />
          <feComposite width={b} height={b} />
          <feTile result="a" />
          <feComposite in="SourceGraphic" in2="a" operator="in" />
          <feMorphology operator="dilate" radius={b / 2} />
        </filter>
      );
    })}
  </svg>
);
