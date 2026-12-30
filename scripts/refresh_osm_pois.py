#!/usr/bin/env python3
"""Refresh Bengaluru nightlife POIs from public OpenStreetMap Overpass API.

Preserves curated reference categories (police, fire, metro) already in
public/data/pois.geojson, enforces Greater BLR bounding box, and refuses to
overwrite existing data if Overpass returns fewer POIs than safety thresholds.
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "public" / "data"
POIS_PATH = DATA_DIR / "pois.geojson"
META_PATH = DATA_DIR / "meta.json"

# Greater Bengaluru bounding box (south, west, north, east)
MIN_LAT, MIN_LON, MAX_LAT, MAX_LON = 12.74, 77.42, 13.25, 77.84

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

PRESERVED_CATS = {"police", "fire", "metro"}
MIN_TOTAL_POIS = 2500

BBOX = f"{MIN_LAT},{MIN_LON},{MAX_LAT},{MAX_LON}"
QUERY = f"""
[out:json][timeout:120];
(
  nwr["craft"="brewery"]({BBOX});
  nwr["amenity"="pub"]({BBOX});
  nwr["amenity"="bar"]({BBOX});
  nwr["amenity"="nightclub"]({BBOX});
  nwr["amenity"="biergarten"]({BBOX});
  nwr["amenity"="ice_cream"]({BBOX});
  nwr["amenity"="cinema"]({BBOX});
  nwr["amenity"="theatre"]({BBOX});
  nwr["amenity"="toilets"]({BBOX});
  nwr["amenity"="hospital"]["emergency"="yes"]({BBOX});
  nwr["amenity"="pharmacy"]["opening_hours"~"24/7"]({BBOX});
  nwr["amenity"="cafe"]["opening_hours"~"24/7|00:00|01:00|02:00|03:00"]({BBOX});
  nwr["amenity"="fast_food"]["opening_hours"~"24/7|00:00|01:00|02:00|03:00"]({BBOX});
  nwr["amenity"="restaurant"]["opening_hours"~"24/7|00:00|01:00|02:00|03:00"]({BBOX});
  nwr["amenity"="restaurant"]["cuisine"~"biryani|kebab|hyderabadi"]({BBOX});
  nwr["amenity"="fast_food"]["cuisine"~"biryani|kebab|hyderabadi"]({BBOX});
  nwr["amenity"="fuel"]({BBOX});
  nwr["amenity"="charging_station"]({BBOX});
  nwr["amenity"="atm"]({BBOX});
  nwr["leisure"="bowling_alley"]({BBOX});
  nwr["leisure"="amusement_arcade"]({BBOX});
  nwr["leisure"="escape_game"]({BBOX});
  nwr["leisure"="fitness_centre"]["opening_hours"~"24/7"]({BBOX});
);
out center tags;
""".strip()


def in_blr(lon: float, lat: float) -> bool:
    return MIN_LON <= lon <= MAX_LON and MIN_LAT <= lat <= MAX_LAT


def classify(tags: dict) -> str | None:
    amenity = tags.get("amenity", "")
    leisure = tags.get("leisure", "")
    craft = tags.get("craft", "")
    cuisine = (tags.get("cuisine") or "").lower()
    name_l = (tags.get("name") or "").lower()
    hrs = (tags.get("opening_hours") or "").lower()

    if craft == "brewery" or "microbrewery" in name_l or "brewpub" in name_l:
        return "brewery"
    if amenity == "nightclub":
        return "club"
    if amenity in ("pub", "bar", "biergarten"):
        return "pub_bar"
    if amenity == "ice_cream":
        return "ice_cream"
    if amenity == "cinema":
        return "cinema"
    if amenity == "theatre":
        return "theatre"
    if amenity == "toilets":
        return "washroom"
    if amenity == "hospital":
        return "emergency_hospital"
    if amenity == "pharmacy":
        return "pharmacy_24_7"
    if amenity == "cafe":
        return "cafe_247"
    if amenity == "fuel":
        return "fuel_station"
    if amenity == "charging_station":
        return "ev_charger"
    if amenity == "atm":
        return "atm"
    if leisure == "fitness_centre":
        return "gym_247"
    if leisure in ("bowling_alley", "amusement_arcade", "escape_game"):
        return "play"
    if amenity in ("restaurant", "fast_food"):
        if "biryani" in cuisine or "kebab" in cuisine or "biryani" in name_l or "kebab" in name_l:
            return "biryani"
        if hrs:
            return "late_night_eats"
    return None


def fetch_overpass() -> list[dict]:
    data = urllib.parse.urlencode({"data": QUERY}).encode("utf-8")
    last_err = None
    for url in OVERPASS_ENDPOINTS:
        try:
            req = urllib.request.Request(
                url,
                data=data,
                headers={"User-Agent": "3AM-BLR-Refresh/1.0 (+https://3am.allindiagraph.info)"},
            )
            with urllib.request.urlopen(req, timeout=130) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                els = payload.get("elements", [])
                if els:
                    print(f"Fetched {len(els)} elements from {url}")
                    return els
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            print(f"Overpass endpoint failed ({url}): {exc}", file=sys.stderr)
    raise RuntimeError(f"All Overpass endpoints failed: {last_err}")


def main() -> int:
    existing = json.loads(POIS_PATH.read_text(encoding="utf-8"))
    preserved: list[dict] = []
    seen: set[tuple[str, str, int, int]] = set()

    for feat in existing.get("features", []):
        props = feat.get("properties") or {}
        coords = (feat.get("geometry") or {}).get("coordinates") or []
        if len(coords) < 2:
            continue
        lon, lat = float(coords[0]), float(coords[1])
        if not in_blr(lon, lat):
            continue
        cat = props.get("c")
        if cat in PRESERVED_CATS:
            key = (cat, (props.get("n") or "").strip().lower(), round(lat * 10000), round(lon * 10000))
            if key not in seen:
                seen.add(key)
                preserved.append(feat)

    elements = fetch_overpass()
    refreshed: list[dict] = []
    for el in elements:
        tags = el.get("tags") or {}
        cat = classify(tags)
        if not cat:
            continue
        lat = el.get("lat") if el.get("lat") is not None else (el.get("center") or {}).get("lat")
        lon = el.get("lon") if el.get("lon") is not None else (el.get("center") or {}).get("lon")
        if lat is None or lon is None:
            continue
        lat, lon = float(lat), float(lon)
        if not in_blr(lon, lat):
            continue
        name = (tags.get("name") or tags.get("operator") or tags.get("brand") or cat.replace("_", " ").title()).strip()
        hrs = tags.get("opening_hours") or None
        h24 = bool(
            (hrs and "24/7" in hrs.lower())
            or cat in ("emergency_hospital", "pharmacy_24_7", "gym_247", "cafe_247")
        )
        key = (cat, name.lower(), round(lat * 10000), round(lon * 10000))
        if key in seen:
            continue
        seen.add(key)
        refreshed.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(lat, 6)]},
                "properties": {"n": name[:90], "c": cat, "h24": h24, "hrs": hrs[:80] if hrs else None},
            }
        )

    merged = preserved + refreshed
    print(f"Preserved={len(preserved)} Refreshed={len(refreshed)} Total={len(merged)}")
    if len(merged) < MIN_TOTAL_POIS:
        print(f"Refusing to overwrite pois.geojson: total {len(merged)} < {MIN_TOTAL_POIS}", file=sys.stderr)
        return 1

    # Also guard against accidental huge drop relative to current snapshot
    prev_len = len(existing.get("features", []))
    if prev_len > 0 and len(merged) < int(prev_len * 0.70):
        print(f"Refusing to overwrite pois.geojson: dropped >30% ({prev_len} -> {len(merged)})", file=sys.stderr)
        return 1

    POIS_PATH.write_text(
        json.dumps({"type": "FeatureCollection", "features": merged}, separators=(",", ":")),
        encoding="utf-8",
    )

    counts = {}
    for fp in sorted(glob.glob(str(DATA_DIR / "*.geojson"))):
        name = Path(fp).stem
        counts[name] = len(json.loads(Path(fp).read_text(encoding="utf-8")).get("features", []))

    meta = {
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "osm-overpass+aig-reference",
        "bounds": [[MIN_LON, MIN_LAT], [MAX_LON, MAX_LAT]],
        "counts": counts,
    }
    META_PATH.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("Updated meta.json:", json.dumps(meta))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
