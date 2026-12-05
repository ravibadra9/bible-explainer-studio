/**
 * GeoGlobe device pack V2, batch 4 (2026-12-05) — GeoGlobeTales/GEOGLOBETALES_DEVICE_LOCK_V2.md
 *  word_swap (D48)  word, red strike, new word drops in            acronym (D49) first letters light up
 *  typewriter (D50) question types out with a cursor               reasons (D51) "1. DISTANCES" with bracket frame
 *  chart (D72)      pie | bars | line                              title_card (D96) year + long official name, glowing, on blueprint
 *  badge (D84)      round portrait / flag badges with name ribbons, optional hierarchy links
 *  flag_char (D81)  free waving flag with eyes, mouth and speech bubble
 *  ui (D97)         phone alert | comments | search bar
 *  fx (D104–D108)   spotlight | iris | flash | wipe | zoom_blur
 */
import React from "react";
import { Easing, spring, staticFile } from "remotion";
import { interpolate } from "./safe";
import type { TextBlock } from "./types";
import { BODY_FONT, SERIF_FONT, TITLE_FONT } from "./fonts";
import { BlueprintBg } from "./GeoDevices";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type P = { t: TextBlock; f: number; fps: number; W: number; H: number };
const TONES: Record<string, string> = {
  yellow: "#FFD43B", white: "#FFFFFF", red: "#E8262B", cyan: "#3FE0FF", green: "#2FD566",
  orange: "#FF9F1C", blue: "#2F6BFF", pink: "#FF5FA2", purple: "#9B5BFF", black: "#111111",
};
const tone = (t?: string | null, d = "yellow") => TONES[t || d] || t || TONES[d];
const exitOf = (t: TextBlock, f: number) => (t.exitFrame != null ? interpolate(f, [t.exitFrame, t.exitFrame + 6], [1, 0], clamp) : 1);
const shadow = (u: number) => `0 ${4 * u}px 0 rgba(0,0,0,0.45), 0 ${6 * u}px ${18 * u}px rgba(0,0,0,0.6)`;
const at = (t: TextBlock) => ({ position: "absolute" as const, left: t.x * 0, top: 0 });
void at;

