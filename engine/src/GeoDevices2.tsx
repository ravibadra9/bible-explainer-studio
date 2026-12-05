/**
 * GeoGlobe device pack V2, batch 2 (2026-12-05) — GeoGlobeTales/GEOGLOBETALES_DEVICE_LOCK_V2.md
 *  timeline   (D95)  bottom year scrubber; knob slides between years at their words
 *  scribble   (D27/D28) hand-drawn ellipse / arrow that draws itself + handwritten label
 *  stamp      (D63)  rubber stamp slam (FAKE, CLOSED, DEBT…) with grunge edge
 *  sticker    (D66/D68/D62) emoji or icon sticker pops in; optional red prohibition slash
 *  split      (D94)  2–3 diagonal panels, each colour + label + flag + value
 *  document   (D70)  paper document / newspaper slides in tilted; one phrase gets highlighted
 *  particles  (D100) snow, rain, fog, dust, fireworks, embers overlay
 */
import React from "react";
import { Easing, spring, staticFile } from "remotion";
import { interpolate } from "./safe";
import type { TextBlock } from "./types";
import { BODY_FONT, HAND_FONT, SERIF_FONT, TITLE_FONT } from "./fonts";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type P = { t: TextBlock; f: number; fps: number; W: number; H: number };
const TONES: Record<string, string> = {
  yellow: "#FFD43B", white: "#FFFFFF", red: "#E8262B", cyan: "#3FE0FF", green: "#2FD566",
  orange: "#FF9F1C", blue: "#2F6BFF", pink: "#FF5FA2", purple: "#9B5BFF", black: "#111111",
};
const tone = (t?: string | null, d = "yellow") => TONES[t || d] || t || TONES[d];
const rnd = (i: number, s = 1) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
const exitOf = (t: TextBlock, f: number) => (t.exitFrame != null ? interpolate(f, [t.exitFrame, t.exitFrame + 6], [1, 0], clamp) : 1);

// ---------------------------------------------------------------- timeline (D95)
// defs: year labels in order ("1700","1803","1836"); item_words: the word each one is reached
export const Timeline: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const labels = t.defs || (t.values || []).map(String);
  const yrs = labels.map((l) => parseFloat(l));
  if (!yrs.length) return null;
  const lo = Math.min(...yrs), hi = Math.max(...yrs);
  const frames = t.itemFrames || labels.map((_, i) => t.frame + i * fps);
  let cur = yrs[0];
  for (let i = 0; i < yrs.length - 1; i++) {
    if (f >= frames[i]) cur = yrs[i] + (yrs[i + 1] - yrs[i]) * interpolate(f, [frames[i + 1] - 14, frames[i + 1]], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  }
  const pos = hi > lo ? (cur - lo) / (hi - lo) : 0;
  const inK = interpolate(g, [0, 8], [0, 1], clamp) * exitOf(t, f);
  const left = W * 0.1, width = W * 0.8, y = (t.y || 0.66) * H;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, pointerEvents: "none", opacity: inK }}>
      <div style={{ position: "absolute", left, width, top: y, height: 5 * u, background: "rgba(255,255,255,0.85)", borderRadius: 4 * u,
        boxShadow: `0 ${3 * u}px ${8 * u}px rgba(0,0,0,0.5)` }} />
      {yrs.map((yv, i) => (
        <div key={i} style={{ position: "absolute", top: y - 9 * u, left: left + (hi > lo ? (yv - lo) / (hi - lo) : 0) * width - 2 * u,
          width: 4 * u, height: 23 * u, background: "rgba(255,255,255,0.8)" }} />
      ))}
      <div style={{ position: "absolute", top: y + 2 * u, left: left + pos * width, transform: "translate(-50%,-50%)" }}>
        <div style={{ width: 30 * u, height: 30 * u, borderRadius: "50%", background: "#FFFFFF", border: `${5 * u}px solid #FFD43B`, boxShadow: `0 0 ${14 * u}px rgba(255,212,59,0.8)` }} />
        <div style={{ position: "absolute", left: "50%", bottom: 40 * u, transform: "translateX(-50%)", fontFamily: SERIF_FONT, fontWeight: 900,
          fontSize: 82 * u, color: "#FFFFFF", textShadow: `0 ${5 * u}px ${14 * u}px rgba(0,0,0,0.7)`, whiteSpace: "nowrap" }}>{Math.round(cur)}</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- scribble (D27 / D28)
