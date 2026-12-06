import React from "react";
import { Img, random, spring, staticFile } from "remotion";
import { interpolate } from "./safe";
import type { SceneT, TextBlock } from "./types";
import { BODY_FONT, HAND_FONT, TITLE_FONT } from "./fonts";
import * as Tp from "./Templates";
import * as R10 from "./Ref10";
import * as GeoTp from "./GeoTemplates";
import * as GeoDv from "./GeoDevices";
import * as GeoDv2 from "./GeoDevices2";
import * as GeoDv3 from "./GeoDevices3";
import * as GeoDv4 from "./GeoDevices4";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ORANGE = "#EF9D17";
const INK = "#141414";
const TONES: Record<string, { grad: [string, string]; depth: string }> = {
  orange: { grad: ["#FFC23E", "#EE8A0C"], depth: "#6E3A06" },
  red: { grad: ["#FF5A48", "#C2160E"], depth: "#4A0805" },
  white: { grad: ["#FFFFFF", "#E8E8E8"], depth: "#2A2A2A" },
  gold: { grad: ["#FFE48A", "#D9A520"], depth: "#5C4300" },
};

/** Entrance timing measured on the reference: ~0.25 s, starting a bit larger, faint and soft, then a slow drift up. */
function entrance(anim: string, g: number, fps: number): { o: number; s: number; clip: number; dy: number; blur: number; dx?: number; rot?: number; chars?: number } {
  const q = Math.round(0.25 * fps);
  switch (anim) {
    case "cut": return { o: 1, s: 1, clip: 100, dy: 0, blur: 0 };
    case "pop": return { o: interpolate(g, [0, 3], [0, 1], clamp), s: interpolate(g, [0, 4, 8], [0.6, 1.1, 1.0], clamp), clip: 100, dy: 0, blur: 0 };
    case "slam": return { o: interpolate(g, [0, 2], [0, 1], clamp), s: interpolate(g, [0, 3, 6], [1.6, 0.95, 1.0], clamp), clip: 100, dy: 0,
      blur: interpolate(g, [0, 4], [10, 0], clamp) };
    case "slam_big": // giant title falls from oversize in ~3 frames (reference V1 "SOLOMON")
      return { o: interpolate(g, [0, 1], [0, 1], clamp), s: interpolate(g, [0, 3, 6, 9], [3.2, 0.94, 1.02, 1.0], clamp), clip: 100, dy: 0,
        blur: interpolate(g, [0, 4], [18, 0], clamp) };
    case "type": // typewriter: one more letter every 2 frames (reference V7 "POLITICS")
      return { o: 1, s: 1, clip: 100, dy: 0, blur: 0, chars: Math.floor(g / 2) + 1 };
    case "fly_l": case "fly_r": { // tag flies in from off-screen, tilted, blurred, settles (reference V1 "Judah", 7 f)
      const sp = spring({ frame: g, fps, config: { damping: 16, stiffness: 170 } });
      const d = anim === "fly_l" ? -1 : 1;
      return { o: 1, s: 1, clip: 100, dy: 0, dx: d * (1 - sp) * 1100, rot: d * (1 - sp) * 14,
        blur: Math.min(16, Math.abs(spring({ frame: g + 1, fps, config: { damping: 16, stiffness: 170 } }) - sp) * 200) };
    }
    case "dissolve": // J7 number ladder: the new value cross-fades in where the old one fades out
      return { o: interpolate(g, [0, 10], [0, 1], clamp), s: interpolate(g, [0, 10], [1.05, 1], clamp), clip: 100, dy: 0, blur: interpolate(g, [0, 10], [5, 0], clamp) };
    case "wipe": return { o: 1, s: 1, clip: interpolate(g, [0, 10], [0, 100], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 2) }), dy: 0, blur: 0 };
    case "slide_up": return { o: interpolate(g, [0, 8], [0, 1], clamp), s: 1, clip: 100, dy: interpolate(g, [0, 10], [40, 0], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) }), blur: 0 };
    default: { // fade_settle
      const k = interpolate(g, [0, q], [0, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
      return { o: 0.25 + 0.75 * k, s: 1.18 - 0.18 * k, clip: 100, dy: -Math.min(g, 240) * 0.035, blur: (1 - k) * 7 };
    }
  }
}

const outline = (px: number, color = INK) =>
  Array.from({ length: 16 }, (_, i) => {
    const a = (i / 16) * Math.PI * 2;
    return `${(Math.cos(a) * px).toFixed(2)}px ${(Math.sin(a) * px).toFixed(2)}px 0 ${color}`;
  }).join(",");
const extrude = (steps: number, step: number, color: string) =>
  Array.from({ length: steps }, (_, i) => `0 ${(i + 1) * step}px 0 ${color}`).join(",");

/** Big title text in two layers: back = outline + 3D depth, front = gradient fill. "[words]" are white.
 *  `reveal[i]` (0..1) per word lets a title build word by word with the voice. */
