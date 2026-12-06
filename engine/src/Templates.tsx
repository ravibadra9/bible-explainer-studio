/** Batch 2 templates from the frame-by-frame study (reference/NEW_REFS_FRAME_STUDY.md §5).
 *  Every template is in frame fractions; items appear on their spoken words (itemFrames) or with a steady stagger. */
import React from "react";
import { Img, spring, staticFile } from "remotion";
import { interpolate } from "./safe";
import type { TextBlock } from "./types";
import { BODY_FONT, TITLE_FONT } from "./fonts";
import { Title } from "./Text";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const INK = "#141414";
const ease3 = (x: number) => 1 - Math.pow(1 - x, 3);
type P = { t: TextBlock; f: number; fps: number; W: number; H: number };
const itemAt = (t: TextBlock, i: number, step = 14) => t.itemFrames?.[i] ?? t.frame + 6 + i * step;
const kIn = (f: number, at: number, len = 7) => interpolate(f - at, [0, len], [0, 1], { ...clamp, easing: ease3 });
const Tag: React.FC<{ text: string; u: number; size?: number; bg?: string; color?: string; style?: React.CSSProperties }> =
  ({ text, u, size = 40, bg = "#101010", color = "white", style }) => (
    <span style={{ display: "inline-block", background: bg, color, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: size * u,
      padding: `${4 * u}px ${16 * u}px ${6 * u}px`, borderRadius: 6 * u, whiteSpace: "nowrap", boxShadow: `0 ${4 * u}px 0 rgba(0,0,0,0.3)`, ...style }}>{text}</span>
  );
const Abs: React.FC<{ W: number; H: number; children: React.ReactNode }> = ({ W, H, children }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, pointerEvents: "none" }}>{children}</div>
);

/** T27 acronym (S-A-F-E): `letters`, `items` = the word for each letter. `focus` = n → one giant tile + its word
 *  (the reference shows each letter full screen first), otherwise the row, each word appearing under its letter. */
export const Acronym: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, L = (t.letters || t.text || "").split(""), its = t.items || [];
  if (t.focus != null) {
    const i = t.focus, s = spring({ frame: f - t.frame, fps, config: { damping: 12, stiffness: 150 } });
    return (
      <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) scale(${s})`, textAlign: "center" }}>
        <div style={{ width: 300 * u, height: 300 * u, background: "#161616", borderRadius: 34 * u, display: "flex", alignItems: "center",
          justifyContent: "center", boxShadow: `0 ${12 * u}px 0 rgba(0,0,0,0.25)`, margin: "0 auto" }}>
          <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 230 * u, color: "white", lineHeight: 1 }}>{L[i]}</span></div>
        {its[i] ? <div style={{ marginTop: 20 * u, opacity: kIn(f, itemAt(t, 0, 8)) }}><Tag text={its[i].toUpperCase()} u={u} size={44} /></div> : null}
      </div>
    );
  }
  const tw = Math.min(230 * u, (W * 0.8) / Math.max(1, L.length) - 24 * u);
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)", display: "flex", gap: 24 * u }}>
      {L.map((ch, i) => {
        const s = spring({ frame: f - t.frame - i * 4, fps, config: { damping: 13, stiffness: 140 } });
        const wk = its[i] ? kIn(f, itemAt(t, i)) : 0;
        return (
          <div key={i} style={{ width: tw, textAlign: "center", transform: `translateY(${(1 - s) * 200 * u}px)`, opacity: f - t.frame - i * 4 < 0 ? 0 : 1 }}>
            <div style={{ width: tw, height: tw, background: "#161616", borderRadius: tw * 0.12, display: "flex", alignItems: "center", justifyContent: "center",
              boxShadow: `0 ${8 * u}px 0 rgba(0,0,0,0.25)` }}>
              <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: tw * 0.72, color: "white", lineHeight: 1 }}>{ch}</span></div>
            <div style={{ marginTop: 14 * u, opacity: wk, transform: `translateY(${(1 - wk) * 14 * u}px)`, fontFamily: TITLE_FONT, fontWeight: 800,
              fontSize: 30 * u, color: INK }}>{its[i] || ""}</div>
          </div>
        );
      })}
    </div>
  );
};

/** T33 evidence slide: header bar (`ref`), big number (`number`), black title bar (`text`), explanation (`sub`),
 *  orange scripture reference (`trait`). One template reused for every point (reference V9). */
export const Evidence: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame;
  const a = (d: number) => kIn(f, t.frame + d, 8);
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)", textAlign: "center", width: W * 0.62 }}>
      {t.ref ? <div style={{ opacity: a(0) }}><Tag text={t.ref.toUpperCase()} u={u} size={34} bg="#fff" color={INK} style={{ border: `${3 * u}px solid ${INK}` }} /></div> : null}
      {t.number != null ? <div style={{ fontFamily: TITLE_FONT, fontWeight: 300, fontSize: 210 * u, color: INK, lineHeight: 1.05,
        transform: `scale(${interpolate(g, [2, 7, 10], [0.5, 1.08, 1], clamp)})`, opacity: a(2) }}>{t.number}</div> : null}
      <div style={{ opacity: a(6), transform: `translateY(${(1 - a(6)) * 20 * u}px)` }}><Tag text={t.text.toUpperCase()} u={u} size={46} /></div>
      {t.sub ? <div style={{ marginTop: 18 * u, fontFamily: BODY_FONT, fontWeight: 600, fontSize: 38 * u, color: "#2A2522", lineHeight: 1.4,
        opacity: a(12) }}>{t.sub}</div> : null}
      {t.trait ? <div style={{ marginTop: 10 * u, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 38 * u, color: "#E8920F", opacity: a(16) }}>{t.trait.toUpperCase()}</div> : null}
    </div>
  );
};

/** T52 sticky-note framework: coloured notes on a vertical ladder, "Phase n" beside each; `number` = the current phase
 *  (lit, the others faded). Returns every chapter as the video's spine (reference V1 POWER 1 / MONEY 2 / LOVE 3). */
export const Sticky: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || [], cols = ["#FFE46B", "#9BE38B", "#9DB7FF", "#FFA9C8", "#FFC27A"];
  const lh = H * 0.62, x = t.x * W, y = t.y * H;
  return (
    <Abs W={W} H={H}>
      <div style={{ position: "absolute", left: x - 40 * u, top: y - lh / 2, width: 80 * u, height: lh, background: "#F3EBDD",
        border: `${4 * u}px solid ${INK}`, borderRadius: 8 * u, backgroundImage: `repeating-linear-gradient(0deg, transparent 0 ${38 * u}px, ${INK} ${38 * u}px ${41 * u}px)` }} />
      {its.map((it, i) => {
        const at = itemAt(t, i, 10), s = spring({ frame: f - at, fps, config: { damping: 12, stiffness: 160 } });
        const py = y + lh / 2 - (i + 0.5) * (lh / its.length), left = i % 2 === 0;
        const lit = t.number == null || t.number === i + 1;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", [left ? "right" : "left"]: left ? W - x + 70 * u : x + 70 * u, top: py - 55 * u, minWidth: 250 * u, height: 110 * u,
              padding: `0 ${26 * u}px`, boxSizing: "border-box", background: cols[i % cols.length], whiteSpace: "nowrap",
              transform: `scale(${s}) rotate(${(left ? -4 : 3) + (1 - s) * 20}deg)`, opacity: (f < at ? 0 : 1) * (lit ? 1 : 0.4),
              boxShadow: `0 ${8 * u}px ${12 * u}px rgba(0,0,0,0.3)`, display: "flex", alignItems: "center", justifyContent: "center", gap: 14 * u,
              fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 46 * u, color: INK }}>
              <span style={{ background: INK, color: "white", borderRadius: "50%", width: 50 * u, height: 50 * u, display: "inline-flex", alignItems: "center",
                justifyContent: "center", fontSize: 30 * u }}>{i + 1}</span>{it.toUpperCase()}</div>
          </React.Fragment>
        );
      })}
    </Abs>
  );
};

/** T53 wooden ruler timeline: ticks slide by while a year counter runs `from` → `to` (`text` = unit, e.g. "YEARS"). */
export const Ruler: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, from = t.fromN ?? 0, to = t.to ?? 0;
  const k = interpolate(g, [6, 6 + Math.min(45, Math.max(20, Math.abs(to - from) * 3))], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) });
  const n = Math.round(from + (to - from) * k), rh = 110 * u, y = t.y * H;
  const shift = (k * 18 * 60 * u) % (60 * u);
  return (
    <Abs W={W} H={H}>
      <div style={{ position: "absolute", left: -20, top: y - rh / 2, width: W + 40, height: rh, opacity: kIn(f, t.frame, 6),
        background: "linear-gradient(180deg, #C8955A, #9E6B36)", borderTop: `${4 * u}px solid #5A3A18`, borderBottom: `${4 * u}px solid #5A3A18`, overflow: "hidden" }}>
        {Array.from({ length: Math.ceil(W / (60 * u)) + 3 }, (_, i) => (
          <div key={i} style={{ position: "absolute", left: i * 60 * u - shift, top: 0, width: 3 * u, height: i % 5 === 0 ? rh * 0.45 : rh * 0.25, background: "#4A2E10" }} />
        ))}
      </div>
      <div style={{ position: "absolute", left: t.x * W, top: y, transform: "translate(-50%, -30%)", opacity: kIn(f, t.frame + 3, 6) }}>
        <Title text={`${n} [${t.text || "YEARS"}]`} size={86} u={u} tone="gold" />
      </div>
    </Abs>
  );
};

