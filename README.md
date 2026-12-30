# 3AM·BLR — Bengaluru After Hours

A sleek, mobile-responsive 3D nightlife & 3 AM survival atlas for **Greater Bengaluru** (`[[77.42, 12.74], [77.84, 13.25]]`) — powered by **All India Graph** open spatial data and live public feeds. Runs 100% client-side on GCP Cloud Run (`asia-southeast1`) at **`https://3am.allindiagraph.info`** with zero Ops/admin exposure.

## What's Inside (`~1.6 MB` static, `~280 KB` gzipped)
- **Locked to Greater Bengaluru:** Map bounds, zoom limits (`10.6–18`), dark outer spotlight mask, and live OpenSky flight box all focus on Greater Bengaluru (198 BBMP wards, Electronic City, up to Kempegowda Airport).
- **Live Real-Time Telemetry:** Overhead flights (`OpenSky Network`, 25s), live weather & cloud cover (`Open-Meteo`, 3m), lunar phase & illumination, and live countdown to the `05:00 IST` first Namma Metro train.
- **`public/data/pois.geojson` — ~4,489 BLR POIs:** craft breweries, pubs & bars, nightclubs, biryani/kebab, ice cream/desserts, late-night eats, public washrooms, cinemas, theatres, bowling/arcade, 24/7 cafes & gyms, K-GIS police stations, ER hospitals, 24/7 pharmacies, fire stations, Namma Metro stations, fuel, EV chargers, and ATMs.
- **`public/data/towers.geojson` — 1,400 real 3D Bengaluru skyscrapers** (`≥ 28m`).
- **`public/data/kia_buses.geojson` — 20 real 24/7 Vayu Vajra (`KIA-*`) airport bus corridors.**
- **`public/data/wards.geojson` — 198 BBMP wards** (Vitality, Streetlight Density from 548k poles, 3 AM dB & Sleep Grade, Bortle Dark-Sky).
- **`public/data/metro.geojson` + `metro_pulse.geojson` + `chokes.geojson`:** Namma Metro lines, 83 ridership-pulse stations, and 42 BTP/ASTraM surge bottlenecks.
- **`public/data/meta.json`:** Timestamp, bounds, and feature counts displayed in the Layers menu.

## Keeping Data Fresh
1. **Decoupled Cloud Data (zero redeploy):** The frontend fetches `https://storage.googleapis.com/aig-3am-blr-data/data/*.geojson` (and falls back automatically to bundled `/data/*.geojson`). A private weekly sync job refreshes wards, skyscrapers, police, fire, metro, chokes, and survival POIs directly to GCS.
2. **Weekly GitHub Action (OpenStreetMap):** `.github/workflows/refresh-data.yml` runs every Sunday (`21:30 UTC`) and refreshes Bengaluru nightlife POIs via `scripts/refresh_osm_pois.py` with Greater BLR clipping and count-drop safety checks.

## Local Preview
```bash
python3 -m http.server 8085 --directory public
```

## Deploy to GCP Cloud Run (`asia-southeast1`)
```bash
docker build -t asia-south1-docker.pkg.dev/<PROJECT_ID>/cloud-run-source-deploy/blr-3am:latest .
docker push asia-south1-docker.pkg.dev/<PROJECT_ID>/cloud-run-source-deploy/blr-3am:latest
gcloud run deploy blr-3am \
  --image asia-south1-docker.pkg.dev/<PROJECT_ID>/cloud-run-source-deploy/blr-3am:latest \
  --region asia-southeast1 --allow-unauthenticated
```