export const Title: React.FC<{ text: string; size: number; u: number; tone?: string; reveal?: number[]; mixed?: boolean }> = ({ text, size, u, tone, reveal, mixed }) => {
  const up = (x: string) => (mixed ? x : x.toUpperCase());
  const T = TONES[tone || "orange"] || TONES.orange;
  const words: { t: string; w: boolean }[] = [];
  text.split(/(\[[^\]]+\])/).filter(Boolean).forEach((p) => {
    const white = p.startsWith("[");
    p.replace(/[[\]]/g, "").split(/\s+/).filter(Boolean).forEach((t) => words.push({ t, w: white }));
  });
  const base: React.CSSProperties = { fontFamily: TITLE_FONT, fontWeight: 900, fontSize: size * u, letterSpacing: 0.5 * u, lineHeight: 1.05 };
  const vis = (i: number) => (reveal ? reveal[i] ?? 1 : 1);
  const wordStyle = (i: number): React.CSSProperties => {
    const k = vis(i);
    return { display: "inline-block", opacity: k, transform: `scale(${1.25 - 0.25 * k})`, marginRight: i < words.length - 1 ? size * 0.22 * u : 0 };
  };
  return (
    <span style={{ position: "relative", display: "inline-block", whiteSpace: "nowrap" }}>
      <span style={{ ...base, color: INK, textShadow: `${outline(size * 0.06 * u)}, ${extrude(6, size * 0.018 * u, T.depth)}, 0 ${size * 0.16 * u}px ${size * 0.12 * u}px rgba(0,0,0,0.45)` }}>
        {words.map((p, i) => <span key={i} style={wordStyle(i)}>{up(p.t)}</span>)}
      </span>
      <span style={{ ...base, position: "absolute", left: 0, top: 0 }}>
        {words.map((p, i) => (
          <span key={i} style={{ ...wordStyle(i), ...(p.w ? { color: "#FFFFFF" } : {
            backgroundImage: `linear-gradient(180deg, ${T.grad[0]} 0%, ${T.grad[1]} 100%)`, WebkitBackgroundClip: "text",
            backgroundClip: "text", color: "transparent" }) }}>{up(p.t)}</span>
        ))}
      </span>
    </span>
  );
};

const Small: React.FC<{ text: string; u: number; size?: number; color?: string }> = ({ text, u, size = 40, color = "white" }) => (
  <div style={{ fontFamily: TITLE_FONT, fontWeight: 800, fontSize: size * u, color, lineHeight: 1.05,
    textShadow: `${outline(2.5 * u)}, 0 ${3 * u}px 0 rgba(0,0,0,0.6)`, textAlign: "center", whiteSpace: "nowrap" }}>{text}</div>
);

/** Letters fly apart (the reference's CURSE → HEALING). */
const Shatter: React.FC<{ text: string; g: number; size: number; u: number; tone?: string; seed: string }> = ({ text, g, size, u, tone, seed }) => {
  const T = TONES[tone || "red"] || TONES.red;
  const letters = text.replace(/[[\]]/g, "").toUpperCase().split("");
  return (
    <span style={{ display: "inline-block", whiteSpace: "nowrap" }}>
      {letters.map((c, i) => {
        const a = random(`${seed}a${i}`) * Math.PI * 2, d = (200 + random(`${seed}d${i}`) * 500) * u;
        const k = interpolate(g, [0, 16], [0, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 2) });
        return <span key={i} style={{ display: "inline-block", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: size * u,
          color: T.grad[1], textShadow: outline(size * 0.05 * u), opacity: 1 - k,
          transform: `translate(${Math.cos(a) * d * k}px, ${Math.sin(a) * d * k + 300 * u * k * k}px) rotate(${(random(`${seed}r${i}`) - 0.5) * 540 * k}deg)` }}>
          {c === " " ? " " : c}</span>;
      })}
    </span>
  );
};