/** T14 word orbit: words on a dashed circle around a point (radius `r` = fraction of height), slowly turning. */
export const Orbit: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || [], R = (t.r ?? 0.28) * H, cx = t.x * W, cy = t.y * H;
  const dk = kIn(f, t.frame, 16), turn = (f - t.frame) * 0.15;
  return (
    <Abs W={W} H={H}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <g style={{ opacity: dk }} transform={`rotate(${turn} ${cx} ${cy})`}>
          <circle cx={cx} cy={cy} r={R} fill="none" stroke={INK} strokeWidth={9 * u} strokeDasharray={`${22 * u} ${16 * u}`} />
          <circle cx={cx} cy={cy} r={R} fill="none" stroke="white" strokeWidth={4.5 * u} strokeDasharray={`${22 * u} ${16 * u}`} />
        </g>
      </svg>
      {its.map((it, i) => {
        const a = ((i / its.length) * 360 - 90 + turn) * (Math.PI / 180), k = kIn(f, itemAt(t, i, 10));
        return <div key={i} style={{ position: "absolute", left: cx + Math.cos(a) * R, top: cy + Math.sin(a) * R, opacity: k,
          transform: `translate(-50%, -50%) scale(${0.6 + 0.4 * k})`, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 46 * u, color: "white",
          textShadow: `0 0 ${6 * u}px ${INK}, 0 ${3 * u}px 0 ${INK}` }}>{it}</div>;
      })}
    </Abs>
  );
};

/** T25 branch diagram: root word with dashed curves drawing down to two (or more) outcomes. */
export const Branch: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || [], n = Math.max(1, its.length), cx = t.x * W, cy = t.y * H;
  const span = W * 0.34, low = H * 0.22;
  return (
    <Abs W={W} H={H}>
      <div style={{ position: "absolute", left: cx, top: cy - 40 * u, transform: "translate(-50%, -50%)", opacity: kIn(f, t.frame) }}>
        <Title text={t.text} size={70} u={u} tone="white" mixed={t.case === "mixed"} /></div>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {its.map((_, i) => {
          const ex = cx + (n === 1 ? 0 : -span / 2 + (span * i) / (n - 1)), ey = cy + low, k = kIn(f, itemAt(t, i, 10) - 8, 12);
          return <path key={i} d={`M ${cx} ${cy + 10 * u} C ${cx} ${cy + low * 0.6}, ${ex} ${cy + low * 0.3}, ${ex} ${ey - 30 * u}`} fill="none"
            stroke={INK} strokeWidth={4 * u} strokeDasharray={`${12 * u} ${10 * u}`} pathLength={1} style={{ opacity: k }} />;
        })}
      </svg>
      {its.map((it, i) => {
        const ex = cx + (n === 1 ? 0 : -span / 2 + (span * i) / (n - 1)), k = kIn(f, itemAt(t, i, 10));
        return <div key={i} style={{ position: "absolute", left: ex, top: cy + low, transform: `translate(-50%, -50%) scale(${0.7 + 0.3 * k})`, opacity: k }}>
          <Tag text={it.toUpperCase()} u={u} size={34} /></div>;
      })}
    </Abs>
  );
};

/** T24 word equation: left side (original word, black tag) · operator (`shape`: "=" or "≠") · right side (`items[0]`). */
export const Equation: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, op = t.shape || "=", k1 = kIn(f, t.frame), k2 = kIn(f, t.frame + 6), k3 = kIn(f, itemAt(t, 0, 12));
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)", display: "flex", alignItems: "center", gap: 26 * u }}>
      <span style={{ opacity: k1, transform: `scale(${0.7 + 0.3 * k1})` }}><Tag text={t.text} u={u} size={50} /></span>
      <span style={{ opacity: k2, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 80 * u, color: op === "≠" ? "#D9261C" : INK }}>{op}</span>
      <span style={{ opacity: k3, transform: `translateX(${(1 - k3) * 30 * u}px)` }}><Tag text={`"${(t.items || [""])[0]}"`} u={u} size={50} bg="#fff" color={INK}
        style={{ border: `${4 * u}px solid ${INK}` }} /></span>
    </div>
  );
};

/** T19 quote badge: a spoken line in big white quotes on a black badge, slightly tilted, popping in. */
export const QuoteBadge: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, s = spring({ frame: f - t.frame, fps, config: { damping: 11, stiffness: 170 } });
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) scale(${s}) rotate(${t.rot ?? -3}deg)`,
      background: "#0E0E0E", borderRadius: 26 * u, padding: `${22 * u}px ${44 * u}px`, maxWidth: W * 0.5, boxShadow: `0 ${10 * u}px 0 rgba(0,0,0,0.3)` }}>
      <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 64 * u, color: "white", lineHeight: 1.1, whiteSpace: "normal", display: "block", textAlign: "center" }}>
        “{t.text}”</span>
    </div>
  );
};

/** E23 bar gauges: vertical glass bars filling like liquid to `values` (0–1), label tag on top of each. */
export const Bars: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || [], vals = t.values || [], n = Math.max(1, its.length);
  const bw = 150 * u, bh = H * 0.5, gap = 120 * u, total = n * bw + (n - 1) * gap;
  return (
    <div style={{ position: "absolute", left: t.x * W - total / 2, top: t.y * H - bh / 2, width: total, height: bh, display: "flex", gap }}>
      {its.map((it, i) => {
        const at = itemAt(t, i, 18), k = interpolate(f - at, [0, 30], [0, 1], { ...clamp, easing: ease3 });
        const lvl = Math.max(0, Math.min(1, vals[i] ?? 0.5)) * k, wob = Math.sin((f - at) / 4) * 4 * u * (1 - k);
        return (
          <div key={i} style={{ position: "relative", width: bw, height: bh, opacity: kIn(f, t.frame + i * 3) }}>
            <div style={{ position: "absolute", top: -58 * u, left: "50%", transform: "translateX(-50%)" }}><Tag text={it.toUpperCase()} u={u} size={28} /></div>
            <div style={{ position: "absolute", inset: 0, border: `${5 * u}px solid ${INK}`, borderTop: "none", borderRadius: `0 0 ${14 * u}px ${14 * u}px`,
              background: "rgba(255,255,255,0.55)", overflow: "hidden" }}>
              <div style={{ position: "absolute", left: -10, right: -10, bottom: 0, height: `${lvl * 100}%`,
                background: "linear-gradient(180deg, #FFC23E, #EE8A0C)", borderTop: `${wob + 6 * u}px solid #FFD873` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** E22 pause: the frame darkens and a big pause sign stamps in ("wait…" beat). */
