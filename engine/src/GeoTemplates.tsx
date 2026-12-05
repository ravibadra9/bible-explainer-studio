import React, { useEffect, useState } from "react";
import { interpolate, spring } from "remotion";
import type { SceneT, TextBlock } from "./types";
import { TITLE_FONT } from "./fonts";
import { loadCountriesGeo } from "./GeoMap";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease3 = (x: number) => 1 - Math.pow(1 - x, 3);

/** Synced Shorts captions: 2-4 words at a time near the lower third, driven directly by `scene.words`. */
export const GeoCaptions: React.FC<{ scene: SceneT; f: number; W: number; H: number }> = ({ scene, f, W, H }) => {
  const words = scene.words || [];
  if (!words.length) return null;
  const opt = typeof scene.captions === "object" && scene.captions ? scene.captions : {};
  const y = opt.y ?? 0.79;
  const fs = (opt.size ?? 44) * (Math.min(W, H) / 1080);
  const hl = opt.highlight !== false;

  // Group words into 3-word chunks (breaking earlier on sentence punctuation or long character counts)
  const chunks: [string, number, number][][] = [];
  let cur: [string, number, number][] = [];
  let chars = 0;
  for (const w of words) {
    cur.push(w);
    chars += w[0].length + 1;
    const endPunct = /[.,!?;:]$/.test(w[0].trim());
    if (cur.length >= 3 || chars >= 20 || endPunct) {
      chunks.push(cur);
      cur = [];
      chars = 0;
    }
  }
  if (cur.length) chunks.push(cur);

  const activeIdx = chunks.findIndex((ch, idx) => {
    const start = ch[0][1];
    const nextStart = idx + 1 < chunks.length ? chunks[idx + 1][0][1] : scene.dur + 999;
    return f >= start && f < nextStart;
  });
  if (activeIdx < 0) return null;
  const active = chunks[activeIdx];
  const g = f - active[0][1];
  const pop = interpolate(g, [0, 4], [0.92, 1.0], { ...clamp, easing: ease3 });
  const u = Math.min(W, H) / 1080;

  return (
    <div style={{
      position: "absolute", left: W * 0.06, right: W * 0.06, top: y * H,
      transform: `translateY(-50%) scale(${pop})`, textAlign: "center", pointerEvents: "none",
    }}>
      <div style={{
        display: "inline-flex", flexWrap: "wrap", justifyContent: "center", gap: `${14 * u}px`,
        padding: `${6 * u}px ${16 * u}px`,
      }}>
        {active.map(([txt, a, b], i) => {
          const isNow = hl && f >= a && f <= Math.max(a + 4, b);
          return (
            <span key={i} style={{
              fontFamily: TITLE_FONT, fontWeight: 900, fontSize: fs,
              color: isNow ? "#FFD43B" : "#FFFFFF",
              textShadow: `0 ${3 * u}px 0 #000, 0 0 ${10 * u}px rgba(0,0,0,0.9), ${2 * u}px ${2 * u}px 0 #000, -${2 * u}px -${2 * u}px 0 #000`,
              transform: isNow ? "scale(1.06)" : "scale(1)",
              margin: `0 ${2 * u}px`,
              display: "inline-block",
            }}>{txt.trim()}</span>
          );
        })}
      </div>
    </div>
  );
};

