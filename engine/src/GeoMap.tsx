import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import { continueRender, delayRender, Easing, interpolate, spring, staticFile } from "remotion";
import type { MapCam, MapHighlight, MapRoute, MapSpec } from "./types";
import { MapExtras } from "./GeoMapExtras";
import { TITLE_FONT } from "./fonts";
import { PinEyes, PinGlyph } from "./MapGlyphs";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
let workerConfigured = false;

type GeoFeature = { type: "Feature"; geometry: any; properties: { iso2?: string; iso3?: string; name?: string; admin?: string } };
type GeoFC = { type: "FeatureCollection"; features: GeoFeature[] };

let geoCache: GeoFC | null = null;
let geoPromise: Promise<GeoFC> | null = null;

export function loadCountriesGeo(): Promise<GeoFC> {
  if (geoCache) return Promise.resolve(geoCache);
  if (!geoPromise) {
    geoPromise = fetch(staticFile("geo/countries.geojson"))
      .then((r) => r.json())
      .then((d: GeoFC) => {
        geoCache = d;
        return d;
      })
      .catch(() => ({ type: "FeatureCollection", features: [] }));
  }
  return geoPromise;
}

function matchCountry(f: GeoFeature, h: MapHighlight): boolean {
  const p = f.properties || {};
  if (h.iso) {
    const q = h.iso.toUpperCase();
    if (p.iso2 === q || p.iso3 === q) return true;
  }
  if (h.name) {
    const q = h.name.toLowerCase();
    if ((p.name || "").toLowerCase() === q || (p.admin || "").toLowerCase() === q) return true;
  }
  return false;
}

function interpCam(spec: MapSpec, f: number, dur: number): MapCam {
  const stops: MapCam[] = spec.waypoints?.length
    ? spec.waypoints
    : [spec.from, spec.to || spec.from];
  if (stops.length === 1) return stops[0];

  const easeFn =
    spec.ease === "out" ? Easing.out(Easing.cubic)
    : spec.ease === "in" ? Easing.in(Easing.cubic)
    : spec.ease === "linear" ? (x: number) => x
    : Easing.inOut(Easing.sin);

  const frames = stops.map((s, i) => s.frame ?? Math.round((i / (stops.length - 1)) * Math.max(1, dur - 1)));
  let idx = 0;
  for (let i = 0; i < frames.length - 1; i++) {
    if (f >= frames[i]) idx = i;
  }
  const a = stops[idx], b = stops[Math.min(idx + 1, stops.length - 1)];
  const fa = frames[idx], fb = frames[Math.min(idx + 1, frames.length - 1)];
  const rawK = fb > fa ? Math.max(0, Math.min(1, (f - fa) / (fb - fa))) : 1;
  const k = easeFn(rawK);
  const lerp = (x: number, y: number) => x + (y - x) * k;
  return {
    lng: lerp(a.lng, b.lng),
    lat: lerp(a.lat, b.lat),
    zoom: lerp(a.zoom, b.zoom),
    pitch: lerp(a.pitch ?? 0, b.pitch ?? a.pitch ?? 0),
    bearing: lerp(a.bearing ?? 0, b.bearing ?? a.bearing ?? 0),
  };
}

/** Sample a great-circle-ish / linear path and slice to progress `p` (0..1) for smooth trim-path route drawing. */
function sliceRoute(pts: [number, number][], p: number): [number, number][] {
  if (pts.length < 2 || p <= 0) return [];
  const dense: [number, number][] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[i + 1];
    const steps = Math.max(8, Math.round(Math.hypot(x1 - x0, y1 - y0) * 2));
    for (let s = 0; s < steps; s++) {
      const t = s / steps;
      dense.push([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t]);
    }
  }
  dense.push(pts[pts.length - 1]);
  const n = Math.max(2, Math.round(dense.length * Math.min(1, p)));
  return dense.slice(0, n);
}

/** D21: bend a route into an arc (quadratic curve per segment, in lng/lat space). */
export function routePts(r: MapRoute): [number, number][] {
  if (!r.curve || r.points.length < 2) return r.points;
  const out: [number, number][] = [];
  for (let i = 0; i < r.points.length - 1; i++) {
    const [x0, y0] = r.points[i], [x1, y1] = r.points[i + 1];
    const mx = (x0 + x1) / 2 - (y1 - y0) * r.curve, my = (y0 + y1) / 2 + (x1 - x0) * r.curve;
    for (let k = 0; k < 24; k++) {
      const t = k / 24;
      out.push([(1 - t) * (1 - t) * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) * (1 - t) * y0 + 2 * (1 - t) * t * my + t * t * y1]);
    }
  }
  out.push(r.points[r.points.length - 1]);
  return out;
}