export const PauseSign: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, s = interpolate(g, [0, 3, 6], [1.6, 0.95, 1], clamp);
  return (
    <Abs W={W} H={H}>
      <div style={{ position: "absolute", inset: 0, background: "rgba(0,0,0,0.35)", opacity: kIn(f, t.frame, 4) }} />
      <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) scale(${s})`, display: "flex", gap: 40 * u,
        opacity: interpolate(g, [0, 2], [0, 1], clamp) }}>
        {[0, 1].map((i) => <div key={i} style={{ width: 70 * u, height: 240 * u, background: "white", borderRadius: 12 * u, border: `${6 * u}px solid ${INK}`,
          boxShadow: `0 ${8 * u}px 0 rgba(0,0,0,0.35)` }} />)}
      </div>
    </Abs>
  );
};

/** T42 measurement callout: a vertical measure line from y to `y2` at x, end ticks, label (`text`) beside it. */
export const Measure: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, x = t.x * W, y1 = t.y * H, y2 = (t.y2 ?? t.y + 0.3) * H, k = kIn(f, t.frame, 14), ym = y1 + (y2 - y1) * k;
  return (
    <Abs W={W} H={H}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <line x1={x} y1={y1} x2={x} y2={ym} stroke="white" strokeWidth={5 * u} />
        <line x1={x - 18 * u} y1={y1} x2={x + 18 * u} y2={y1} stroke="white" strokeWidth={5 * u} />
        {k > 0.95 ? <line x1={x - 18 * u} y1={y2} x2={x + 18 * u} y2={y2} stroke="white" strokeWidth={5 * u} /> : null}
      </svg>
      <div style={{ position: "absolute", left: x + 30 * u, top: (y1 + y2) / 2, transform: "translateY(-50%)", opacity: kIn(f, t.frame + 10) }}>
        <Tag text={t.text.toUpperCase()} u={u} size={34} />
        {t.sub ? <div style={{ marginTop: 8 * u }}><Tag text={t.sub} u={u} size={30} bg="#fff" color={INK} /></div> : null}
      </div>
    </Abs>
  );
};

/** T49 section tracker: a bar of blocks along the bottom, the current one (`number`) lit, its label above. */
export const Progress: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || [], n = Math.max(1, its.length), cur = (t.number ?? 1) - 1;
  const bw = Math.min(380 * u, (W * 0.84) / n - 16 * u), k = kIn(f, t.frame, 8);
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) translateY(${(1 - k) * 60 * u}px)`, opacity: k,
      display: "flex", gap: 14 * u }}>
      {its.map((it, i) => (
        <div key={i} style={{ width: bw, height: 76 * u, borderRadius: 12 * u, background: i === cur ? "#2E2A6E" : "rgba(40,40,60,0.55)",
          border: `${3 * u}px solid ${i === cur ? "#FFB52E" : "rgba(255,255,255,0.4)"}`, display: "flex", alignItems: "center", justifyContent: "center",
          transform: `scale(${i === cur ? 1.08 : 1})`, fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 34 * u, color: i === cur ? "white" : "rgba(255,255,255,0.7)" }}>
          {it}</div>
      ))}
    </div>
  );
};

/** T50 Bible map: rainbow section bars of the whole Bible; `number` = the lit section; `text` = caption (e.g. "31,102 VERSES"). */
const SECTIONS: [string, string, number][] = [["LAW", "#E8453C", 5], ["HISTORY", "#F08A24", 12], ["POETRY", "#F2C230", 5], ["PROPHETS", "#4CB848", 17],
  ["GOSPELS", "#2FB5C8", 4], ["ACTS", "#3E6FD8", 1], ["LETTERS", "#8A4FD0", 22]];
export const BibleMap: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, secs = t.items?.length ? SECTIONS.filter((s) => t.items!.includes(s[0])) : SECTIONS;
  const width = W * 0.86, cur = t.number;
  return (
    <div style={{ position: "absolute", left: t.x * W - width / 2, top: t.y * H, width }}>
      <div style={{ display: "flex", gap: 8 * u, alignItems: "flex-end", height: 120 * u }}>
        {secs.map((s, i) => {
          const sp = spring({ frame: f - t.frame - i * 3, fps, config: { damping: 13, stiffness: 150 } });
          const lit = cur == null || cur === i + 1;
          return <div key={i} style={{ flex: s[2] + 2, height: 90 * u, background: s[1], borderRadius: 10 * u, transform: `scaleY(${sp}) translateY(${lit && cur != null ? -14 * u : 0}px)`,
            transformOrigin: "50% 100%", opacity: lit ? 1 : 0.35, border: `${4 * u}px solid ${INK}`, display: "flex", alignItems: "center", justifyContent: "center",
            fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 22 * u, color: "white", textShadow: `0 ${2 * u}px 0 ${INK}` }}>{s[0]}</div>;
        })}
      </div>
      {t.text ? <div style={{ textAlign: "center", marginTop: 30 * u, opacity: kIn(f, t.frame + 20) }}><Title text={t.text} size={80} u={u} /></div> : null}
    </div>
  );
};

/** Distance line (T54): West → East red line with end labels (`items`) and the distance (`text`) in the middle. */
export const Distance: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || ["WEST", "EAST"], x0 = 0.1 * W, x1 = 0.9 * W, y = t.y * H, k = kIn(f, t.frame + 6, 24);
  return (
    <Abs W={W} H={H}>
      <div style={{ position: "absolute", left: x0, top: y - 4 * u, width: (x1 - x0) * k, height: 8 * u, background: "#D9261C", borderRadius: 4 * u }} />
      {[x0, x1].map((x, i) => <div key={i} style={{ position: "absolute", left: x, top: y - 70 * u, transform: "translateX(-50%)", opacity: kIn(f, t.frame + i * 20) }}>
        <Tag text={its[i]} u={u} size={30} bg="#fff" color={INK} style={{ border: `${3 * u}px solid ${INK}` }} /></div>)}
      <div style={{ position: "absolute", left: (x0 + x1) / 2, top: y + 24 * u, transform: "translateX(-50%)", opacity: kIn(f, t.frame + 26) }}>
        <Tag text={t.text} u={u} size={32} /></div>
    </Abs>
  );
};

/** T59 pyramid: a triangle split into levels, labels (`items`, top → bottom) appearing on their words. */
export const Pyramid: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || [], n = Math.max(1, its.length), ph = H * 0.6, pw = ph * 1.15, cx = t.x * W, top = t.y * H - ph / 2;
  return (
    <Abs W={W} H={H}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {its.map((_, i) => {
          const y0 = top + (ph * i) / n, y1 = top + (ph * (i + 1)) / n, w0 = (pw * i) / n / 2, w1 = (pw * (i + 1)) / n / 2, k = kIn(f, itemAt(t, i, 12));
          return <polygon key={i} points={`${cx - w0},${y0} ${cx + w0},${y0} ${cx + w1},${y1} ${cx - w1},${y1}`} fill={i % 2 ? "#F3EBDD" : "#FFFFFF"}
            stroke={INK} strokeWidth={5 * u} style={{ opacity: k }} />;
        })}
      </svg>
      {its.map((it, i) => <div key={i} style={{ position: "absolute", left: cx, top: top + (ph * (i + 0.62)) / n, transform: "translate(-50%, -50%)",
        opacity: kIn(f, itemAt(t, i, 12) + 3), fontFamily: TITLE_FONT, fontWeight: 900, fontSize: Math.min(40, 18 + i * 8) * u, color: INK }}>{it.toUpperCase()}</div>)}
    </Abs>
  );
};

/** T40 full-screen chapter card on a soft gradient: thin big word + number ("POWER 1"). */
export const ChapterCard: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, k = kIn(f, t.frame, 10);
  const bg = { yellow: ["#FFF6CF", "#E9C96A"], green: ["#EAF8C8", "#A9D46A"], blue: ["#DCE7FF", "#7F9BE0"], pink: ["#FFE2EC", "#E594B4"] }[t.tone || "yellow"] || ["#FFF6CF", "#E9C96A"];
  return (
    <Abs W={W} H={H}>
      <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 50% 50%, ${bg[0]} 0%, ${bg[1]} 100%)`, opacity: kIn(f, t.frame, 4) }} />
      <div style={{ position: "absolute", left: W / 2, top: H / 2, transform: `translate(-50%, -50%) scale(${1.08 - 0.08 * k})`, opacity: k, letterSpacing: 6 * u,
        fontFamily: TITLE_FONT, fontWeight: 400, fontSize: 130 * u, color: t.tone === "green" ? "#2F8F2F" : "#D98A10", whiteSpace: "nowrap" }}>
        {t.text.toUpperCase()}{t.number != null ? <span style={{ marginLeft: 50 * u }}>{t.number}</span> : null}</div>
    </Abs>
  );
};

/** T22 word study: the original word in quotes on an orange tag, a note card with the definition (`sub`), the English
 *  meaning (`trait`) as a black tag under it (reference V9 "chamas" → VIOLENCE). */
export const WordStudy: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, s = spring({ frame: f - t.frame, fps, config: { damping: 14, stiffness: 150 } });
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) scale(${0.5 + 0.5 * s})`, opacity: Math.min(1, s * 1.4), textAlign: "center" }}>
      <Tag text={`"${t.text}"`} u={u} size={46} bg="#EE8A0C" color="#1A1A1A" />
      {t.sub ? <div style={{ marginTop: 14 * u, width: W * 0.36, background: "#F6F3EC", border: `${4 * u}px solid ${INK}`, borderRadius: 10 * u,
        padding: `${20 * u}px ${26 * u}px`, fontFamily: BODY_FONT, fontWeight: 600, fontSize: 30 * u, color: "#2A2522", lineHeight: 1.4, whiteSpace: "normal",
        opacity: kIn(f, t.frame + 8) }}>{t.sub}</div> : null}
      {t.trait ? <div style={{ marginTop: 12 * u, opacity: kIn(f, itemAt(t, 0, 18)) }}><Tag text={t.trait.toUpperCase()} u={u} size={34} /></div> : null}
    </div>
  );
};