/** Helper: project a GeoJSON country polygon into normalized SVG path inside a 100x100 box, preserving relative scale. */
function projectPolygons(features: any[]) {
  const ringsOf = (geom: any): [number, number][][] => {
    if (!geom) return [];
    if (geom.type === "Polygon") return geom.coordinates;
    if (geom.type === "MultiPolygon") return geom.coordinates.flat();
    return [];
  };
  const boxes = features.map((f) => {
    const rawRings = ringsOf(f.geometry);
    const ringMeta = rawRings.map((r) => {
      let lx0 = 1e9, lx1 = -1e9, ly0 = 1e9, ly1 = -1e9, cy = 0;
      for (const [lon, lat] of r) {
        if (lon < lx0) lx0 = lon; if (lon > lx1) lx1 = lon;
        if (lat < ly0) ly0 = lat; if (lat > ly1) ly1 = lat;
        cy += lat;
      }
      return { r, area: (lx1 - lx0) * (ly1 - ly0), meanLat: r.length ? cy / r.length : 0 };
    });
    const maxA = Math.max(...ringMeta.map((m) => m.area), 1e-6);
    const kept = ringMeta.filter((m) => m.area >= maxA * 0.04); // ignore tiny distant islands (e.g. Azores) so mainland scales cleanly
    const meanLat = kept.length ? kept[0].meanLat : 0;
    const cosLat = Math.max(0.25, Math.cos((meanLat * Math.PI) / 180));
    let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
    const projRings = kept.map((m) =>
      m.r.map(([lon, lat]) => {
        const x = lon * cosLat, y = -lat;
        if (x < minX) minX = x; if (x > maxX) maxX = x;
        if (y < minY) minY = y; if (y > maxY) maxY = y;
        return [x, y] as [number, number];
      }),
    );
    return { f, projRings, minX, maxX, minY, maxY, w: Math.max(1e-4, maxX - minX), h: Math.max(1e-4, maxY - minY) };
  });
  const maxSpan = Math.max(...boxes.map((b) => Math.max(b.w, b.h)), 1e-4);
  return boxes.map((b) => {
    const sc = 90 / maxSpan;
    const ox = 50 - (b.w * sc) / 2, oy = 50 - (b.h * sc) / 2;
    const d = b.projRings.map((r) =>
      r.map(([x, y], i) => `${i === 0 ? "M" : "L"}${(ox + (x - b.minX) * sc).toFixed(1)},${(oy + (y - b.minY) * sc).toFixed(1)}`).join(" ") + " Z"
    ).join(" ");
    return { d, name: b.f.properties?.name || "", area: b.f.properties?.area_km2 };
  });
}