export const TextLayer: React.FC<{ t: TextBlock; f: number; fps: number; W: number; H: number; scene: SceneT }> =
  ({ t, f, fps, W, H, scene }) => {
    const g = f - t.frame;
    if (g < 0) return null;
    const u = Math.min(W, H) / 1080;
    let fadeOut = 1;
    if (t.exitFrame != null && f >= t.exitFrame && t.exit === "strike") {
      // crossed out in red, the correction appears underneath (stays on screen)
      const k = interpolate(f - t.exitFrame, [0, 8], [0, 1], clamp);
      return (
        <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)", textAlign: "center" }}>
          <div style={{ position: "relative", display: "inline-block", opacity: 0.85 }}>
            <Title text={t.text} size={t.size === "small" ? 62 : 90} u={u} tone={t.tone} mixed={t.case === "mixed"} />
            <div style={{ position: "absolute", left: "-4%", top: "48%", height: 12 * u, width: `${108 * k}%`, background: "#E0261A",
              borderRadius: 6 * u, transform: "rotate(-4deg)", boxShadow: "0 2px 0 rgba(0,0,0,0.5)" }} />
          </div>
          {t.strikeTo ? <div style={{ marginTop: 10 * u, opacity: interpolate(f - t.exitFrame, [6, 12], [0, 1], clamp) }}>
            <span style={{ background: "#101010", padding: `${6 * u}px ${20 * u}px`, borderRadius: 8 * u, display: "inline-block" }}>
              <Title text={t.strikeTo} size={62} u={u} tone="orange" mixed={t.case === "mixed"} /></span></div> : null}
        </div>
      );
    }
    if (t.exitFrame != null && f >= t.exitFrame) {
      if (t.exit === "shatter") {
        const sz = t.style === "big_word" ? 230 : 100;
        return <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)" }}>
          <Shatter text={t.text} g={f - t.exitFrame} size={sz} u={u} tone={t.tone || (t.style === "big_word" ? "red" : "orange")} seed={`${scene.id}${t.text}`} />
        </div>;
      }
      if (t.exit === "fade") fadeOut = interpolate(f - t.exitFrame, [0, 6], [1, 0], clamp);
      else if (t.exit === "dissolve") fadeOut = interpolate(f - t.exitFrame, [0, 10], [1, 0], clamp);
      else return null; // replaced in place (word swaps)
      if (fadeOut <= 0) return null;
    }
    const e = entrance(t.anim, g, fps);
    if (e.chars != null) { // typewriter: cut the text to the letters typed so far
      const full = t.text;
      if (e.chars < full.replace(/[[\]]/g, "").length) {
        let n = 0, out = "";
        for (const ch of full) { if (ch === "[" || ch === "]") { out += ch; continue; } if (n >= e.chars) break; out += ch; n++; }
        if ((out.match(/\[/g) || []).length > (out.match(/\]/g) || []).length) out += "]";
        t = { ...t, text: out };
      }
    }
    const pos: React.CSSProperties = {
      position: "absolute", left: t.x * W + (e.dx || 0) * u, top: t.y * H + e.dy * u,
      transform: `translate(-50%, -50%) scale(${e.s}) rotate(${(t.rot || 0) + (e.rot || 0)}deg)`, opacity: e.o * fadeOut,
      filter: e.blur > 0.2 ? `blur(${e.blur * u}px)` : undefined,
      clipPath: e.clip < 100 ? `inset(-20% ${100 - e.clip}% -20% -5%)` : undefined, whiteSpace: "nowrap",
    };
    const reveal = t.build ? t.build.map((bf) => interpolate(f - bf, [0, 5], [0, 1], clamp)) : undefined;
    switch (t.style) {
      case "keyword":
      case "number": {
        const subK = t.sub ? 1 : 0;
        return (
          <div style={{ ...pos, textAlign: "center" }}>
            <div style={{ display: "inline-block", padding: `${8 * u}px ${24 * u}px ${12 * u}px`, borderRadius: 14 * u,
              background: "linear-gradient(180deg, rgba(40,40,40,0.6), rgba(20,20,20,0.68))",
              boxShadow: `0 ${6 * u}px ${18 * u}px rgba(0,0,0,0.25), inset 0 0 0 ${1.5 * u}px rgba(255,255,255,0.08)` }}>
              {t.above ? <Small text={t.above} u={u} size={38} /> : null}
              <Title text={t.text} size={t.style === "number" ? 150 : t.size === "small" ? 62 : 100} u={u} tone={t.tone} reveal={reveal} mixed={t.case === "mixed"} />
              {subK ? t.sub!.split("\n").map((ln, i) => (
                <div key={i} style={{ opacity: interpolate(g, [4 + i * 10, 10 + i * 10], [0, 1], clamp) }}>
                  <Small text={ln} u={u} size={42} color={t.subTone === "orange" ? "#FFB52E" : "white"} /></div>)) : null}
            </div>
          </div>
        );
      }
      case "stack": {
        const k = interpolate(g, [0, 6], [0, 1], clamp);
        return (
          <div style={{ ...pos, transform: `translate(-50%, -50%) translateX(${(1 - k) * -18 * u}px) scale(${e.s})` }}>
            <div style={{ background: "#101010", padding: `${5 * u}px ${18 * u}px ${7 * u}px`, borderRadius: 7 * u,
              boxShadow: `0 ${5 * u}px 0 rgba(0,0,0,0.35)` }}>
              <span style={{ fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 54 * u, color: t.tone === "red" ? "#FF5A48" : "white", letterSpacing: 0.5 * u }}>
                {reveal ? t.text.split(/\s+/).map((w, i, all) => ( // J2: words appear one by one with the voice
                  <span key={i} style={{ display: (reveal[i] ?? 1) > 0 ? "inline-block" : "none", opacity: reveal[i] ?? 1, transform: `scale(${1.25 - 0.25 * (reveal[i] ?? 1)})`,
                    marginRight: i < all.length - 1 ? 14 * u : 0 }}>{w}</span>)) : t.text}</span>
            </div>
          </div>
        );
      }
      case "label": {
        const big = t.size === "big";
        const ptr = t.point ? <Tp.Pointer from={[t.x, t.y + 0.03]} to={t.point} k={interpolate(g, [4, 14], [0, 1], clamp)} W={W} H={H} /> : null;
        return (
          <>{ptr}
          <div style={{ ...pos, textAlign: "center" }}>
            <div style={{ display: "inline-block", background: "#101010", padding: `${5 * u}px ${18 * u}px ${7 * u}px`, borderRadius: 6 * u,
              border: `${3 * u}px solid rgba(255,255,255,0.9)`, boxShadow: `0 ${5 * u}px 0 rgba(0,0,0,0.35)` }}>
              <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: (big ? 88 : 44) * u, color: t.tone === "orange" ? "#FFB52E" : "white", letterSpacing: 2 * u }}>
                {t.case === "mixed" ? t.text : t.text.toUpperCase()}
              </span>
            </div>
            {(t.traits || []).map((tr, i) => (
              <div key={i} style={{ marginTop: 8 * u, opacity: interpolate(f - (t.itemFrames?.[i] ?? t.frame + 10 + i * 12), [0, 6], [0, 1], clamp) }}>
                <span style={{ background: "#101010", color: "white", fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 34 * u,
                  padding: `${3 * u}px ${12 * u}px`, borderRadius: 5 * u }}>{tr}</span></div>
            ))}
            {t.trait ? (
              <div style={{ marginTop: 10 * u, opacity: interpolate(g, [8, 14], [0, 1], clamp) }}>
                <span style={{ background: "#101010", color: "white", fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 40 * u,
                  padding: `${4 * u}px ${14 * u}px`, borderRadius: 6 * u }}>{t.trait}</span>
              </div>
            ) : null}
          </div></>
        );
      }
      case "big_word":
        return <div style={{ ...pos }}><Title text={t.text} size={230} u={u} tone={t.tone || "red"} reveal={reveal} /></div>;
      case "caption_bar": {
        // full-width black bar (reference V8/V1): bottom lower-third, or `edge: "top"` = the running question pinned on top
        const top = t.edge === "top";
        const k = interpolate(g, [0, 7], [0, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
        const bh = (t.size === "small" ? 58 : 78) * u;
        const ty = (top ? -1 : 1) * (1 - k) * bh * 1.4;
        return (
          <div style={{ position: "absolute", left: 0, width: W, height: bh, top: (t.y ?? (top ? 0.035 : 0.9)) * H - (top ? 0 : bh / 2),
            transform: `translateY(${ty}px)`, opacity: fadeOut, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <div style={{ background: "rgba(12,12,12,0.92)", height: "100%", padding: `0 ${48 * u}px`, display: "flex", alignItems: "center",
              borderRadius: top ? 8 * u : 0, width: top ? undefined : "100%", justifyContent: "center", boxShadow: `0 ${4 * u}px 0 rgba(0,0,0,0.3)` }}>
              <span style={{ fontFamily: TITLE_FONT, fontWeight: 800, fontSize: (t.size === "small" ? 30 : 40) * u,
                color: t.tone === "white" ? "#FFFFFF" : "#FFB52E", letterSpacing: 0.5 * u, whiteSpace: "nowrap" }}>
                {t.case === "mixed" ? t.text : t.text.toUpperCase()}</span>
            </div>
          </div>
        );
      }
      case "emote": {
        const s = interpolate(g, [0, 4, 8], [0, 1.3, 1], clamp);
        const shake = g < 14 ? Math.sin(g * 2.2) * 4 : 0;
        const icon = t.text || "!";
        return (
          <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) scale(${s}) rotate(${shake}deg)` }}>
            <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 120 * u, color: icon === "!" ? "#E5281B" : "#FFFFFF",
              textShadow: `${outline(6 * u)}, 0 ${6 * u}px 0 rgba(0,0,0,0.5)` }}>{icon}</span>
          </div>
        );
      }
      case "bubble": {
        // text types in like the reference's dialogue bubbles
        const chars = Math.floor(interpolate(g, [2, 2 + Math.max(8, t.text.length * 0.9)], [0, t.text.length], clamp));
        const small = t.size === "small";
        const fs = (small ? 34 : 50) * u;
        const edge = t.edge;
        if (edge) { // giant callout bubble from the side of the screen
          const sp = spring({ frame: g, fps, config: { damping: 15, stiffness: 120 } });
          const right = edge === "right";
          return (
            <div style={{ position: "absolute", top: H * 0.16, [right ? "right" : "left"]: -W * 0.04 - (1 - sp) * W * 0.5,
              width: W * 0.5, height: H * 0.68, background: "white", border: `${7 * u}px solid ${INK}`, borderRadius: `${H * 0.3}px`,
              display: "flex", alignItems: "center", justifyContent: "center", padding: `0 ${W * 0.07}px`, boxSizing: "border-box",
              boxShadow: `0 ${10 * u}px 0 rgba(0,0,0,0.2)` }}>
              <div style={{ fontFamily: BODY_FONT, fontWeight: 700, fontSize: 46 * u, color: INK, textAlign: "center", lineHeight: 1.35 }}>
                {t.text.slice(0, chars)}</div>
            </div>
          );
        }
        return (
          <div style={{ ...pos, transformOrigin: "10% 100%" }}>
            <div style={{ position: "relative", background: "white", border: `${(small ? 4 : 6) * u}px solid ${INK}`, borderRadius: 30 * u,
              padding: `${(small ? 10 : 18) * u}px ${(small ? 20 : 32) * u}px`, fontFamily: BODY_FONT, fontWeight: 700, fontSize: fs, color: INK,
              maxWidth: W * (small ? 0.2 : 0.36), minWidth: W * 0.06, whiteSpace: "normal", textAlign: "center", boxShadow: `0 ${6 * u}px 0 rgba(0,0,0,0.25)` }}>
              <span>{t.text.slice(0, chars)}</span><span style={{ opacity: 0 }}>{t.text.slice(chars)}</span>
              <svg width={50 * u} height={40 * u} style={{ position: "absolute", left: 40 * u, bottom: -34 * u }}>
                <path d={`M0 0 L${50 * u} 0 L${10 * u} ${40 * u} Z`} fill="white" stroke={INK} strokeWidth={(small ? 4 : 6) * u} strokeLinejoin="round" />
                <rect x={3 * u} y={-8 * u} width={44 * u} height={10 * u} fill="white" />
              </svg>
            </div>
          </div>
        );
      }
      case "note":
        return <TornNote t={t} g={g} fps={fps} W={W} H={H} scene={scene} />;
      case "dict":
        return <DictCard t={t} g={g} fps={fps} W={W} H={H} />;
      case "tiles":
        return <Tiles t={t} f={f} fps={fps} W={W} H={H} />;
      case "checklist":
      case "numbered": {
        // items tick / appear one by one on their spoken words
        const its = t.items || [];
        return (
          <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)" }}>
            {its.map((it, i) => {
              const k = interpolate(f - (t.itemFrames?.[i] ?? t.frame + i * 15), [0, 6], [0, 1], clamp);
              return (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 18 * u, margin: `${12 * u}px 0`, opacity: k, transform: `translateX(${(1 - k) * -30 * u}px)` }}>
                  {t.style === "checklist" ? (
                    <div style={{ width: 54 * u, height: 54 * u, border: `${5 * u}px solid #1A1A1A`, background: "white", borderRadius: 6 * u, display: "flex", alignItems: "center", justifyContent: "center" }}>
                      <span style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 48 * u, color: "#1E9E3A", transform: `scale(${interpolate(f - (t.itemFrames?.[i] ?? 0), [2, 6, 9], [0, 1.3, 1], clamp)})` }}>✓</span></div>
                  ) : t.shape === "tag" ? (
                    <div style={{ background: "#EE8A0C", padding: `${4 * u}px ${14 * u}px`, borderRadius: 6 * u, fontFamily: TITLE_FONT, fontWeight: 900,
                      fontSize: 36 * u, color: "#1A1A1A", whiteSpace: "nowrap" }}>{(t.ref || "DAY").toUpperCase()} {i + 1}</div>
                  ) : (
                    <div style={{ width: 70 * u, height: 70 * u, borderRadius: "50%", border: `${5 * u}px solid #1A1A1A`, background: "white", display: "flex", alignItems: "center", justifyContent: "center",
                      fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 40 * u, color: "#1A1A1A" }}>{i + 1}</div>
                  )}
                  <div style={{ background: "#101010", padding: `${6 * u}px ${18 * u}px`, borderRadius: 7 * u }}>
                    <span style={{ fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 44 * u, color: t.style === "checklist" ? "#FFB52E" : "white" }}>{it}</span></div>
                </div>
              );
            })}
          </div>
        );
      }
      case "counter": {
        const n = Math.round(interpolate(g, [0, 36], [0, t.to ?? 0], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) }));
        return <div style={{ ...pos }}><Title text={`${n.toLocaleString("en-US")} ${t.text ? `[${t.text}]` : ""}`} size={130} u={u} tone={t.tone || "orange"} /></div>;
      }
      case "stops":
        return <Stops t={t} f={f} fps={fps} W={W} H={H} />;
      case "roadmap":
        return <Roadmap t={t} f={f} fps={fps} W={W} H={H} />;
      case "chapter_title":
        return (
          <div style={{ ...pos, textAlign: "center" }}>
            <div><Title text={t.ref || ""} size={170} u={u} /></div>
            <div style={{ marginTop: 10 * u }}><Title text={`[${t.text}]`} size={76} u={u} tone="white" /></div>
          </div>
        );
      case "acronym": return <Tp.Acronym t={t} f={f} fps={fps} W={W} H={H} />;
      case "evidence": return <Tp.Evidence t={t} f={f} fps={fps} W={W} H={H} />;
      case "sticky": return <Tp.Sticky t={t} f={f} fps={fps} W={W} H={H} />;
      case "ruler": return <Tp.Ruler t={t} f={f} fps={fps} W={W} H={H} />;
      case "orbit": return <Tp.Orbit t={t} f={f} fps={fps} W={W} H={H} />;
      case "branch": return <Tp.Branch t={t} f={f} fps={fps} W={W} H={H} />;
      case "equation": return <Tp.Equation t={t} f={f} fps={fps} W={W} H={H} />;
      case "quote_badge": return <Tp.QuoteBadge t={t} f={f} fps={fps} W={W} H={H} />;
      case "bars": return <Tp.Bars t={t} f={f} fps={fps} W={W} H={H} />;
      case "pause": return <Tp.PauseSign t={t} f={f} fps={fps} W={W} H={H} />;
      case "measure": return <Tp.Measure t={t} f={f} fps={fps} W={W} H={H} />;
      case "progress": return <Tp.Progress t={t} f={f} fps={fps} W={W} H={H} />;
      case "bible_map": return <Tp.BibleMap t={t} f={f} fps={fps} W={W} H={H} />;
      case "distance": return <Tp.Distance t={t} f={f} fps={fps} W={W} H={H} />;
      case "pyramid": return <Tp.Pyramid t={t} f={f} fps={fps} W={W} H={H} />;
      case "chapter_card": return <Tp.ChapterCard t={t} f={f} fps={fps} W={W} H={H} />;
      case "word_study": return <Tp.WordStudy t={t} f={f} fps={fps} W={W} H={H} />;
      case "count_tiles": return <Tp.CountTiles t={t} f={f} fps={fps} W={W} H={H} />;
      case "date_stamp": return <Tp.DateStamp t={t} f={f} fps={fps} W={W} H={H} />;
      case "map_inset": return <Tp.MapInset t={t} f={f} fps={fps} W={W} H={H} />;
      case "clock": return <Tp.Clock t={t} f={f} fps={fps} W={W} H={H} />;
      case "morph": return <Tp.Morph t={t} f={f} fps={fps} W={W} H={H} />;
      case "choice": return <Tp.Choice t={t} f={f} fps={fps} W={W} H={H} />;
      case "mascot": return <Tp.Mascot t={t} f={f} fps={fps} W={W} H={H} />;
      case "recap": return <Tp.Recap t={t} f={f} fps={fps} W={W} H={H} />;
      case "golden_thread": return <Tp.GoldenThread t={t} f={f} fps={fps} W={W} H={H} />;
      case "myth_bible": return <Tp.MythBible t={t} f={f} fps={fps} W={W} H={H} />;
      case "compare": return <Tp.Compare t={t} f={f} fps={fps} W={W} H={H} />;
      case "artifact": return <Tp.Artifact t={t} f={f} fps={fps} W={W} H={H} />;
      case "guess": return <Tp.Guess t={t} f={f} fps={fps} W={W} H={H} />;
      case "shelf": return <R10.Shelf t={t} f={f} fps={fps} W={W} H={H} />;
      case "shape": return <R10.Shape t={t} f={f} fps={fps} W={W} H={H} />;
      case "subscribe": return <R10.Subscribe t={t} f={f} fps={fps} W={W} H={H} />;
      case "quiet": return <R10.Quiet t={t} f={f} fps={fps} W={W} H={H} />;
      case "pov": return <Tp.Pov t={t} f={f} fps={fps} W={W} H={H} />;
      case "hidden_lamp": return <Tp.HiddenLamp t={t} f={f} fps={fps} W={W} H={H} />;
      case "size_compare": return <GeoTp.SizeCompare t={t} f={f} fps={fps} W={W} H={H} />;
      case "icon_bar": return <GeoTp.IconBar t={t} f={f} fps={fps} W={W} H={H} />;
      case "cross_section": return <GeoTp.CrossSection t={t} f={f} fps={fps} W={W} H={H} />;
      case "year_slam": return <GeoDv.YearSlam t={t} f={f} fps={fps} W={W} H={H} />;
      case "film_strip": return <GeoDv.FilmStrip t={t} f={f} fps={fps} W={W} H={H} />;
      case "rank_list": return <GeoDv.RankList t={t} f={f} fps={fps} W={W} H={H} />;
      case "map_title": return <GeoDv.MapTitle t={t} f={f} fps={fps} W={W} H={H} />;
      case "crowd": return <GeoDv.Crowd t={t} f={f} fps={fps} W={W} H={H} />;
      case "timeline": return <GeoDv2.Timeline t={t} f={f} fps={fps} W={W} H={H} />;
      case "scribble": return <GeoDv2.Scribble t={t} f={f} fps={fps} W={W} H={H} />;
      case "stamp": return <GeoDv2.Stamp t={t} f={f} fps={fps} W={W} H={H} />;
      case "sticker": return <GeoDv2.Sticker t={t} f={f} fps={fps} W={W} H={H} />;
      case "split": return <GeoDv2.Split t={t} f={f} fps={fps} W={W} H={H} />;
      case "document": return <GeoDv2.DocumentProp t={t} f={f} fps={fps} W={W} H={H} />;
      case "particles": return <GeoDv2.Particles2 t={t} f={f} fps={fps} W={W} H={H} />;
      case "word_swap": return <GeoDv3.WordSwap t={t} f={f} fps={fps} W={W} H={H} />;
      case "acronym_geo": return <GeoDv3.Acronym2 t={t} f={f} fps={fps} W={W} H={H} />;
      case "typewriter": return <GeoDv3.Typewriter t={t} f={f} fps={fps} W={W} H={H} />;
      case "reasons": return <GeoDv3.Reasons t={t} f={f} fps={fps} W={W} H={H} />;
      case "chart": return <GeoDv3.Chart t={t} f={f} fps={fps} W={W} H={H} />;
      case "title_card": return <GeoDv3.TitleCard t={t} f={f} fps={fps} W={W} H={H} />;
      case "badge": return <GeoDv3.Badge t={t} f={f} fps={fps} W={W} H={H} />;
      case "flag_char": return <GeoDv3.FlagChar t={t} f={f} fps={fps} W={W} H={H} />;
      case "ui": return <GeoDv3.UiMock t={t} f={f} fps={fps} W={W} H={H} />;
      case "fx": return <GeoDv3.Fx t={t} f={f} fps={fps} W={W} H={H} />;
      case "science": return <GeoDv3.Science t={t} f={f} fps={fps} W={W} H={H} />;
      case "depth": return <GeoDv3.Depth t={t} f={f} fps={fps} W={W} H={H} />;
      case "curved_text": return <GeoDv4.CurvedText t={t} f={f} fps={fps} W={W} H={H} />;
      case "checklist_geo": return <GeoDv4.ChecklistGeo t={t} f={f} fps={fps} W={W} H={H} />;
      case "signpost": return <GeoDv4.Signpost t={t} f={f} fps={fps} W={W} H={H} />;
      case "world_card": return <GeoDv4.WorldCard t={t} f={f} fps={fps} W={W} H={H} />;
      case "explosion": return <GeoDv4.Explosion t={t} f={f} fps={fps} W={W} H={H} />;
      case "page_curl": return <GeoDv4.PageCurl t={t} f={f} fps={fps} W={W} H={H} />;
      case "verse_card":
        return <VerseCard t={t} g={g} fps={fps} W={W} H={H} scene={scene} />;
      default:
        return null;
    }
  };