/** Build highlight + route GeoJSON FeatureCollections for frame f. */
function buildOverlays(spec: MapSpec, geo: GeoFC, f: number, fps: number) {
  const hlFeatures: any[] = [];
  for (const h of spec.highlights || []) {
    const start = h.frame ?? 0;
    if (f < start) continue;
    if (h.exitFrame != null && f >= h.exitFrame) continue;
    if (h.spread || h.lift) continue; // drawn in SVG (GeoMapExtras)
    const k = interpolate(f - start, [0, 8], [0, 1], clamp);
    const flashOp = h.flash ? interpolate(f - start, [0, 2, 10], [0, 0.92, 0], clamp) : 0;
    const matches = geo.features.filter((gf) => matchCountry(gf, h));
    for (const m of matches) {
      hlFeatures.push({
        type: "Feature",
        geometry: m.geometry,
        properties: {
          color: h.color || "#EF9D17",
          outline: h.outline || "#FFD166",
          opacity: (h.opacity ?? 0.72) * k,
        },
      });
      if (flashOp > 0.02) {
        hlFeatures.push({
          type: "Feature",
          geometry: m.geometry,
          properties: { color: "#FFFFFF", outline: "#FFFFFF", opacity: flashOp },
        });
      }
    }
  }

  if (spec.choropleth && f >= (spec.choropleth.frame ?? 0)) {
    const ch = spec.choropleth;
    const vals = Object.values(ch.values);
    const lo = Math.min(...vals), hi = Math.max(...vals);
    const ck = interpolate(f - (ch.frame ?? 0), [0, 12], [0, 1], clamp);
    const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
    const [a, b] = [hex(ch.lo || "#FFE7A3"), hex(ch.hi || "#C1121F")];
    for (const [code, v] of Object.entries(ch.values)) {
      const q = hi > lo ? (v - lo) / (hi - lo) : 1;
      const col = `rgb(${a.map((x, i) => Math.round(x + (b[i] - x) * q)).join(",")})`;
      for (const m of geo.features.filter((gf) => matchCountry(gf, { iso: code }))) {
        hlFeatures.push({ type: "Feature", geometry: m.geometry, properties: { color: col, outline: "#FFFFFF", opacity: 0.85 * ck } });
      }
    }
  }

  const routeFeatures: any[] = [];
  const routeTips: { lng: number; lat: number; color: string }[] = [];
  for (const r of spec.routes || []) {
    const start = r.frame ?? 0;
    if (f < start) continue;
    if (r.exitFrame != null && f >= r.exitFrame) continue;
    const dur = Math.max(8, r.dur ?? Math.round(1.6 * fps));
    const p = interpolate(f - start, [0, dur], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
    const coords = sliceRoute(routePts(r), p);
    if (coords.length >= 2) {
      routeFeatures.push({
        type: "Feature",
        geometry: { type: "LineString", coordinates: coords },
        properties: {
          color: r.color || "#FFD426",
          width: r.width ?? 6,
          dashed: r.dashed ? 1 : 0,
        },
      });
      const tip = coords[coords.length - 1];
      if (r.glow !== false && p < 0.99) routeTips.push({ lng: tip[0], lat: tip[1], color: r.color || "#FFD426" });
    }
  }

  return {
    hlFC: { type: "FeatureCollection", features: hlFeatures },
    routeFC: { type: "FeatureCollection", features: routeFeatures },
    routeTips,
  };
}

/** MapLibre GL WebGL 3D globe + satellite map synced frame-by-frame to Remotion. */
export const GeoMap: React.FC<{ spec: MapSpec; f: number; dur: number; fps: number; W: number; H: number }> = ({
  spec, f, dur, fps, W, H,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const geoRef = useRef<GeoFC | null>(null);
  const fRef = useRef(f);
  fRef.current = f;
  const [ready, setReady] = useState(false);
  const [projTick, setProjTick] = useState(0);

  const applyFrame = (map: maplibregl.Map, geo: GeoFC, frameIdx: number) => {
    const cam = interpCam(spec, frameIdx, dur);
    map.jumpTo({
      center: [cam.lng, cam.lat],
      zoom: cam.zoom,
      pitch: cam.pitch ?? 0,
      bearing: cam.bearing ?? 0,
    });
    const darkOn = spec.darkMode ? interpolate(frameIdx - (spec.darkFrame ?? 0), [0, 8], [0, 0.84], clamp) : 0;
    if (map.getLayer("dark-veil")) {
      map.setPaintProperty("dark-veil", "background-opacity", darkOn);
    }
    const { hlFC, routeFC } = buildOverlays(spec, geo, frameIdx, fps);
    (map.getSource("highlights") as maplibregl.GeoJSONSource | undefined)?.setData(hlFC as any);
    (map.getSource("routes") as maplibregl.GeoJSONSource | undefined)?.setData(routeFC as any);
  };

  // Initialize MapLibre once for this scene (and preload any flag SVGs)
  useLayoutEffect(() => {
    if (!workerConfigured) {
      maplibregl.setWorkerUrl(staticFile("geo/maplibre-worker.js"));
      workerConfigured = true;
    }
    const el = containerRef.current;
    if (!el) return;
    const initHandle = delayRender("GeoMap init");
    let cancelled = false;
    const cam0 = interpCam(spec, fRef.current, dur);
    const parch = spec.basemap === "parchment";
    const light = spec.basemap === "light";
    const political = spec.basemap === "political";
    const relief = spec.basemap === "relief";
    const flat = parch || light || political;
    const sat = spec.basemap !== "dark" && !flat && !relief;

    const style: any = {
      version: 8,
      projection: { type: spec.projection || "mercator" },
      sources: {
        countries: { type: "geojson", data: { type: "FeatureCollection", features: [] } },
        highlights: { type: "geojson", data: { type: "FeatureCollection", features: [] } },
        routes: { type: "geojson", data: { type: "FeatureCollection", features: [] } },
        ...(relief ? { relief: { type: "raster", tiles: ["https://server.arcgisonline.com/ArcGIS/rest/services/World_Shaded_Relief/MapServer/tile/{z}/{y}/{x}"], tileSize: 256, maxzoom: 13 } } : {}),
        ...((spec.layers || []).reduce((acc: any, l) => ({ ...acc, [`x_${l.name}`]: { type: "geojson", data: staticFile(`geo/${l.name}.geojson`) } }), {})),
        ...(sat ? {
          esri: {
            type: "raster",
            tiles: ["https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"],
            tileSize: 256,
            maxzoom: 18,
          },
        } : {}),
      },
      layers: [
        { id: "bg-ocean", type: "background", paint: { "background-opacity": spec.projection === "globe" && !flat ? 0 : 1, "background-color": parch ? "#7D9A95" : light ? "#DCE6EE" : political ? "#2B6E93" : relief ? "#B9D3E0" : spec.projection === "globe" ? "#050B16" : "#0A1B2E" } },
        ...(parch ? [{ id: "land-shadow", type: "line", source: "countries", paint: { "line-color": "#5E7A74", "line-width": 9, "line-blur": 7, "line-opacity": 0.55 } }] : []),
        { id: "land-fallback", type: "fill", source: "countries", paint: { "fill-color": parch ? "#D9C49B" : light ? "#F7F5F0" : political ? ["get", "pc"] : "#1E2D3D", "fill-outline-color": parch ? "#A88E66" : light ? "#B9B9B9" : "#30475E" } },
        ...(light || political ? [{ id: "land-borders2", type: "line", source: "countries", paint: { "line-color": light ? "#A9A9A9" : "#FFFFFF", "line-width": light ? 1 : 1.6, "line-opacity": 0.9 } }] : []),
        ...(relief ? [{ id: "relief-tiles", type: "raster", source: "relief", paint: { "raster-fade-duration": 0 } }] : []),
        ...(parch ? [{ id: "land-borders", type: "line", source: "countries", paint: { "line-color": "#9B8260", "line-width": 1.2, "line-opacity": 0.7 } }] : []),
        ...(sat ? [{ id: "sat-tiles", type: "raster", source: "esri", paint: { "raster-fade-duration": 0, "raster-saturation": spec.basemap === "satellite_dark" ? -0.35 : 0.08, "raster-brightness-max": spec.basemap === "satellite_dark" ? 0.55 : 1.0 } }] : []),
        { id: "dark-veil", type: "background", paint: { "background-color": "#05080D", "background-opacity": 0 } },
        ...((spec.layers || []).flatMap((l): any[] => {
          const c = l.color || (l.name === "graticule" ? "rgba(255,255,255,0.45)" : l.name === "plates" ? "#FF4D2E" : "#4FD1FF");
          if (l.name === "lakes") return [{ id: "x_lakes", type: "fill", source: "x_lakes", paint: { "fill-color": c, "fill-opacity": 0.85 } }];
          if (l.name === "plates") return [
            { id: "x_plates_glow", type: "line", source: "x_plates", paint: { "line-color": c, "line-width": 10, "line-blur": 6, "line-opacity": 0.6 } },
            { id: "x_plates", type: "line", source: "x_plates", paint: { "line-color": "#FFD9A0", "line-width": 2.2 } }];
          return [{ id: `x_${l.name}`, type: "line", source: `x_${l.name}`, paint: { "line-color": c, "line-width": l.name === "rivers" ? 2.2 : 1.2,
            ...(l.name === "graticule" ? { "line-dasharray": [3, 3] } : {}) } }];
        })),
        { id: "hl-glow", type: "line", source: "highlights", paint: { "line-color": ["get", "outline"], "line-width": 10, "line-blur": 8, "line-opacity": ["*", ["get", "opacity"], 0.85] } },
        { id: "hl-fill", type: "fill", source: "highlights", paint: { "fill-color": ["get", "color"], "fill-opacity": ["get", "opacity"] } },
        { id: "hl-edge", type: "line", source: "highlights", paint: { "line-color": ["get", "outline"], "line-width": 2.5, "line-opacity": ["get", "opacity"] } },
        { id: "route-glow", type: "line", source: "routes", layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": ["get", "color"], "line-width": ["*", ["get", "width"], 2.4], "line-blur": 6, "line-opacity": 0.45 } },
        { id: "route-solid", type: "line", source: "routes", filter: ["==", ["get", "dashed"], 0], layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": ["get", "color"], "line-width": ["get", "width"] } },
        { id: "route-dash", type: "line", source: "routes", filter: ["==", ["get", "dashed"], 1], layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": ["get", "color"], "line-width": ["get", "width"], "line-dasharray": [2, 2] } },
      ],
      sky: spec.projection === "globe" ? {
        "atmosphere-blend": ["interpolate", ["linear"], ["zoom"], 0, 1, 5, 1, 7, 0],
      } : undefined,
    };

    const map = new maplibregl.Map({
      container: el,
      style,
      center: [cam0.lng, cam0.lat],
      zoom: cam0.zoom,
      pitch: cam0.pitch ?? 0,
      bearing: cam0.bearing ?? 0,
      interactive: false,
      attributionControl: false,
      fadeDuration: 0,
      canvasContextAttributes: { preserveDrawingBuffer: true },
    });
    map.on("error", (e: any) => { console.error("MAP_ERR", e?.error?.message || e); });
    mapRef.current = map;

    const timer = window.setTimeout(() => {
      if (!cancelled) {
        setReady(true);
        continueRender(initHandle);
      }
    }, 8000);

    const flagCodes = Array.from(new Set([
      ...(spec.highlights || []).map((h) => h.flag).filter(Boolean),
      ...(spec.pins || []).map((p) => p.flag).filter(Boolean),
    ])) as string[];
    const preloadFlags = Promise.all(flagCodes.map((c) => new Promise<void>((res) => {
      const im = new window.Image();
      im.onload = () => res();
      im.onerror = () => res();
      im.src = staticFile(`geo/flags/${c.toLowerCase()}.svg`);
    })));

    Promise.all([
      loadCountriesGeo(),
      preloadFlags,
      new Promise<void>((res) => map.once("load", () => res())),
    ]).then(([geo]) => {
      if (cancelled) return;
      geoRef.current = geo;
      if (political) {
        const pal = ["#E4572E", "#F3A712", "#A8C686", "#669BBC", "#D98E73", "#8E6C8A", "#F2D0A4", "#5DA9A6", "#C3B299", "#E07A5F"];
        geo.features.forEach((ft: any) => { const k = (ft.properties?.iso3 || ft.properties?.name || "x").split("").reduce((a: number, ch: string) => a + ch.charCodeAt(0), 0); ft.properties.pc = pal[k % pal.length]; });
      }
      (map.getSource("countries") as maplibregl.GeoJSONSource | undefined)?.setData(geo as any);
      applyFrame(map, geo, fRef.current);
      map.once("idle", () => {
        if (cancelled) return;
        window.clearTimeout(timer);
        setReady(true);
        setProjTick((t) => t + 1);
        requestAnimationFrame(() => requestAnimationFrame(() => {
          if (!cancelled) continueRender(initHandle);
        }));
      });
      map.triggerRepaint();
    });

    return () => {
      cancelled = true;
      window.clearTimeout(timer);
      map.remove();
      mapRef.current = null;
    };
  }, [spec.projection, spec.basemap]);

  // Synchronize exact frame camera + GeoJSON overlays on subsequent frames
  useLayoutEffect(() => {
    const map = mapRef.current;
    const geo = geoRef.current;
    if (!ready || !map || !geo) return;

    const handle = delayRender(`GeoMap frame ${f}`);
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      setProjTick((t) => t + 1);
      requestAnimationFrame(() => continueRender(handle));
    };

    const timer = window.setTimeout(finish, 4000);
    applyFrame(map, geo, f);

    map.once("idle", () => {
      window.clearTimeout(timer);
      finish();
    });
    map.triggerRepaint();

    return () => {
      window.clearTimeout(timer);
      if (!done) {
        done = true;
        continueRender(handle);
      }
    };
  }, [ready, f, dur, fps]);

  // Project pins, brackets & flags to exact screen coordinates
  const map = mapRef.current;
  const u = Math.min(W, H) / 1080;
  const project = (lng: number, lat: number): [number, number] | null => {
    if (!map || !ready) return null;
    const pt = map.project([lng, lat]);
    return [pt.x, pt.y];
  };
  void projTick;

  const overlays = ready && geoRef.current ? buildOverlays(spec, geoRef.current, f, fps) : null;
  const flagMasks: { id: string; flag: string | null; d: string; box: [number, number, number, number]; op: number; wave: boolean; face?: MapHighlight["face"]; start: number; big: [number, number, number, number]; h: MapHighlight }[] = [];
  if (ready && geoRef.current && map) {
    (spec.highlights || []).forEach((h, hi) => {
      if (!h.flag && !h.face && !h.hatch && !h.lift && !h.spread && !h.isolate && !h.neon) return;
      const start = h.frame ?? 0;
      if (f < start || (h.exitFrame != null && f >= h.exitFrame)) return;
      const op = (h.opacity ?? 0.9) * interpolate(f - start, [0, 8], [0, 1], clamp);
      const matches = geoRef.current!.features.filter((gf) => matchCountry(gf, h));
      matches.forEach((m, mi) => {
        const rings: [number, number][][] = m.geometry?.type === "Polygon"
          ? m.geometry.coordinates
          : m.geometry?.type === "MultiPolygon" ? m.geometry.coordinates.flat() : [];
        let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
        let big: [number, number, number, number] = [0, 0, 0, 0];
        const parts: string[] = [];
        for (const r of rings) {
          let rMinX = 1e9, rMaxX = -1e9, rMinY = 1e9, rMaxY = -1e9;
          let jump = false;
          const pts: string[] = [];
          let prevX: number | null = null;
          for (const [lng, lat] of r) {
            const pt = map.project([lng, lat]);
            if (!Number.isFinite(pt.x) || !Number.isFinite(pt.y) || (prevX != null && Math.abs(pt.x - prevX) > W * 0.6)) {
              jump = true;
              break;
            }
            prevX = pt.x;
            if (pt.x < rMinX) rMinX = pt.x; if (pt.x > rMaxX) rMaxX = pt.x;
            if (pt.y < rMinY) rMinY = pt.y; if (pt.y > rMaxY) rMaxY = pt.y;
            pts.push(`${pt.x.toFixed(1)},${pt.y.toFixed(1)}`);
          }
          if (!jump && pts.length >= 3 && rMaxX > -W && rMinX < W * 2 && rMaxY > -H && rMinY < H * 2) {
            if (rMinX < minX) minX = rMinX; if (rMaxX > maxX) maxX = rMaxX;
            if (rMinY < minY) minY = rMinY; if (rMaxY > maxY) maxY = rMaxY;
            if ((rMaxX - rMinX) * (rMaxY - rMinY) > big[2] * big[3]) big = [rMinX, rMinY, rMaxX - rMinX, rMaxY - rMinY];
            parts.push(`M${pts.join(" L")} Z`);
          }
        }
        if (parts.length && maxX > minX && maxY > minY) {
          flagMasks.push({ id: `fclip_${hi}_${mi}`, flag: h.flag ? h.flag.toLowerCase() : null, d: parts.join(" "), box: [minX, minY, maxX - minX, maxY - minY], op,
            wave: h.wave !== false, face: mi === 0 ? h.face : undefined, start, big, h });
        }
      });
    });
  }

  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: spec.projection === "globe" ? "radial-gradient(circle at 50% 45%, #12443F 0%, #071A1C 55%, #02070A 100%)" : "#050B16" }}>
      {spec.projection === "globe" ? (
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
          {Array.from({ length: 140 }, (_, i) => { const r = (n: number) => { const x = Math.sin(i * 91.3 + n * 17.7) * 43758.5; return x - Math.floor(x); };
            return <circle key={i} cx={r(1) * W} cy={r(2) * H} r={(0.6 + r(3) * 1.8) * Math.min(W, H) / 1080} fill="#FFFFFF" opacity={0.25 + 0.6 * r(4) * (0.7 + 0.3 * Math.sin(f / 9 + i))} />; })}
        </svg>
      ) : null}
      <div ref={containerRef} style={{ width: W, height: H, position: "relative" }} />
      {spec.basemap === "parchment" ? (
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none", mixBlendMode: "multiply", opacity: 0.55 }}>
          <filter id="paperNoise"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.018" numOctaves={4} seed={7} /><feColorMatrix values="0 0 0 0 0.55  0 0 0 0 0.45  0 0 0 0 0.32  0 0 0 0.9 0" /></filter>
          <rect width={W} height={H} filter="url(#paperNoise)" />
          <rect width={W} height={H} fill="url(#paperVig)" />
          <defs><radialGradient id="paperVig" cx="50%" cy="50%" r="75%"><stop offset="55%" stopColor="#fff" stopOpacity="0" /><stop offset="100%" stopColor="#5A4126" stopOpacity="0.85" /></radialGradient></defs>
        </svg>
      ) : null}
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
        <defs>
          {flagMasks.map((fm) => <clipPath key={fm.id} id={fm.id}><path d={fm.d} /></clipPath>)}
        </defs>
        <MapExtras layer="under" spec={spec} masks={flagMasks} f={f} fps={fps} W={W} H={H} u={u} project={project} />
        {flagMasks.filter((fm) => fm.flag).map((fm) => {
          // D04 waving flag: slight cloth ripple (displacement that breathes) + light/shadow folds travelling across
          const ph = f / fps;
          const bandOff = (ph * 0.55) % 1;
          return (
            <g key={`fg_${fm.id}`} opacity={fm.op}>
              {fm.wave ? (
                <defs>
                  <filter id={`wv_${fm.id}`} x="-5%" y="-5%" width="110%" height="110%">
                    <feTurbulence type="fractalNoise" baseFrequency={`${(0.9 / Math.max(60, fm.box[2])).toFixed(4)} ${(3.2 / Math.max(60, fm.box[3])).toFixed(4)}`} numOctaves={1} seed={3} />
                    <feDisplacementMap in="SourceGraphic" scale={(10 + 6 * Math.sin(ph * 4.2)) * u} xChannelSelector="R" yChannelSelector="G" />
                  </filter>
                  <linearGradient id={`fold_${fm.id}`} gradientUnits="userSpaceOnUse" x1={fm.box[0]} y1={fm.box[1]} x2={fm.box[0] + fm.box[2] * 0.45} y2={fm.box[1] + fm.box[3] * 0.18}
                    spreadMethod="repeat" gradientTransform={`translate(${bandOff * fm.box[2] * 0.45} ${bandOff * fm.box[3] * 0.18})`}>
                    <stop offset="0" stopColor="#000" stopOpacity="0.28" />
                    <stop offset="0.35" stopColor="#FFF" stopOpacity="0.22" />
                    <stop offset="0.6" stopColor="#000" stopOpacity="0.05" />
                    <stop offset="1" stopColor="#000" stopOpacity="0.28" />
                  </linearGradient>
                </defs>
              ) : null}
              <g clipPath={`url(#${fm.id})`}>
                <image
                  href={staticFile(`geo/flags/${fm.flag}.svg`)}
                  x={fm.box[0] - fm.box[2] * 0.04} y={fm.box[1] - fm.box[3] * 0.04} width={fm.box[2] * 1.08} height={fm.box[3] * 1.08}
                  preserveAspectRatio="xMidYMid slice"
                  filter={fm.wave ? `url(#wv_${fm.id})` : undefined}
                />
                {fm.wave ? <rect x={fm.box[0]} y={fm.box[1]} width={fm.box[2]} height={fm.box[3]} fill={`url(#fold_${fm.id})`} style={{ mixBlendMode: "overlay" }} /> : null}
              </g>
              <path d={fm.d} fill="none" stroke="#FFFFFF" strokeWidth={2.5 * u} opacity={0.85} />
            </g>
          );
        })}
        <MapExtras layer="over" spec={spec} masks={flagMasks} f={f} fps={fps} W={W} H={H} u={u} project={project} />
        {/* D25 arrowheads on routes with arrow: true */}
        {(spec.routes || []).map((r, i) => {
          if (!r.arrow) return null;
          const start = r.frame ?? 0;
          if (f < start || (r.exitFrame != null && f >= r.exitFrame)) return null;
          const rd = Math.max(8, r.dur ?? Math.round(1.6 * fps));
          const p = interpolate(f - start, [0, rd], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          const cs = sliceRoute(routePts(r), p);
          if (cs.length < 2) return null;
          const a = project(cs[Math.max(0, cs.length - 4)][0], cs[Math.max(0, cs.length - 4)][1]);
          const b = project(cs[cs.length - 1][0], cs[cs.length - 1][1]);
          if (!a || !b) return null;
          const ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
          const L = (r.width ?? 6) * 4.2 * u + 22 * u;
          const pt = (da: number, len: number) => `${b[0] - len * Math.cos(ang + da)},${b[1] - len * Math.sin(ang + da)}`;
          const col = r.color || "#FFD426";
          return (
            <polygon key={`ah${i}`} points={`${b[0] + 6 * u * Math.cos(ang)},${b[1] + 6 * u * Math.sin(ang)} ${pt(0.55, L)} ${pt(0, L * 0.62)} ${pt(-0.55, L)}`}
              fill={col} stroke="#FFFFFF" strokeWidth={3 * u} strokeLinejoin="round" style={{ filter: `drop-shadow(0 ${4 * u}px ${6 * u}px rgba(0,0,0,0.6))` }} />
          );
        })}
        {/* Glowing moving route tip */}
        {overlays?.routeTips.map((tp, i) => {
          const p = project(tp.lng, tp.lat);
          if (!p) return null;
          return (
            <g key={`tip${i}`}>
              <circle cx={p[0]} cy={p[1]} r={16 * u} fill={tp.color} opacity={0.35} />
              <circle cx={p[0]} cy={p[1]} r={7 * u} fill="#FFFFFF" stroke={tp.color} strokeWidth={3 * u} />
            </g>
          );
        })}
        {/* Distance brackets (80 km, 2.4 mi, 85 m) */}
        {(spec.brackets || []).map((br, i) => {
          const start = br.frame ?? 0;
          if (f < start) return null;
          const p1 = project(br.from[0], br.from[1]);
          const p2 = project(br.to[0], br.to[1]);
          if (!p1 || !p2) return null;
          const k = interpolate(f - start, [0, 12], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          const mx = (p1[0] + p2[0]) / 2, my = (p1[1] + p2[1]) / 2;
          const dx = p2[0] - p1[0], dy = p2[1] - p1[1], len = Math.max(1, Math.hypot(dx, dy));
          const nx = -dy / len, ny = dx / len, bulge = (br.curve ?? 0.22) * len;
          const cx = mx + nx * bulge, cy = my + ny * bulge;
          const d = `M ${p1[0]} ${p1[1]} Q ${cx} ${cy} ${p2[0]} ${p2[1]}`;
          const col = br.color || "#FFFFFF";
          return (
            <g key={`br${i}`} opacity={k}>
              <path d={d} fill="none" stroke="rgba(0,0,0,0.6)" strokeWidth={9 * u} strokeLinecap="round"
                pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} />
              <path d={d} fill="none" stroke={col} strokeWidth={5 * u} strokeLinecap="round" strokeDasharray={`${14 * u} ${10 * u}`} />
              <circle cx={p1[0]} cy={p1[1]} r={7 * u} fill={col} />
              <circle cx={p2[0]} cy={p2[1]} r={7 * u} fill={col} />
              <g transform={`translate(${(mx + cx) / 2}, ${(my + cy) / 2})`}>
                <rect x={-110 * u} y={-28 * u} width={220 * u} height={52 * u} rx={10 * u} fill="rgba(12,14,18,0.86)" stroke={col} strokeWidth={2.5 * u} />
                <text textAnchor="middle" dominantBaseline="central" fontFamily={TITLE_FONT} fontWeight={900} fontSize={30 * u} fill={col}>
                  {br.label}
                </text>
              </g>
            </g>
          );
        })}
      </svg>

      {/* D80 country faces: eyes on the shape + speech bubble */}
      {flagMasks.filter((fm) => fm.face).map((fm) => {
        const fc = fm.face!;
        const fs = fc.frame ?? fm.start;
        if (f < fs) return null;
        const g = f - fs;
        const sp = spring({ frame: g, fps, config: { damping: 12, stiffness: 170 } });
        const bb = fm.big[2] > 0 ? fm.big : fm.box;
        const sc = (fc.size ?? 1.6) * Math.max(0.6, Math.min(2.2, Math.min(bb[2], bb[3]) / (260 * u)));
        const cx = bb[0] + bb[2] / 2, cy = bb[1] + bb[3] * 0.45;
        const bf = fc.bubbleFrame ?? fs + 8;
        const bk = spring({ frame: f - bf, fps, config: { damping: 13, stiffness: 190 } });
        return (
          <div key={`face_${fm.id}`} style={{ position: "absolute", left: cx, top: cy, transform: `translate(-50%,-50%) scale(${sp * sc})`, pointerEvents: "none" }}>
            <PinEyes mood={fc.mood || "look_right"} u={u} g={g} />
            {fc.bubble && f >= bf ? (
              <div style={{
                position: "absolute", left: "60%", bottom: 46 * u, transform: `scale(${bk})`, transformOrigin: "0% 100%",
                background: "#FFFFFF", color: "#111827", borderRadius: 16 * u, padding: `${8 * u}px ${14 * u}px`,
                border: `${3 * u}px solid #111827`, fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 20 * u, whiteSpace: "nowrap",
                boxShadow: `0 ${5 * u}px ${12 * u}px rgba(0,0,0,0.45)`,
              }}>{fc.bubble}</div>
            ) : null}
          </div>
        );
      })}
      {/* Pins, radar rings, flags, icons, eyes, speech bubbles & moving pins */}
      {(spec.pins || []).map((pin, i) => {
        const start = pin.frame ?? 0;
        if (f < start) return null;
        if (pin.exitFrame != null && f >= pin.exitFrame) return null;
        let curLng = pin.lng, curLat = pin.lat;
        if (pin.moveTo) {
          const mf = pin.moveFrame ?? start;
          const md = Math.max(6, pin.moveDur ?? Math.round(0.9 * fps));
          const mt = interpolate(f - mf, [0, md], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
          curLng = pin.lng + (pin.moveTo[0] - pin.lng) * mt;
          curLat = pin.lat + (pin.moveTo[1] - pin.lat) * mt;
        }
        const p = project(curLng, curLat);
        if (!p) return null;
        const g = f - start;
        const sp = spring({ frame: g, fps, config: { damping: 13, stiffness: 150 } });
        const sizeScale = pin.size ?? 1;
        // Photo-to-pin morph: first 16 frames big in center of screen, then lands on [px, py]
        const mk = pin.morph ? interpolate(g, [14, 30], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) }) : 1;
        const x = (W * 0.5) + (p[0] - W * 0.5) * mk;
        const y = (H * 0.44) + (p[1] - H * 0.44) * mk;
        const sz = (pin.morph ? interpolate(mk, [0, 1], [300, 68 * sizeScale]) : 68 * sizeScale) * u * sp;
        const pulsePhase = (g % 36) / 36;
        const col = pin.color || "#EF9D17";
        const hexClip = "polygon(50% 0%, 93% 25%, 93% 75%, 50% 100%, 7% 75%, 7% 25%)";

        return (
          <div key={`pin${i}`} style={{ position: "absolute", left: x, top: y, transform: "translate(-50%, -50%)", pointerEvents: "none" }}>
            {pin.pulse && mk > 0.9 ? (
              <div style={{
                position: "absolute", left: "50%", top: "50%",
                width: sz * (1 + pulsePhase * 2.8), height: sz * (1 + pulsePhase * 2.8),
                transform: "translate(-50%, -50%)", borderRadius: "50%",
                border: `${4 * u}px solid ${col}`, opacity: (1 - pulsePhase) * 0.85,
              }} />
            ) : null}
            {pin.eyes ? (
              <div style={{ transform: `scale(${sp * sizeScale})`, transformOrigin: "center", position: "relative" }}>
                <PinEyes mood={pin.eyes} u={u} g={g} />
                {pin.bubble ? (
                  <div style={{
                    position: "absolute", left: "50%", bottom: 56 * u, transform: "translateX(-50%)",
                    background: "#FFFFFF", color: "#111827", borderRadius: 16 * u,
                    padding: `${10 * u}px ${18 * u}px`, border: `${3.5 * u}px solid #111827`,
                    fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 28 * u, whiteSpace: "nowrap",
                    boxShadow: `0 ${6 * u}px ${16 * u}px rgba(0,0,0,0.45)`,
                  }}>
                    {pin.bubble}
                    <div style={{
                      position: "absolute", left: "50%", bottom: -11 * u,
                      width: 16 * u, height: 16 * u, background: "#FFFFFF",
                      borderRight: `${3.5 * u}px solid #111827`, borderBottom: `${3.5 * u}px solid #111827`,
                      transform: "translateX(-50%) rotate(45deg)",
                    }} />
                  </div>
                ) : null}
              </div>
            ) : pin.num ? (
              <div style={{
                fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 78 * sizeScale * u * sp,
                color: pin.color || "#FFFFFF", lineHeight: 1,
                WebkitTextStroke: `${3.5 * u}px #111827`,
                textShadow: `0 ${6 * u}px 0 rgba(0,0,0,0.85), 0 0 ${18 * u}px rgba(0,0,0,0.6)`,
                transform: "translateY(-4%)",
              }}>
                {pin.num}
              </div>
            ) : (pin.src || pin.flag) ? (
              <div style={{
                width: pin.shape === "hex" ? sz + 8 * u : sz,
                height: pin.shape === "hex" ? sz + 8 * u : sz,
                borderRadius: pin.shape === "hex" ? 0 : "50%",
                clipPath: pin.shape === "hex" ? hexClip : undefined,
                padding: pin.shape === "hex" ? 4 * u : 0,
                background: pin.shape === "hex" ? "#FFFFFF" : "#161B22",
                border: pin.shape === "hex" ? undefined : `${4 * u}px solid #FFFFFF`,
                boxShadow: `0 ${6 * u}px ${16 * u}px rgba(0,0,0,0.55)`,
                boxSizing: "border-box",
              }}>
                <div style={{
                  width: "100%", height: "100%",
                  borderRadius: pin.shape === "hex" ? 0 : "50%",
                  clipPath: pin.shape === "hex" ? hexClip : undefined,
                  overflow: "hidden", background: "#161B22",
                }}>
                  <img
                    src={staticFile(pin.src || `geo/flags/${pin.flag!.toLowerCase()}.svg`)}
                    style={{ width: "100%", height: "100%", objectFit: "cover" }}
                  />
                </div>
              </div>
            ) : pin.icon ? (
              pin.color === "none" ? (
                <div style={{
                  transform: `scale(${sp})`,
                  filter: `drop-shadow(0 ${5 * u}px ${12 * u}px rgba(0,0,0,0.75))`,
                }}>
                  <PinGlyph icon={pin.icon} size={sz * 1.1} />
                </div>
              ) : (
                <div style={{
                  width: pin.shape === "hex" ? sz + 8 * u : sz,
                  height: pin.shape === "hex" ? sz + 8 * u : sz,
                  borderRadius: pin.shape === "hex" ? 0 : "50%",
                  clipPath: pin.shape === "hex" ? hexClip : undefined,
                  padding: pin.shape === "hex" ? 4 * u : 0,
                  background: pin.shape === "hex" ? "#FFFFFF" : col,
                  border: pin.shape === "hex" ? undefined : `${4 * u}px solid #FFFFFF`,
                  boxShadow: `0 ${6 * u}px ${18 * u}px rgba(0,0,0,0.6), 0 0 ${22 * u}px ${col}88`,
                  boxSizing: "border-box",
                  display: "flex", alignItems: "center", justifyContent: "center",
                }}>
                  <div style={{
                    width: "100%", height: "100%",
                    borderRadius: pin.shape === "hex" ? 0 : "50%",
                    clipPath: pin.shape === "hex" ? hexClip : undefined,
                    background: col,
                    display: "flex", alignItems: "center", justifyContent: "center",
                  }}>
                    <PinGlyph icon={pin.icon} size={sz * 0.62} />
                  </div>
                </div>
              )
            ) : (
              <div style={{
                width: 24 * u * sp * sizeScale, height: 24 * u * sp * sizeScale, borderRadius: "50%",
                background: col, border: `${4 * u}px solid #FFFFFF`,
                boxShadow: `0 0 ${14 * u}px ${col}`,
              }} />
            )}
            {pin.label && mk > 0.7 ? (
              <div style={{
                position: "absolute", left: "50%", bottom: sz * 0.54 + 6 * u,
                transform: `translateX(-50%) ${pin.tilt ? `perspective(400px) rotateX(${pin.tilt}deg)` : ""}`,
                whiteSpace: "nowrap", textAlign: "center", opacity: interpolate(mk, [0.7, 1], [0, 1], clamp),
              }}>
                <div style={{
                  fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 27 * u, color: "#FFFFFF",
                  textShadow: `0 ${3 * u}px 0 rgba(0,0,0,0.9), 0 0 ${12 * u}px rgba(0,0,0,0.85)`,
                  letterSpacing: 0.4 * u,
                }}>{pin.label}</div>
                {pin.sub ? (
                  <div style={{
                    display: "inline-block", marginTop: 4 * u, padding: `${3 * u}px ${12 * u}px`,
                    background: col, color: "#111", borderRadius: 6 * u,
                    fontFamily: TITLE_FONT, fontWeight: 900, fontSize: 22 * u,
                  }}>{pin.sub}</div>
                ) : null}
              </div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};