/** T28 count tiles: black numbered tiles filling a grid one by one under a small header (`text`), up to `to`. */
export const CountTiles: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, N = t.to ?? 5, per = N > 5 ? Math.ceil(N / 2) : N, ts = 96 * u;
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)", textAlign: "center" }}>
      {t.text ? <div style={{ marginBottom: 16 * u, opacity: kIn(f, t.frame) }}><Tag text={t.text} u={u} size={28} /></div> : null}
      <div style={{ display: "grid", gridTemplateColumns: `repeat(${per}, ${ts}px)`, gap: 18 * u, justifyContent: "center" }}>
        {Array.from({ length: N }, (_, i) => {
          const at = itemAt(t, i, 5), s = spring({ frame: f - at, fps, config: { damping: 11, stiffness: 180 } });
          return <div key={i} style={{ width: ts, height: ts, background: "#161616", borderRadius: 14 * u, transform: `scale(${s}) rotate(${(1 - s) * 18}deg)`,
            opacity: f < at ? 0 : 1, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 56 * u,
            color: "white", boxShadow: `0 ${6 * u}px 0 rgba(0,0,0,0.3)` }}>{i + 1}</div>;
        })}
      </div>
    </div>
  );
};

/** T11 pointer line from a label to a point (used by `label` when `point` is set). */
export const Pointer: React.FC<{ from: [number, number]; to: [number, number]; k: number; W: number; H: number }> = ({ from, to, k, W, H }) => {
  const u = H / 1080, [x0, y0] = [from[0] * W, from[1] * H], [x1, y1] = [to[0] * W, to[1] * H];
  const mx = (x0 + x1) / 2 + (y1 - y0) * 0.25, my = (y0 + y1) / 2 - Math.abs(x1 - x0) * 0.15;
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
      {[["#141414", 10], ["white", 5]].map(([c, w], i) => (
        <path key={i} d={`M ${x0} ${y0} Q ${mx} ${my} ${x1} ${y1}`} fill="none" stroke={c as string} strokeWidth={(w as number) * u} strokeLinecap="round"
          pathLength={100} strokeDasharray="100 100" strokeDashoffset={100 * (1 - k)} />))}
      {k > 0.95 ? <circle cx={x1} cy={y1} r={10 * u} fill="white" stroke="#141414" strokeWidth={4 * u} /> : null}
    </svg>
  );
};

// ============================ Signature devices (our own, 2026-12-04) — what the reference channel does not do ============================

/** S1a date stamp: small black stamp in a corner, types itself ("AD 33 · THURSDAY · NIGHT"). Grounds the story in time. */
export const DateStamp: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, s = interpolate(g, [0, 3, 6], [1.5, 0.94, 1], clamp);
  const txt = t.text.toUpperCase(), n = Math.min(txt.length, Math.floor(g / 1.2) + 1);
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) scale(${s}) rotate(${t.rot ?? -2}deg)`,
      background: "#0E0E0E", border: `${3 * u}px solid #EF9D17`, borderRadius: 8 * u, padding: `${8 * u}px ${18 * u}px`, whiteSpace: "nowrap",
      boxShadow: `0 ${6 * u}px 0 rgba(0,0,0,0.3)`, opacity: interpolate(g, [0, 2], [0, 1], clamp) }}>
      <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 30 * u, color: "#FFB52E", letterSpacing: 2 * u }}>{txt.slice(0, n)}</span>
      <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 30 * u, color: "transparent", letterSpacing: 2 * u }}>{txt.slice(n)}</span>
    </div>
  );
};

/** S1b map inset: parchment card in a corner with a hand-drawn city, places as dots and a dashed route drawing
 *  from place to place on their words. `points` = [[name, px, py], …] inside the card (0–1). */
export const MapInset: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, cw = 0.3 * W, ch = 0.36 * H, pts = t.points || [];
  const s = spring({ frame: f - t.frame, fps, config: { damping: 15, stiffness: 140 } });
  const at = (i: number) => itemAt(t, i, 18);
  const seg = pts.map((p, i) => (i ? kIn(f, at(i) - 10, 14) : 1));
  return (
    <div style={{ position: "absolute", left: t.x * W - cw / 2, top: t.y * H - ch / 2, width: cw, height: ch, transform: `scale(${0.4 + 0.6 * s}) rotate(${(1 - s) * 6 + 1.5}deg)`,
      opacity: Math.min(1, s * 1.5), background: "linear-gradient(160deg, #F3E6C8, #E2CC9C)", border: `${6 * u}px solid #3A2A14`, borderRadius: 14 * u,
      boxShadow: `0 ${14 * u}px ${26 * u}px rgba(0,0,0,0.45)`, overflow: "hidden" }}>
      <svg width={cw} height={ch} style={{ position: "absolute" }}>
        <path d={`M ${cw * 0.05} ${ch * 0.82} Q ${cw * 0.3} ${ch * 0.62} ${cw * 0.55} ${ch * 0.8} T ${cw * 0.98} ${ch * 0.7}`} fill="none" stroke="#B89660" strokeWidth={4 * u} />
        <polygon points={`${cw * 0.32},${ch * 0.22} ${cw * 0.72},${ch * 0.18} ${cw * 0.78},${ch * 0.55} ${cw * 0.36},${ch * 0.6}`} fill="rgba(140,100,50,0.15)"
          stroke="#7A5A2E" strokeWidth={4 * u} strokeDasharray={`${10 * u} ${5 * u}`} />
        {pts.map((p, i) => i ? <line key={i} x1={pts[i - 1][1] * cw} y1={pts[i - 1][2] * ch} x2={(pts[i - 1][1] + (p[1] - pts[i - 1][1]) * seg[i]) * cw}
          y2={(pts[i - 1][2] + (p[2] - pts[i - 1][2]) * seg[i]) * ch} stroke="#D9261C" strokeWidth={5 * u} strokeDasharray={`${12 * u} ${8 * u}`} /> : null)}
        {pts.map((p, i) => { const k = kIn(f, at(i), 6); return <circle key={`c${i}`} cx={p[1] * cw} cy={p[2] * ch} r={11 * u * k} fill="#D9261C" stroke="#fff" strokeWidth={3 * u} />; })}
      </svg>
      {pts.map((p, i) => { const k = kIn(f, at(i) + 2, 6); return (
        <div key={`l${i}`} style={{ position: "absolute", left: p[1] * cw, top: p[2] * ch + 16 * u, transform: `translateX(-50%) scale(${0.6 + 0.4 * k})`, opacity: k,
          fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 22 * u, color: "#2A1C0A", whiteSpace: "nowrap" }}>{String(p[0]).toUpperCase()}</div>); })}
      {t.ref ? <div style={{ position: "absolute", left: 0, right: 0, top: 8 * u, textAlign: "center", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 24 * u,
        color: "#3A2A14", letterSpacing: 3 * u }}>{t.ref.toUpperCase()}</div> : null}
    </div>
  );
};

