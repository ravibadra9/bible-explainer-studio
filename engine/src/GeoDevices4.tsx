/**
 * GeoGlobe device pack V2, batch 6 (2026-12-05) — GeoGlobeTales/GEOGLOBETALES_DEVICE_LOCK_V2.md
 *  curved_text (D43) text along an arc            checklist_geo (D74) rows get ✓ / ✗ stamps
 *  signpost (D75)    wood | road | shield sign      world_card (D98) whole world on an ellipse card with an era label
 *  explosion (D101)  fireball + shock ring + smoke  page_curl (D107) paper page peels away to reveal the scene
 */
import React, { useEffect, useState } from "react";
import { Easing, spring } from "remotion";
import { interpolate } from "./safe";
import type { TextBlock } from "./types";
import { BODY_FONT, HAND_FONT, SERIF_FONT, TITLE_FONT } from "./fonts";
import { loadCountriesGeo } from "./GeoMap";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type P = { t: TextBlock; f: number; fps: number; W: number; H: number };
const TONES: Record<string, string> = {
  yellow: "#FFD43B", white: "#FFFFFF", red: "#E8262B", cyan: "#3FE0FF", green: "#2FD566", orange: "#FF9F1C", blue: "#2F6BFF",
};
const tone = (t?: string | null, d = "white") => TONES[t || d] || t || TONES[d];
const exitOf = (t: TextBlock, f: number) => (t.exitFrame != null ? interpolate(f, [t.exitFrame, t.exitFrame + 6], [1, 0], clamp) : 1);
const rnd = (i: number, s = 1) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------------------------------------------------------- curved_text (D43): r = radius (frac of W), y2 = arc span degrees, rot = arc centre angle; shape "serif"
export const CurvedText: React.FC<P> = ({ t, f, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const R = (t.r ?? 0.45) * W;
  const span = t.y2 ?? 70;
  const mid = ((t.rot || 0) - 90) * Math.PI / 180; // rot = turn from the top of the circle
  const a0 = mid - (span * Math.PI) / 360, a1 = mid + (span * Math.PI) / 360;
  const cx = t.x * W, cy = t.y * H + R;
  const d = `M${cx + R * Math.cos(a0)},${cy + R * Math.sin(a0)} A${R},${R} 0 0 1 ${cx + R * Math.cos(a1)},${cy + R * Math.sin(a1)}`;
  const id = `ct_${t.frame}_${Math.round(t.x * 1000)}`;
  const k = interpolate(g, [0, 14], [0, 100], { ...clamp, easing: Easing.out(Easing.cubic) });
  const serif = t.shape === "serif";
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none", opacity: exitOf(t, f), overflow: "visible" }}>
      <defs><path id={id} d={d} /></defs>
      <text fontFamily={serif ? SERIF_FONT : TITLE_FONT} fontWeight={serif ? 700 : 900} fontSize={(t.size === "l" ? 96 : t.size === "s" ? 50 : 70) * u}
        fill={tone(t.tone)} stroke="rgba(0,0,0,0.55)" strokeWidth={6 * u} paintOrder="stroke" letterSpacing={serif ? 6 * u : 2 * u}
        fontStyle={serif ? "italic" : "normal"}>
        <textPath href={`#${id}`} startOffset="50%" textAnchor="middle" style={{ clipPath: `inset(0 ${100 - k}% 0 0)` } as any}>{t.text}</textPath>
      </text>
    </svg>
  );
};