// shape: "circle" (ellipse around x,y with r = radius frac of W, y2 = vertical squash) | "arrow" (from x,y to point [x2,y2]) | "underline"
export const Scribble: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const col = tone(t.tone, "white");
  const draw = interpolate(g, [0, 12], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
  const op = exitOf(t, f);
  const cx = t.x * W, cy = t.y * H;
  const sw = 9 * u;
  let d = "", labelAt: [number, number] = [cx, cy];
  if ((t.shape || "circle") === "circle") {
    const rx = (t.r ?? 0.22) * W, ry = rx * (t.y2 ?? 0.6);
    const pts: string[] = [];
    const turns = 1.12, n = 60;
    for (let i = 0; i <= n; i++) {
      const a = -Math.PI * 0.6 + (i / n) * Math.PI * 2 * turns;
      const wob = 1 + 0.05 * Math.sin(i * 0.7) + (i / n) * 0.06;
      pts.push(`${(cx + Math.cos(a) * rx * wob).toFixed(1)},${(cy + Math.sin(a) * ry * wob).toFixed(1)}`);
    }
    d = `M${pts.join(" L")}`;
    labelAt = [cx + rx * 0.55, cy - ry * 1.25];
  } else if (t.shape === "underline") {
    const w2 = (t.r ?? 0.25) * W;
    d = `M${cx - w2},${cy} Q${cx},${cy + 18 * u} ${cx + w2},${cy - 6 * u}`;
    labelAt = [cx, cy + 50 * u];
  } else {
    const [x2, y2] = t.point ? [t.point[0] * W, t.point[1] * H] : [cx + W * 0.2, cy + H * 0.1];
    const mx = (cx + x2) / 2 + (y2 - cy) * 0.35, my = (cy + y2) / 2 - (x2 - cx) * 0.35;
    const ang = Math.atan2(y2 - my, x2 - mx), hl = 34 * u;
    d = `M${cx},${cy} Q${mx},${my} ${x2},${y2} M${x2 - hl * Math.cos(ang - 0.5)},${y2 - hl * Math.sin(ang - 0.5)} L${x2},${y2} L${x2 - hl * Math.cos(ang + 0.5)},${y2 - hl * Math.sin(ang + 0.5)}`;
    labelAt = [cx, cy - 40 * u];
  }
  const lk = spring({ frame: g - 6, fps, config: { damping: 14, stiffness: 180 } });
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: op }}>
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        <path d={d} fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={sw + 5 * u} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} transform={`translate(${2 * u},${4 * u})`} />
        <path d={d} fill="none" stroke={col} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} />
      </svg>
      {t.text ? (
        <div style={{ position: "absolute", left: labelAt[0], top: labelAt[1], transform: `translate(-50%,-50%) rotate(${t.rot ?? -6}deg) scale(${lk})`,
          fontFamily: HAND_FONT, fontWeight: 700, fontSize: (t.size === "l" ? 96 : t.size === "s" ? 52 : 72) * u, color: tone(t.subTone, t.tone || "white"),
          whiteSpace: "nowrap", textShadow: `0 ${3 * u}px 0 rgba(0,0,0,0.6), 0 0 ${12 * u}px rgba(0,0,0,0.5)` }}>{t.text}</div>
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- stamp (D63)
export const Stamp: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const s = interpolate(g, [0, 4, 7], [2.6, 0.92, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const op = interpolate(g, [0, 2], [0, 1], clamp) * exitOf(t, f);
  const shake = g < 8 ? Math.sin(g * 3.1) * (8 - g) * 0.8 * u : 0;
  const col = tone(t.tone, "red");
  const fs = (t.size === "l" ? 150 : t.size === "s" ? 80 : 112) * u;
  const id = `stg_${t.frame}_${Math.round(t.x * 100)}`;
  return (
    <div style={{ position: "absolute", left: t.x * W + shake, top: t.y * H, transform: `translate(-50%,-50%) rotate(${t.rot ?? -12}deg) scale(${s})`, opacity: op, pointerEvents: "none" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id={id}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={4} /><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.9 1.25" /><feComposite in="SourceGraphic" operator="in" /></filter>
      </svg>
      <div style={{ filter: `url(#${id})`, border: `${10 * u}px solid ${col}`, borderRadius: 14 * u, padding: `${4 * u}px ${30 * u}px`,
        fontFamily: TITLE_FONT, fontWeight: 900, fontSize: fs, color: col, letterSpacing: "0.04em", whiteSpace: "nowrap", lineHeight: 1.1,
        background: t.plain ? "transparent" : "rgba(255,255,255,0.9)", boxShadow: `0 ${8 * u}px ${20 * u}px rgba(0,0,0,0.35)` }}>{t.text}</div>
    </div>
  );
};

// ---------------------------------------------------------------- sticker (D66 / D68 / D62)
// icons: ["emoji:1f631"] or ["icon:plane"] (copied to build/stickers by the resolver as stickers/<name>.svg); shape "badge" = round coloured badge
export const Sticker: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const list = t.icons || [];
  if (!list.length) return null;
  const sz = (t.size === "l" ? 340 : t.size === "s" ? 160 : 230) * u;
  const gap = sz * 0.25;
  const frames = t.itemFrames || list.map((_, i) => t.frame + i * 5);
  const totalW = list.length * sz + (list.length - 1) * gap;
  const crossF = t.crossAllFrame;
  const op = exitOf(t, f);
  const badge = t.shape === "badge";
  const col = tone(t.tone, "blue");
  return (
    <div style={{ position: "absolute", left: t.x * W - totalW / 2, top: t.y * H - sz / 2, display: "flex", gap, pointerEvents: "none", opacity: op }}>
      {list.map((name, i) => {
        const at = frames[i] ?? t.frame;
        if (f < at) return <div key={i} style={{ width: sz, height: sz }} />;
        const sp = spring({ frame: f - at, fps, config: { damping: 10, stiffness: 200, mass: 0.6 } });
        const bob = Math.sin((f - at) / 18 + i) * 4 * u;
        const ck = crossF != null ? interpolate(f, [crossF, crossF + 8], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) }) : 0;
        const file = name.replace(":", "_");
        return (
          <div key={i} style={{ position: "relative", width: sz, height: sz, transform: `translateY(${bob}px) scale(${sp}) rotate(${(1 - sp) * -20}deg)` }}>
            <div style={{ width: "100%", height: "100%", borderRadius: "50%", display: "flex", alignItems: "center", justifyContent: "center",
              background: badge ? col : "transparent", border: badge ? `${6 * u}px solid #FFFFFF` : "none",
              boxShadow: badge ? `0 ${8 * u}px ${18 * u}px rgba(0,0,0,0.5)` : "none",
              filter: badge ? "none" : `drop-shadow(0 ${8 * u}px ${10 * u}px rgba(0,0,0,0.55))` }}>
              <img src={staticFile(`stickers/${file}.svg`)} style={{ width: badge ? "58%" : "100%", height: badge ? "58%" : "100%" }} />
            </div>
            {ck > 0 ? (
              <svg width={sz} height={sz} viewBox="0 0 100 100" style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
                <circle cx="50" cy="50" r="47" fill="none" stroke="#E8262B" strokeWidth="9" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - ck} />
                <line x1="17" y1="83" x2="83" y2="17" stroke="#E8262B" strokeWidth="9" strokeLinecap="round" opacity={ck > 0.6 ? 1 : 0} />
              </svg>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- split (D94)
// items: panel titles; codes: flags; defs: value lines; values[0] = panel count override; tone per panel via traits (colour names)
export const Split: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const items = t.items || [];
  const n = Math.max(2, Math.min(3, items.length));
  const cols = (t.traits || ["blue", "red", "green"]).map((c) => tone(c));
  const op = exitOf(t, f);
  const frames = t.itemFrames || items.map((_, i) => t.frame + i * 6);
  const slant = H * 0.06;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: op }}>
      {items.slice(0, n).map((name, i) => {
        const at = frames[i] ?? t.frame;
        const k = interpolate(f - at, [0, 9], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
        const y0 = (i / n) * H, y1 = ((i + 1) / n) * H;
        const top0 = i === 0 ? 0 : y0 - slant, top1 = i === 0 ? 0 : y0 + slant;
        const bot0 = i === n - 1 ? H : y1 - slant, bot1 = i === n - 1 ? H : y1 + slant;
        const clip = `polygon(0 ${top1}px, ${W}px ${top0}px, ${W}px ${bot0}px, 0 ${bot1}px)`;
        const dx = (i % 2 ? 1 : -1) * (1 - k) * W;
        return (
          <div key={i} style={{ position: "absolute", inset: 0, clipPath: clip, transform: `translateX(${dx}px)` }}>
            <div style={{ position: "absolute", inset: 0, background: `linear-gradient(160deg, ${cols[i % cols.length]} 0%, rgba(0,0,0,0.55) 140%)` }} />
            <div style={{ position: "absolute", inset: 0, backgroundImage: "repeating-linear-gradient(135deg, rgba(255,255,255,0.07) 0 14px, transparent 14px 34px)" }} />
            <div style={{ position: "absolute", left: 0, right: 0, top: y0 + (y1 - y0) * (i === n - 1 ? 0.3 : 0.5), transform: "translateY(-50%)", textAlign: "center" }}>
              {t.codes?.[i] ? <img src={staticFile(`geo/flags/${t.codes[i].toLowerCase()}.svg`)} style={{ height: 110 * u, borderRadius: 8 * u, border: `${5 * u}px solid #FFF`, boxShadow: `0 ${6 * u}px ${14 * u}px rgba(0,0,0,0.5)` }} /> : null}
              <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 92 * u, color: "#FFFFFF", textShadow: `0 ${5 * u}px ${14 * u}px rgba(0,0,0,0.55)` }}>{name}</div>
              {t.defs?.[i] ? <div style={{ fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 60 * u, color: "#FFD43B", textShadow: `0 ${4 * u}px ${12 * u}px rgba(0,0,0,0.6)` }}>{t.defs[i]}</div> : null}
            </div>
          </div>
        );
      })}
      {Array.from({ length: n - 1 }, (_, i) => {
        const y = ((i + 1) / n) * H;
        const k = interpolate(f - (frames[i + 1] ?? t.frame), [0, 9], [0, 1], clamp);
        return <div key={`d${i}`} style={{ position: "absolute", left: 0, width: W * k, top: y, height: 10 * u, background: "#FFFFFF",
          transform: `translateY(-50%) rotate(${-Math.atan2(2 * slant, W) * 180 / Math.PI}deg)`, transformOrigin: "0 50%", boxShadow: `0 0 ${18 * u}px rgba(0,0,0,0.6)` }} />;
      })}
    </div>
  );
};

// ---------------------------------------------------------------- document (D70)
// text: headline; sub: kicker/date; items: body lines; highlight: phrases (marker when spoken at `to` frame-word); shape "news" | "treaty"
export const DocumentProp: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const sp = spring({ frame: g, fps, config: { damping: 16, stiffness: 120, mass: 0.9 } });
  const news = t.shape !== "treaty";
  const op = exitOf(t, f);
  const dw = W * 0.9;
  const hlF = t.focus ?? t.frame + 14;
  const hk = interpolate(f, [hlF, hlF + 10], [0, 1], clamp);
  const push = interpolate(g, [0, 90], [1, 1.08], clamp);
  const hl = (t.highlight || []).map((h) => h.toLowerCase());
  const line = (s: string, i: number) => {
    const low = s.toLowerCase();
    const hit = hl.find((h) => low.includes(h));
    if (!hit) return <div key={i}>{s}</div>;
    const a = low.indexOf(hit);
    return (
      <div key={i}>{s.slice(0, a)}<span style={{ backgroundImage: "linear-gradient(#FFE14D,#FFE14D)", backgroundRepeat: "no-repeat",
        backgroundSize: `${hk * 100}% 88%`, backgroundPosition: "0 60%", padding: `0 ${4 * u}px` }}>{s.slice(a, a + hit.length)}</span>{s.slice(a + hit.length)}</div>
    );
  };
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: op, background: `rgba(0,0,0,${0.45 * sp})` }}>
      <div style={{
        position: "absolute", left: "50%", top: "50%", width: dw,
        transform: `translate(-50%, ${-50 + (1 - sp) * 90}%) rotate(${(t.rot ?? -4) + (1 - sp) * 14}deg) scale(${push})`,
        background: news ? "#F2EEE4" : "#E9DAB4", color: "#1A1714", padding: `${44 * u}px ${48 * u}px`,
        boxShadow: `0 ${24 * u}px ${60 * u}px rgba(0,0,0,0.55)`, borderRadius: news ? 2 * u : 10 * u,
        backgroundImage: news ? "none" : "radial-gradient(circle at 50% 50%, rgba(255,255,255,0) 50%, rgba(110,70,20,0.35) 100%)",
      }}>
        {t.sub ? <div style={{ fontFamily: BODY_FONT, fontWeight: 700, fontSize: 30 * u, letterSpacing: "0.12em", textTransform: "uppercase",
          borderBottom: news ? `${3 * u}px solid #1A1714` : "none", paddingBottom: 10 * u, marginBottom: 16 * u, textAlign: "center" }}>{t.sub}</div> : null}
        <div style={{ fontFamily: SERIF_FONT, fontWeight: 900, fontSize: (news ? 96 : 80) * u, lineHeight: 1.05, textAlign: news ? "left" : "center", marginBottom: 22 * u }}>{t.text}</div>
        <div style={{ fontFamily: SERIF_FONT, fontWeight: 700, fontSize: 44 * u, lineHeight: 1.4, columnCount: news ? 2 : 1, columnGap: 30 * u }}>
          {(t.items || []).map(line)}
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- particles (D100)
// shape: snow | rain | fog | dust | fireworks | embers; values[0] = amount (default 60); lasts until exit
export const Particles2: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const kind = t.shape || "snow";
  const n = Math.round(t.values?.[0] ?? (kind === "rain" ? 140 : kind === "fireworks" ? 8 : 70));
  const op = interpolate(g, [0, 10], [0, 1], clamp) * exitOf(t, f);
  if (kind === "fog" || kind === "dust") {
    const col = kind === "fog" ? "rgba(225,232,240," : "rgba(160,110,60,";
    return (
      <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: op }}>
        {Array.from({ length: 7 }, (_, i) => {
          const x = ((rnd(i, 2) * 1.4 - 0.2 + (g / fps) * (0.03 + rnd(i, 5) * 0.04)) % 1.4) - 0.2;
          return <div key={i} style={{ position: "absolute", left: x * W, top: (0.1 + rnd(i, 3) * 0.8) * H, width: W * 0.9, height: H * 0.28,
            transform: "translate(-50%,-50%)", borderRadius: "50%", background: `radial-gradient(ellipse at center, ${col}${kind === "fog" ? 0.55 : 0.6}) 0%, ${col}0) 70%)`, filter: `blur(${20 * u}px)` }} />;
        })}
        {kind === "dust" ? <div style={{ position: "absolute", inset: 0, background: "rgba(140,90,40,0.28)", mixBlendMode: "multiply" }} /> : null}
      </div>
    );
  }
  if (kind === "fireworks") {
    return (
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none", opacity: op }}>
        {Array.from({ length: n }, (_, i) => {
          const period = Math.round(fps * (1.3 + rnd(i, 1)));
          const lg = (g + Math.round(rnd(i, 9) * period)) % period;
          const k = lg / period;
          const cx = (0.15 + rnd(i + Math.floor((g + rnd(i, 9) * period) / period), 4) * 0.7) * W, cy = (0.12 + rnd(i, 6) * 0.45) * H;
          const hue = Math.round(rnd(i, 8) * 360);
          return (
            <g key={i} opacity={1 - k}>
              {Array.from({ length: 16 }, (_, j) => {
                const a = (j / 16) * Math.PI * 2, r = Math.pow(k, 0.5) * 260 * u;
                return <circle key={j} cx={cx + Math.cos(a) * r} cy={cy + Math.sin(a) * r + k * k * 60 * u} r={10 * u * (1 - k * 0.6)} fill={`hsl(${hue},95%,68%)`} style={{ filter: `drop-shadow(0 0 ${8 * u}px hsl(${hue},95%,60%))` }} />;
              })}
            </g>
          );
        })}
      </svg>
    );
  }
  // snow / rain / embers
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none", opacity: op }}>
      {Array.from({ length: n }, (_, i) => {
        const depth = 0.4 + rnd(i, 1) * 0.6;
        const tsec = g / fps;
        if (kind === "rain") {
          const sp = 1.8 * depth;
          const y = ((rnd(i, 2) + tsec * sp) % 1.1) * H - H * 0.05;
          const x = rnd(i, 3) * W * 1.2 - y * 0.18;
          return <line key={i} x1={x} y1={y} x2={x - 10 * u} y2={y + 46 * u * depth} stroke="rgba(210,225,255,0.75)" strokeWidth={3.5 * u * depth} strokeLinecap="round" />;
        }
        const up = kind === "embers";
        const spd = (up ? 0.18 : 0.12) * depth;
        const yy = ((rnd(i, 2) + tsec * spd) % 1.05);
        const y = up ? H - yy * H : yy * H;
        const x = rnd(i, 3) * W + Math.sin(tsec * 1.5 + i) * 18 * u;
        return <circle key={i} cx={x} cy={y} r={(up ? 3.5 : 6) * u * depth}
          fill={up ? `rgba(255,${120 + Math.round(rnd(i, 7) * 80)},40,${0.6 + 0.4 * Math.sin(tsec * 6 + i)})` : "rgba(255,255,255,0.9)"}
          style={{ filter: up ? `drop-shadow(0 0 ${6 * u}px #FF7A1A)` : `blur(${(1 - depth) * 2}px)` }} />;
      })}
    </svg>
  );
};