/** GeoGlobe signature: 3D tilted blue blueprint grid comparing real country outlines to scale (TIP_4hrzLTk style). */
export const SizeCompare: React.FC<{ t: TextBlock; f: number; fps: number; W: number; H: number }> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  const [geo, setGeo] = useState<any>(null);
  useEffect(() => { loadCountriesGeo().then(setGeo); }, []);

  const codes = t.codes || ["AE", "PT", "AT"];
  const labels = t.items || [];
  const cols = ["#2D9CDB", "#27AE60", "#EB5757", "#F2C94C"];
  const feats = geo ? codes.map((c) => geo.features.find((ft: any) => ft.properties?.iso2 === c.toUpperCase() || ft.properties?.iso3 === c.toUpperCase())).filter(Boolean) : [];
  const shapes = feats.length ? projectPolygons(feats) : [];
  const bgIn = interpolate(g, [0, 10], [0, 1], clamp);

  return (
    <div style={{
      position: "absolute", inset: 0, opacity: bgIn, pointerEvents: "none",
      background: "radial-gradient(circle at 50% 45%, #163A59 0%, #0A1B2E 85%)",
    }}>
      {/* Blueprint grid */}
      <div style={{
        position: "absolute", inset: "-20%",
        backgroundImage: `linear-gradient(rgba(255,255,255,0.10) ${2 * u}px, transparent ${2 * u}px), linear-gradient(90deg, rgba(255,255,255,0.10) ${2 * u}px, transparent ${2 * u}px)`,
        backgroundSize: `${64 * u}px ${64 * u}px`,
        transform: "perspective(900px) rotateX(22deg)",
      }} />
      {t.text ? (
        <div style={{ position: "absolute", left: "50%", top: H * 0.14, transform: "translate(-50%, -50%)",
          fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 54 * u, color: "#FFFFFF", textShadow: `0 ${4 * u}px 0 rgba(0,0,0,0.45)`, whiteSpace: "nowrap" }}>
          {t.text}
        </div>
      ) : null}
      <div style={{
        position: "absolute", left: "8%", right: "8%", top: H * 0.24, bottom: H * 0.24,
        display: "flex", flexDirection: W < H ? "column" : "row", alignItems: "center", justifyContent: "space-evenly", gap: 20 * u,
      }}>
        {shapes.map((sh, i) => {
          const at = t.itemFrames?.[i] ?? t.frame + 6 + i * 12;
          const sp = spring({ frame: f - at, fps, config: { damping: 13, stiffness: 140 } });
          const sz = (W < H ? 360 : 380) * u;
          const cap = labels[i] || (sh.area ? `${Math.round(sh.area).toLocaleString("en-US")} km²` : sh.name);
          return (
            <div key={i} style={{ textAlign: "center", transform: `scale(${sp})`, opacity: f < at ? 0 : 1 }}>
              <svg width={sz} height={sz * 0.62} viewBox="0 0 100 100" style={{ filter: `drop-shadow(0 ${8 * u}px ${16 * u}px rgba(0,0,0,0.45))` }}>
                <path d={sh.d} fill={cols[i % cols.length]} stroke="#FFFFFF" strokeWidth={2.2} strokeLinejoin="round" />
              </svg>
              <div style={{
                marginTop: 6 * u, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 34 * u, color: "#FFFFFF",
                textShadow: `0 ${3 * u}px 0 rgba(0,0,0,0.5)`,
              }}>{sh.name}</div>
              <div style={{
                display: "inline-block", marginTop: 4 * u, padding: `${4 * u}px ${14 * u}px`, borderRadius: 8 * u,
                background: "rgba(0,0,0,0.55)", color: "#FFD43B", fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 26 * u,
              }}>{cap}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const ICON_GLYPHS: Record<string, string> = {
  car: "M4 13l2-5h12l2 5v5h-2v-2H6v2H4v-5zm3-1.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm10 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z",
  plane: "M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z",
  ship: "M4 17l2-7h12l2 7-8 3-8-3zm5-10h6v3H9V7zm-5 13c2 1 4 1 6 0 2 1 4 1 6 0 2 1 4 1 6 0",
  quake: "M2 12h4l2.5-6 4 12 3-8 2.5 4H22",
  wind: "M3 8h11a3 3 0 1 0-3-3M3 12h15a3 3 0 1 1-3 3M3 16h8",
  water: "M12 2.5C8 8 6 11.5 6 14.5a6 6 0 0 0 12 0C18 11.5 16 8 12 2.5z",
  money: "M12 2v20M17 6.5c0-1.9-2.2-3.5-5-3.5S7 4.6 7 6.5 9.2 10 12 10s5 1.6 5 3.5S14.8 17 12 17s-5-1.6-5-3.5",
  jail: "M5 3v18M10 3v18M15 3v18M20 3v18M3 6h18M3 18h18",
  army: "M12 2l7 4v6c0 5-3 9-7 10-4-1-7-5-7-10V6l7-4z",
  skull: "M12 3a7 7 0 0 0-7 7c0 2.5 1.3 4.7 3 6v3h8v-3c1.7-1.3 3-3.5 3-6a7 7 0 0 0-7-7zm-3 8a1.2 1.2 0 1 1 0-2.4 1.2 1.2 0 0 1 0 2.4zm6 0a1.2 1.2 0 1 1 0-2.4 1.2 1.2 0 0 1 0 2.4z",
};

/** GeoGlobe icon bar: glowing circular icons that can turn red/crossed out or resolve into `= $` (mtXDt-TJht4 / yMplWGXdA3Q). */
export const IconBar: React.FC<{ t: TextBlock; f: number; fps: number; W: number; H: number }> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const icons = t.icons || t.items || ["car", "plane", "ship"];
  const crossAt = t.crossAllFrame;
  const crossed = crossAt != null && f >= crossAt;
  const crossK = crossed ? interpolate(f - crossAt!, [0, 8], [0, 1], clamp) : 0;
  const sz = Math.min(130 * u, (W * 0.72) / Math.max(1, icons.length));

  return (
    <div style={{
      position: "absolute", left: t.x * W, top: t.y * H, transform: "translate(-50%, -50%)",
      display: "flex", alignItems: "center", gap: 20 * u, pointerEvents: "none",
    }}>
      {icons.map((ic, i) => {
        const at = t.itemFrames?.[i] ?? t.frame + i * 6;
        const sp = spring({ frame: f - at, fps, config: { damping: 12, stiffness: 160 } });
        const path = ICON_GLYPHS[ic] || ICON_GLYPHS.car;
        const bg = crossed ? "#D9261C" : "#2596F3";
        return (
          <div key={i} style={{ position: "relative", width: sz, height: sz, transform: `scale(${sp})`, opacity: f < at ? 0 : 1 }}>
            <div style={{
              width: "100%", height: "100%", borderRadius: "50%", background: bg,
              border: `${5 * u}px solid #FFFFFF`, boxShadow: `0 0 ${24 * u}px ${bg}`,
              display: "flex", alignItems: "center", justifyContent: "center",
            }}>
              <svg width={sz * 0.56} height={sz * 0.56} viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round">
                <path d={path} />
              </svg>
            </div>
            {crossed ? (
              <svg width={sz} height={sz} style={{ position: "absolute", left: 0, top: 0, opacity: crossK }}>
                <line x1={sz * 0.2} y1={sz * 0.2} x2={sz * 0.8} y2={sz * 0.8} stroke="#FFFFFF" strokeWidth={7 * u} strokeLinecap="round" />
                <line x1={sz * 0.8} y1={sz * 0.2} x2={sz * 0.2} y2={sz * 0.8} stroke="#FFFFFF" strokeWidth={7 * u} strokeLinecap="round" />
              </svg>
            ) : null}
          </div>
        );
      })}
      {t.eqText ? (
        <div style={{
          opacity: crossed ? crossK : interpolate(f - t.frame, [10, 18], [0, 1], clamp),
          fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 64 * u, color: "#4ADE80",
          textShadow: `0 ${4 * u}px 0 #000`, marginLeft: 8 * u, whiteSpace: "nowrap",
        }}>{t.eqText}</div>
      ) : null}
    </div>
  );
};

/** 2D Sea-depth / Elevation cutaway diagram (yMplWGXdA3Q 900m vs 75m, yCNSI_EUDow 33,000ft vs 14,800ft). */
export const CrossSection: React.FC<{ t: TextBlock; f: number; fps: number; W: number; H: number }> = ({ t, f, fps, W, H }) => {
  const u = Math.min(W, H) / 1080;
  const g = f - t.frame;
  const k = interpolate(g, [0, 14], [0, 1], { ...clamp, easing: ease3 });
  const vals = t.values || [900, 75];
  const its = t.items || ["STRAIT OF GIBRALTAR", "ENGLISH CHANNEL"];
  const unit = t.sub || "m";
  const mx = Math.max(...vals, 1);

  return (
    <div style={{
      position: "absolute", inset: 0, opacity: k, pointerEvents: "none",
      background: "linear-gradient(180deg, #E8F4FA 0%, #D2E9F5 28%, #0E4D78 28%, #062138 100%)",
    }}>
      {t.text ? (
        <div style={{ position: "absolute", left: "50%", top: H * 0.12, transform: "translate(-50%, -50%)",
          fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 48 * u, color: "#112233", whiteSpace: "nowrap" }}>
          {t.text}
        </div>
      ) : null}
      {/* Two side-by-side sea-depth/height columns */}
      <div style={{
        position: "absolute", left: "8%", right: "8%", top: H * 0.28, height: H * 0.56,
        display: "flex", justifyContent: "space-around", alignItems: "flex-start", gap: 24 * u,
      }}>
        {vals.slice(0, 2).map((v, i) => {
          const at = t.itemFrames?.[i] ?? t.frame + 6 + i * 14;
          const barK = interpolate(f - at, [0, 20], [0, 1], { ...clamp, easing: ease3 });
          const bh = (v / mx) * (H * 0.44) * barK;
          return (
            <div key={i} style={{ width: "44%", textAlign: "center", position: "relative" }}>
              <div style={{
                position: "absolute", top: -48 * u, left: 0, right: 0,
                fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 28 * u, color: "#E88B00",
              }}>{String(its[i] || "").toUpperCase()}</div>
              <div style={{
                width: "80%", height: Math.max(12 * u, bh), margin: "0 auto",
                background: i === 0 ? "rgba(217, 38, 28, 0.35)" : "rgba(59, 185, 80, 0.35)",
                borderLeft: `${4 * u}px dashed #FFFFFF`, borderRight: `${4 * u}px dashed #FFFFFF`,
                borderBottom: `${5 * u}px solid #FFFFFF`,
                display: "flex", alignItems: "flex-end", justifyContent: "center", paddingBottom: 14 * u,
              }}>
                {bh >= 75 * u ? (
                  <span style={{
                    fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 46 * u, color: "#FFFFFF",
                    textShadow: `0 ${3 * u}px 0 rgba(0,0,0,0.6)`,
                  }}>{Math.round(v * barK).toLocaleString("en-US")} {unit}</span>
                ) : null}
              </div>
              {bh < 75 * u ? (
                <div style={{
                  marginTop: 12 * u, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 44 * u, color: "#FFFFFF",
                  textShadow: `0 ${3 * u}px 0 rgba(0,0,0,0.6)`,
                }}>{Math.round(v * barK).toLocaleString("en-US")} {unit}</div>
              ) : null}
            </div>
          );
        })}
      </div>
    </div>
  );
};
