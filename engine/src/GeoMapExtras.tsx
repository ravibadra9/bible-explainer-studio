/**
 * Map devices drawn in screen space on top of MapLibre (2026-12-05, GeoGlobeTales device lock V2, batch 3).
 *  layer "under": L02 isolation veil, D07 spread fill, D05 lifted slab, D03 hatch, D02 neon edge
 *  layer "over":  D17 radius circle, D18 exclusion zone, D30 rings, D31 crosshair, D12 latitude / meridian lines, D10 dot swarm
 */
import React from "react";
import { Easing, spring } from "remotion";
import { interpolate } from "./safe";
import type { MapHighlight, MapSpec } from "./types";
import { TITLE_FONT } from "./fonts";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export type Mask = { id: string; d: string; box: [number, number, number, number]; op: number; start: number; h: MapHighlight };
type Props = {
  layer: "under" | "over"; spec: MapSpec; masks: Mask[]; f: number; fps: number; W: number; H: number; u: number;
  project: (lng: number, lat: number) => [number, number] | null;
};

const label = (x: number, y: number, txt: string, col: string, u: number, k = 1, size = 34) => (
  <g transform={`translate(${x},${y}) scale(${k})`}>
    <text textAnchor="middle" dominantBaseline="central" fontFamily={TITLE_FONT} fontWeight={900} fontSize={size * u}
      fill="#FFFFFF" stroke="rgba(0,0,0,0.8)" strokeWidth={7 * u} paintOrder="stroke">{txt}</text>
    <text textAnchor="middle" dominantBaseline="central" fontFamily={TITLE_FONT} fontWeight={900} fontSize={size * u} fill={col === "#FFFFFF" ? "#FFFFFF" : "#FFFFFF"}>{txt}</text>
  </g>
);

