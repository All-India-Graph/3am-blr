# 3AM·BLR — Bengaluru After Hours

A sleek, mobile-responsive 3D nightlife & 3 AM survival atlas for Bengaluru — powered by **All India Graph** open spatial data and live public feeds. Runs 100% client-side on GCP Cloud Run (`~$0/mo`) with zero Ops/admin exposure.

## What's Inside (`1.6 MB` static, `~280 KB` gzipped)
- **Live Real-Time Telemetry:** Overhead flights (`OpenSky Network`), live weather & cloud cover (`Open-Meteo`), lunar phase & illumination, and live countdown to the `05:00 IST` first Namma Metro train.
- **`public/data/pois.geojson` — 4,630 POIs:** 81 craft breweries, 392 pubs & bars, 6 nightclubs, 357 biryani/kebab spots, 208 ice-cream/dessert spots, 394 late-night eats, 391 public washrooms, 109 cinemas, 54 theatres, 28 bowling/arcade/escape/dance spots, 8 24/7 cafes, 8 24/7 gyms, 268 K-GIS police stations, 124 ER hospitals, 3 24/7 pharmacies, 67 fire stations, 88 Namma Metro stations, 812 fuel stations, 55 EV chargers, and 1,177 ATMs.
- **`public/data/towers.geojson` — 1,400 real 3D Bengaluru skyscrapers** (`≥ 28m`).
- **`public/data/kia_buses.geojson` — 20 real 24/7 Vayu Vajra (`KIA-*`) airport bus corridors.**
- **`public/data/wards.geojson` — 198 BBMP wards** (Nightlife Vitality, real BBMP Streetlight Density from 548k poles, 3 AM dB & Sleep Grade, Bortle Dark-Sky).
- **`public/data/metro.geojson` + `metro_pulse.geojson` + `chokes.geojson`:** Namma Metro lines, 83 ridership-pulse stations, and 42 BTP/ASTraM surge bottlenecks.

## Local Preview
```bash
python3 -m http.server 8085 --directory public
```

## Deploy to GCP Cloud Run (`asia-south1`)
```bash
docker build -t asia-south1-docker.pkg.dev/<PROJECT_ID>/cloud-run-source-deploy/blr-3am:latest .
docker push asia-south1-docker.pkg.dev/<PROJECT_ID>/cloud-run-source-deploy/blr-3am:latest
gcloud run deploy blr-3am \
  --image asia-south1-docker.pkg.dev/<PROJECT_ID>/cloud-run-source-deploy/blr-3am:latest \
  --region asia-south1 --allow-unauthenticated
```