/** S2 Bible clock: a clock face whose hour hand sweeps from `from` to `to` (hours), the day under it. Returns each chapter. */
export const Clock: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, R = (t.r ?? 0.13) * H, s = spring({ frame: f - t.frame, fps, config: { damping: 13, stiffness: 150 } });
  const k = interpolate(f - t.frame, [6, 40], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) });
  const hr = (t.fromN ?? 0) + ((t.to ?? 0) - (t.fromN ?? 0)) * k, ha = (hr % 12) * 30, ma = hr * 360;
  return (
    <div style={{ position: "absolute", left: t.x * W - R, top: t.y * H - R, width: R * 2, transform: `scale(${s})`, textAlign: "center" }}>
      <svg width={R * 2} height={R * 2}>
        <circle cx={R} cy={R} r={R - 5 * u} fill="#F6F0E2" stroke="#141414" strokeWidth={8 * u} />
        {Array.from({ length: 12 }, (_, i) => <line key={i} x1={R} y1={14 * u} x2={R} y2={(i % 3 ? 26 : 36) * u} stroke="#141414" strokeWidth={(i % 3 ? 3 : 6) * u}
          transform={`rotate(${i * 30} ${R} ${R})`} />)}
        <line x1={R} y1={R} x2={R} y2={R * 0.42} stroke="#141414" strokeWidth={9 * u} strokeLinecap="round" transform={`rotate(${ha} ${R} ${R})`} />
        <line x1={R} y1={R} x2={R} y2={R * 0.22} stroke="#D9261C" strokeWidth={5 * u} strokeLinecap="round" transform={`rotate(${ma} ${R} ${R})`} />
        <circle cx={R} cy={R} r={9 * u} fill="#141414" />
      </svg>
      {t.text ? <div style={{ marginTop: 8 * u, opacity: kIn(f, t.frame + 8) }}><Tag text={t.text.toUpperCase()} u={u} size={28} /></div> : null}
    </div>
  );
};

/** S3 original-language morph: the Hebrew/Greek word glows in gold, then dissolves into the English word, which stamps in. */
export const Morph: React.FC<P> = ({ t, f, fps, W, H }) => {
  // m = morph moment; at least 14 frames after it appears (a plan with the morph on the first word crashed the
  // render on 2026-12-05: interpolate got [0, 8, -4, 6])
  const u = H / 1080, g = f - t.frame, m = Math.max(14, (t.itemFrames?.[0] ?? t.frame + 30) - t.frame);
  const a = interpolate(g, [0, 8, m - 4, m + 6], [0, 1, 1, 0], clamp), b = interpolate(g, [m, m + 4], [0, 1], clamp);
  const glow = 0.6 + 0.4 * Math.sin(g / 5);
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)", textAlign: "center", whiteSpace: "nowrap" }}>
      <div style={{ opacity: a, filter: `blur(${interpolate(g, [m - 4, m + 6], [0, 14], clamp)}px)`, transform: `scale(${1 + interpolate(g, [m - 4, m + 6], [0, 0.4], clamp)})`,
        fontFamily: "'Times New Roman', 'Noto Serif', serif", fontWeight: 700, fontSize: 130 * u, color: "#FFE48A",
        textShadow: `0 0 ${24 * u * glow}px rgba(255,214,110,0.95), 0 0 ${60 * u * glow}px rgba(255,180,60,0.6), 0 ${4 * u}px 0 #5C4300` }}>{t.original || ""}</div>
      <div style={{ position: "absolute", left: "50%", top: "50%", transform: `translate(-50%, -50%) scale(${interpolate(g - m, [0, 3, 6], [1.6, 0.95, 1], clamp)})`, opacity: b }}>
        <Title text={t.text} size={110} u={u} tone={t.tone || "orange"} />
        {t.sub ? <div style={{ marginTop: 6 * u }}><Tag text={t.sub} u={u} size={30} /></div> : null}
      </div>
    </div>
  );
};

/** S4 viewer choice: the question on top, two option cards (A / B, pictures from `tiles`), a 3-second countdown ring. */
export const Choice: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, its = t.items || [], tl = t.tiles || [];
  const cw = 0.27 * W, chh = 0.4 * H, ring = interpolate(g, [12, 12 + 3 * fps], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H }}>
      <div style={{ position: "absolute", left: W / 2, top: 0.15 * H, transform: "translate(-50%, -50%)", opacity: kIn(f, t.frame) }}>
        <Title text={t.text} size={70} u={u} mixed={t.case === "mixed"} /></div>
      {[0, 1].map((i) => { const s = spring({ frame: g - 4 - i * 5, fps, config: { damping: 13, stiffness: 150 } }); return (
        <div key={i} style={{ position: "absolute", left: (i ? 0.7 : 0.3) * W - cw / 2, top: 0.55 * H - chh / 2, width: cw, height: chh,
          transform: `scale(${s}) rotate(${i ? 3 : -3}deg)`, background: "#fff", border: `${7 * u}px solid #141414`, borderRadius: 20 * u, overflow: "hidden",
          boxShadow: `0 ${12 * u}px 0 rgba(0,0,0,0.25)` }}>
          {tl[i]?.src ? <Img src={staticFile(tl[i].src!)} style={{ width: "100%", height: "72%", objectFit: "contain", background: "#EFE6D2" }} /> : <div style={{ height: "72%", background: "#EFE6D2" }} />}
          <div style={{ position: "absolute", left: 14 * u, top: 12 * u, width: 56 * u, height: 56 * u, borderRadius: "50%", background: i ? "#2E6FD8" : "#D9261C",
            color: "#fff", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 34 * u, display: "flex", alignItems: "center", justifyContent: "center" }}>{i ? "B" : "A"}</div>
          <div style={{ height: "28%", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 40 * u,
            color: "#141414" }}>{String(tl[i]?.label || (typeof its[i] === "string" ? its[i] : "")).toUpperCase()}</div>
        </div>); })}
      <svg width={120 * u} height={120 * u} style={{ position: "absolute", left: W / 2 - 60 * u, top: 0.55 * H - 60 * u, opacity: kIn(f, t.frame + 10) }}>
        <circle cx={60 * u} cy={60 * u} r={48 * u} fill="#141414" />
        <circle cx={60 * u} cy={60 * u} r={48 * u} fill="none" stroke="#FFB52E" strokeWidth={10 * u} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - ring}
          transform={`rotate(-90 ${60 * u} ${60 * u})`} />
        <text x={60 * u} y={74 * u} textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={900} fontSize={42 * u} fill="#fff">{Math.max(1, Math.ceil(ring * 3))}</text>
      </svg>
    </div>
  );
};

/** S5 mascot: our own little oil-lamp companion (drawn in code). Peeks in from a corner and reacts: `emote` = wow / happy /
 *  sad / scared / think. Optional short line in a bubble (`text`). */
export const Mascot: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, s = spring({ frame: g, fps, config: { damping: 10, stiffness: 160 } }), e = t.emote || "wow";
  const S0 = 220 * u, shake = e === "scared" ? Math.sin(g * 2.4) * 4 * u : 0, hop = e === "happy" ? -Math.abs(Math.sin(g / 5)) * 14 * u : 0;
  const fl = 1 + 0.12 * Math.sin(g / 2.5);
  const eyeH = e === "wow" || e === "scared" ? 20 : e === "sad" ? 8 : 14;
  return (
    <div style={{ position: "absolute", left: t.x * W - S0 / 2, top: t.y * H - S0 / 2, width: S0, height: S0,
      transform: `translate(${shake}px, ${(1 - s) * 260 * u + hop}px) rotate(${(1 - s) * -20}deg)` }}>
      <svg width={S0} height={S0} viewBox="0 0 220 220">
        <path d={`M110 ${40 - 18 * fl} C ${96} 30, ${100} 52, 110 62 C 120 52, 124 30, 110 ${40 - 18 * fl} Z`} fill="#FF9A1F" stroke="#7A3A06" strokeWidth="4" />
        <path d="M110 30 C 104 40, 106 50, 110 56 C 114 50, 116 40, 110 30 Z" fill="#FFE07A" />
        <rect x="104" y="60" width="12" height="16" rx="3" fill="#3A2A14" />
        <path d="M30 120 C 30 84, 80 74, 110 76 C 150 74, 200 88, 196 120 C 192 156, 150 172, 110 172 C 66 172, 30 156, 30 120 Z" fill="#E8B44A" stroke="#5C3A08" strokeWidth="6" />
        <path d="M196 112 C 214 104, 216 132, 198 130" fill="none" stroke="#5C3A08" strokeWidth="8" strokeLinecap="round" />
        <ellipse cx="88" cy="116" rx="10" ry={eyeH / 2 + 2} fill="#fff" /><ellipse cx="132" cy="116" rx="10" ry={eyeH / 2 + 2} fill="#fff" />
        <circle cx={e === "think" ? 92 : 88} cy={e === "think" ? 110 : 118} r="5" fill="#141414" /><circle cx={e === "think" ? 136 : 132} cy={e === "think" ? 110 : 118} r="5" fill="#141414" />
        {e === "wow" || e === "scared" ? <ellipse cx="110" cy="146" rx="9" ry="12" fill="#5C1A06" /> :
          e === "sad" ? <path d="M94 152 Q110 138 126 152" fill="none" stroke="#5C1A06" strokeWidth="6" strokeLinecap="round" /> :
          e === "think" ? <path d="M98 148 L124 144" stroke="#5C1A06" strokeWidth="6" strokeLinecap="round" /> :
          <path d="M92 142 Q110 162 128 142" fill="none" stroke="#5C1A06" strokeWidth="6" strokeLinecap="round" />}
        <ellipse cx="110" cy="180" rx="60" ry="10" fill="rgba(0,0,0,0.25)" />
      </svg>
      {t.text ? <div style={{ position: "absolute", left: S0 * 0.5, bottom: S0 * 0.95, transform: "translateX(-50%)", opacity: kIn(f, t.frame + 6),
        background: "#fff", border: `${4 * u}px solid #141414`, borderRadius: 22 * u, padding: `${6 * u}px ${16 * u}px`, whiteSpace: "nowrap",
        fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 30 * u, color: "#141414" }}>{t.text}</div> : null}
    </div>
  );
};