export const MapExtras: React.FC<Props> = ({ layer, spec, masks, f, fps, W, H, u, project }) => {
  if (layer === "under") {
    const iso = masks.filter((m) => m.h.isolate);
    return (
      <g>
        <defs>
          {masks.map((m) => <clipPath key={`xc_${m.id}`} id={`xc_${m.id}`}><path d={m.d} /></clipPath>)}
          <pattern id="hatchP" width={22 * u} height={22 * u} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <rect width={9 * u} height={22 * u} fill="rgba(255,255,255,0.55)" />
          </pattern>
          {masks.filter((m) => m.h.lift).map((m) => (
            <filter key={`lf_${m.id}`} id={`lf_${m.id}`} x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur stdDeviation={14 * u} /></filter>
          ))}
        </defs>
        {/* L02 isolation: dark veil with a hole */}
        {iso.length ? (() => {
          const k = Math.max(...iso.map((m) => interpolate(f - m.start, [0, 10], [0, 1], clamp)));
          const dim = typeof iso[0].h.isolate === "number" ? (iso[0].h.isolate as number) : 0.82;
          return (
            <g>
              <defs>
                <mask id="isoMask" maskUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}>
                  <rect x={0} y={0} width={W} height={H} fill="#FFFFFF" />
                  {iso.map((m) => <path key={m.id} d={m.d} fill="#000000" />)}
                </mask>
              </defs>
              <rect x={0} y={0} width={W} height={H} fill="rgb(3,7,14)" opacity={dim * k} mask="url(#isoMask)" />
              {/* vignette */}
              <rect width={W} height={H} fill="url(#isoVig)" opacity={k} />
              <defs><radialGradient id="isoVig" cx="50%" cy="45%" r="70%"><stop offset="60%" stopColor="#000" stopOpacity="0" /><stop offset="100%" stopColor="#000" stopOpacity="0.7" /></radialGradient></defs>
            </g>
          );
        })() : null}
        {masks.map((m) => {
          const h = m.h;
          const g = f - m.start;
          const col = h.color || "#EF9D17";
          const edge = h.outline || "#FFD166";
          const els: React.ReactNode[] = [];
          if (h.spread) {
            const c = project(h.spread.from[0], h.spread.from[1]);
            if (c) {
              const far = Math.hypot(Math.max(Math.abs(c[0] - m.box[0]), Math.abs(c[0] - m.box[0] - m.box[2])), Math.max(Math.abs(c[1] - m.box[1]), Math.abs(c[1] - m.box[1] - m.box[3])));
              const r = far * interpolate(g, [0, h.spread.dur ?? Math.round(fps * 1.6)], [0, 1.05], { ...clamp, easing: Easing.inOut(Easing.cubic) });
              els.push(
                <g key="sp" clipPath={`url(#xc_${m.id})`}>
                  <circle cx={c[0]} cy={c[1]} r={r} fill={col} opacity={h.opacity ?? 0.8} />
                  <circle cx={c[0]} cy={c[1]} r={r} fill="none" stroke={edge} strokeWidth={10 * u} opacity={0.8} style={{ filter: `blur(${4 * u}px)` }} />
                </g>,
              );
            }
          }
          if (h.lift) {
            const lk = spring({ frame: g, fps, config: { damping: 14, stiffness: 120 } });
            const dy = -26 * u * lk;
            els.push(
              <g key="lift">
                <path d={m.d} fill="rgba(0,0,0,0.45)" filter={`url(#lf_${m.id})`} transform={`translate(${6 * u * lk},${12 * u * lk})`} />
                <g transform={`translate(0,${dy})`}>
                  <path d={m.d} fill={col} opacity={(h.opacity ?? 0.92) * Math.min(1, lk * 2)} />
                  <path d={m.d} fill="none" stroke="#FFFFFF" strokeWidth={4 * u} strokeLinejoin="round" />
                  <path d={m.d} fill="none" stroke={edge} strokeWidth={14 * u} opacity={0.35} style={{ filter: `blur(${6 * u}px)` }} />
                </g>
              </g>,
            );
          }
          if (h.hatch) {
            els.push(<rect key="hatch" x={m.box[0]} y={m.box[1]} width={m.box[2]} height={m.box[3]} fill="url(#hatchP)" clipPath={`url(#xc_${m.id})`}
              opacity={interpolate(g, [0, 10], [0, 1], clamp) * (typeof h.hatch === "string" ? 1 : 0.85)} />);
          }
          if (h.neon || h.isolate) {
            const pulse = 0.75 + 0.25 * Math.sin((g / fps) * Math.PI * 2 * 0.8);
            const w = (h.neon ?? 1) * 1;
            els.push(
              <g key="neon" opacity={interpolate(g, [0, 8], [0, 1], clamp)}>
                <path d={m.d} fill="none" stroke={edge} strokeWidth={22 * u * w} opacity={0.35 * pulse} style={{ filter: `blur(${10 * u}px)` }} />
                <path d={m.d} fill="none" stroke={edge} strokeWidth={7 * u * w} opacity={0.9} style={{ filter: `blur(${2 * u}px)` }} />
                <path d={m.d} fill="none" stroke="#FFFFFF" strokeWidth={2.2 * u} />
              </g>,
            );
          }
          return <g key={`x_${m.id}`}>{els}</g>;
        })}
      </g>
    );
  }

  // ---------------- over
  const pxPerKm = (lng: number, lat: number) => {
    const a = project(lng, lat);
    const b = project(lng + 1 / (111.32 * Math.max(0.05, Math.cos((lat * Math.PI) / 180))), lat);
    return a && b ? Math.hypot(b[0] - a[0], b[1] - a[1]) : 0;
  };
  const tz = spec.timezones;
  const tzEl = tz && f >= (tz.frame ?? 0) ? (() => {
    const g = f - (tz.frame ?? 0);
    const bands: React.ReactNode[] = [];
    for (let z = -12; z < 12; z++) {
      const k = interpolate(g - (z + 12) * 0.8, [0, 8], [0, 1], clamp);
      if (k <= 0) continue;
      const l0 = z * 15 - 7.5, l1 = l0 + 15;
      const a = project(l0, 78), b = project(l1, 78), c = project(l1, -60), d = project(l0, -60);
      if (!a || !b || !c || !d) continue;
      const hiOn = (tz.highlight || []).includes(z);
      const hue = Math.round(((z + 12) / 24) * 330);
      bands.push(
        <g key={z} opacity={k}>
          <polygon points={`${a[0]},${a[1]} ${b[0]},${b[1]} ${c[0]},${c[1]} ${d[0]},${d[1]}`} fill={hiOn ? "rgba(120,255,140,0.45)" : `hsla(${hue},80%,60%,${z % 2 ? 0.16 : 0.28})`}
            stroke="rgba(255,255,255,0.65)" strokeWidth={1.5 * u} />
          <text x={(a[0] + b[0]) / 2} y={Math.max(H * 0.06, Math.min(a[1], b[1]) + 36 * u)} textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={900}
            fontSize={32 * u} fill={hiOn ? "#B6FFB9" : "#FFD43B"} stroke="rgba(0,0,0,0.7)" strokeWidth={4 * u} paintOrder="stroke">{z > 0 ? `+${z}` : z}</text>
        </g>,
      );
    }
    return <g>{bands}</g>;
  })() : null;
  const ch = spec.choropleth;
  const legend = ch?.legend && f >= (ch.frame ?? 0) ? (
    <g transform={`translate(${W * 0.08},${H * 0.62})`} opacity={interpolate(f - (ch.frame ?? 0), [6, 14], [0, 1], clamp)}>
      <defs><linearGradient id="chLg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stopColor={ch.lo || "#FFE7A3"} /><stop offset="1" stopColor={ch.hi || "#C1121F"} /></linearGradient></defs>
      <rect width={26 * u} height={220 * u} fill="url(#chLg)" stroke="#FFFFFF" strokeWidth={2 * u} />
      <text x={0} y={-16 * u} fontFamily={TITLE_FONT} fontWeight={900} fontSize={26 * u} fill="#FFFFFF" stroke="rgba(0,0,0,0.7)" strokeWidth={4 * u} paintOrder="stroke">{ch.legend}</text>
      <text x={36 * u} y={14 * u} fontFamily={TITLE_FONT} fontWeight={800} fontSize={22 * u} fill="#FFFFFF">{Math.max(...Object.values(ch.values)).toLocaleString("en-US")}</text>
      <text x={36 * u} y={220 * u} fontFamily={TITLE_FONT} fontWeight={800} fontSize={22 * u} fill="#FFFFFF">{Math.min(...Object.values(ch.values)).toLocaleString("en-US")}</text>
    </g>
  ) : null;
  const hav = (a: [number, number], b: [number, number]) => {
    const R = 6371, r = Math.PI / 180, dLa = (b[1] - a[1]) * r, dLo = (b[0] - a[0]) * r;
    const q = Math.sin(dLa / 2) ** 2 + Math.cos(a[1] * r) * Math.cos(b[1] * r) * Math.sin(dLo / 2) ** 2;
    return 2 * R * Math.asin(Math.sqrt(q));
  };
  const shapesEl = (spec.shapes || []).map((sh, i) => {
    const st = sh.frame ?? 0;
    if (f < st || (sh.exitFrame != null && f >= sh.exitFrame)) return null;
    const pts = sh.points.map(([a, b]) => project(a, b)).filter(Boolean) as [number, number][];
    if (pts.length < 3) return null;
    const k = interpolate(f - st, [0, 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
    const cx = pts.reduce((a, p) => a + p[0], 0) / pts.length, cy = pts.reduce((a, p) => a + p[1], 0) / pts.length;
    const d = `M${pts.map((p) => `${(cx + (p[0] - cx) * (0.6 + 0.4 * k)).toFixed(1)},${(cy + (p[1] - cy) * (0.6 + 0.4 * k)).toFixed(1)}`).join(" L")} Z`;
    const col = sh.color || "#3FE0FF", edge = sh.edge || "#FFFFFF";
    return (
      <g key={`sh${i}`} opacity={k}>
        {sh.glow !== false ? <path d={d} fill="none" stroke={col} strokeWidth={22 * u} opacity={0.45} style={{ filter: `blur(${10 * u}px)` }} /> : null}
        <path d={d} fill={col} fillOpacity={sh.opacity ?? 0.55} stroke={edge} strokeWidth={4 * u} strokeLinejoin="round" />
        {sh.fog ? (
          <g clipPath={`url(#shc${i})`}>
            <defs><clipPath id={`shc${i}`}><path d={d} /></clipPath><filter id={`shf${i}`}><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves={3} seed={i + 3} />
              <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.9 -0.25" /><feOffset dx={(f * 0.6) % 200} /></filter></defs>
            <rect x={cx - W} y={cy - H} width={W * 2} height={H * 2} filter={`url(#shf${i})`} />
          </g>
        ) : null}
        {sh.label ? label(cx, cy, sh.label, col, u, k, 40) : null}
      </g>
    );
  });
  const gr = spec.grid;
  const gridEl = gr && f >= (gr.frame ?? 0) ? (() => {
    const [w0, s0, e0, n0] = gr.bbox;
    const step = gr.step ?? (e0 - w0) / 14;
    const ang = ((gr.angle ?? 0) * Math.PI) / 180;
    const cxl = (w0 + e0) / 2, cyl = (s0 + n0) / 2;
    const rot = (x: number, y: number): [number, number] => [cxl + (x - cxl) * Math.cos(ang) - (y - cyl) * Math.sin(ang), cyl + (x - cxl) * Math.sin(ang) + (y - cyl) * Math.cos(ang)];
    const segs: [[number, number], [number, number]][] = [];
    for (let x = w0; x <= e0 + 1e-9; x += step) segs.push([rot(x, s0), rot(x, n0)]);
    for (let y = s0; y <= n0 + 1e-9; y += step * 0.45) segs.push([rot(w0, y), rot(e0, y)]);
    const dur = gr.dur ?? Math.round(fps * 1.6);
    const col = gr.color || "#3FC8FF";
    return (
      <g>
        {segs.map((sg, i) => {
          const k = interpolate(f - (gr.frame ?? 0) - (i / segs.length) * dur, [0, 8], [0, 1], clamp);
          if (k <= 0) return null;
          const a = project(sg[0][0], sg[0][1]), b = project(sg[1][0], sg[1][1]);
          if (!a || !b) return null;
          return (
            <g key={i}>
              <line x1={a[0]} y1={a[1]} x2={a[0] + (b[0] - a[0]) * k} y2={a[1] + (b[1] - a[1]) * k} stroke={col} strokeWidth={8 * u} opacity={0.35} style={{ filter: `blur(${3 * u}px)` }} />
              <line x1={a[0]} y1={a[1]} x2={a[0] + (b[0] - a[0]) * k} y2={a[1] + (b[1] - a[1]) * k} stroke="#E8FBFF" strokeWidth={2.5 * u} />
            </g>
          );
        })}
      </g>
    );
  })() : null;
  const tri = spec.triangulate;
  const triEl = tri && f >= (tri.frame ?? 0) ? (() => {
    const a = project(tri.from[0], tri.from[1]);
    if (!a) return null;
    const col = tri.color || "#FFFFFF";
    return (
      <g>
        {tri.to.map((t3, i) => {
          const k = interpolate(f - (tri.frame ?? 0) - i * 8, [0, 12], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          if (k <= 0) return null;
          const b = project(t3[0], t3[1]);
          if (!b) return null;
          const km = hav(tri.from, [t3[0], t3[1]]);
          const txt = tri.unit === "mi" ? `${Math.round(km * 0.621).toLocaleString("en-US")} mi` : tri.unit === "both" ? `${Math.round(km).toLocaleString("en-US")} km (${Math.round(km * 0.621).toLocaleString("en-US")} mi)` : `${Math.round(km).toLocaleString("en-US")} km`;
          const x2 = a[0] + (b[0] - a[0]) * k, y2 = a[1] + (b[1] - a[1]) * k;
          const ang = (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;
          const flip = ang > 90 || ang < -90;
          return (
            <g key={i}>
              <line x1={a[0]} y1={a[1]} x2={x2} y2={y2} stroke="rgba(0,0,0,0.5)" strokeWidth={7 * u} />
              <line x1={a[0]} y1={a[1]} x2={x2} y2={y2} stroke={col} strokeWidth={3.5 * u} />
              <circle cx={x2} cy={y2} r={8 * u} fill={col} />
              {k > 0.95 ? (
                <g>
                  <g transform={`translate(${(a[0] + b[0]) / 2},${(a[1] + b[1]) / 2}) rotate(${flip ? ang + 180 : ang})`}>
                    <text y={-14 * u} textAnchor="middle" fontFamily={TITLE_FONT} fontWeight={900} fontSize={26 * u} fill="#FFFFFF" stroke="rgba(0,0,0,0.8)" strokeWidth={5 * u} paintOrder="stroke">{txt}</text>
                  </g>
                  {t3[2] ? label(b[0], b[1] - 30 * u, t3[2], col, u, 1, 26) : null}
                </g>
              ) : null}
            </g>
          );
        })}
        <circle cx={a[0]} cy={a[1]} r={12 * u} fill="#E8262B" stroke="#FFFFFF" strokeWidth={3 * u} />
      </g>
    );
  })() : null;
  const forceEl = (spec.forces || []).map((fo, i) => {
    const st = fo.frame ?? 0;
    if (f < st) return null;
    const p = project(fo.at[0], fo.at[1]);
    if (!p) return null;
    const dirs = fo.dirs || [0, 90, 180, 270];
    const R = Math.min(W, H) * 0.36;
    return (
      <g key={`fo${i}`}>
        {dirs.map((deg, j) => {
          const k = interpolate(f - st - j * 4, [0, 14], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          if (k <= 0) return null;
          const a = ((deg - 90) * Math.PI) / 180;
          const col = fo.colors?.[j % (fo.colors?.length || 1)] || ["#3FE0FF", "#FF5FA2", "#FFD43B", "#B26BFF"][j % 4];
          const far = R * (fo.out ? 0.35 + 0.65 * k : 1.0), near = R * (fo.out ? 0.25 : 1 - 0.65 * k);
          const x0 = p[0] + Math.cos(a) * far, y0 = p[1] + Math.sin(a) * far, x1 = p[0] + Math.cos(a) * near, y1 = p[1] + Math.sin(a) * near;
          const [tx, ty, bx, by] = fo.out ? [x0, y0, x1, y1] : [x1, y1, x0, y0];
          const ang = Math.atan2(ty - by, tx - bx), w = 30 * u;
          const pts = [[tx, ty], [tx - 2.2 * w * Math.cos(ang) + w * 1.4 * Math.sin(ang), ty - 2.2 * w * Math.sin(ang) - w * 1.4 * Math.cos(ang)],
            [tx - 2.2 * w * Math.cos(ang) + w * 0.6 * Math.sin(ang), ty - 2.2 * w * Math.sin(ang) - w * 0.6 * Math.cos(ang)],
            [bx + w * 0.6 * Math.sin(ang), by - w * 0.6 * Math.cos(ang)], [bx - w * 0.6 * Math.sin(ang), by + w * 0.6 * Math.cos(ang)],
            [tx - 2.2 * w * Math.cos(ang) - w * 0.6 * Math.sin(ang), ty - 2.2 * w * Math.sin(ang) + w * 0.6 * Math.cos(ang)],
            [tx - 2.2 * w * Math.cos(ang) - w * 1.4 * Math.sin(ang), ty - 2.2 * w * Math.sin(ang) + w * 1.4 * Math.cos(ang)]];
          return (
            <g key={j} opacity={Math.min(1, k * 1.6)}>
              <polygon points={pts.map((q) => q.join(",")).join(" ")} fill={col} stroke="#FFFFFF" strokeWidth={3 * u} style={{ filter: `drop-shadow(0 0 ${10 * u}px ${col})` }} />
              {fo.labels?.[j] ? label(bx, by + (Math.sin(a) > 0 ? 40 : -40) * u, fo.labels[j], col, u, 1, 28) : null}
            </g>
          );
        })}
      </g>
    );
  });
  return (
    <g>
      {shapesEl}
      {gridEl}
      {triEl}
      {forceEl}
      {tzEl}
      {legend}
      {(spec.lines || []).map((ln, i) => {
        const st = ln.frame ?? 0;
        if (f < st || (ln.exitFrame != null && f >= ln.exitFrame)) return null;
        const k = interpolate(f - st, [0, 14], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
        const pts: [number, number][] = [];
        for (let s = 0; s <= 120; s++) {
          const q = ln.lat != null ? project(-180 + s * 3, ln.lat) : project(ln.lng ?? 0, -85 + s * (170 / 120));
          if (q && Number.isFinite(q[0]) && Number.isFinite(q[1])) pts.push(q);
        }
        if (pts.length < 2) return null;
        const d = `M${pts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" L")}`;
        const col = ln.color || "#FFD43B";
        // label at the on-screen point nearest the frame centre
        let best = pts[0], bd = 1e12;
        for (const p of pts) { const dd = Math.hypot(p[0] - W / 2, p[1] - H * 0.4); if (dd < bd) { bd = dd; best = p; } }
        return (
          <g key={`ln${i}`}>
            {ln.glow !== false ? <path d={d} fill="none" stroke={col} strokeWidth={16 * u} opacity={0.3 * k} style={{ filter: `blur(${6 * u}px)` }} /> : null}
            <path d={d} fill="none" stroke={col} strokeWidth={5 * u} strokeDasharray={ln.dashed ? `${18 * u} ${12 * u}` : undefined}
              pathLength={ln.dashed ? undefined : 1} {...(ln.dashed ? { opacity: k } : { strokeDasharray: "1 1", strokeDashoffset: 1 - k })} />
            {ln.label ? label(best[0], best[1] - 34 * u, ln.label, col, u, interpolate(f - st, [8, 16], [0, 1], clamp)) : null}
          </g>
        );
      })}
      {(spec.circles || []).map((c, i) => {
        const st = c.frame ?? 0;
        if (f < st || (c.exitFrame != null && f >= c.exitFrame)) return null;
        const p = project(c.lng, c.lat);
        if (!p) return null;
        const g = f - st;
        const R = c.km * pxPerKm(c.lng, c.lat);
        const col = c.color || (c.style === "zone" ? "#E8262B" : "#3FE0FF");
        const k = interpolate(g, [0, 14], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.4)) });
        const style = c.style || "radius";
        if (style === "rings") {
          return (
            <g key={`c${i}`}>
              {[0, 1, 2].map((j) => {
                const ph = ((g / fps) * 0.9 + j / 3) % 1;
                return <circle key={j} cx={p[0]} cy={p[1]} r={R * ph} fill="none" stroke={col} strokeWidth={6 * u * (1 - ph)} opacity={1 - ph} />;
              })}
              <circle cx={p[0]} cy={p[1]} r={10 * u} fill={col} />
              {c.label ? label(p[0], p[1] - 40 * u, c.label, col, u) : null}
            </g>
          );
        }
        if (style === "crosshair") {
          const rot = (g / fps) * 25;
          return (
            <g key={`c${i}`} opacity={Math.min(1, k)} transform={`translate(${p[0]},${p[1]}) scale(${interpolate(g, [0, 10], [1.8, 1], clamp)})`}>
              {[1, 0.66, 0.33].map((q, j) => <circle key={j} r={R * q} fill="none" stroke={col} strokeWidth={(j === 0 ? 7 : 4) * u} opacity={0.9} />)}
              <g transform={`rotate(${rot})`}>
                {[0, 90, 180, 270].map((a) => <line key={a} x1={0} y1={-R * 0.2} x2={0} y2={-R * 1.15} stroke={col} strokeWidth={5 * u} transform={`rotate(${a})`} />)}
              </g>
              {c.label ? label(0, -R - 40 * u, c.label, col, u) : null}
            </g>
          );
        }
        return (
          <g key={`c${i}`}>
            <defs>
              <pattern id={`zp${i}`} width={26 * u} height={26 * u} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                <rect width={10 * u} height={26 * u} fill={col} opacity={0.45} />
              </pattern>
            </defs>
            <circle cx={p[0]} cy={p[1]} r={R * k} fill={style === "zone" ? `url(#zp${i})` : col} fillOpacity={style === "zone" ? 1 : 0.22} />
            <circle cx={p[0]} cy={p[1]} r={R * k} fill="none" stroke={col} strokeWidth={6 * u} strokeDasharray={style === "zone" ? `${20 * u} ${12 * u}` : undefined}
              style={{ filter: `drop-shadow(0 0 ${8 * u}px ${col})` }} />
            {style === "radius" ? (
              <g opacity={interpolate(g, [10, 18], [0, 1], clamp)}>
                <line x1={p[0]} y1={p[1]} x2={p[0] + R * k} y2={p[1]} stroke="#FFFFFF" strokeWidth={4 * u} strokeDasharray={`${10 * u} ${8 * u}`} />
                <circle cx={p[0]} cy={p[1]} r={8 * u} fill="#FFFFFF" />
              </g>
            ) : null}
            {c.label ? label(p[0] + (style === "radius" ? R * 0.5 : 0), p[1] + (style === "radius" ? -30 * u : 0), c.label, col, u, interpolate(g, [10, 18], [0, 1], clamp)) : null}
          </g>
        );
      })}
      {(spec.dots || []).map((ds, i) => {
        const st = ds.frame ?? 0;
        if (f < st || (ds.exitFrame != null && f >= ds.exitFrame)) return null;
        const col = ds.color || "#FF3B3B";
        const n = ds.points.length;
        const span = ds.stagger ?? Math.round(fps * 1.2);
        return (
          <g key={`d${i}`}>
            {ds.points.map(([lng, lat], j) => {
              const at = st + Math.round((j / Math.max(1, n)) * span);
              if (f < at) return null;
              const p = project(lng, lat);
              if (!p) return null;
              const k = interpolate(f - at, [0, 5], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
              const r = (ds.size ?? 7) * u * k;
              return (
                <g key={j}>
                  <circle cx={p[0]} cy={p[1]} r={r * 2.2} fill={col} opacity={0.25} />
                  <circle cx={p[0]} cy={p[1]} r={r} fill={col} stroke="#FFFFFF" strokeWidth={1.5 * u} />
                  {ds.labels?.[j] ? label(p[0], p[1] - 24 * u, ds.labels[j], col, u, k, 22) : null}
                </g>
              );
            })}
          </g>
        );
      })}
    </g>
  );
};
