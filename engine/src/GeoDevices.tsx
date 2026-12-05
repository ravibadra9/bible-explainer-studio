/**
 * GeoGlobe device pack V2 (2026-12-05) — devices locked in GeoGlobeTales/GEOGLOBETALES_DEVICE_LOCK_V2.md
 *  year_slam   (D47)  huge year slams in, settles, small sub line
 *  film_strip  (D103) old-film overlay that marks the jump into history (~0.6 s)
 *  rank_list   (D73)  1..N ranked rows on the blueprint studio (L05), flags + values, one row highlighted
 *  map_title   (D41/D42) big 3D-tilted title lying on the map, glow; case "spaced" = letter-spaced variant
 *  crowd       (D64/D46/D52) people-icon crowd that grows with a count-up number + unit
 */
import React from "react";
import { Easing, spring, staticFile } from "remotion";
import { interpolate } from "./safe";
import type { TextBlock } from "./types";
import { BODY_FONT, TITLE_FONT, SERIF_FONT } from "./fonts";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type P = { t: TextBlock; f: number; fps: number; W: number; H: number };

const TONES: Record<string, string> = {
  yellow: "#FFD43B", white: "#FFFFFF", red: "#FF3B3B", cyan: "#3FE0FF", green: "#3DFF7A",
  orange: "#FF9F1C", blue: "#3D8BFF", pink: "#FF5FA2", purple: "#B26BFF",
};
const tone = (t?: string | null, d = "yellow") => TONES[t || d] || t || TONES[d];