/** S7 recap cards: 3 tilted picture cards fanned out, each with its title, popping in one by one (save-worthy summary). */
export const Recap: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, tl = t.tiles || [], n = Math.max(1, tl.length), cw = Math.min(0.28 * W, (0.9 * W) / n - 30 * u), chh = cw * 1.2;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H }}>
      {t.text ? <div style={{ position: "absolute", left: W / 2, top: 0.13 * H, transform: "translate(-50%, -50%)", opacity: kIn(f, t.frame) }}>
        <Title text={t.text} size={70} u={u} /></div> : null}
      {tl.map((c, i) => { const at = c.frame || t.frame + 6 + i * 10, s = spring({ frame: f - at, fps, config: { damping: 12, stiffness: 150 } });
        const cx = W / 2 + (i - (n - 1) / 2) * (cw + 34 * u), rot = (i - (n - 1) / 2) * 6;
        return (
          <div key={i} style={{ position: "absolute", left: cx - cw / 2, top: 0.56 * H - chh / 2, width: cw, height: chh, opacity: f < at ? 0 : 1,
            transform: `translateY(${(1 - s) * 300 * u}px) rotate(${rot}deg)`, background: "#fff", padding: 14 * u, boxSizing: "border-box",
            boxShadow: `0 ${16 * u}px ${30 * u}px rgba(0,0,0,0.4)` }}>
            <div style={{ width: "100%", height: "78%", background: "#EFE6D2", overflow: "hidden" }}>
              {c.src ? <Img src={staticFile(c.src)} style={{ width: "100%", height: "100%", objectFit: "contain" }} /> : null}</div>
            <div style={{ height: "22%", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: TITLE_FONT, fontWeight: 900,
              fontSize: 40 * u, color: "#141414" }}>{c.label.toUpperCase()}</div>
          </div>); })}
    </div>
  );
};

// ============================ Signature devices batch 2 (our own, 2026-12-04) ============================
// Pace rule (pace-and-layers): every device here sits ON a held shot. Card devices dim the painting with a see-through
// scrim (the painting and its layers stay visible behind, so depth is kept) and must stay on screen ≥ 4 s;
// overlays (pov, hidden_lamp) leave the shot untouched.

/** See-through dark scrim over the held painting (never a flat full-screen card). */
const Scrim: React.FC<{ k: number; W: number; H: number; a?: number }> = ({ k, W, H, a = 0.55 }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: k,
    background: `radial-gradient(ellipse at 50% 50%, rgba(10,8,6,${a * 0.75}) 0%, rgba(10,8,6,${a}) 100%)` }} />
);

/** Parchment verse card used by golden_thread. */
const VerseSlip: React.FC<{ refTxt: string; body?: string; u: number; w: number; tone: "ot" | "nt"; glow: number }> = ({ refTxt, body, u, w, tone, glow }) => (
  <div style={{ width: w, background: "linear-gradient(160deg, #F6ECD4, #E6D3A8)", border: `${5 * u}px solid #3A2A14`, borderRadius: 14 * u,
    padding: `${18 * u}px ${24 * u}px`, boxSizing: "border-box", textAlign: "center",
    boxShadow: `0 ${12 * u}px ${24 * u}px rgba(0,0,0,0.45), 0 0 ${40 * u * glow}px rgba(255,200,80,${0.85 * glow})` }}>
    <div style={{ display: "inline-block", background: tone === "ot" ? "#6B3E12" : "#1F3D7A", color: "#fff", fontFamily: TITLE_FONT, fontWeight: 900,
      fontSize: 22 * u, letterSpacing: 2 * u, padding: `${3 * u}px ${12 * u}px`, borderRadius: 6 * u }}>{tone === "ot" ? "OLD TESTAMENT" : "NEW TESTAMENT"}</div>
    <div style={{ marginTop: 8 * u, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 44 * u, color: "#2A1C0A" }}>{refTxt.toUpperCase()}</div>
    {body ? <div style={{ marginTop: 8 * u, fontFamily: "'Times New Roman', 'Noto Serif', serif", fontStyle: "italic", fontSize: 30 * u, color: "#3A2A14",
      lineHeight: 1.35, whiteSpace: "normal" }}>“{body}”</div> : null}
  </div>
);

/** N1 golden thread (prophecy → fulfilment): OT verse card on the left, a gold thread draws across the screen on
 *  `item_words[0]` and lands on the NT card on the right, which lights up. `ref` + `sub` = OT ref + words,
 *  `items[0]` + `trait` = NT ref + words, `text` = caption under the thread ("700 YEARS BEFORE"). */
export const GoldenThread: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, cw = 0.3 * W, land = itemAt(t, 0, 30);
  const k1 = spring({ frame: g, fps, config: { damping: 14, stiffness: 140 } });
  const draw = interpolate(f - land, [0, 36], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) });
  const k2 = spring({ frame: f - land - 30, fps, config: { damping: 12, stiffness: 150 } });
  const x0 = 0.2 * W + cw / 2 - 20 * u, x1 = 0.8 * W - cw / 2 + 20 * u, y = t.y * H;
  const pulse = 0.5 + 0.5 * Math.sin(g / 6), bx = x0 + (x1 - x0) * draw, by = y - Math.sin(Math.PI * draw) * 0.16 * H;
  return (
    <Abs W={W} H={H}>
      <Scrim k={kIn(f, t.frame, 10)} W={W} H={H} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <path d={`M ${x0} ${y} Q ${(x0 + x1) / 2} ${y - 0.32 * H} ${x1} ${y}`} fill="none" stroke="#FFD35A" strokeWidth={9 * u} strokeLinecap="round"
          pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} style={{ filter: `drop-shadow(0 0 ${10 * u}px rgba(255,200,60,0.95))` }} />
        {draw > 0 && draw < 1 ? <circle cx={bx} cy={by} r={14 * u} fill="#FFF4C0" style={{ filter: `drop-shadow(0 0 ${18 * u}px #FFC93A)` }} /> : null}
      </svg>
      <div style={{ position: "absolute", left: 0.2 * W - cw / 2, top: y, transform: `translateY(-50%) scale(${0.6 + 0.4 * k1})`, opacity: Math.min(1, k1 * 1.4) }}>
        <VerseSlip refTxt={t.ref || ""} body={t.sub} u={u} w={cw} tone="ot" glow={draw > 0 ? 0.5 * pulse : 0} /></div>
      <div style={{ position: "absolute", left: 0.8 * W - cw / 2, top: y, transform: `translateY(-50%) scale(${0.6 + 0.4 * k2})`, opacity: f < land + 30 ? 0 : Math.min(1, k2 * 1.4) }}>
        <VerseSlip refTxt={(t.items || [""])[0]} body={t.trait} u={u} w={cw} tone="nt" glow={0.6 + 0.4 * pulse} /></div>
      {t.text ? <div style={{ position: "absolute", left: W / 2, top: y - 0.2 * H, transform: "translate(-50%, -50%)", opacity: kIn(f, land + 12, 10) }}>
        <Title text={t.text} size={58} u={u} tone="gold" /></div> : null}
    </Abs>
  );
};

/** N2 movie vs Bible (myth buster): left card "MOVIES SAY" with the popular idea (`items[0]`), a red X stamps on it on
 *  `item_words[0]`, then the right card "THE BIBLE SAYS" (`items[1]`, `ref`) slides in. `text` = optional header. */
