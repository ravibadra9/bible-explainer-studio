import React from "react";
import { staticFile } from "remotion";
import { interpolate } from "./safe";
import type { Connector } from "./types";
import { ORANGE } from "./Text";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Arrows and dotted routes that link one element to another; they draw on over ~10 frames. */
export const ConnectorLayer: React.FC<{ conns: Connector[]; f: number; W: number; H: number }> = ({ conns, f, W, H }) => {
  if (!conns?.length) return null;
  const u = H / 1080;
  return (
    <>
    {conns.map((c, i) => {
      const g = f - c.frame;
      if (!c.label || g < 0) return null;
      const s = interpolate(g, [0, 4, 8], [0.5, 1.1, 1.0], clamp);
      return (
        <div key={`lb${i}`} style={{ position: "absolute", left: c.from[0] * W, top: c.from[1] * H,
          transform: `translate(-50%, -110%) scale(${s})`, background: "#101010", color: "white", fontFamily: "sans-serif",
          fontWeight: 800, fontSize: 40 * u, padding: `${4 * u}px ${14 * u}px ${6 * u}px`, borderRadius: 6 * u,
          border: `${3 * u}px solid white`, whiteSpace: "nowrap", boxShadow: `0 ${4 * u}px 0 rgba(0,0,0,0.35)` }}>{c.label}</div>
      );
    })}
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
      {conns.map((c, i) => {
        const g = f - c.frame;
        if (g < 0) return null;
        const [x1, y1] = [c.from[0] * W, c.from[1] * H];
        const [x2, y2] = [c.to[0] * W, c.to[1] * H];
        const len = Math.hypot(x2 - x1, y2 - y1);
        // shorten so the arrow stops just before both objects
        const k1 = Math.min(0.25, 90 * u / Math.max(1, len)), k2 = Math.min(0.25, 120 * u / Math.max(1, len));
        const ax = x1 + (x2 - x1) * k1, ay = y1 + (y2 - y1) * k1, bx = x2 - (x2 - x1) * k2, by = y2 - (y2 - y1) * k2;
        // a gentle curve
        const mx = (ax + bx) / 2 - (by - ay) * 0.18, my = (ay + by) / 2 + (bx - ax) * 0.18;
        const d = `M ${ax} ${ay} Q ${mx} ${my} ${bx} ${by}`;
        const p = interpolate(g, [0, 10], [0, 1], clamp);
        const ang = Math.atan2(by - my, bx - mx);
        const hs = 30 * u;
        const head = `M ${bx} ${by} L ${bx - hs * Math.cos(ang - 0.45)} ${by - hs * Math.sin(ang - 0.45)} M ${bx} ${by} L ${bx - hs * Math.cos(ang + 0.45)} ${by - hs * Math.sin(ang + 0.45)}`;
        const route = c.type === "route";
        if (c.type === "divider") { // straight drawn line, e.g. God's side / world side
          const p2 = interpolate(g, [0, 12], [0, 1], clamp);
          return <line key={i} x1={x1} y1={y1} x2={x1 + (x2 - x1) * p2} y2={y1 + (y2 - y1) * p2} stroke="#1A1A1A" strokeWidth={6 * u} strokeLinecap="round" />;
        }
        const color = route ? ORANGE : "white";
        return (
          <g key={i} style={{ filter: `drop-shadow(0 ${3 * u}px 0 rgba(0,0,0,0.6))` }}>
            <path d={d} fill="none" stroke="#1A1A1A" strokeWidth={14 * u} strokeLinecap="round" pathLength={1}
              strokeDasharray={route ? `${0.02} ${0.015}` : "1"} strokeDashoffset={route ? 0 : 1 - p}
              opacity={route ? p : 1} />
            <path d={d} fill="none" stroke={color} strokeWidth={7 * u} strokeLinecap="round" pathLength={1}
              strokeDasharray={route ? `${0.02} ${0.015}` : "1"} strokeDashoffset={route ? 0 : 1 - p}
              opacity={route ? p : 1} />
            {route && c.icon ? (() => {
              // an icon (ship, person) travels along the route after it is drawn
              const tt = interpolate(g, [10, 10 + (c.travel || 60)], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) });
              const px = (1 - tt) * (1 - tt) * ax + 2 * (1 - tt) * tt * mx + tt * tt * bx;
              const py = (1 - tt) * (1 - tt) * ay + 2 * (1 - tt) * tt * my + tt * tt * by;
              const ih = 110 * u, iw = ih * (c.iconAspect || 1);
              return <image href={staticFile(c.icon)} x={px - iw / 2} y={py - ih * 0.8} width={iw} height={ih}
                transform={`rotate(${Math.sin(g / 8) * 3} ${px} ${py})`} />;
            })() : null}
            {!route && p >= 1 ? (
              <>
                <path d={head} stroke="#1A1A1A" strokeWidth={14 * u} strokeLinecap="round" fill="none" />
                <path d={head} stroke={color} strokeWidth={7 * u} strokeLinecap="round" fill="none" />
              </>
            ) : null}
          </g>
        );
      })}
    </svg>
    </>
  );
};