// ---------------------------------------------------------------- word_swap (D48): text → strike_to (at `to` frame-word via itemFrames[0])
export const WordSwap: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const swapF = t.itemFrames?.[0] ?? t.frame + Math.round(fps * 1.2);
  const strike = interpolate(f, [swapF - 8, swapF], [0, 1], clamp);
  const nk = spring({ frame: f - swapF, fps, config: { damping: 12, stiffness: 200 } });
  const size = (t.size === "l" ? 130 : t.size === "s" ? 70 : 100) * u;
  const inK = spring({ frame: g, fps, config: { damping: 14, stiffness: 190 } });
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%,-50%) rotate(${t.rot || 0}deg)`, textAlign: "center", opacity: exitOf(t, f), pointerEvents: "none" }}>
      <div style={{ position: "relative", display: "inline-block", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: size, color: "#FFFFFF",
        textShadow: shadow(u), transform: `scale(${inK * (1 - 0.25 * nk)})`, opacity: 1 - 0.45 * nk }}>
        {t.text}
        <div style={{ position: "absolute", left: "-4%", top: "52%", height: size * 0.12, width: `${108 * strike}%`, background: "#E8262B", borderRadius: 6 * u, transform: "rotate(-4deg)" }} />
      </div>
      {f >= swapF ? (
        <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: size * 1.05, color: tone(t.tone, "yellow"), textShadow: shadow(u),
          transform: `translateY(${(1 - nk) * -size}px) scale(${nk})`, marginTop: -size * 0.15 }}>{t.strikeTo}</div>
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- acronym (D49): letters listed in `letters` (indexes of words) light up one by one
export const Acronym2: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const words = (t.text || "").split(" ");
  const size = (t.size === "l" ? 96 : t.size === "s" ? 56 : 76) * u;
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%,-50%)", whiteSpace: "nowrap", opacity: exitOf(t, f), pointerEvents: "none",
      fontFamily: TITLE_FONT, fontWeight: 900, fontSize: size, textShadow: shadow(u) }}>
      {words.map((w, i) => {
        const k = spring({ frame: g - i * 6, fps, config: { damping: 14, stiffness: 200 } });
        const lit = interpolate(g - i * 6, [6, 10], [0, 1], clamp);
        return (
          <span key={i} style={{ display: "inline-block", marginRight: size * 0.28, transform: `translateY(${(1 - k) * 30 * u}px)`, opacity: k }}>
            <span style={{ color: lit > 0.5 ? tone(t.tone, "yellow") : "#FFFFFF", fontSize: size * (1 + 0.25 * lit) }}>{w[0]}</span>
            <span style={{ color: "#FFFFFF" }}>{w.slice(1)}</span>
          </span>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- typewriter (D50)
export const Typewriter: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const txt = t.text || "";
  const cps = t.r ?? 22; // characters per second
  const n = Math.min(txt.length, Math.floor((g / fps) * cps));
  const hl = (t.highlight || []).map((h) => h.toLowerCase());
  const shown = txt.slice(0, n);
  const cursor = Math.floor(g / 8) % 2 === 0 || n < txt.length;
  const size = (t.size === "l" ? 88 : t.size === "s" ? 50 : 66) * u;
  const parts = shown.split(/(\s+)/);
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, width: W * 0.86, transform: "translate(-50%,-50%)", textAlign: "center", opacity: exitOf(t, f), pointerEvents: "none",
      fontFamily: TITLE_FONT, fontWeight: 900, fontSize: size, lineHeight: 1.15, color: "#FFFFFF", textShadow: shadow(u) }}>
      {parts.map((p, i) => <span key={i} style={{ color: hl.includes(p.toLowerCase().replace(/[?.!,]/g, "")) ? tone(t.tone, "yellow") : "#FFFFFF" }}>{p}</span>)}
      <span style={{ opacity: cursor ? 1 : 0, color: tone(t.tone, "yellow") }}>|</span>
    </div>
  );
};

// ---------------------------------------------------------------- reasons (D51): number + title in a bracket frame
export const Reasons: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const k = spring({ frame: g, fps, config: { damping: 13, stiffness: 190 } });
  const br = interpolate(g, [3, 12], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const size = (t.size === "l" ? 110 : t.size === "s" ? 64 : 86) * u;
  const col = tone(t.tone, "yellow");
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%,-50%) rotate(${t.rot ?? -3}deg) scale(${k})`, whiteSpace: "nowrap", opacity: exitOf(t, f), pointerEvents: "none" }}>
      <div style={{ position: "relative", padding: `${14 * u}px ${34 * u}px`, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: size, color: "#FFFFFF", textShadow: shadow(u) }}>
        <span style={{ color: col }}>{t.number ?? 1}.</span> {t.text}
        {[0, 1].map((side) => (
          <div key={side} style={{ position: "absolute", top: 0, bottom: 0, width: 26 * u * br, [side ? "right" : "left"]: 0,
            border: `${6 * u}px solid ${col}`, [side ? "borderLeft" : "borderRight"]: "none", opacity: br, boxShadow: `0 0 ${10 * u}px ${col}` } as any} />
        ))}
      </div>
      {t.sub ? <div style={{ textAlign: "center", fontFamily: BODY_FONT, fontWeight: 700, fontSize: size * 0.46, color: "#FFFFFF", textShadow: shadow(u), opacity: br }}>{t.sub}</div> : null}
    </div>
  );
};