/** Torn paper note: slides in at an angle; handwritten lines appear one by one, spread over the spoken words. */
const TornNote: React.FC<{ t: TextBlock; g: number; fps: number; W: number; H: number; scene: SceneT }> = ({ t, g, fps, W, H, scene }) => {
  const u = H / 1080;
  const sp = spring({ frame: g, fps, config: { damping: 16, stiffness: 110 } });
  const lines = t.text.split("\n");
  const spokenEnd = scene.words.length ? scene.words[scene.words.length - 1][2] : t.frame + 60;
  const span = Math.max(12, spokenEnd - t.frame);
  const jag = Array.from({ length: 22 }, (_, i) => `${(i / 21) * 100}% ${i % 2 ? 2.5 : 0}%`).join(",");
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H,
      transform: `translate(-50%, -50%) translate(${(1 - sp) * W * 0.45}px, ${(1 - sp) * H * 0.25}px) rotate(${-5 + (1 - sp) * 14}deg)` }}>
      <div style={{ width: W * 0.42, padding: `${56 * u}px ${54 * u}px ${48 * u}px`, background: "#F4F1E8",
        clipPath: `polygon(${jag}, 100% 100%, 0% 100%)`, filter: `drop-shadow(0 ${10 * u}px ${12 * u}px rgba(0,0,0,0.35))`,
        backgroundImage: "radial-gradient(circle at 30% 20%, rgba(255,255,255,0.7), transparent 60%)" }}>
        {lines.map((ln, i) => {
          const at = (i / Math.max(1, lines.length)) * span * 0.8;
          const k = interpolate(g - at, [0, 10], [0, 100], clamp);
          return <div key={i} style={{ fontFamily: HAND_FONT, fontWeight: 700, fontSize: 92 * u, color: "#222", lineHeight: 1.12,
            clipPath: `inset(-10% ${100 - k}% -10% -2%)` }}>{ln}</div>;
        })}
      </div>
    </div>
  );
};

