<div align="center">

# 🚦 RoadAthena AI

### Intelligent Road Safety & Emergency Response

**Goa Buildathon 2027 · Open Innovation · Team Deen Tech**

Automatic accident detection from CCTV/video, severity grading, live dispatcher alerts and congestion-aware ambulance routing — a real-time perception layer above ERSS 112 / iRAD / RAMAS, not a replacement.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688)
![React](https://img.shields.io/badge/React-frontend-61DAFB)
![YOLO](https://img.shields.io/badge/YOLO-vision-orange)
![MongoDB](https://img.shields.io/badge/MongoDB-database-47A248)
![OSRM](https://img.shields.io/badge/OSRM-routing-purple)
![Status](https://img.shields.io/badge/status-MVP-yellow)

**Detect → Grade → Alert → Route**

### 🌐 Live: [roadathena.vercel.app](https://roadathena.vercel.app/) · API: [/api/health](https://roadathena.vercel.app/api/health)
Frontend + FastAPI serverless backend (`frontend/api/index.py`) deploy together on Vercel from this repo. Mirror: [GitHub Pages](https://motalib6.github.io/RoadAthena_GoaBuildathon/) (UI, demo fallback).

</div>

---

## 📌 Problem

India 2023: **4,80,583 accidents, 1,72,890 deaths**. Goa: **2,846 accidents, 290 deaths** (MoRTH 2023).

Existing systems start after a human phone call, or record the accident after the event. RoadAthena targets the critical **first 0–15 minutes**.

## ✨ Features

| Feature | What it does |
|---|---|
| 🎥 Accident detection | Hybrid YOLO pipeline on CCTV/video frames |
| 🚨 Severity grading | 5-tier Class 0–4 damage grading |
| ⚡ Live alerts | FastAPI WebSockets push alerts to dispatcher console |
| 🚑 Smart routing | Congestion-aware dynamic route vs static baseline |
| 🗺️ Dispatcher dashboard | React console with incident pin + route comparison |
| 🔗 Govt integration-ready | Designed to feed ERSS 112 / iRAD / RAMAS via APIs |

## 🏗️ Architecture

```text
CCTV / Video Feed
        │
        ▼
Hybrid YOLO + ByteTrack
        │
        ▼
FastAPI Telemetry Core  →  MongoDB (2dsphere + Change Streams)
        │
        ▼
Dynamic Routing (OSRM-style weighted graph)
        │
        ▼
React Dispatcher Console
```

## 🖥️ Demo

> Demo/seeded data is labelled **demo**. No measured accuracy claim until evaluated on held-out data.

1. Open dispatcher console
2. Trigger **Demo Crash** (Class-3)
3. Nearest ambulance auto-dispatches
4. Baseline vs dynamic route comparison shown

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python 3.11, FastAPI, WebSockets |
| Vision | Ultralytics YOLO, OpenCV, ByteTrack |
| Database | MongoDB, 2dsphere, Change Streams |
| Routing | OSRM / weighted Dijkstra |
| Datasets | RDD2022, Kaggle CCTV, Roboflow |

## 🚀 Run Locally

```bash
pip install -r requirements-dev.txt
uvicorn backend.main:app --reload
curl -X POST localhost:8000/demo/crash
cd frontend && npm install && npm run dev
python vision/detect.py
pytest -q
```

## 🔌 API

`GET /health` · `GET /ambulances` · `GET/POST /incidents` · `POST /demo/crash` · `WS /ws/alerts`

## 📁 Structure

```text
backend/    FastAPI + routing engine
vision/     YOLO detection + severity pipeline
frontend/   React dispatcher console
tests/      pytest suite (5 tests)
docs/       research references
```

## 📚 References

Full list: [docs/REFERENCES.md](docs/REFERENCES.md) — MoRTH 2023, YOLOv11 Heliyon 2025, TUM Accid3nD, RDD2022, OSRM.

## ⚠️ Honesty Notes

Seeded/demo data is labelled demo. Severity heuristic without trained weights is not claimed as measured accuracy.

---

<div align="center"><b>RoadAthena AI — Detect. Grade. Alert. Route.</b></div>