// ---------------------------------------------------------------- chart (D72): shape pie | bars | line; values; items labels; traits colours
export const Chart: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const vals = (t.values || []).map(Number);
  const labels = t.items || [];
  const cols = (t.traits || ["blue", "red", "yellow", "green", "purple", "orange"]).map((c) => tone(c));
  const grow = interpolate(g, [0, 24], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const size = (t.size === "l" ? 640 : t.size === "s" ? 420 : 530) * u;
  const kind = t.shape || "pie";
  const card = (children: React.ReactNode) => (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%,-50%) scale(${spring({ frame: g, fps, config: { damping: 15, stiffness: 160 } })})`,
      opacity: exitOf(t, f), pointerEvents: "none", textAlign: "center" }}>
      {t.text ? <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 66 * u, color: "#FFFFFF", textShadow: shadow(u), marginBottom: 14 * u }}>{t.text}</div> : null}
      {children}
    </div>
  );
  if (kind === "pie") {
    const tot = vals.reduce((a, b) => a + b, 0) || 1;
    let a0 = -Math.PI / 2;
    const R = size / 2;
    return card(
      <svg width={size * 1.6} height={size} viewBox={`${-R * 1.6} ${-R} ${size * 1.6} ${size}`} style={{ overflow: "visible", filter: `drop-shadow(0 ${8 * u}px ${16 * u}px rgba(0,0,0,0.5))` }}>
        {vals.map((v, i) => {
          const a1 = a0 + (v / tot) * Math.PI * 2 * grow;
          const large = a1 - a0 > Math.PI ? 1 : 0;
          const d = `M0,0 L${R * Math.cos(a0)},${R * Math.sin(a0)} A${R},${R} 0 ${large} 1 ${R * Math.cos(a1)},${R * Math.sin(a1)} Z`;
          const mid = (a0 + a1) / 2;
          a0 = a1;
          return (
            <g key={i}>
              <path d={d} fill={cols[i % cols.length]} stroke="#FFFFFF" strokeWidth={4 * u} />
              {labels[i] && grow > 0.9 ? (
                <text x={Math.cos(mid) * R * 1.22} y={Math.sin(mid) * R * 1.22} textAnchor={Math.cos(mid) > 0 ? "start" : "end"} dominantBaseline="central"
                  fontFamily={TITLE_FONT} fontWeight={900} fontSize={46 * u} fill="#FFFFFF" stroke="rgba(0,0,0,0.7)" strokeWidth={6 * u} paintOrder="stroke">
                  {labels[i]} {Math.round((v / tot) * 100)}%
                </text>
              ) : null}
            </g>
          );
        })}
      </svg>,
    );
  }
  const mx = Math.max(...vals, 1);
  if (kind === "bars") {
    const bw = size / Math.max(1, vals.length) * 0.62;
    return card(
      <div style={{ display: "flex", alignItems: "flex-end", gap: bw * 0.5, height: size, justifyContent: "center" }}>
        {vals.map((v, i) => {
          const k = interpolate(g - i * 4, [0, 18], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          return (
            <div key={i} style={{ width: bw, textAlign: "center" }}>
              <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 34 * u, color: "#FFFFFF", textShadow: shadow(u), opacity: k }}>{t.defs?.[i] ?? v.toLocaleString("en-US")}</div>
              <div style={{ height: (v / mx) * size * 0.78 * k, background: `linear-gradient(180deg, ${cols[i % cols.length]}, ${cols[i % cols.length]}AA)`, borderRadius: 10 * u,
                border: `${4 * u}px solid #FFFFFF`, boxShadow: `0 ${6 * u}px ${14 * u}px rgba(0,0,0,0.5)` }} />
              <div style={{ fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 28 * u, color: "#FFFFFF", textShadow: shadow(u), marginTop: 8 * u }}>{labels[i]}</div>
            </div>
          );
        })}
      </div>,
    );
  }
  // line
  const w = size * 1.5, h = size * 0.8;
  const pts = vals.map((v, i) => [(i / Math.max(1, vals.length - 1)) * w, h - (v / mx) * h] as [number, number]);
  const d = `M${pts.map((p) => p.join(",")).join(" L")}`;
  return card(
    <svg width={w} height={h + 50 * u} style={{ overflow: "visible", background: "rgba(0,0,0,0.35)", borderRadius: 12 * u }}>
      {[0.25, 0.5, 0.75].map((q) => <line key={q} x1={0} x2={w} y1={h * q} y2={h * q} stroke="rgba(255,255,255,0.2)" strokeWidth={2 * u} />)}
      <path d={d} fill="none" stroke={cols[0]} strokeWidth={8 * u} strokeLinejoin="round" strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - grow}
        style={{ filter: `drop-shadow(0 0 ${8 * u}px ${cols[0]})` }} />
      {labels.map((l, i) => <text key={i} x={pts[i]?.[0] ?? 0} y={h + 36 * u} textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={800} fontSize={26 * u} fill="#FFFFFF">{l}</text>)}
    </svg>,
  );
};

// ---------------------------------------------------------------- title_card (D96)
export const TitleCard: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const k = spring({ frame: g, fps, config: { damping: 16, stiffness: 140 } });
  const glow = tone(t.tone, "cyan");
  return (
    <div style={{ position: "absolute", inset: 0, opacity: exitOf(t, f), pointerEvents: "none" }}>
      <BlueprintBg f={f} W={W} H={H} op={interpolate(g, [0, 8], [0, 1], clamp)} />
      <div style={{ position: "absolute", left: 0, right: 0, top: H * 0.36, textAlign: "center", transform: `scale(${0.8 + 0.2 * k})`, opacity: k }}>
        {t.sub ? <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 130 * u, color: "#FFFFFF", textShadow: shadow(u) }}>{t.sub}</div> : null}
        <div style={{ margin: `${10 * u}px auto 0`, width: W * 0.84, fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 54 * u, lineHeight: 1.15, color: "#FFFFFF",
          textShadow: `0 0 ${14 * u}px ${glow}, 0 0 ${30 * u}px ${glow}` }}>{t.text}</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- badge (D84): items names, icons = image paths (build-relative) or flags via codes