// ---------------------------------------------------------------- checklist_geo (D74): items rows, values 1 = ✓ / 0 = ✗, item_words when each stamps
export const ChecklistGeo: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const items = t.items || [];
  const frames = t.itemFrames || items.map((_, i) => t.frame + 10 + i * 10);
  const k = spring({ frame: g, fps, config: { damping: 16, stiffness: 160 } });
  const rowH = 118 * u;
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%,-50%) perspective(${H}px) rotateY(${(1 - k) * 40}deg) rotate(${t.rot ?? -3}deg)`,
      opacity: Math.min(1, k * 1.4) * exitOf(t, f), pointerEvents: "none", width: W * 0.8 }}>
      {t.text ? <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 64 * u, color: "#FFFFFF", textAlign: "center", marginBottom: 14 * u,
        textShadow: `0 ${4 * u}px ${12 * u}px rgba(0,0,0,0.7)` }}>{t.text}</div> : null}
      {items.map((it, i) => {
        const ok = (t.values?.[i] ?? 1) > 0;
        const sf = frames[i] ?? t.frame;
        const sk = interpolate(f - sf, [0, 3, 6], [2.4, 0.9, 1], clamp);
        const so = interpolate(f - sf, [0, 2], [0, 1], clamp);
        const col = ok ? "#2FD566" : "#E8262B";
        return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 20 * u, height: rowH, marginBottom: 12 * u, padding: `0 ${24 * u}px`,
            background: f >= sf ? (ok ? "rgba(20,90,40,0.85)" : "rgba(110,15,15,0.85)") : "rgba(10,16,28,0.82)", borderRadius: 14 * u,
            border: `${3 * u}px solid rgba(255,255,255,0.35)`, boxShadow: `0 ${6 * u}px ${16 * u}px rgba(0,0,0,0.45)` }}>
            <div style={{ flex: 1, fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 46 * u, color: "#FFFFFF" }}>{it}</div>
            <div style={{ width: 84 * u, height: 84 * u, borderRadius: 14 * u, border: `${6 * u}px solid ${col}`, display: "flex", alignItems: "center", justifyContent: "center",
              transform: `scale(${sk}) rotate(-8deg)`, opacity: so, color: col, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 64 * u, background: "#FFFFFF" }}>{ok ? "✓" : "✕"}</div>
          </div>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- signpost (D75): shape wood | road | shield; text; sub (second line / number)
export const Signpost: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0) return null;
  const k = spring({ frame: g, fps, config: { damping: 9, stiffness: 170, mass: 0.7 } });
  const kind = t.shape || "wood";
  const sway = Math.sin(g / 10) * 2 * Math.exp(-g / 40);
  const wrap = (child: React.ReactNode) => (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%,-100%) scale(${k}) rotate(${(t.rot ?? 0) + sway}deg)`, transformOrigin: "50% 100%",
      opacity: exitOf(t, f), pointerEvents: "none", filter: `drop-shadow(0 ${10 * u}px ${14 * u}px rgba(0,0,0,0.55))` }}>{child}</div>
  );
  if (kind === "shield") {
    return wrap(
      <svg width={260 * u} height={280 * u} viewBox="0 0 100 108">
        <path d="M6,8 Q50,-2 94,8 Q96,60 50,104 Q4,60 6,8 Z" fill="#FFFFFF" />
        <path d="M11,12 Q50,4 89,12 L88,30 L12,30 Z" fill="#C8102E" />
        <path d="M12,32 L88,32 Q86,62 50,98 Q14,62 12,32 Z" fill="#002868" />
        <text x="50" y="25" textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={900} fontSize="10" fill="#FFFFFF">{t.sub || "INTERSTATE"}</text>
        <text x="50" y="72" textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={900} fontSize="34" fill="#FFFFFF">{t.text}</text>
      </svg>,
    );
  }
  if (kind === "road") {
    return wrap(
      <div style={{ textAlign: "center" }}>
        <div style={{ background: "#0B6B3A", border: `${8 * u}px solid #FFFFFF`, outline: `${4 * u}px solid #0B6B3A`, borderRadius: 18 * u, padding: `${18 * u}px ${44 * u}px`,
          fontFamily: BODY_FONT, fontWeight: 700, fontSize: 78 * u, color: "#FFFFFF", whiteSpace: "nowrap" }}>
          {t.text}{t.sub ? <div style={{ fontSize: 44 * u, opacity: 0.95 }}>{t.sub}</div> : null}
        </div>
        <div style={{ margin: "0 auto", width: 22 * u, height: 260 * u, background: "linear-gradient(90deg,#6B7078,#C9CDD2,#6B7078)" }} />
      </div>,
    );
  }
  return wrap(
    <div style={{ textAlign: "center" }}>
      <div style={{ position: "relative", display: "inline-block", background: "linear-gradient(180deg,#B9773C,#8A5426)", borderRadius: 10 * u, padding: `${16 * u}px ${40 * u}px`,
        border: `${5 * u}px solid #5A3415`, fontFamily: SERIF_FONT, fontWeight: 900, fontSize: 64 * u, color: "#FFF1D6", whiteSpace: "nowrap",
        backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.08) 0 6px, transparent 6px 14px)", textShadow: "0 2px 0 rgba(0,0,0,0.4)" }}>
        {t.text}{t.sub ? <div style={{ fontFamily: HAND_FONT, fontSize: 44 * u }}>{t.sub}</div> : null}
        {[0.1, 0.9].map((q) => <div key={q} style={{ position: "absolute", top: "50%", left: `${q * 100}%`, width: 12 * u, height: 12 * u, borderRadius: "50%", background: "#3A220E", transform: "translate(-50%,-50%)" }} />)}
      </div>
      <div style={{ margin: "0 auto", width: 30 * u, height: 300 * u, background: "linear-gradient(90deg,#5A3415,#8A5426,#5A3415)" }} />
    </div>,
  );
};

