# 3AM·BLR — Bengaluru After Hours

A standalone, zero-backend nightlife & 3 AM survival atlas powered by **All India Graph** open spatial data — designed to run on GCP Cloud Run at ~$0/month with zero Ops/admin exposure.

## Included Public Data Snapshot (696 KB total, ~140 KB gzipped)
- **`public/data/pois.geojson`** — **2,988** Bengaluru nocturnal lifelines (`late_night_eats`, `pharmacy_24_7`, `emergency_hospital`, `police` [K-GIS], `fire` [K-GIS], `fuel_station`, `ev_charger`, `atm`, `metro` [Namma Metro]).
- **`public/data/wards.geojson`** — **198** BBMP wards with Evening Vitality, real BBMP Streetlight Density (`lights/km²` from 548k poles), 3 AM Noise (`dB` + Sleep Grade), NASA VIIRS Bortle Dark-Sky class, and late-night 5G Mobile Speeds (`Mbps`).
- **`public/data/metro.geojson`** — **42** Namma Metro line segments.

## Deploy to GCP Cloud Run (`asia-south1`)
```bash
gcloud run deploy blr-3am \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --platform managed
```

## Map a Custom Subdomain (e.g. `3am.allindiagraph.in`)
```bash
gcloud run domain-mappings create \
  --service blr-3am \
  --domain 3am.allindiagraph.in \
  --region asia-south1
```

## Local Preview
```bash
python3 -m http.server 8085 --directory public
```
