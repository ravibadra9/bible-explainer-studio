import React from "react";
import { AbsoluteFill } from "remotion";

/** Backgrounds drawn in code, so study scenes need no image: grid board, old Bible page, wooden desk, night sky, glory. */
/** Light and effect layers placed over a scene: x,y = centre (frame fractions), h = size (fraction of height). */
export const FxLayer: React.FC<{ kind: string; f: number; W: number; H: number; x: number; y: number; h: number; color?: string }> = ({ kind, f, W, H, x, y, h, color }) => {
  const u = H / 1080;
  const cx = x * W, cy = y * H, r = Math.max(0.1, h) * H;
  switch (kind) {
    case "spotlight": // cone of light from above onto a point
      return (
        <svg width={W} height={H} style={{ position: "absolute", mixBlendMode: "screen" }}>
          <defs><linearGradient id="sl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFF6D8" stopOpacity="0.75" /><stop offset="1" stopColor="#FFF6D8" stopOpacity="0.08" /></linearGradient></defs>
          <path d={`M ${cx - r * 0.12} 0 L ${cx + r * 0.12} 0 L ${cx + r * 0.55} ${cy} L ${cx - r * 0.55} ${cy} Z`} fill="url(#sl)" style={{ filter: `blur(${10 * u}px)` }} />
          <ellipse cx={cx} cy={cy} rx={r * 0.55} ry={r * 0.08} fill="#FFF6D8" opacity={0.35} style={{ filter: `blur(${14 * u}px)` }} />
        </svg>
      );
    case "burst": { // radial light burst around a point (the Spirit / a revelation), thick rays slowly turning
      const rot = f * 0.6;
      return (
        <AbsoluteFill style={{ mixBlendMode: "screen" }}>
          <AbsoluteFill style={{ background: `repeating-conic-gradient(from ${rot}deg at ${x * 100}% ${y * 100}%, rgba(255,250,235,0.85) 0deg 5deg, rgba(255,250,235,0) 5deg 30deg)`,
            maskImage: `radial-gradient(circle at ${x * 100}% ${y * 100}%, black ${r * 0.15}px, transparent ${r}px)`,
            WebkitMaskImage: `radial-gradient(circle at ${x * 100}% ${y * 100}%, black ${r * 0.15}px, transparent ${r}px)`, filter: `blur(${4 * u}px)` }} />
          <div style={{ position: "absolute", left: cx - r * 0.35, top: cy - r * 0.35, width: r * 0.7, height: r * 0.7, borderRadius: "50%",
            background: "radial-gradient(circle, rgba(255,255,255,0.95), rgba(255,255,255,0) 70%)" }} />
        </AbsoluteFill>
      );
    }
    case "stars":
      return (
        <AbsoluteFill>
          {Array.from({ length: 90 }, (_, i) => <div key={i} style={{ position: "absolute", left: ((i * 211) % 997) / 997 * W, top: ((i * 389) % 983) / 983 * H,
            width: (1 + (i % 3)) * u * 2, height: (1 + (i % 3)) * u * 2, borderRadius: "50%", background: "white",
            opacity: 0.3 + 0.6 * Math.abs(Math.sin((f + i * 13) / 22)) }} />)}
        </AbsoluteFill>
      );
    case "dawn": { // storm kit (signature 6): the sky warms from storm-dark to sunrise over ~3 s, sun glow rising at the horizon
      const k = Math.min(1, f / 90);
      return (
        <AbsoluteFill style={{ mixBlendMode: "screen", pointerEvents: "none" }}>
          <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(255,170,90,${0.05 + 0.25 * k}) 0%, rgba(255,214,150,${0.1 + 0.35 * k}) 60%, rgba(255,240,200,${0.15 + 0.45 * k}) 100%)` }} />
          <div style={{ position: "absolute", left: cx - r, top: cy - r * (0.2 + 0.6 * k), width: r * 2, height: r * 2, borderRadius: "50%",
            background: "radial-gradient(circle, rgba(255,246,216,0.95) 0%, rgba(255,200,120,0.5) 35%, rgba(255,200,120,0) 70%)", opacity: k }} />
        </AbsoluteFill>
      );
    }
    case "rays": // god rays fanning down from the top
      return (
        <AbsoluteFill style={{ mixBlendMode: "screen", opacity: 0.55 + 0.1 * Math.sin(f / 40),
          background: `repeating-conic-gradient(from ${170 + Math.sin(f / 90) * 3}deg at ${x * 100}% -10%, rgba(255,246,216,0.55) 0deg 3deg, rgba(255,246,216,0) 3deg 9deg)`,
          maskImage: "linear-gradient(180deg, black 0%, transparent 85%)", WebkitMaskImage: "linear-gradient(180deg, black 0%, transparent 85%)",
          filter: `blur(${6 * u}px)` }} />
      );
    case "halo": // warm glow behind a character
      return <div style={{ position: "absolute", left: cx - r, top: cy - r, width: r * 2, height: r * 2, borderRadius: "50%",
        background: color === "red" ? "radial-gradient(circle, rgba(255,60,40,0.95) 0%, rgba(220,20,10,0.6) 35%, rgba(200,0,0,0) 70%)"
          : "radial-gradient(circle, rgba(255,240,200,0.95) 0%, rgba(255,215,140,0.55) 35%, rgba(255,200,120,0) 70%)",
        transform: `scale(${1 + 0.04 * Math.sin(f / 20)})`, mixBlendMode: "screen" }} />;
    case "portal": { // fiery glowing ring
      const s = 1 + 0.03 * Math.sin(f / 6);
      return (
        <div style={{ position: "absolute", left: cx - r * 0.42, top: cy - r * 0.5, width: r * 0.84, height: r, borderRadius: "50%",
          transform: `scale(${s}) rotate(${Math.sin(f / 30) * 3}deg)`,
          background: "radial-gradient(ellipse at center, rgba(120,20,0,0.9) 0%, rgba(200,50,10,0.85) 45%, rgba(255,140,30,0.95) 62%, rgba(255,200,80,0.0) 75%)",
          boxShadow: `0 0 ${40 * u}px ${12 * u}px rgba(255,120,20,0.8), inset 0 0 ${60 * u}px rgba(255,180,60,0.9)` }} />
      );
    }
    case "waves_back":
    case "waves_front":
    case "sea": { // layered cartoon waves that scroll sideways and bob (Ref 5 sea): back = behind the boat, front = covers its hull
      const storm = color === "storm";
      const bands = kind === "waves_front" ? [0.9, 1.0] : kind === "waves_back" ? [0.62, 0.72, 0.8] : [0.62, 0.72, 0.8, 0.9, 1.0];
      const top = y || 0.6; // where the sea starts (fraction of height)
      const pal = storm ? ["#24495A", "#2D5A6E", "#36687D", "#3F7389", "#4C8096"] : ["#3E7FA8", "#4A8DB6", "#5A9CC4", "#68AAD0", "#7DB9DC"];
      return (
        <svg width={W} height={H} style={{ position: "absolute" }}>
          {bands.map((d, i) => {
            const yb = H * (top + (1 - top) * ((d - 0.6) / 0.4) * 0.9);
            const amp = H * (storm ? 0.035 : 0.018) * (0.6 + d * 0.6), wl = W * (0.16 + 0.08 * (1 - d));
            const speed = (storm ? 2.4 : 1.1) * (0.5 + d) * (i % 2 ? -1 : 1); // alternate directions, nearer = faster
            const off = ((f * speed) % wl + wl) % wl, bob = Math.sin(f / (storm ? 9 : 22) + i) * amp * 0.35;
            let p = `M ${-wl + off} ${H}`;
            for (let x = -wl + off; x <= W + wl; x += wl / 2) {
              const c = (Math.round((x - off) / (wl / 2)) % 2) ? 1 : -1;
              p += ` Q ${x + wl / 4} ${yb + bob + c * amp} ${x + wl / 2} ${yb + bob}`;
            }
            p += ` L ${W + wl} ${H} Z`;
            const ci = Math.min(pal.length - 1, Math.round(((d - 0.6) / 0.4) * (pal.length - 1)));
            return <g key={i}><path d={p} fill={pal[ci]} stroke="#16323F" strokeWidth={4 * u} />
              <path d={p} fill="none" stroke="rgba(255,255,255,0.35)" strokeWidth={3 * u} transform={`translate(0 ${7 * u})`} /></g>;
          })}
        </svg>
      );
    }
    case "clouds": { // soft cartoon clouds drifting sideways, two speeds
      return (
        <AbsoluteFill>
          {Array.from({ length: 6 }, (_, i) => {
            const sp = (0.25 + (i % 3) * 0.15) * u, w0 = W * (0.18 + (i % 3) * 0.06);
            const x = ((W * (i * 0.21) + f * sp * (i % 2 ? 1 : 0.7)) % (W + w0)) - w0;
            // always in the sky (2026-12-05: a plan put feet_y 0.5 and white ovals covered the ground and the figures)
            const yy = H * (Math.min(0.22, y || 0.1) + (i % 3) * 0.05);
            const dark = color === "storm" || color === "night";
            return <div key={i} style={{ position: "absolute", left: x, top: yy, width: w0, height: w0 * 0.32, opacity: (dark ? 0.55 : 0.6) - (i % 3) * 0.12,
              filter: `blur(${(3 + (i % 3) * 2) * u}px)` }}>
              {[0, 0.22, 0.48, 0.7].map((cx, j) => <div key={j} style={{ position: "absolute", left: `${cx * 100}%`, bottom: 0, width: `${30 + (j % 2) * 14}%`,
                height: `${70 + (j % 2) * 30}%`, borderRadius: "50%", background: dark ? "#4A5560" : "#FFFFFF" }} />)}
            </div>;
          })}
        </AbsoluteFill>
      );
    }
    case "rain": {
      return (
        <svg width={W} height={H} style={{ position: "absolute", opacity: 0.55 }}>
          {Array.from({ length: 140 }, (_, i) => {
            const x0 = ((i * 137.5) % W), sp = 28 + (i % 7) * 4, len = 26 + (i % 5) * 8;
            const yy = ((i * 61 + f * sp) % (H + 100)) - 100;
            return <line key={i} x1={x0 - yy * 0.18} y1={yy} x2={x0 - (yy + len) * 0.18} y2={yy + len} stroke="#D6E6F0" strokeWidth={2 * u} />;
          })}
        </svg>
      );
    }
    case "lightning": { // a white flash every ~3 s with a bolt
      const ph = f % 95, on = ph < 5;
      return on ? <AbsoluteFill style={{ background: `rgba(255,255,255,${(5 - ph) * 0.12})` }}>
        <svg width={W} height={H}><path d={`M ${W * (x || 0.7)} 0 L ${W * ((x || 0.7) - 0.03)} ${H * 0.18} L ${W * ((x || 0.7) + 0.01)} ${H * 0.2} L ${W * ((x || 0.7) - 0.04)} ${H * 0.42}`}
          fill="none" stroke="white" strokeWidth={8 * u} strokeLinejoin="round" /></svg></AbsoluteFill> : null;
    }
    case "ripples": { // rings spreading on water around a point
      return (
        <svg width={W} height={H} style={{ position: "absolute" }}>
          {[0, 1, 2].map((i) => {
            const k = ((f + i * 20) % 60) / 60;
            return <ellipse key={i} cx={x * W} cy={y * H} rx={W * (0.04 + k * 0.12)} ry={H * (0.01 + k * 0.03)} fill="none"
              stroke="white" strokeWidth={3 * u} opacity={(1 - k) * 0.7} />;
          })}
        </svg>
      );
    }
    case "endscreen": { // two video slots + subscribe circle (the reference's last ~20 s)
      const box: React.CSSProperties = { position: "absolute", border: `${5 * u}px solid rgba(255,255,255,0.9)`, borderRadius: 20 * u,
        boxShadow: `0 ${8 * u}px ${30 * u}px rgba(0,0,0,0.35)` };
      const lab: React.CSSProperties = { position: "absolute", color: "white", fontFamily: "sans-serif", fontWeight: 800, fontSize: 44 * u,
        textShadow: "0 3px 6px rgba(0,0,0,0.6)", textAlign: "center", width: 520 * u };
      return (
        <AbsoluteFill>
          <div style={{ ...box, left: 0.12 * W, top: 0.36 * H, width: 0.32 * W, height: 0.18 * W }} />
          <div style={{ ...lab, left: 0.12 * W + (0.32 * W - 520 * u) / 2, top: 0.36 * H - 70 * u }}>Continue the Journey</div>
          <div style={{ ...box, left: 0.64 * W, top: 0.38 * H, width: 0.16 * W, height: 0.16 * W, borderRadius: "50%" }} />
          <div style={{ ...lab, left: 0.72 * W - 260 * u, top: 0.38 * H - 70 * u }}>Subscribe</div>
        </AbsoluteFill>
      );
    }
    default:
      return null;
  }
};

export const Builtin: React.FC<{ kind: string; f: number; W: number; H: number }> = ({ kind, f, W, H }) => {
  const u = H / 1080;
  switch (kind) {
    case "grid":
      return (
        <AbsoluteFill style={{ background: "#EEEDE9",
          backgroundImage: `linear-gradient(rgba(0,0,0,0.075) ${1.5 * u}px, transparent ${1.5 * u}px), linear-gradient(90deg, rgba(0,0,0,0.075) ${1.5 * u}px, transparent ${1.5 * u}px)`,
          backgroundSize: `${46 * u}px ${46 * u}px` }}>
          <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, rgba(255,255,255,0.65), rgba(255,255,255,0) 60%)" }} />
        </AbsoluteFill>
      );
    case "bible_page": {
      // rows of faint grey "print" lines in two columns, like a printed Bible page behind the verse
      const rows = Array.from({ length: 34 }, (_, i) => i);
      return (
        <AbsoluteFill style={{ background: "linear-gradient(180deg, #E4E0D8, #D3CEC4)" }}>
          {[0.08, 0.53].map((x0, c) => rows.map((r) => (
            <div key={`${c}-${r}`} style={{ position: "absolute", left: (x0 + (r % 5 === 0 ? 0.02 : 0)) * W, top: (0.06 + r * 0.026) * H,
              width: (0.39 - (r % 7 === 3 ? 0.12 : 0) - (r % 5 === 0 ? 0.02 : 0)) * W, height: 6 * u, borderRadius: 3 * u,
              background: "rgba(60,55,50,0.22)", filter: `blur(${1.2 * u}px)` }} />
          )))}
          <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 50%, rgba(255,255,255,0.35), rgba(0,0,0,0.18) 85%)" }} />
        </AbsoluteFill>
      );
    }
    case "desk":
      return (
        <AbsoluteFill style={{ background: "#5A3A22",
          backgroundImage: `repeating-linear-gradient(90deg, rgba(0,0,0,0.0) 0, rgba(0,0,0,0.0) ${90 * u}px, rgba(0,0,0,0.12) ${92 * u}px, rgba(0,0,0,0.0) ${94 * u}px), repeating-linear-gradient(0deg, rgba(255,255,255,0.03) 0, rgba(255,255,255,0.03) ${3 * u}px, transparent ${3 * u}px, transparent ${9 * u}px)` }}>
          <AbsoluteFill style={{ background: "radial-gradient(circle at 45% 35%, rgba(255,210,150,0.35), rgba(0,0,0,0.45) 80%)" }} />
        </AbsoluteFill>
      );
    case "library": { // book stacks and shelves for word studies (Ref 2)
      const book = (x: number, y: number, w: number, h: number, c: string, k: number) => (
        <div key={k} style={{ position: "absolute", left: x * W, top: y * H, width: w * W, height: h * H, background: c,
          border: `${4 * u}px solid #1A1A1A`, borderRadius: 6 * u, boxShadow: `inset 0 -${6 * u}px 0 rgba(0,0,0,0.15)` }} />);
      const shelf = Array.from({ length: 4 }, (_, r) => Array.from({ length: 26 }, (_, c) => (
        <div key={`${r}-${c}`} style={{ position: "absolute", left: (0.02 + c * 0.037) * W, top: (0.06 + r * 0.2) * H, width: 0.03 * W,
          height: (0.15 - (c % 3) * 0.02) * H, marginTop: ((c % 3) * 0.02) * H, background: ["#7A3B2A", "#3F5A3A", "#8C6A2A", "#4A3A6A", "#6A2A2A"][(c + r) % 5],
          borderLeft: `${2 * u}px solid rgba(0,0,0,0.35)` }} />)));
      return (
        <AbsoluteFill style={{ background: "#5B3A22" }}>
          {shelf}
          {Array.from({ length: 4 }, (_, r) => <div key={r} style={{ position: "absolute", left: 0, width: W, top: (0.21 + r * 0.2) * H, height: 14 * u, background: "#3A2414" }} />)}
          {Array.from({ length: 7 }, (_, i) => book(0.02 + (i % 2) * 0.02, 0.62 + i * 0.055, 0.3, 0.05, i % 2 ? "#E8E2D6" : "#CFC8BA", i))}
          {Array.from({ length: 5 }, (_, i) => book(0.68 + (i % 2) * 0.015, 0.68 + i * 0.06, 0.28, 0.055, i % 2 ? "#DCD5C8" : "#EFE9DD", 10 + i))}
          <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 30%, rgba(0,0,0,0.45) 90%)" }} />
        </AbsoluteFill>
      );
    }
    case "speedlines": {
      // the reference's "travel" / time-jump background: cyan radial speed lines rushing out from the centre
      return (
        <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 50%, #FFFFFF 0%, #DFF7FB 18%, #7FD6E6 60%, #3BB3CB 100%)" }}>
          <AbsoluteFill style={{ background: `repeating-conic-gradient(from ${f * 3}deg at 50% 50%, rgba(255,255,255,0.75) 0deg 1.2deg, rgba(255,255,255,0) 1.2deg 7deg)`,
            maskImage: "radial-gradient(circle at 50% 50%, transparent 12%, black 40%)", WebkitMaskImage: "radial-gradient(circle at 50% 50%, transparent 12%, black 40%)" }} />
        </AbsoluteFill>
      );
    }
    case "night":
      return <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 30%, #23305A, #0B1020 70%)" }} />;
    case "glory":
      return (
        <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #FFFBEA, #F3DFA6 45%, #B89A55 100%)" }}>
          <AbsoluteFill style={{ background: `repeating-conic-gradient(from 0deg at 50% 40%, rgba(255,255,255,0.22) 0deg 6deg, rgba(255,255,255,0) 6deg 18deg)` }} />
        </AbsoluteFill>
      );
    default:
      return <AbsoluteFill style={{ background: "#333" }} />;
  }
};