export const MythBible: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || ["", ""], hit = itemAt(t, 0, 36), cw = 0.36 * W, chh = 0.42 * H, y = t.y * H;
  const k1 = spring({ frame: f - t.frame, fps, config: { damping: 13, stiffness: 150 } });
  const xs = interpolate(f - hit, [0, 3, 6], [2.2, 0.9, 1], clamp), xo = interpolate(f - hit, [0, 2], [0, 1], clamp);
  const k2 = spring({ frame: f - hit - 10, fps, config: { damping: 13, stiffness: 140 } });
  const card = (head: string, body: string, bg: string, hd: string, bible = false) => (
    <div style={{ width: cw, height: chh, background: bg, border: `${6 * u}px solid ${INK}`, borderRadius: 18 * u, boxSizing: "border-box",
      boxShadow: `0 ${12 * u}px 0 rgba(0,0,0,0.3)`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: 28 * u, gap: 22 * u }}>
      <Tag text={head} u={u} size={34} bg={hd} />
      <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 50 * u, color: INK, textAlign: "center", lineHeight: 1.15, whiteSpace: "normal" }}>{body}</div>
      {bible && t.ref ? <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 32 * u, color: "#E8920F" }}>{t.ref.toUpperCase()}</div> : null}
    </div>
  );
  return (
    <Abs W={W} H={H}>
      <Scrim k={kIn(f, t.frame, 8)} W={W} H={H} a={0.5} />
      {t.text ? <div style={{ position: "absolute", left: W / 2, top: 0.14 * H, transform: "translate(-50%, -50%)", opacity: kIn(f, t.frame) }}>
        <Title text={t.text} size={64} u={u} /></div> : null}
      <div style={{ position: "absolute", left: 0.27 * W - cw / 2, top: y - chh / 2, transform: `scale(${k1}) rotate(${-3 + (1 - k1) * -10}deg)` }}>
        {/* 2026-12-04 fix: grey only the card, not the X (it turned brown); the X is thinner and multiplied, so the
            "MOVIES SAY" tag and the myth stay readable under it */}
        <div style={{ filter: f >= hit + 4 ? "grayscale(0.85)" : "none" }}>{card((t.sub || "MOVIES SAY").toUpperCase(), its[0], "#F1ECE4", "#555")}</div>
        <svg width={cw} height={chh} style={{ position: "absolute", left: 0, top: 0, opacity: xo * 0.9, transform: `scale(${xs})`, mixBlendMode: "multiply" }}>
          {[[0.1, 0.12, 0.9, 0.88], [0.9, 0.12, 0.1, 0.88]].map(([a, b, c, d], i) => (
            <line key={i} x1={a * cw} y1={b * chh} x2={c * cw} y2={d * chh} stroke="#D9261C" strokeWidth={18 * u} strokeLinecap="round" />))}
        </svg>
      </div>
      <div style={{ position: "absolute", left: 0.73 * W - cw / 2, top: y - chh / 2, opacity: f < hit + 10 ? 0 : 1,
        transform: `translateX(${(1 - k2) * 0.3 * W}px) rotate(${2 * k2}deg)` }}>{card("THE BIBLE SAYS", its[1] || "", "#FFF7DF", "#1F3D7A", true)}</div>
    </Abs>
  );
};

/** N3 then vs today: two bars drawn to scale (`values` = [then, today], same unit), labels `items` = [then, today],
 *  numbers count up, optional pictures from `tiles` at the bar ends. `text` = unit ("METRES", "DAYS' WAGES"). */
export const Compare: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, its = t.items || ["THEN", "TODAY"], vals = t.values || [1, 1], tl = t.tiles || [];
  const mx = Math.max(...vals.map((v) => Math.abs(v)), 1e-6), x0 = 0.12 * W, bh = 0.11 * H, gap = 24 * u;
  // keep the number label inside the frame (2026-12-04 fix: "2,000 SILVER COINS" ran off the right edge): estimate each
  // final label's width (Montserrat 900 caps ≈ 0.70 × size per letter, 0.22 per space — same as app/layout.py) and
  // shorten both bars together (still to scale) so the longest label fits; below 25 % width the font shrinks instead
  const fmt = (v: number) => (Math.abs(v) >= 100 ? Math.round(v).toLocaleString("en-US") : v.toFixed(Number.isInteger(v) ? 0 : 1));
  const labW = (i: number) => {
    const s = `${fmt(vals[i] ?? 0)} ${t.text || ""}`.trim(), sp = (s.match(/ /g) || []).length;
    return ((s.length - sp) * 0.7 + sp * 0.22) * 54 * u + (tl[i]?.src ? bh * 0.9 : 0);
  };
  const room = 0.95 * W - x0 - gap, maxLab = Math.max(labW(0), labW(1));
  const full = Math.max(0.25 * W, Math.min(0.62 * W, room - maxLab)), fs = 54 * Math.min(1, (room - full) / maxLab);
  return (
    <Abs W={W} H={H}>
      <Scrim k={kIn(f, t.frame, 8)} W={W} H={H} a={0.45} />
      {[0, 1].map((i) => {
        const at = itemAt(t, i, 30), k = interpolate(f - at, [0, 28], [0, 1], { ...clamp, easing: ease3 });
        const y = (t.y + (i ? 0.13 : -0.13)) * H, w = (Math.abs(vals[i] ?? 0) / mx) * full * k, n = (vals[i] ?? 0) * k;
        const shown = Math.abs(vals[i] ?? 0) >= 100 ? Math.round(n).toLocaleString("en-US") : n.toFixed(Number.isInteger(vals[i] ?? 0) ? 0 : 1);
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: x0, top: y - bh / 2 - 52 * u, opacity: kIn(f, at - 4) }}>
              <Tag text={String(its[i]).toUpperCase()} u={u} size={30} bg={i ? "#1F3D7A" : "#6B3E12"} /></div>
            <div style={{ position: "absolute", left: x0, top: y - bh / 2, width: w, height: bh, borderRadius: 12 * u, border: `${5 * u}px solid ${INK}`,
              boxSizing: "border-box", background: i ? "linear-gradient(90deg, #5B8DEF, #2E5FC8)" : "linear-gradient(90deg, #F2B544, #D9861A)",
              opacity: f < at ? 0 : 1 }} />
            {tl[i]?.src ? <Img src={staticFile(tl[i].src!)} style={{ position: "absolute", left: x0 + w - bh * 0.6, top: y - bh * 1.05, height: bh * 1.5,
              opacity: k }} /> : null}
            <div style={{ position: "absolute", left: x0 + w + gap + (tl[i]?.src ? bh * 0.9 : 0), top: y, transform: "translateY(-50%)", opacity: f < at ? 0 : 1 }}>
              <Title text={`${shown} ${t.text || ""}`.trim()} size={fs} u={u} tone={i ? "white" : "gold"} /></div>
          </React.Fragment>
        );
      })}
    </Abs>
  );
};

/** N4 evidence cabinet: a museum display — glass case with the artifact picture (`tiles[0]`) under a spotlight, brass
 *  plaque with the name (`text`), where/when found (`sub`) and the verse it confirms (`ref`). */