// points: optional [[name, x, y]...] positions; shape "tree" draws dotted links from badge 0 to the others
export const Badge: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const names = t.items || [];
  const n = names.length;
  const sz = (t.size === "l" ? 300 : t.size === "s" ? 170 : 230) * u;
  const pos = (i: number): [number, number] => {
    if (t.points?.[i]) return [t.points[i][1] * W, t.points[i][2] * H];
    if (t.shape === "tree") return i === 0 ? [t.x * W, t.y * H - sz * 1.1] : [t.x * W + ((i - 1) - (n - 2) / 2) * sz * 1.25, t.y * H + sz * 0.6];
    return [t.x * W + (i - (n - 1) / 2) * sz * 1.2, t.y * H];
  };
  const frames = t.itemFrames || names.map((_, i) => t.frame + i * 5);
  if (f < t.frame) return null;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: exitOf(t, f) }}>
      {t.shape === "tree" ? (
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
          {names.slice(1).map((_, j) => {
            const i = j + 1;
            if (f < (frames[i] ?? t.frame)) return null;
            const a = pos(0), b = pos(i);
            const k = interpolate(f - frames[i], [0, 10], [0, 1], clamp);
            return <line key={i} x1={a[0]} y1={a[1]} x2={a[0] + (b[0] - a[0]) * k} y2={a[1] + (b[1] - a[1]) * k} stroke="#FFFFFF" strokeWidth={4 * u} strokeDasharray={`${6 * u} ${8 * u}`} />;
          })}
        </svg>
      ) : null}
      {names.map((name, i) => {
        const af = frames[i] ?? t.frame;
        if (f < af) return null;
        const k = spring({ frame: f - af, fps, config: { damping: 11, stiffness: 200, mass: 0.6 } });
        const [x, y] = pos(i);
        const src = t.icons?.[i] ? staticFile(t.icons[i]) : t.codes?.[i] ? staticFile(`geo/flags/${t.codes[i].toLowerCase()}.svg`) : null;
        const col = tone((t.traits || [])[i] || t.tone, "red");
        const big = t.shape === "tree" && i === 0 ? 1.25 : 1;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) scale(${k * big})` }}>
            <div style={{ width: sz, height: sz, borderRadius: "50%", border: `${7 * u}px solid ${col}`, background: "#1B2330", overflow: "hidden",
              boxShadow: `0 ${8 * u}px ${18 * u}px rgba(0,0,0,0.55), 0 0 0 ${4 * u}px #FFFFFF`, display: "flex", alignItems: "center", justifyContent: "center" }}>
              {src ? <img src={src} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                : <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: sz * 0.38, color: "#FFFFFF" }}>{name.split(" ").map((w) => w[0]).join("").slice(0, 2)}</span>}
            </div>
            <div style={{ position: "absolute", left: "50%", top: sz * 0.86, transform: "translateX(-50%)", whiteSpace: "nowrap", background: col, color: "#FFFFFF",
              fontFamily: TITLE_FONT, fontWeight: 900, fontSize: sz * 0.15, padding: `${4 * u}px ${14 * u}px`, borderRadius: 8 * u, boxShadow: `0 ${4 * u}px ${10 * u}px rgba(0,0,0,0.5)` }}>{name}</div>
          </div>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- flag_char (D81): codes[0] flag, emote mood, sub = bubble text