/** Dictionary card on the grid board: 'WORD' in orange quotes, the original word, the transliteration, numbered meanings. */
const DictCard: React.FC<{ t: TextBlock; g: number; fps: number; W: number; H: number }> = ({ t, g, fps, W, H }) => {
  const u = H / 1080;
  const e = entrance("fade_settle", g, fps);
  const defs = t.defs || [];
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: `translate(-50%, -50%) scale(${e.s})`, opacity: e.o,
      filter: e.blur > 0.2 ? `blur(${e.blur * u}px)` : undefined, textAlign: "center" }}>
      <Title text={`'${t.text}'`} size={96} u={u} />
      {t.original ? <div style={{ fontSize: 50 * u, fontWeight: 700, color: "#333", marginTop: 4 * u, fontFamily: "serif", direction: "rtl" }}>{t.original}</div> : null}
      {t.translit ? <div style={{ fontFamily: BODY_FONT, fontSize: 30 * u, color: "#555", fontStyle: "italic" }}>{t.translit}</div> : null}
      <div style={{ marginTop: 18 * u, textAlign: "left", display: "inline-block" }}>
        {defs.map((d, i) => (
          <div key={i} style={{ fontFamily: BODY_FONT, fontWeight: 600, fontSize: 36 * u, color: "#222", lineHeight: 1.45,
            opacity: interpolate(g, [10 + i * 18, 18 + i * 18], [0, 1], clamp) }}>{i + 1}. {d}</div>
        ))}
      </div>
    </div>
  );
};