/** Deterministic pseudo-random 0..1 */
const rnd = (i: number, s = 1) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------------------------------------------------------- year_slam (D47)
export const YearSlam: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const sp = spring({ frame: g, fps, config: { damping: 14, stiffness: 170, mass: 0.7 } });
  const scale = interpolate(sp, [0, 1], [2.3, 1]);
  const blur = interpolate(g, [0, 5], [14, 0], clamp);
  const op = interpolate(g, [0, 3], [0, 1], clamp);
  const exitK = t.exitFrame != null ? interpolate(f, [t.exitFrame, t.exitFrame + 6], [1, 0], clamp) : 1;
  const serif = t.shape !== "bold";
  const col = tone(t.tone, "white");
  const size = (t.size === "s" ? 150 : t.size === "l" ? 300 : 230) * u;
  return (
    <div style={{
      position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%,-50%) scale(${scale}) rotate(${t.rot || 0}deg)`,
      opacity: op * exitK, filter: `blur(${blur}px)`, textAlign: "center", pointerEvents: "none", whiteSpace: "nowrap",
    }}>
      <div style={{
        fontFamily: serif ? SERIF_FONT : TITLE_FONT, fontWeight: serif ? 700 : 900, fontSize: size, lineHeight: 1,
        color: col, letterSpacing: serif ? "-0.02em" : "0",
        textShadow: `0 ${6 * u}px ${18 * u}px rgba(0,0,0,0.55), 0 0 ${2 * u}px rgba(0,0,0,0.8)`,
      }}>{t.text}</div>
      {t.sub ? (
        <div style={{
          fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 46 * u, color: tone(t.subTone, "yellow"), marginTop: 6 * u,
          opacity: interpolate(g, [6, 12], [0, 1], clamp), textShadow: `0 ${3 * u}px ${10 * u}px rgba(0,0,0,0.7)`,
        }}>{t.sub}</div>
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- film_strip (D103)
export const FilmStrip: React.FC<P> = ({ t, f, W, H }) => {
  const g = f - t.frame;
  const D = 20;
  if (g < 0 || g > D) return null;
  const env = interpolate(g, [0, 3, D - 6, D], [0, 1, 1, 0], clamp);
  const scroll = (g * H * 0.09) % (H * 0.2);
  const holeW = W * 0.07, holeH = H * 0.035;
  const holes = Array.from({ length: 14 }, (_, i) => i);
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: env }}>
      <div style={{ position: "absolute", inset: 0, background: "rgba(120,40,160,0.55)", mixBlendMode: "multiply" }} />
      <div style={{ position: "absolute", inset: 0, background: `rgba(255,200,255,${0.12 + 0.12 * rnd(g, 3)})`, mixBlendMode: "screen" }} />
      {[0, 1].map((side) => (
        <div key={side} style={{ position: "absolute", top: 0, bottom: 0, width: W * 0.12, [side ? "right" : "left"]: 0, background: "#0B0710" }}>
          {holes.map((i) => (
            <div key={i} style={{
              position: "absolute", left: (W * 0.12 - holeW) / 2, width: holeW, height: holeH, borderRadius: holeH * 0.25,
              top: i * H * 0.1 - scroll, background: "#EADFF0", opacity: 0.85,
            }} />
          ))}
        </div>
      ))}
      {/* frame line that rolls through */}
      <div style={{ position: "absolute", left: W * 0.12, right: W * 0.12, height: H * 0.012, top: ((g * 0.13) % 1) * H, background: "#0B0710" }} />
      {/* scratches */}
      {[0, 1, 2].map((i) => (
        <div key={i} style={{
          position: "absolute", top: 0, bottom: 0, width: 2, left: `${15 + rnd(i + g, 7) * 70}%`,
          background: "rgba(255,255,255,0.35)", opacity: rnd(i * 3 + g, 9) > 0.5 ? 1 : 0,
        }} />
      ))}
      {t.text ? (
        <div style={{
          position: "absolute", left: 0, right: 0, top: "50%", transform: "translateY(-50%)", textAlign: "center",
          fontFamily: SERIF_FONT, fontWeight: 700, fontSize: Math.min(W, H) * 0.15, color: "#FFE9FF",
          textShadow: "0 0 24px rgba(200,120,255,0.9)", opacity: interpolate(g, [2, 6], [0, 1], clamp),
        }}>{t.text}</div>
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- blueprint studio background (L05)
export const BlueprintBg: React.FC<{ f: number; W: number; H: number; tilt?: number; op?: number }> = ({ f, W, H, tilt = 58, op = 1 }) => {
  const cell = Math.min(W, H) * 0.075;
  const drift = (f * 0.6) % cell;
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", opacity: op, background: "linear-gradient(180deg,#1E63E8 0%,#1149C4 55%,#0B3A9E 100%)" }}>
      <div style={{
        position: "absolute", left: "-50%", width: "200%", top: "-10%", height: "160%",
        transform: `perspective(${H * 1.2}px) rotateX(${tilt}deg) translateY(${drift}px)`, transformOrigin: "50% 100%",
        backgroundImage: `linear-gradient(rgba(255,255,255,0.22) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.22) 2px, transparent 2px),
          linear-gradient(rgba(255,255,255,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.08) 1px, transparent 1px)`,
        backgroundSize: `${cell * 4}px ${cell * 4}px, ${cell * 4}px ${cell * 4}px, ${cell}px ${cell}px, ${cell}px ${cell}px`,
      }} />
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 40%, rgba(120,200,255,0.25), rgba(0,0,0,0) 60%)" }} />
      <div style={{ position: "absolute", inset: 0, boxShadow: "inset 0 0 220px rgba(0,10,40,0.55)" }} />
    </div>
  );
};

// ---------------------------------------------------------------- rank_list (D73) on blueprint (L05)
// items: row names; values: numbers or strings via `defs` (display text); codes: ISO2 flags; focus: highlighted index
export const RankList: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const items = t.items || [];
  const vals = t.defs || (t.values || []).map((v) => v.toLocaleString("en-US"));
  const codes = t.codes || [];
  const hi = t.focus ?? -1;
  const bgK = interpolate(g, [0, 8], [0, 1], clamp);
  const rowH = Math.min(170 * u, (H * 0.58) / Math.max(1, items.length));
  const frames = t.itemFrames || items.map((_, i) => t.frame + 6 + i * 5);
  const top = H * 0.24;
  const exitK = t.exitFrame != null ? interpolate(f, [t.exitFrame, t.exitFrame + 6], [1, 0], clamp) : 1;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: exitK }}>
      <BlueprintBg f={f} W={W} H={H} op={bgK} />
      {t.text ? (
        <div style={{
          position: "absolute", left: 0, right: 0, top: H * 0.12, textAlign: "center", fontFamily: TITLE_FONT, fontWeight: 900,
          fontSize: 84 * u, color: "#FFFFFF", textShadow: `0 ${5 * u}px ${16 * u}px rgba(0,20,80,0.6)`,
          transform: `translateY(${interpolate(g, [0, 8], [-30 * u, 0], { ...clamp, easing: Easing.out(Easing.cubic) })}px)`, opacity: bgK,
        }}>{t.text}</div>
      ) : null}
      <div style={{ position: "absolute", left: W * 0.08, right: W * 0.08, top, transform: `perspective(${H * 1.5}px) rotateX(10deg) rotateZ(-3deg)` }}>
        {items.map((name, i) => {
          const at = frames[i] ?? t.frame;
          const sp = spring({ frame: f - at, fps, config: { damping: 15, stiffness: 190, mass: 0.6 } });
          if (f < at) return null;
          const isHi = i === hi;
          const hiK = isHi ? interpolate(f - at, [6, 12], [0, 1], clamp) : 0;
          return (
            <div key={i} style={{
              display: "flex", alignItems: "center", height: rowH, gap: 22 * u, position: "relative",
              transform: `translateX(${(1 - sp) * -W * 0.5}px) scale(${1 + 0.06 * hiK})`, transformOrigin: "left center",
            }}>
              <div style={{ width: 90 * u, textAlign: "right", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: rowH * 0.52, color: isHi ? "#FFD43B" : "#FFFFFF" }}>{i + 1}.</div>
              {codes[i] ? (
                <img src={staticFile(`geo/flags/${codes[i].toLowerCase()}.svg`)} style={{
                  height: rowH * 0.5, width: rowH * 0.5 * 1.33, objectFit: "cover", borderRadius: 6 * u,
                  boxShadow: `0 ${4 * u}px ${10 * u}px rgba(0,0,0,0.45)`, border: `${3 * u}px solid #FFFFFF`,
                }} />
              ) : null}
              <div style={{ flex: 1 }}>
                <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: rowH * 0.42, color: isHi ? "#FFD43B" : "#FFFFFF", lineHeight: 1.05,
                  textShadow: `0 ${3 * u}px ${8 * u}px rgba(0,20,80,0.6)` }}>{name}</div>
                {vals[i] ? <div style={{ fontFamily: BODY_FONT, fontWeight: 700, fontSize: rowH * 0.24, color: "rgba(255,255,255,0.85)" }}>{vals[i]}</div> : null}
              </div>
              {isHi ? <div style={{ position: "absolute", left: -10 * u, right: -10 * u, top: rowH * 0.07, height: rowH * 0.86, border: `${4 * u}px solid #FFD43B`,
                borderRadius: 14 * u, opacity: hiK, boxShadow: `0 0 ${24 * u}px rgba(255,212,59,0.7)` }} /> : null}
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- map_title (D41 / D42)
export const MapTitle: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const spaced = t.case === "spaced";
  const col = tone(t.tone, "white");
  const glow = t.edge || (t.tone ? tone(t.tone) : "rgba(0,0,0,0)");
  const txt = t.text || "";
  const size = (t.size === "s" ? 70 : t.size === "l" ? 170 : 115) * u;
  const exitK = t.exitFrame != null ? interpolate(f, [t.exitFrame, t.exitFrame + 6], [1, 0], clamp) : 1;
  const tiltX = t.r ?? 38; // degrees the title "lies down" on the map
  const letters = Array.from(txt);
  const estW = letters.length * size * (spaced ? 0.72 + 0.55 : 0.78);
  const fit = Math.min(1, (W * 0.9) / Math.max(1, estW));
  return (
    <div style={{
      position: "absolute", left: t.x * W, top: t.y * H, pointerEvents: "none", whiteSpace: "nowrap", opacity: exitK,
      transform: `translate(-50%,-50%) perspective(${H * 1.1}px) rotateX(${tiltX}deg) rotateZ(${t.rot ?? -8}deg) scale(${fit})`,
    }}>
      {letters.map((ch, i) => {
        const at = i * (spaced ? 2 : 1);
        const sp = spring({ frame: g - at, fps, config: { damping: 13, stiffness: 200, mass: 0.6 } });
        return (
          <span key={i} style={{
            display: "inline-block", fontFamily: TITLE_FONT, fontWeight: spaced ? 700 : 900, fontSize: size,
            color: col, letterSpacing: spaced ? "0.55em" : "-0.01em",
            transform: `translateY(${(1 - sp) * -size * 0.9}px) scale(${0.6 + 0.4 * sp})`, opacity: Math.min(1, sp * 1.4),
            textShadow: `0 ${size * 0.06}px 0 rgba(0,0,0,0.35), 0 ${size * 0.12}px ${size * 0.25}px rgba(0,0,0,0.55), 0 0 ${size * 0.3}px ${glow}`,
            WebkitTextStroke: spaced ? undefined : `${Math.max(1, size * 0.012)}px rgba(0,0,0,0.25)`,
          }}>{ch === " " ? " " : ch}</span>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- crowd (D64 + D46 count-up + D52 chip)
const PERSON = "M12 2.2a3.3 3.3 0 1 1 0 6.6 3.3 3.3 0 0 1 0-6.6zM6.6 22V14.2c0-2.7 1.8-4.6 4.2-4.6h2.4c2.4 0 4.2 1.9 4.2 4.6V22z";
export const Crowd: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const target = t.number ?? 1000;
  const from = t.fromN ?? 0;
  const countDur = Math.round(fps * 0.9);
  const k = interpolate(g, [0, countDur], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const n = Math.round(from + (target - from) * k);
  const icons = Math.max(1, Math.min(40, (t.values?.[0] as number) ?? 18));
  const cols = Math.ceil(Math.sqrt(icons * 1.6));
  const icon = 74 * u * (t.size === "s" ? 0.75 : t.size === "l" ? 1.35 : 1);
  const col = tone(t.tone, "white");
  const exitK = t.exitFrame != null ? interpolate(f, [t.exitFrame, t.exitFrame + 6], [1, 0], clamp) : 1;
  const fmt = (x: number) => (t.trait === "compact"
    ? (x >= 1e9 ? `${(x / 1e9).toFixed(1)}B` : x >= 1e6 ? `${(x / 1e6).toFixed(1)}M` : x >= 1e3 ? `${Math.round(x / 1e3)}K` : `${x}`)
    : x.toLocaleString("en-US"));
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%,-50%)", pointerEvents: "none", textAlign: "center", opacity: exitK }}>
      <div style={{ display: "grid", gridTemplateColumns: `repeat(${cols}, ${icon * 0.62}px)`, justifyContent: "center", marginBottom: 10 * u }}>
        {Array.from({ length: icons }, (_, i) => {
          const at = Math.round((i / icons) * countDur * 0.8);
          const sp = spring({ frame: g - at, fps, config: { damping: 12, stiffness: 220, mass: 0.5 } });
          return (
            <svg key={i} width={icon * 0.62} height={icon} viewBox="0 0 24 24" style={{
              transform: `translateY(${(1 - sp) * -icon}px) scale(${sp})`, opacity: Math.min(1, sp * 2),
              filter: `drop-shadow(0 ${3 * u}px ${4 * u}px rgba(0,0,0,0.55))`,
            }}>
              <path d={PERSON} fill={col} />
            </svg>
          );
        })}
      </div>
      <div style={{
        display: "inline-flex", alignItems: "center", gap: 12 * u, padding: `${8 * u}px ${22 * u}px`, borderRadius: 14 * u,
        background: t.shape === "chip" ? "#FFD43B" : "rgba(0,0,0,0)", boxShadow: t.shape === "chip" ? `0 ${5 * u}px ${14 * u}px rgba(0,0,0,0.4)` : "none",
      }}>
        <svg width={64 * u} height={64 * u} viewBox="0 0 24 24"><path d={PERSON} fill={t.shape === "chip" ? "#111" : "#FFD43B"} /></svg>
        <span style={{
          fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 104 * u, color: t.shape === "chip" ? "#111" : "#FFD43B",
          textShadow: t.shape === "chip" ? "none" : `0 ${4 * u}px ${12 * u}px rgba(0,0,0,0.7)`, fontVariantNumeric: "tabular-nums",
        }}>{fmt(n)}</span>
      </div>
      {t.text ? (
        <div style={{ fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 52 * u, color: "#FFFFFF", marginTop: 4 * u,
          textShadow: `0 ${3 * u}px ${10 * u}px rgba(0,0,0,0.75)`, opacity: interpolate(g, [8, 14], [0, 1], clamp) }}>{t.text}</div>
      ) : null}
    </div>
  );
};