export const FlagChar: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const code = (t.codes?.[0] || "us").toLowerCase();
  const sz = (t.size === "l" ? 480 : t.size === "s" ? 270 : 370) * u;
  const k = spring({ frame: g, fps, config: { damping: 10, stiffness: 180, mass: 0.6 } });
  const ph = g / fps;
  const mood = t.emote || "happy";
  const blink = g % 70 > 66 ? 0.15 : 1;
  const look = mood === "angry" ? 0 : Math.sin(ph * 1.3) * 3;
  const mouth = mood === "angry" ? "M-22,20 Q0,8 22,20" : mood === "sad" ? "M-20,22 Q0,10 20,22" : mood === "shocked" ? "" : "M-24,10 Q0,32 24,10";
  const talk = t.sub && Math.floor(g / 5) % 2 === 0 && g < (t.itemFrames?.[0] ?? t.frame + 50) + 40;
  const id = `fc_${t.frame}_${Math.round(t.x * 100)}`;
  const bf = t.itemFrames?.[0] ?? t.frame + 10;
  const bk = spring({ frame: f - bf, fps, config: { damping: 13, stiffness: 190 } });
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%,-50%) scale(${k}) rotate(${Math.sin(ph * 2) * 3 + (t.rot || 0)}deg)`, opacity: exitOf(t, f), pointerEvents: "none" }}>
      <svg width={sz} height={sz * 0.75} viewBox="-60 -45 120 90" style={{ overflow: "visible", filter: `drop-shadow(0 ${8 * u}px ${12 * u}px rgba(0,0,0,0.55))` }}>
        <defs>
          <filter id={id}><feTurbulence type="fractalNoise" baseFrequency="0.02 0.05" numOctaves={1} seed={2} /><feDisplacementMap in="SourceGraphic" scale={5 + 3 * Math.sin(ph * 4)} /></filter>
          <clipPath id={`${id}c`}><rect x={-56} y={-40} width={112} height={80} rx={6} /></clipPath>
        </defs>
        <g filter={`url(#${id})`}>
          <image href={staticFile(`geo/flags/${code}.svg`)} x={-56} y={-40} width={112} height={80} preserveAspectRatio="none" clipPath={`url(#${id}c)`} />
          <rect x={-56} y={-40} width={112} height={80} rx={6} fill="none" stroke="#111" strokeWidth={3} />
        </g>
        {[-17, 17].map((cx) => (
          <g key={cx} transform={`translate(${cx},-6) scale(1,${blink})`}>
            <ellipse rx={12} ry={14} fill="#FFFFFF" stroke="#111" strokeWidth={2.6} />
            <circle cx={look + (mood === "look_right" ? 4 : 0)} cy={2} r={5.5} fill="#111" />
            {mood === "angry" ? <line x1={cx < 0 ? -12 : 12} y1={-18} x2={cx < 0 ? 8 : -8} y2={-12} stroke="#111" strokeWidth={4} strokeLinecap="round" /> : null}
          </g>
        ))}
        {mood === "shocked" || talk ? <ellipse cx={0} cy={22} rx={9} ry={talk ? 7 : 10} fill="#3A0A0A" stroke="#111" strokeWidth={2.5} />
          : <path d={mouth} transform="translate(0,6)" fill="none" stroke="#111" strokeWidth={4} strokeLinecap="round" />}
      </svg>
      {t.sub && f >= bf ? (
        <div style={{ position: "absolute", left: "70%", bottom: "85%", transform: `scale(${bk})`, transformOrigin: "0% 100%", background: "#FFFFFF", color: "#111827",
          borderRadius: 18 * u, padding: `${10 * u}px ${18 * u}px`, border: `${3.5 * u}px solid #111827`, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 34 * u,
          whiteSpace: "nowrap", boxShadow: `0 ${6 * u}px ${14 * u}px rgba(0,0,0,0.45)` }}>{t.sub}</div>
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- ui (D97): shape alert | comments | search
export const UiMock: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const kind = t.shape || "alert";
  const k = spring({ frame: g, fps, config: { damping: 15, stiffness: 170 } });
  const base: React.CSSProperties = { position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%,-50%) translateY(${(1 - k) * -80 * u}px) rotate(${t.rot || 0}deg)`,
    opacity: Math.min(1, k * 1.5) * exitOf(t, f), pointerEvents: "none", width: W * 0.86 };
  if (kind === "search") {
    const txt = t.text || "";
    const n = Math.min(txt.length, Math.floor((g / fps) * 18));
    return (
      <div style={base}>
        <div style={{ display: "flex", alignItems: "center", gap: 18 * u, background: "#FFFFFF", borderRadius: 60 * u, padding: `${22 * u}px ${32 * u}px`,
          boxShadow: `0 ${10 * u}px ${30 * u}px rgba(0,0,0,0.5)` }}>
          <svg width={44 * u} height={44 * u} viewBox="0 0 24 24"><circle cx="10" cy="10" r="7" fill="none" stroke="#666" strokeWidth="2.5" /><line x1="15" y1="15" x2="21" y2="21" stroke="#666" strokeWidth="2.5" strokeLinecap="round" /></svg>
          <span style={{ fontFamily: BODY_FONT, fontWeight: 600, fontSize: 44 * u, color: "#202124" }}>{txt.slice(0, n)}<span style={{ opacity: Math.floor(g / 8) % 2 ? 0 : 1 }}>|</span></span>
        </div>
      </div>
    );
  }
  if (kind === "comments") {
    const items = t.items || [];
    const frames = t.itemFrames || items.map((_, i) => t.frame + i * 8);
    return (
      <div style={{ ...base, transform: `translate(-50%,-50%) rotate(${t.rot ?? -4}deg)`, opacity: exitOf(t, f) }}>
        {items.map((c, i) => {
          const af = frames[i] ?? t.frame;
          if (f < af) return null;
          const ck = spring({ frame: f - af, fps, config: { damping: 14, stiffness: 200 } });
          return (
            <div key={i} style={{ display: "flex", gap: 18 * u, alignItems: "flex-start", background: "#FFFFFF", borderRadius: 18 * u, padding: `${18 * u}px ${22 * u}px`,
              marginBottom: 14 * u, boxShadow: `0 ${8 * u}px ${20 * u}px rgba(0,0,0,0.45)`, transform: `translateX(${(1 - ck) * (i % 2 ? 1 : -1) * W * 0.6}px) rotate(${(i % 2 ? 1.5 : -1.5)}deg)` }}>
              <div style={{ width: 62 * u, height: 62 * u, borderRadius: "50%", background: `hsl(${(i * 77) % 360},60%,55%)`, flex: "none" }} />
              <div style={{ flex: 1 }}>
                <div style={{ fontFamily: BODY_FONT, fontWeight: 700, fontSize: 26 * u, color: "#606060" }}>@{(t.traits || [])[i] || `viewer${i + 1}`}</div>
                <div style={{ fontFamily: BODY_FONT, fontWeight: 600, fontSize: 36 * u, color: "#0F0F0F", lineHeight: 1.25 }}>{c}</div>
              </div>
              <div style={{ fontFamily: BODY_FONT, fontWeight: 700, fontSize: 26 * u, color: "#E8262B" }}>♥ {(t.values || [])[i] ?? 1337}</div>
            </div>
          );
        })}
      </div>
    );
  }
  // alert
  return (
    <div style={base}>
      <div style={{ background: "rgba(245,245,247,0.96)", borderRadius: 34 * u, padding: `${24 * u}px ${28 * u}px`, boxShadow: `0 ${14 * u}px ${40 * u}px rgba(0,0,0,0.55)` }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 * u, marginBottom: 8 * u }}>
          <div style={{ width: 48 * u, height: 48 * u, borderRadius: 12 * u, background: tone(t.tone, "red"), display: "flex", alignItems: "center", justifyContent: "center",
            color: "#FFF", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 32 * u }}>!</div>
          <div style={{ fontFamily: BODY_FONT, fontWeight: 700, fontSize: 28 * u, color: "#555", letterSpacing: "0.06em" }}>{t.sub || "EMERGENCY ALERT"}</div>
          <div style={{ marginLeft: "auto", fontFamily: BODY_FONT, fontWeight: 600, fontSize: 26 * u, color: "#888" }}>now</div>
        </div>
        <div style={{ fontFamily: BODY_FONT, fontWeight: 700, fontSize: 40 * u, color: "#111", lineHeight: 1.25 }}>{t.text}</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- fx (D104–D108): shape spotlight | iris | flash | wipe | zoom_blur; point = [x,y] centre
export const Fx: React.FC<P> = ({ t, f, fps, W, H }) => {
  const g = f - t.frame;
  if (g < 0) return null;
  const kind = t.shape || "flash";
  const cx = (t.point?.[0] ?? 0.5) * W, cy = (t.point?.[1] ?? 0.45) * H;
  const ex = exitOf(t, f);
  if (kind === "flash") {
    const o = interpolate(g, [0, 2, 8], [0, 1, 0], clamp);
    if (o <= 0) return null;
    return <div style={{ position: "absolute", inset: 0, background: tone(t.tone, "white"), opacity: o, pointerEvents: "none" }} />;
  }
  if (kind === "wipe") {
    const k = interpolate(g, [0, 10], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
    if (g > 16) return null;
    const x = -W * 0.3 + k * W * 1.6;
    return (
      <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <div style={{ position: "absolute", top: -H * 0.2, height: H * 1.4, left: x, width: 14, background: "#FFFFFF", transform: "rotate(12deg)",
          boxShadow: "0 0 40px 18px rgba(255,255,255,0.55)", opacity: interpolate(g, [10, 16], [1, 0], clamp) }} />
      </div>
    );
  }
  if (kind === "zoom_blur") {
    const o = interpolate(g, [0, 4, 12], [0, 1, 0], clamp);
    if (o <= 0) return null;
    return (
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none", opacity: o }}>
        {Array.from({ length: 70 }, (_, i) => {
          const a = (i / 70) * Math.PI * 2 + (i % 3) * 0.02;
          const r0 = Math.min(W, H) * (0.18 + (i % 5) * 0.03), r1 = Math.max(W, H) * 0.9;
          return <line key={i} x1={cx + Math.cos(a) * r0} y1={cy + Math.sin(a) * r0} x2={cx + Math.cos(a) * r1} y2={cy + Math.sin(a) * r1}
            stroke="rgba(255,255,255,0.55)" strokeWidth={3 + (i % 4) * 2} />;
        })}
      </svg>
    );
  }
  // spotlight (stays) / iris (closes to black then reopens)
  const R0 = Math.hypot(W, H);
  const r = kind === "iris"
    ? R0 * interpolate(g, [0, 10, 14, 24], [1, 0, 0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) })
    : Math.min(W, H) * (t.r ?? 0.32) + R0 * interpolate(g, [0, 12], [1, 0], { ...clamp, easing: Easing.out(Easing.cubic) });
  if (kind === "iris" && g > 24) return null;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: ex,
      background: `radial-gradient(circle at ${cx}px ${cy}px, rgba(0,0,0,0) ${Math.max(0, r - (kind === "iris" ? 2 : 40))}px, rgba(0,0,0,${kind === "iris" ? 1 : 0.86}) ${r}px)` }}>
      {kind === "spotlight" && t.text ? (
        <div style={{ position: "absolute", left: cx, top: cy - r - 30, transform: "translate(-50%,-100%)", fontFamily: TITLE_FONT, fontWeight: 900,
          fontSize: Math.min(W, H) * 0.07, color: "#FFFFFF", textShadow: "0 4px 14px rgba(0,0,0,0.8)", whiteSpace: "nowrap" }}>{t.text}</div>
      ) : null}
    </div>
  );
};
export const _serif = SERIF_FONT;

// ---------------------------------------------------------------- science (D93, on the purple studio L11): shape "tilt" (axis tilt + day/night) | "angle" (sun-ray angle on a curved surface)
export const Science: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const inK = interpolate(g, [0, 10], [0, 1], clamp);
  const R = W * 0.3, cx = W * 0.42, cy = H * 0.45;
  const tilt = interpolate(g, [10, 40], [0, t.r ?? 23.5], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const spin = (g / fps) * 40;
  const kind = t.shape || "tilt";
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: inK * exitOf(t, f),
      background: "radial-gradient(circle at 50% 45%, #5B1F8A 0%, #2D0B4E 60%, #16052A 100%)" }}>
      <svg width={W} height={H}>
        <defs>
          <radialGradient id="sunG"><stop offset="0" stopColor="#FFFBE0" /><stop offset="0.35" stopColor="#FFD43B" /><stop offset="1" stopColor="#FFB000" stopOpacity="0" /></radialGradient>
          <linearGradient id="nightG" x1="0" x2="1"><stop offset="0.5" stopColor="#000" stopOpacity="0.62" /><stop offset="0.56" stopColor="#000" stopOpacity="0" /></linearGradient>
          <clipPath id="earthC"><circle cx={cx} cy={cy} r={R} /></clipPath>
        </defs>
        <circle cx={W * 1.02} cy={cy} r={R * 1.3} fill="url(#sunG)" />
        {kind === "angle" ? (
          [0.0, 0.42, 0.75].map((q, i) => {
            const y = cy - R * q;
            const x = cx + Math.sqrt(Math.max(0, R * R - (R * q) ** 2));
            return (
              <g key={i}>
                <rect x={x} y={y - 18 * u} width={W} height={36 * u} fill="rgba(255,212,59,0.35)" />
                <line x1={x} y1={y} x2={W} y2={y} stroke="#FFD43B" strokeWidth={4 * u} strokeDasharray={`${14 * u} ${10 * u}`} />
                <text x={x + 30 * u} y={y - 26 * u} fontFamily={TITLE_FONT} fontWeight={900} fontSize={40 * u} fill="#FFFFFF">{[90, 50, 20][i]}°</text>
              </g>
            );
          })
        ) : null}
        <g transform={`rotate(${tilt} ${cx} ${cy})`}>
          <circle cx={cx} cy={cy} r={R} fill="#2F6BFF" stroke="#0D2A6B" strokeWidth={6 * u} />
          <g clipPath="url(#earthC)">
            {[0, 1, 2, 3].map((i) => {
              const x = cx - R + (((spin + i * 90) % 360) / 360) * R * 3 - R * 0.5;
              return <ellipse key={i} cx={x} cy={cy + (i % 2 ? -R * 0.35 : R * 0.25)} rx={R * 0.42} ry={R * 0.3} fill="#9BE564" stroke="#3E8E2F" strokeWidth={4 * u} />;
            })}
          </g>
          <line x1={cx} y1={cy - R * 1.35} x2={cx} y2={cy + R * 1.35} stroke="#FFFFFF" strokeWidth={6 * u} strokeLinecap="round" />
        </g>
        <rect x={cx - R} y={cy - R} width={2 * R} height={2 * R} fill="url(#nightG)" clipPath="url(#earthC)" />
        {kind === "tilt" && tilt > 1 ? (
          <text x={cx + R * 0.15} y={cy - R * 1.45} fontFamily={TITLE_FONT} fontWeight={900} fontSize={64 * u} fill="#FFD43B">{tilt.toFixed(1)}°</text>
        ) : null}
        <text x={cx - R * 0.55} y={cy + R * 1.5} fontFamily={TITLE_FONT} fontWeight={900} fontSize={52 * u} fill="#FFFFFF">Night</text>
        <text x={cx + R * 0.55} y={cy + R * 1.5} fontFamily={TITLE_FONT} fontWeight={900} fontSize={52 * u} fill="#FFD43B">Day</text>
      </svg>
      {t.text ? <div style={{ position: "absolute", left: 0, right: 0, top: H * 0.1, textAlign: "center", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 80 * u,
        color: "#FFFFFF", textShadow: shadow(u) }}>{t.text}</div> : null}
    </div>
  );
};

// ---------------------------------------------------------------- depth (D90 trench / height compare): number = depth (m), points [[name, height_m, 0]] landmarks stacked inside
export const Depth: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const depth = t.number ?? 10994;
  const marks = t.points || [["Mount Everest", 8849, 0]];
  const top = H * 0.24, bottom = H * 0.88, sea = top + H * 0.04;
  const scale = (bottom - sea) / depth;
  const k = interpolate(g, [0, 14], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const tw = W * 0.34, cx = W * 0.5;
  const trench = `M0,${sea} L${cx - tw},${sea} C${cx - tw * 0.6},${sea} ${cx - tw * 0.35},${bottom} ${cx},${bottom} C${cx + tw * 0.35},${bottom} ${cx + tw * 0.6},${sea} ${cx + tw},${sea} L${W},${sea} L${W},${H} L0,${H} Z`;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: interpolate(g, [0, 8], [0, 1], clamp) * exitOf(t, f) }}>
      <svg width={W} height={H}>
        <defs><linearGradient id="dpW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#5FB7E8" /><stop offset="1" stopColor="#06163A" /></linearGradient></defs>
        <rect width={W} height={H} fill="#8FD3F5" />
        <rect y={sea} width={W} height={H - sea} fill="url(#dpW)" />
        <path d={trench} fill="#1B1430" />
        {marks.map(([name, hm], i) => {
          const hpx = (hm as number) * scale * k;
          const x = cx + (i - (marks.length - 1) / 2) * tw * 0.42;
          const w0 = tw * 0.32;
          const isMountain = /mount|everest|peak|k2/i.test(String(name));
          const shape = isMountain
            ? `M${x - w0},${bottom} L${x},${bottom - hpx} L${x + w0},${bottom} Z`
            : `M${x - w0 * 0.22},${bottom} L${x - w0 * 0.08},${bottom - hpx * 0.75} L${x},${bottom - hpx} L${x + w0 * 0.08},${bottom - hpx * 0.75} L${x + w0 * 0.22},${bottom} Z`;
          return (
            <g key={i}>
              <path d={shape} fill="rgba(160,215,255,0.55)" stroke="#E6F6FF" strokeWidth={3 * u} />
              <text x={x} y={bottom - hpx - 16 * u} textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={900} fontSize={40 * u} fill="#FFFFFF">{name}</text>
              <text x={x} y={bottom - hpx - 60 * u} textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={800} fontSize={34 * u} fill="#FFD43B">{(hm as number).toLocaleString("en-US")} m</text>
            </g>
          );
        })}
        <line x1={W * 0.12} y1={sea} x2={W * 0.12} y2={sea + (bottom - sea) * k} stroke="#FFFFFF" strokeWidth={5 * u} />
        <polygon points={`${W * 0.12 - 12 * u},${sea + (bottom - sea) * k - 18 * u} ${W * 0.12 + 12 * u},${sea + (bottom - sea) * k - 18 * u} ${W * 0.12},${sea + (bottom - sea) * k}`} fill="#FFFFFF" />
        <text x={W * 0.15} y={(sea + bottom) / 2} fontFamily={TITLE_FONT} fontWeight={900} fontSize={46 * u} fill="#FFFFFF" transform={`rotate(-90 ${W * 0.15} ${(sea + bottom) / 2})`}
          textAnchor="middle">{depth.toLocaleString("en-US")} m</text>
      </svg>
      {t.text ? <div style={{ position: "absolute", left: 0, right: 0, top: H * 0.1, textAlign: "center", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 78 * u,
        color: "#0B2545", textShadow: "0 3px 0 rgba(255,255,255,0.5)" }}>{t.text}</div> : null}
    </div>
  );
};