/** Recap tiles: small framed pictures (earlier shots or props) in a row, labels popping one by one. */
const Tiles: React.FC<{ t: TextBlock; f: number; fps: number; W: number; H: number }> = ({ t, f, fps, W, H }) => {
  const u = H / 1080;
  const items = t.tiles || [];
  const n = Math.max(1, items.length);
  const round = t.shape === "circle";
  const tw = Math.min(W * (round ? 0.2 : 0.26), (W * 0.84) / n - 30 * u), th = round ? tw : tw * 0.72;
  return (
    <div style={{ position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)", display: "flex", gap: 40 * u }}>
      {items.map((it, i) => {
        const g = f - (t.frame + i * 4);
        const s = spring({ frame: g, fps, config: { damping: 14, stiffness: 130 } });
        const lk = interpolate(f - it.frame, [0, 6], [0, 1], clamp);
        return (
          <div key={i} style={{ width: tw, textAlign: "center", opacity: g < 0 ? 0 : 1, transform: `scale(${0.6 + 0.4 * s}) rotate(${(1 - s) * (i % 2 ? 4 : -4)}deg)` }}>
            <div style={{ width: tw, height: th, background: "#ddd", border: `${6 * u}px solid ${round ? "#1A1A1A" : "white"}`, borderRadius: round ? "50%" : 0, boxShadow: `0 ${8 * u}px ${18 * u}px rgba(0,0,0,0.35)`, overflow: "hidden" }}>
              {it.src ? <Img src={staticFile(it.src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : null}
            </div>
            <div style={{ display: "inline-block", marginTop: 14 * u, background: "#101010", color: "white", fontFamily: TITLE_FONT, fontWeight: 900,
              fontSize: 34 * u, padding: `${4 * u}px ${14 * u}px`, borderRadius: 5 * u, opacity: lk, transform: `scale(${0.7 + 0.3 * lk})` }}>
              {it.label.toUpperCase()}</div>
          </div>
        );
      })}
    </div>
  );
};

/** Verse card: reference as a black badge; the verse appears with the voice and the key words are highlighted
 *  by a yellow sweep as they are reached. `x` < 0.4 or > 0.6 places it beside the subject at 55 % width. */
const VerseCard: React.FC<{ t: TextBlock; g: number; fps: number; W: number; H: number; scene: SceneT }> = ({ t, g, fps, W, H, scene }) => {
  const u = H / 1080;
  const s = spring({ frame: g, fps, config: { damping: 15, stiffness: 140 } });
  const words = t.text.split(/\s+/);
  const spoken = scene.words.length ? scene.words[scene.words.length - 1][2] : 60;
  const shown = interpolate(g, [0, Math.max(10, spoken - t.frame)], [0, words.length], clamp);
  const hl = (t.highlight || []).map((x) => x.toLowerCase());
  const marks: boolean[] = words.map(() => false);
  hl.forEach((ph) => {
    const pw = ph.split(/\s+/);
    for (let i = 0; i + pw.length <= words.length; i++) {
      if (pw.every((p, j) => words[i + j].toLowerCase().replace(/[^a-z']/g, "") === p.replace(/[^a-z']/g, ""))) {
        for (let j = 0; j < pw.length; j++) marks[i + j] = true;
      }
    }
  });
  if (t.plain) { // full-screen printed Bible page: underlined reference, text below, no card
    const k = interpolate(g, [0, 12], [0, 1], clamp);
    return (
      <div style={{ position: "absolute", left: W * (t.x ?? 0.5), top: H * 0.47, transform: `translate(-50%, -50%) scale(${0.96 + 0.04 * k})`, opacity: k, textAlign: "center", width: W * 0.56 }}>
        <div style={{ fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 66 * u, color: "#1A1A1A", textDecoration: "underline", textUnderlineOffset: 10 * u }}>{(t.ref || "").toUpperCase()}</div>
        <div style={{ marginTop: 22 * u, fontFamily: BODY_FONT, fontWeight: 600, fontSize: 40 * u, lineHeight: 1.45, color: "#2A2522" }}>
          {words.map((w, i) => <span key={i} style={{ opacity: Math.max(0, Math.min(1, shown - i)), marginRight: 9 * u, display: "inline-block",
            background: marks[i] && shown > i ? "rgba(255,235,59,0.75)" : "transparent" }}>{w}</span>)}
        </div>
      </div>
    );
  }
  const side = t.x < 0.4 || t.x > 0.6;
  const cw = W * (side ? 0.44 : 0.62);
  const fs = (side ? 42 : 54) * u;
  return (
    <div style={{ position: "absolute", left: t.x * W, top: (side ? t.y : 0.52) * H,
      transform: `translate(-50%, -50%) scale(${0.3 + 0.7 * s}) rotate(${(1 - s) * -4}deg)`, opacity: Math.min(1, s * 1.5) }}>
      <div style={{ position: "relative", width: cw, padding: `${74 * u}px ${56 * u}px ${48 * u}px`, borderRadius: 16 * u,
        background: "#F6F3EC", border: `${5 * u}px solid ${INK}`, boxShadow: `0 ${20 * u}px ${44 * u}px rgba(0,0,0,0.4)`,
        backgroundImage: `linear-gradient(rgba(0,0,0,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(0,0,0,0.05) 1px, transparent 1px)`,
        backgroundSize: `${40 * u}px ${40 * u}px` }}>
        <div style={{ position: "absolute", top: -40 * u, left: "50%", transform: "translateX(-50%)", background: "#111",
          color: "white", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: (side ? 50 : 60) * u, padding: `${6 * u}px ${32 * u}px ${8 * u}px`,
          borderRadius: 9 * u, whiteSpace: "nowrap", boxShadow: `0 ${6 * u}px 0 rgba(0,0,0,0.3)` }}>{(t.ref || "").toUpperCase()}</div>
        <div style={{ fontFamily: BODY_FONT, fontWeight: 600, fontSize: fs, lineHeight: 1.42, color: "#231F20", textAlign: "center" }}>
          {words.map((w, i) => {
            const k = Math.max(0, Math.min(1, shown - i));
            const sweep = marks[i] ? Math.max(0, Math.min(1, (shown - i) * 2)) : 0;
            return (
              <span key={i} style={{ display: "inline-block",
                backgroundImage: marks[i] ? "linear-gradient(90deg, rgba(255,235,59,0.85), rgba(255,235,59,0.85))" : undefined,
                backgroundRepeat: "no-repeat", backgroundSize: `${sweep * 100}% 70%`, backgroundPosition: "0 70%",
                borderRadius: 4 * u, padding: marks[i] ? `0 ${4 * u}px` : 0, marginRight: 10 * u }}>{w}</span>
            );
          })}
        </div>
      </div>
    </div>
  );
};

/** Stop header (Ref 2): last stop and next stop as round medallions on poles, joined by a dotted route,
 *  the next stop's number above it. items[0] = last stop, items[1] = next stop. */
const Stops: React.FC<{ t: TextBlock; f: number; fps: number; W: number; H: number }> = ({ t, f, fps, W, H }) => {
  const u = H / 1080;
  const it = t.tiles || [];
  const g = f - t.frame;
  const r = 0.085 * W;
  const pos = [[0.11, 0.22], [0.89, 0.22]];
  const k = interpolate(g, [8, 40], [0, 1], clamp);
  return (
    <AbsoluteFillLike W={W} H={H}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <path d={`M ${pos[0][0] * W + r} ${pos[0][1] * H} Q ${W / 2} ${pos[0][1] * H + 140 * u} ${pos[1][0] * W - r} ${pos[1][1] * H}`}
          fill="none" stroke="#E89A2A" strokeWidth={9 * u} strokeDasharray={`${18 * u} ${14 * u}`} pathLength={undefined}
          style={{ clipPath: `inset(0 ${100 - k * 100}% 0 0)` }} />
      </svg>
      {it.slice(0, 2).map((x, i) => {
        const s = spring({ frame: g - i * 6, fps, config: { damping: 13, stiffness: 120 } });
        return (
          <div key={i} style={{ position: "absolute", left: pos[i][0] * W - r, top: pos[i][1] * H - r, width: r * 2, transform: `scale(${s})`, transformOrigin: "50% 100%" }}>
            <div style={{ width: r * 2, height: r * 2, borderRadius: "50%", overflow: "hidden", border: `${7 * u}px solid #1A1A1A`, background: "#333",
              boxShadow: `0 ${8 * u}px ${14 * u}px rgba(0,0,0,0.35)` }}>
              {x.src ? <Img src={staticFile(x.src)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: i === 0 ? "grayscale(0.6) brightness(0.7)" : "none" }} /> : null}
            </div>
            <div style={{ width: 9 * u, height: H * 0.2, background: "#1A1A1A", margin: "0 auto" }} />
            {i === 1 && t.number != null ? <div style={{ position: "absolute", top: -78 * u, left: 0, width: r * 2, textAlign: "center" }}>
              <Title text={`${t.number}.`} size={70} u={u} /></div> : null}
          </div>
        );
      })}
    </AbsoluteFillLike>
  );
};
const AbsoluteFillLike: React.FC<{ W: number; H: number; children: React.ReactNode }> = ({ W, H, children }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H }}>{children}</div>
);