export const Artifact: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, cw = 0.34 * W, chh = 0.5 * H, cx = t.x * W, cy = t.y * H - 0.05 * H;
  const s = spring({ frame: g, fps, config: { damping: 14, stiffness: 130 } }), lamp = interpolate(g, [0, 4, 6, 10], [0, 1, 0.5, 1], clamp);
  const pl = kIn(f, itemAt(t, 0, 20), 8), src = t.tiles?.[0]?.src;
  return (
    <Abs W={W} H={H}>
      <Scrim k={kIn(f, t.frame, 8)} W={W} H={H} a={0.62} />
      <div style={{ position: "absolute", left: cx - cw * 0.9, top: 0, width: cw * 1.8, height: cy + chh / 2, opacity: lamp * 0.9,
        background: "linear-gradient(180deg, rgba(255,236,180,0.55), rgba(255,236,180,0.05))", clipPath: "polygon(42% 0, 58% 0, 100% 100%, 0 100%)" }} />
      <div style={{ position: "absolute", left: cx - cw / 2, top: cy - chh / 2, width: cw, height: chh, transform: `translateY(${(1 - s) * 80 * u}px)`, opacity: Math.min(1, s * 1.5) }}>
        <div style={{ position: "absolute", left: "8%", right: "8%", top: "6%", bottom: "16%", display: "flex", alignItems: "center", justifyContent: "center" }}>
          {src ? <Img src={staticFile(src)} style={{ maxWidth: "100%", maxHeight: "100%", objectFit: "contain", filter: `drop-shadow(0 ${14 * u}px ${18 * u}px rgba(0,0,0,0.6))` }} /> : null}</div>
        <div style={{ position: "absolute", inset: 0, border: `${4 * u}px solid rgba(255,255,255,0.75)`, borderRadius: 10 * u,
          background: "linear-gradient(115deg, rgba(255,255,255,0.18) 0%, rgba(255,255,255,0) 30%, rgba(255,255,255,0) 62%, rgba(255,255,255,0.12) 70%, rgba(255,255,255,0) 78%)" }} />
        <div style={{ position: "absolute", left: -20 * u, right: -20 * u, bottom: -26 * u, height: 0.16 * chh, background: "linear-gradient(180deg, #3B2A1C, #1E140C)",
          borderRadius: 8 * u, boxShadow: `0 ${10 * u}px ${20 * u}px rgba(0,0,0,0.6)` }} />
      </div>
      <div style={{ position: "absolute", left: cx, top: cy + chh / 2 + 70 * u, transform: `translate(-50%, 0) translateY(${(1 - pl) * 20 * u}px)`, opacity: pl,
        background: "linear-gradient(160deg, #E7C46A, #B88A2E)", border: `${4 * u}px solid #5C4310`, borderRadius: 10 * u, padding: `${10 * u}px ${30 * u}px`,
        textAlign: "center", whiteSpace: "nowrap", boxShadow: `0 ${6 * u}px 0 rgba(0,0,0,0.35)` }}>
        <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 40 * u, color: "#2A1C04" }}>{t.text.toUpperCase()}</div>
        {t.sub ? <div style={{ fontFamily: BODY_FONT, fontWeight: 700, fontSize: 26 * u, color: "#3A2A08" }}>{t.sub}</div> : null}
        {t.ref ? <div style={{ marginTop: 4 * u, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 26 * u, color: "#7A1A0A" }}>CONFIRMS: {t.ref.toUpperCase()}</div> : null}
      </div>
    </Abs>
  );
};

/** N5 guess, then reveal: the question (`text`), a big 3-2-1 countdown ("pause and guess"), then the answer (`trait`)
 *  stamps in on `item_words[0]` (default 3.5 s after the start). Different from `choice`: there is one right answer. */
export const Guess: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, rv = t.itemFrames?.[0] ?? t.frame + Math.round(3.5 * fps);
  const c0 = t.frame + 10, step = Math.max(8, Math.floor((rv - c0) / 3));
  const n = 3 - Math.floor((f - c0) / step), inStep = (f - c0) % step;
  const pop = interpolate(inStep, [0, 4, 8], [1.6, 0.92, 1], clamp), ans = interpolate(f - rv, [0, 3, 6], [1.8, 0.94, 1], clamp);
  return (
    <Abs W={W} H={H}>
      <Scrim k={kIn(f, t.frame, 8)} W={W} H={H} a={0.55} />
      <div style={{ position: "absolute", left: W / 2, top: 0.2 * H, transform: "translate(-50%, -50%)", opacity: kIn(f, t.frame) }}>
        {/* shrinks to fit the frame (2026-12-05: a long question ran off both edges) */}
        <Title text={t.text} size={Math.min(66, (0.86 * W / u) / Math.max(1, (t.text || "").length * 0.72))} u={u} mixed={t.case === "mixed"} /></div>
      {f >= c0 && f < rv ? (
        <div style={{ position: "absolute", left: W / 2, top: 0.55 * H, transform: `translate(-50%, -50%) scale(${pop})`, width: 260 * u, height: 260 * u,
          borderRadius: "50%", background: "#141414", border: `${10 * u}px solid #FFB52E`, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 170 * u, color: "#fff", lineHeight: 1 }}>{Math.max(1, Math.min(3, n))}</span></div>) : null}
      {f >= c0 && f < rv ? <div style={{ position: "absolute", left: W / 2, top: 0.8 * H, transform: "translate(-50%, -50%)", opacity: 0.7 + 0.3 * Math.sin(g / 4) }}>
        <Tag text="PAUSE AND GUESS" u={u} size={34} /></div> : null}
      {f >= rv ? <div style={{ position: "absolute", left: W / 2, top: 0.55 * H, transform: `translate(-50%, -50%) scale(${ans}) rotate(-2deg)` }}>
        <Tag text={(t.trait || "").toUpperCase()} u={u} size={78} bg="#FFB52E" color={INK} style={{ border: `${6 * u}px solid ${INK}` }} /></div> : null}
    </Abs>
  );
};

/** N6 POV ("you are here"): camera viewfinder corners, a soft vignette, a blinking REC dot and the place/time (`text`)
 *  with a line under it (`sub`, "You are standing in the crowd"). An overlay: the shot and its layers stay as they are. */
export const Pov: React.FC<P> = ({ t, f, fps, W, H }) => {
  const u = H / 1080, g = f - t.frame, k = kIn(f, t.frame, 10), m = 60 * u, L = 120 * u, th = 7 * u;
  const corner = (x: number, y: number, sx: number, sy: number, i: number) => (
    <div key={i} style={{ position: "absolute", left: x, top: y, width: L, height: L, transform: `scale(${sx}, ${sy})`, transformOrigin: "0 0",
      borderLeft: `${th}px solid rgba(255,255,255,0.92)`, borderTop: `${th}px solid rgba(255,255,255,0.92)` }} />
  );
  const inset = (1 - k) * 40 * u;
  return (
    <Abs W={W} H={H}>
      <div style={{ position: "absolute", inset: 0, opacity: k, background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
      <div style={{ opacity: k }}>
        {corner(m - inset, m - inset, 1, 1, 0)}{corner(W - m + inset, m - inset, -1, 1, 1)}
        {corner(m - inset, H - m + inset, 1, -1, 2)}{corner(W - m + inset, H - m + inset, -1, -1, 3)}
      </div>
      <div style={{ position: "absolute", left: m + 40 * u, top: m + 30 * u, display: "flex", alignItems: "center", gap: 12 * u, opacity: k }}>
        <div style={{ width: 22 * u, height: 22 * u, borderRadius: "50%", background: "#E8302A", opacity: Math.floor(g / 15) % 2 ? 0.25 : 1 }} />
        <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 28 * u, color: "#fff", letterSpacing: 3 * u, textShadow: `0 ${2 * u}px ${4 * u}px #000` }}>YOU ARE HERE</span>
      </div>
      <div style={{ position: "absolute", left: W / 2, top: t.y * H, transform: `translate(-50%, -50%) translateY(${(1 - kIn(f, t.frame + 6, 10)) * 20 * u}px)`,
        opacity: kIn(f, t.frame + 6, 10), textAlign: "center" }}>
        <Title text={t.text} size={60} u={u} tone="white" />
        {t.sub ? <div style={{ marginTop: 6 * u }}><Tag text={t.sub} u={u} size={30} /></div> : null}
      </div>
    </Abs>
  );
};

/** N7 hidden lamp (easter egg): a tiny version of our oil-lamp mascot tucked into the scene, no pop, no sound, just a
 *  flicker. `r` = size (fraction of height, default 0.05). Ask "where did you spot the lamp?" near the end. */
export const HiddenLamp: React.FC<P> = ({ t, f, fps, W, H }) => {
  const S0 = (t.r ?? 0.05) * H, g = f - t.frame, fl = 1 + 0.15 * Math.sin(g / 2.2);
  return (
    <div style={{ position: "absolute", left: t.x * W - S0 / 2, top: t.y * H - S0 / 2, width: S0, height: S0, opacity: kIn(f, t.frame, 20) * 0.95 }}>
      <svg width={S0} height={S0} viewBox="0 0 220 220">
        <path d={`M110 ${40 - 18 * fl} C 96 30, 100 52, 110 62 C 120 52, 124 30, 110 ${40 - 18 * fl} Z`} fill="#FF9A1F" stroke="#7A3A06" strokeWidth="5" />
        <path d="M30 120 C 30 84, 80 74, 110 76 C 150 74, 200 88, 196 120 C 192 156, 150 172, 110 172 C 66 172, 30 156, 30 120 Z" fill="#E8B44A" stroke="#5C3A08" strokeWidth="8" />
        <path d="M196 112 C 214 104, 216 132, 198 130" fill="none" stroke="#5C3A08" strokeWidth="10" strokeLinecap="round" />
        <circle cx="88" cy="118" r="7" fill="#141414" /><circle cx="132" cy="118" r="7" fill="#141414" />
        <path d="M94 142 Q110 156 126 142" fill="none" stroke="#5C1A06" strokeWidth="7" strokeLinecap="round" />
      </svg>
    </div>
  );
};