// ---------------------------------------------------------------- world_card (D98): world on an ellipse (pseudo-Mollweide), era label (text) + sub; shape "dark" | "paper"
export const WorldCard: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  const [geo, setGeo] = useState<any>(null);
  useEffect(() => { loadCountriesGeo().then(setGeo); }, []);
  if (g < 0) return null;
  const k = spring({ frame: g, fps, config: { damping: 16, stiffness: 130 } });
  const ew = W * 0.88, eh = ew * 0.5;
  const proj = (lng: number, lat: number): [number, number] => {
    const y = lat / 90;
    const x = (lng / 180) * Math.sqrt(Math.max(0, 1 - y * y));
    return [ew / 2 + x * ew / 2, eh / 2 - y * eh / 2];
  };
  const paths: string[] = [];
  for (const ft of geo?.features || []) {
    const gm = ft.geometry;
    const polys = gm?.type === "Polygon" ? [gm.coordinates] : gm?.type === "MultiPolygon" ? gm.coordinates : [];
    for (const poly of polys) {
      const ring = poly[0];
      if (!ring || ring.length < 4) continue;
      paths.push(`M${ring.filter((_: any, i: number) => i % 2 === 0).map((c: number[]) => proj(c[0], c[1]).map((v) => v.toFixed(1)).join(",")).join(" L")} Z`);
    }
  }
  const paper = t.shape === "paper";
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: exitOf(t, f) * interpolate(g, [0, 8], [0, 1], clamp), background: paper ? "#E9DAB4" : "#000" }}>
      <svg width={ew} height={eh} style={{ position: "absolute", left: (W - ew) / 2, top: H * 0.38 - eh / 2, transform: `scale(${0.85 + 0.15 * k})` }}>
        <defs><clipPath id="wcE"><ellipse cx={ew / 2} cy={eh / 2} rx={ew / 2} ry={eh / 2} /></clipPath>
          <radialGradient id="wcS" cx="40%" cy="35%" r="75%"><stop offset="0" stopColor={paper ? "#9FC1C9" : "#2B5D8A"} /><stop offset="1" stopColor={paper ? "#6E949C" : "#0A1E3A"} /></radialGradient></defs>
        <ellipse cx={ew / 2} cy={eh / 2} rx={ew / 2} ry={eh / 2} fill="url(#wcS)" stroke="#FFFFFF" strokeWidth={3 * u} />
        <g clipPath="url(#wcE)">
          {paths.map((d, i) => <path key={i} d={d} fill={paper ? "#D2B98A" : "#5E8F4B"} stroke={paper ? "#8C7048" : "#2F5A28"} strokeWidth={0.8 * u} />)}
        </g>
      </svg>
      {t.text ? <div style={{ position: "absolute", left: 0, right: 0, top: H * 0.38 - eh / 2 - 110 * u, textAlign: "center", fontFamily: TITLE_FONT, fontWeight: 900,
        fontSize: 72 * u, color: paper ? "#2A1D0E" : "#FFFFFF" }}>{t.text}</div> : null}
      {t.sub ? <div style={{ position: "absolute", left: W * 0.08, top: H * 0.38 - eh / 2 - 20 * u, fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 44 * u,
        color: paper ? "#5A3415" : "#FFD43B" }}>{t.sub}</div> : null}
    </div>
  );
};