/** Roadmap (Ref 5 opening): the whole video as numbered round medallions on poles along a winding route,
 *  popping in one after another. Points are placed along a gentle S-curve across the frame. */
const Roadmap: React.FC<{ t: TextBlock; f: number; fps: number; W: number; H: number }> = ({ t, f, fps, W, H }) => {
  const u = H / 1080;
  const it = t.tiles || [];
  const n = Math.max(1, it.length);
  const pts = it.map((_, i) => {
    const k = n === 1 ? 0.5 : i / (n - 1);
    return [0.06 + 0.88 * k, 0.6 + 0.12 * Math.sin(k * Math.PI * 3.2)];
  });
  const r = Math.min(0.045 * W, (0.8 * W) / n / 2.2);
  const g = f - t.frame;
  const lineK = interpolate(g, [0, n * 3 + 10], [0, 1], clamp);
  const d = pts.map((p, i) => `${i ? "L" : "M"} ${p[0] * W} ${p[1] * H + r * 2.4}`).join(" ");
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H }}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <path d={d} fill="none" stroke="#E89A2A" strokeWidth={7 * u} strokeDasharray={`${16 * u} ${12 * u}`}
          style={{ clipPath: `inset(0 ${100 - lineK * 100}% 0 0)` }} />
      </svg>
      {it.map((x, i) => {
        const s = spring({ frame: g - i * 3, fps, config: { damping: 12, stiffness: 140 } });
        const [px, py] = pts[i];
        return (
          <div key={i} style={{ position: "absolute", left: px * W - r, top: py * H - r, width: r * 2, transform: `scale(${s})`, transformOrigin: "50% 100%" }}>
            <div style={{ position: "absolute", top: -r * 0.95, width: r * 2, textAlign: "center", fontFamily: TITLE_FONT, fontWeight: 900,
              fontSize: r * 0.75, color: "#FFB52E", textShadow: `${outline(3 * u)}` }}>{i + 1}</div>
            <div style={{ width: r * 2, height: r * 2, borderRadius: "50%", overflow: "hidden", border: `${5 * u}px solid #1A1A1A`, background: "#333",
              boxShadow: `0 ${6 * u}px ${10 * u}px rgba(0,0,0,0.35)` }}>
              {x.src ? <Img src={staticFile(x.src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : null}
            </div>
            <div style={{ width: 6 * u, height: r * 1.3, background: "#1A1A1A", margin: "0 auto" }} />
          </div>
        );
      })}
    </div>
  );
};
