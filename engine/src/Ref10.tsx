/** Ref 10 devices (2026-12-06, "The Entire Bible Drawn and Explained", first 3 min): our own versions.
 *  shelf (J1) · shape (J26) · subscribe (J19) · quiet (J18/J20). Card flip, 3D tilt, echo and bg pose swaps live in Scene.tsx;
 *  dissolve swaps (J7) in Text.tsx; hold_scenes (J23) in app/resolve.py. */
import React from "react";
import { Img, spring, staticFile } from "remotion";
import { interpolate } from "./safe";
import type { TextBlock } from "./types";
import { THIN_FONT, TITLE_FONT } from "./fonts";

type P = { t: TextBlock; f: number; fps: number; W: number; H: number };
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
// one colour per category, red → pink like a rainbow shelf
export const SHELF_COLORS = ["#E53935", "#F57C00", "#FBC02D", "#7CB342", "#26C6DA", "#1E88E5", "#8E24AA", "#EC407A", "#6D4C41", "#546E7A"];

/** J1 colour-block shelf: rounded glossy blocks in a row, an icon sitting on each, label inside; the row drifts sideways. */
export const Shelf: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame;
  const tiles = t.tiles || [];
  const n = Math.max(1, tiles.length);
  const total = W * (t.size === "small" ? 0.7 : 0.9);
  const gap = 12 * u, bw = (total - gap * (n - 1)) / n, bh = H * (t.size === "small" ? 0.12 : 0.17);
  const drift = interpolate(g, [0, 10 * fps], [0.02, -0.02], clamp) * W; // camera travelling along the shelf
  const colors = t.codes && t.codes.length ? t.codes : SHELF_COLORS;
  return (
    <div style={{ position: "absolute", left: t.x * W - total / 2 + drift, top: t.y * H - bh / 2, width: total, height: bh }}>
      {tiles.map((tl, i) => {
        const gi = f - Math.max(tl.frame, t.frame + i * 2);
        if (gi < 0) return null;
        const sp = spring({ frame: gi, fps, config: { damping: 12, stiffness: 150 } });
        const c = colors[i % colors.length];
        const ig = gi - 4, ik = ig < 0 ? 0 : spring({ frame: ig, fps, config: { damping: 9, stiffness: 160 } });
        return (
          <div key={i} style={{ position: "absolute", left: i * (bw + gap), top: 0, width: bw, height: bh,
            transform: `translateY(${(1 - sp) * bh * 1.2}px)`, opacity: Math.min(1, sp * 1.5) }}>
            <div style={{ position: "absolute", inset: 0, borderRadius: Math.min(bw, bh) * 0.16, background: `linear-gradient(180deg, ${c} 0%, ${c} 72%, rgba(0,0,0,0.25) 100%), ${c}`,
              boxShadow: `inset 0 ${6 * u}px 0 rgba(255,255,255,0.35), inset 0 ${-10 * u}px 0 rgba(0,0,0,0.22), 0 ${8 * u}px ${14 * u}px rgba(0,0,0,0.25)`,
              border: `${3 * u}px solid rgba(0,0,0,0.55)` }} />
            <div style={{ position: "absolute", left: 0, right: 0, top: "38%", textAlign: "center", fontFamily: TITLE_FONT, fontWeight: 900,
              fontSize: Math.min(bh * 0.2, (bw / Math.max(4, (tl.label || "").length)) * 1.5), color: "white", textTransform: "uppercase",
              textShadow: `0 ${2 * u}px 0 rgba(0,0,0,0.55)`, whiteSpace: "nowrap", overflow: "hidden" }}>{tl.label}</div>
            {tl.src ? (
              <Img src={staticFile(tl.src)} style={{ position: "absolute", left: "50%", bottom: "92%", height: bh * 0.75, width: bw * 0.9, objectFit: "contain",
                transform: `translateX(-50%) scale(${ik})`, transformOrigin: "50% 100%" }} />
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

/** J26 meaning shape: a polygon with numbered corners (PENTA-teuch = 5) pops in, its outline draws, numbers tick in. */
export const Shape: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame;
  const n = Math.max(3, Math.min(12, t.number || 5));
  const R = (t.r || 0.22) * H;
  const pop = spring({ frame: g, fps, config: { damping: 10, stiffness: 160 } });
  const pts = Array.from({ length: n }, (_, i) => {
    const a = -Math.PI / 2 + (i / n) * Math.PI * 2;
    return [Math.cos(a) * R, Math.sin(a) * R] as [number, number];
  });
  const per = 2 * n * R * Math.sin(Math.PI / n);
  const draw = interpolate(g, [2, 16], [per, 0], clamp);
  const labels = t.items && t.items.length ? t.items : pts.map((_, i) => String(i + 1));
  const box = R * 1.5;
  return (
    <div style={{ position: "absolute", left: t.x * W - box, top: t.y * H - box, width: box * 2, height: box * 2, transform: `scale(${pop})` }}>
      <svg width={box * 2} height={box * 2} viewBox={`${-box} ${-box} ${box * 2} ${box * 2}`} style={{ overflow: "visible" }}>
        <polygon points={pts.map((p) => p.join(",")).join(" ")} fill="white" stroke="none"
          style={{ filter: `drop-shadow(0 ${10 * u}px ${18 * u}px rgba(0,0,0,0.35))` }} />
        <polygon points={pts.map((p) => p.join(",")).join(" ")} fill="none" stroke="#141414" strokeWidth={16 * u}
          strokeLinejoin="round" strokeDasharray={per} strokeDashoffset={draw} />
        {pts.map((p, i) => {
          const k = interpolate(g, [12 + i * 3, 16 + i * 3], [0, 1], clamp);
          return <text key={i} x={p[0] * 0.8} y={p[1] * 0.8 + 12 * u} textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={900}
            fontSize={34 * u} fill="#141414" opacity={k}>{labels[i] ?? ""}</text>;
        })}
        {t.text ? <text x={0} y={16 * u} textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={900} fontSize={Math.min(64 * u, (R * 2.6) / Math.max(4, t.text.length))}
          fill="#141414" opacity={interpolate(g, [10, 16], [0, 1], clamp)}>{t.text.toUpperCase()}</text> : null}
      </svg>
    </div>
  );
};

/** J19 subscribe ask — our own design: dark card, one line, red pill + bell; a cursor clicks it and it turns grey. */
export const Subscribe: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame;
  const sp = spring({ frame: g, fps, config: { damping: 13, stiffness: 140 } });
  const click = 24, done = g >= click + 2;
  const press = g >= click && g < click + 4 ? 0.92 : 1;
  const cx = interpolate(g, [8, 22], [260, 0], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) }) * u;
  const cy = interpolate(g, [8, 22], [160, 0], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) }) * u;
  const bell = g > click + 2 && g < click + 30 ? Math.sin((g - click) * 0.9) * 18 * (1 - (g - click) / 30) : 0;
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) translateY(${(1 - sp) * 120 * u}px)`, opacity: Math.min(1, sp * 1.4) }}>
      <div style={{ background: "rgba(16,16,16,0.92)", borderRadius: 26 * u, padding: `${26 * u}px ${36 * u}px`, display: "flex", flexDirection: "column",
        alignItems: "center", gap: 18 * u, boxShadow: `0 ${14 * u}px ${30 * u}px rgba(0,0,0,0.45)`, border: `${3 * u}px solid rgba(255,255,255,0.12)` }}>
        {t.text ? <div style={{ fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 38 * u, color: "white", whiteSpace: "nowrap" }}>{t.text}</div> : null}
        <div style={{ display: "flex", alignItems: "center", gap: 18 * u, position: "relative" }}>
          <div style={{ transform: `scale(${press})`, background: done ? "#6B6B6B" : "#E0261A", color: "white", fontFamily: TITLE_FONT, fontWeight: 900,
            fontSize: 44 * u, padding: `${14 * u}px ${38 * u}px`, borderRadius: 60 * u, letterSpacing: 1.5 * u, boxShadow: `inset 0 ${-5 * u}px 0 rgba(0,0,0,0.25)` }}>
            {done ? "SUBSCRIBED ✓" : "SUBSCRIBE"}</div>
          <svg width={64 * u} height={64 * u} viewBox="0 0 24 24" style={{ transform: `rotate(${bell}deg)`, transformOrigin: "50% 15%" }}>
            <path d="M12 2a6 6 0 0 0-6 6v4.5L4 16v1h16v-1l-2-3.5V8a6 6 0 0 0-6-6zm0 21a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 23z" fill={done ? "#FFB52E" : "white"} />
          </svg>
          {g >= 8 && g < click + 22 ? ( // cursor
            <svg width={54 * u} height={54 * u} viewBox="0 0 24 24" style={{ position: "absolute", left: `calc(28% + ${cx}px)`, top: `calc(55% + ${cy}px)`,
              transform: `scale(${press})`, filter: `drop-shadow(0 ${3 * u}px ${3 * u}px rgba(0,0,0,0.5))` }}>
              <path d="M4 2l15 9-6.5 1.5L16 20l-3 1.5-3.4-7.5L4 18z" fill="white" stroke="#141414" strokeWidth={1.4} strokeLinejoin="round" />
            </svg>) : null}
        </div>
      </div>
    </div>
  );
};

/** J18 / J20 quiet text: one thin, wide-spaced line (question or section word); tone "dark" for light backgrounds. */
export const Quiet: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame;
  const k = interpolate(g, [0, 14], [0, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
  const dark = t.tone === "dark";
  const size = t.size === "big" ? 92 : t.size === "small" ? 34 : 52;
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) translateY(${(1 - k) * 14 * u}px)`, opacity: k,
      fontFamily: THIN_FONT, fontWeight: 300, fontSize: size * u, letterSpacing: size * 0.08 * u, color: dark ? "#2A2A2A" : "white",
      textShadow: dark ? "none" : `0 ${2 * u}px ${10 * u}px rgba(0,0,0,0.55)`, whiteSpace: "nowrap", textAlign: "center" }}>
      {t.case === "mixed" ? t.text : t.text.toUpperCase()}
    </div>
  );
};
