"""Local free GeoJSON borders & SVG flag library helper for GeoGlobe scenes.

Downloads (once, cached in library/geo/) public-domain Natural Earth country polygons and provides helpers
to copy slim GeoJSON + needed country SVG flags into <project>/build/geo/.
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEO_LIB = ROOT / "library" / "geo"
FLAG_SRC = ROOT / "engine" / "node_modules" / "flag-icons" / "flags" / "4x3"
WORKER_SRC = ROOT / "engine" / "node_modules" / "maplibre-gl" / "dist" / "maplibre-gl-worker.mjs"

SOURCES = {
    "countries_110m.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson",
    "countries_50m.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
    "subunits_50m.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_map_subunits.geojson",
}


# extra Natural Earth / plate layers used by GeoGlobe device pack V2 (map.layers, dots.cities_min_pop); downloaded once
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
EXTRA = {
    "ne_50m_graticules_10.geojson": NE + "ne_50m_graticules_10.geojson",
    "ne_10m_rivers_lake_centerlines.geojson": NE + "ne_10m_rivers_lake_centerlines.geojson",
    "ne_10m_lakes.geojson": NE + "ne_10m_lakes.geojson",
    "ne_10m_populated_places_simple.geojson": NE + "ne_10m_populated_places_simple.geojson",
    "tectonic_boundaries.geojson": "https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/PB2002_boundaries.json",
}


def ensure_extra(name: str) -> Path | None:
    """Path of an EXTRA layer in library/geo/, downloading it the first time. None if unknown or offline."""
    dst = GEO_LIB / name
    if dst.exists():
        return dst
    url = EXTRA.get(name)
    if not url:
        return None
    try:
        import requests
        GEO_LIB.mkdir(parents=True, exist_ok=True)
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        dst.write_bytes(r.content)
        return dst
    except Exception:
        return None


def ensure_geo_lib():
    """Ensure Natural Earth slim GeoJSON files exist in library/geo/."""
    import requests

    GEO_LIB.mkdir(parents=True, exist_ok=True)
    info = {}
    for name, url in SOURCES.items():
        raw = GEO_LIB / name
        slim = GEO_LIB / name.replace(".geojson", "_slim.geojson")
        if not raw.exists():
            r = requests.get(url, timeout=45)
            r.raise_for_status()
            raw.write_bytes(r.content)
        if not slim.exists():
            data = json.loads(raw.read_text(encoding="utf-8"))
            feats = []
            for f in data.get("features", []):
                pr = f.get("properties", {})
                iso2 = (pr.get("ISO_A2_EH") or pr.get("ISO_A2") or "").upper()
                iso3 = (pr.get("SU_A3") or pr.get("ISO_A3_EH") or pr.get("ISO_A3") or "").upper()
                if iso2 == "-99":
                    iso2 = ""
                feats.append({
                    "type": "Feature",
                    "geometry": f["geometry"],
                    "properties": {
                        "iso2": iso2,
                        "iso3": iso3,
                        "name": pr.get("SUBUNIT") or pr.get("NAME") or pr.get("ADMIN") or "",
                        "admin": pr.get("ADMIN") or "",
                        "area_km2": round(float(pr.get("AREA_SQKM") or 0), 1) if pr.get("AREA_SQKM") else None,
                    },
                })
            slim.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")), encoding="utf-8")
        info[slim.name] = slim.stat().st_size // 1024
    return info


def prepare_build_geo(build_dir: Path, codes: set[str] | None = None):
    """Copy slim 50m countries + subunits GeoJSON + MapLibre worker + requested ISO2 flag SVGs into build/geo/."""
    ensure_geo_lib()
    dst = build_dir / "geo"
    dst.mkdir(parents=True, exist_ok=True)
    c_data = json.loads((GEO_LIB / "countries_50m_slim.geojson").read_text(encoding="utf-8"))
    s_data = json.loads((GEO_LIB / "subunits_50m_slim.geojson").read_text(encoding="utf-8"))
    # Include constituent subunits (England, Wales, Scotland, N. Ireland, etc.) whose iso3 isn't already in countries
    seen = {f["properties"]["iso3"] for f in c_data["features"] if f["properties"].get("iso3")}
    merged = list(c_data["features"])
    for sf in s_data["features"]:
        if sf["properties"].get("iso3") and sf["properties"]["iso3"] not in seen:
            merged.append(sf)
            seen.add(sf["properties"]["iso3"])
    (dst / "countries.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": merged}, separators=(",", ":")), encoding="utf-8")
    if WORKER_SRC.exists():
        shutil.copy2(WORKER_SRC, dst / "maplibre-worker.js")
    flags_dst = dst / "flags"
    flags_dst.mkdir(exist_ok=True)
    if FLAG_SRC.exists():
        wanted = {c.lower() for c in codes} if codes else None
        for p in FLAG_SRC.glob("*.svg"):
            if wanted is None or p.stem.lower() in wanted:
                shutil.copy2(p, flags_dst / p.name)
    return dst


if __name__ == "__main__":
    res = ensure_geo_lib()
    flags = len(list(FLAG_SRC.glob("*.svg"))) if FLAG_SRC.exists() else 0
    print("Geo lib ready:", res, "flags:", flags)