// ---------------------------------------------------------------- explosion (D101): at x,y; size s|m|l
export const Explosion: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  if (g < 0 || g > fps * 2.4) return null;
  const S = (t.size === "l" ? 520 : t.size === "s" ? 220 : 360) * u;
  const cx = t.x * W, cy = t.y * H;
  const fire = interpolate(g, [0, 3, 12, 30], [0.2, 1, 0.85, 0], clamp);
  const ring = interpolate(g, [0, 18], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const flash = interpolate(g, [0, 2, 6], [0, 0.9, 0], clamp);
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <div style={{ position: "absolute", inset: 0, background: "#FFF4D6", opacity: flash * 0.6 }} />
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
        <defs><radialGradient id={`exG${t.frame}`}><stop offset="0" stopColor="#FFFFFF" /><stop offset="0.25" stopColor="#FFE27A" /><stop offset="0.6" stopColor="#FF7A1A" /><stop offset="1" stopColor="#B3200B" stopOpacity="0" /></radialGradient></defs>
        <circle cx={cx} cy={cy} r={S * 1.6 * ring} fill="none" stroke="#FFFFFF" strokeWidth={10 * u * (1 - ring)} opacity={1 - ring} />
        {Array.from({ length: 12 }, (_, i) => {
          const a = rnd(i, 2) * Math.PI * 2, d = S * (0.15 + 0.4 * rnd(i, 3)) * interpolate(g, [0, 20], [0.2, 1], clamp);
          const smoke = interpolate(g, [8, 60], [0, 1], clamp);
          return (
            <g key={i}>
              <circle cx={cx + Math.cos(a) * d} cy={cy + Math.sin(a) * d - smoke * S * 0.4} r={S * (0.22 + 0.2 * rnd(i, 4)) * (0.6 + smoke * 0.8)}
                fill={`rgba(60,50,48,${0.55 * smoke * (1 - interpolate(g, [40, 72], [0, 1], clamp))})`} />
              <circle cx={cx + Math.cos(a) * d * 0.7} cy={cy + Math.sin(a) * d * 0.7} r={S * (0.2 + 0.18 * rnd(i, 5))} fill={`url(#exG${t.frame})`} opacity={fire} />
            </g>
          );
        })}
        {Array.from({ length: 16 }, (_, i) => {
          const a = rnd(i, 7) * Math.PI * 2, d = S * 1.3 * ring * (0.6 + rnd(i, 8) * 0.6);
          return <circle key={`s${i}`} cx={cx + Math.cos(a) * d} cy={cy + Math.sin(a) * d + ring * ring * 40 * u} r={5 * u} fill="#FFD27A" opacity={1 - ring} />;
        })}
      </svg>
    </div>
  );
};

// ---------------------------------------------------------------- page_curl (D107): a paper page (shape paper|map) covers the scene and peels from bottom-right; text on the page
export const PageCurl: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  const D = Math.round(fps * 0.7);
  if (g < 0 || g > D + 2) return null;
  const hold = t.r ?? 0; // frames the page stays flat before curling
  const k = interpolate(g - hold, [0, D - hold], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const L = k * (W + H) * 1.05; // fold line distance from bottom-right corner along the diagonal
  const pts = (x0: number, y0: number) => [[W, H - L], [W - L, H]].map(([x, y]) => [Math.max(x0, x), Math.max(y0, y)]);
  void pts;
  // page = polygon of the screen minus the corner triangle (W,H),(W-L,H),(W,H-L)
  const poly = L <= 0 ? `0,0 ${W},0 ${W},${H} 0,${H}`
    : L < Math.min(W, H) ? `0,0 ${W},0 ${W},${H - L} ${W - L},${H} 0,${H}`
      : L < Math.max(W, H) ? (W < H ? `0,0 ${W},0 ${W},${H - L} 0,${H - L + W}` : `0,0 ${W - L + H},0 ${W - L},${H} 0,${H}`)
        : `0,0 ${Math.max(0, W + H - L)},0 0,${Math.max(0, W + H - L)}`;
  // curl flap: mirror of the removed corner, drawn as a lighter triangle over the fold
  const flap = L > 0 && L < Math.min(W, H) ? `${W},${H - L} ${W - L},${H} ${W - L},${H - L}` : null;
  const paper = t.shape !== "map";
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
      <defs>
        <filter id="pcN"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves={3} seed={5} /><feColorMatrix values="0 0 0 0 0.55  0 0 0 0 0.45  0 0 0 0 0.3  0 0 0 0.35 0" /></filter>
        <clipPath id="pcC"><polygon points={poly} /></clipPath>
        <linearGradient id="pcF" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stopColor="#FFFFFF" /><stop offset="1" stopColor="#CDBE9C" /></linearGradient>
      </defs>
      <g clipPath="url(#pcC)">
        <rect width={W} height={H} fill={paper ? "#EFE3C6" : "#D9C49B"} />
        <rect width={W} height={H} filter="url(#pcN)" />
        {t.text ? <text x={W / 2} y={H * 0.42} textAnchor="middle" fontFamily={SERIF_FONT} fontWeight={900} fontSize={110 * u} fill="#2A1D0E">{t.text}</text> : null}
        {t.sub ? <text x={W / 2} y={H * 0.42 + 90 * u} textAnchor="middle" fontFamily={SERIF_FONT} fontWeight={700} fontStyle="italic" fontSize={54 * u} fill="#5A3415">{t.sub}</text> : null}
      </g>
      {flap ? <polygon points={flap} fill="url(#pcF)" stroke="rgba(0,0,0,0.25)" strokeWidth={2 * u} style={{ filter: `drop-shadow(-${12 * u}px -${12 * u}px ${18 * u}px rgba(0,0,0,0.45))` }} /> : null}
    </svg>
  );
};
