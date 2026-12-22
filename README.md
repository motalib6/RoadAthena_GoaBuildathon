# RoadAthena AI
**Intelligent Road Safety & Emergency Response** — Goa Buildathon 2027, Open Innovation (Team Deen Tech).

Automatic CCTV/video accident detection (hybrid YOLO), 5-tier severity grading (Class 0-4), live dispatcher dashboard (FastAPI WebSockets + MongoDB Change Streams) and congestion-aware ambulance routing (OSRM dynamic weights). A real-time perception layer above ERSS 112 / iRAD / RAMAS — not a replacement.

## Problem
India 2023: 4,80,583 accidents, 1,72,890 deaths; Goa: 2,846 accidents, 290 deaths (MoRTH 2023). Existing systems start after a human call or record after the event. RoadAthena targets the first 0-15 minutes.

## Architecture
CCTV/Video -> Hybrid YOLO + ByteTrack -> FastAPI -> MongoDB (2dsphere + Change Streams) -> OSRM dynamic routing -> React dispatcher console.

## Structure
- `vision/` YOLO detection + severity pipeline (scaffold)
- `backend/` FastAPI + WebSocket alert service (scaffold)
- `frontend/` React dispatcher console (scaffold)
- `docs/REFERENCES.md` research papers, datasets, APIs

## MVP (36h)
Video sample -> YOLO accident detection -> incident pin -> nearest ambulance (seeded demo data, labelled demo) -> dynamic route vs baseline -> dashboard alert.

## Honesty notes
Demo/seeded data is labelled demo. No measured accuracy or response-time claim until evaluated on held-out data.

## Run it
```bash
pip install -r requirements-dev.txt
uvicorn backend.main:app --reload        # API + WebSocket on :8000
curl -X POST localhost:8000/demo/crash   # simulate Class-3 crash -> dispatch + route
cd frontend && npm install && npm run dev  # dispatcher console :5173
python vision/detect.py                  # severity demo (heuristic, no weights)
pytest -q                                # 5 tests
```
## API
`GET /health` · `GET /ambulances` · `GET/POST /incidents` · `POST /demo/crash` · `WS /ws/alerts`
Severity >=3 auto-dispatches nearest ambulance with congestion-penalised dynamic route + baseline ETA comparison.
