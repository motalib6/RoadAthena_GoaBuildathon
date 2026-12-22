# RoadAthena AI — Resources
Goa Buildathon, Open Innovation. AI accident detection + traffic-aware ambulance routing.
Compiled 22 Dec 2026. Honest notes: vendor/demo claims marked unverified; do not present them as measured results.

## Problem stats (sourced)
- India 2023: 4,80,583 road accidents, 1,72,890 deaths, 4,62,825 injured — MoRTH "Road Accidents in India 2023", via Rajya Sabha answer 3 Dec 2025. ~1,317 accidents / 474 deaths per day. Overspeeding 68.1% of deaths; two-wheeler users 44.8% of fatalities; pedestrians 20.4%. Source: https://sansad.in/getFile/annex/269/AU439_GizQX2.pdf?source=pqars and https://www.business-standard.com/india-news/india-road-accidents-deaths-injuries-report-road-highway-ministry-nitin-gadkari-125082801527_1.html
- Goa 2023: 2,846 accidents, 290 deaths (same MoRTH annexure) — useful local angle for Goa Buildathon.
- Golden hour: first hour after crash crucial; KGMU Lucknow study found first intervention within 1h associated with lower mortality odds (adjusted OR 0.172). Source: https://www.ovid.com/jnls/jssr/fulltext/10.4103/jssrp.jssrp_20_23~prehospital-care-in-road-traffic-accident-cases — cite as association, not guarantee.

## Research papers
1. Real-time rapid accident detection, Bangladesh — YOLOv11 vs v9/v10, 9,000 labelled images, precision 1.0 / mAP50 0.994 / 19.93ms per frame (their dataset, likely optimistic). Heliyon 2025. https://pmc.ncbi.nlm.nih.gov/articles/PMC11869112/
2. Real-Time Accident Detection in Traffic Surveillance Using Deep Learning — YOLOv4 + Kalman/Hungarian tracking + trajectory conflict analysis; dataset on GitHub hadi-ghnd/AccidentDetection. arXiv:2208.06461. https://www.researchgate.net/publication/362707215_Real-Time_Accident_Detection_in_Traffic_Surveillance_Using_Deep_Learning
3. TUM Traffic Accid3nD — large real highway accident dataset, roadside camera+LiDAR, YOLOv8 learning-based + rule-based; YOLOv8 custom set 3,725 images. https://arxiv.org/html/2502.00402v1
4. YOLOv9 backbone enhancements for accident detection — 250 videos, ~3,000 annotated frames, mAP50 0.35→0.50 (shows real difficulty, honest baseline). https://www.mdpi.com/2079-9292/15/10/2178/pdf
5. Real-Time Road Accident Detection and Severity Assessment Using IoU — YOLO v5/v8/v11 adaptive switching, code github.com/772003pranav/Accident-Detection. https://www.amrita.edu/publication/real-time-road-accident-detection-and-severity-assessment-using-iou-and-deep-learning-models/

## Datasets
- Kaggle Accident Detection from CCTV Footage (ckay16): 469 accident + 526 non-accident images, train/test/val. Small — good for MVP demo, not production. https://www.kaggle.com/datasets/ckay16/accident-detection-from-cctv-footage
- Roboflow Project Suraa accident detection: 3,200+ annotated images, CC BY 4.0, YOLOv8. https://universe.roboflow.com/project-suraa/accident-detection-model-j7dom
- Roboflow Accident/Non-accident labelled dataset, public domain. https://universe.roboflow.com/sweats-workspace/accident-and-non-accident-label-image-dataset-lhvh0
- TUMTraf-Accid3nD (above) — highway only, heavy; reference, not 36h training set.

## Existing solutions / apps (comparative analysis)
- ERSS 112 / 108 ambulance (India govt): single emergency number 112, 108 ambulance in most states; call-based, no automatic camera detection. RoadAthena complements, does not replace. Verify at 112.gov.in before pitching.
- MedCab MCHRS (Play Store): ambulance emergency mode alerts traffic police, live-traffic fastest route, control-room dashboard. No public accident-detection claim found. https://play.google.com/store/apps/details?id=com.medcab.traffic
- Save A Life Maps (Devpost hackathon prototype, 2022): notifies road users on ambulance path to clear way, Google Maps routing. Prototype, not deployed product. https://devpost.com/software/save-a-life-maps-lj0c5z
- ResqRoute (ATS Global case study): Flutter patient/paramedic apps + React dispatch + FastAPI + Firebase GPS + Google Maps traffic routing; vendor claims 35% arrival reduction in pilot — UNVERIFIED vendor claim, cite as such. https://atsglobal.in/work/mobile-engineering/resqroute-emergency-ambulance-response
- TiNova Health emergency protocol: AI dispatch claims — marketing page, unverified. https://www.tinovahealth.com/emergency.html
- Gap RoadAthena fills: automatic CCTV/video incident detection (no caller needed) + congestion-aware route + dashboard in one loop. Existing apps mostly start after a human call/SOS.

## APIs / tech
- Google Routes API: TRAFFIC_AWARE / TRAFFIC_AWARE_OPTIMAL routing, duration/distance/polyline; pay-as-you-go, needs API key + billing. https://developers.google.com/maps/documentation/routes/compute_route_directions
- Free fallback for hackathon: OSRM (OpenStreetMap routing, no live traffic) + Leaflet map; label honestly "no live traffic in demo" if used. (No URL verified in this run — check project-osrm.org.)
- Ultralytics YOLOv8/YOLO11, OpenCV for video pipeline; FastAPI backend; React dashboard; MongoDB/Postgres for incidents.
- Traffic prediction MVP: start rule-based (vehicle count + speed estimate from tracking) — do not claim ML traffic prediction unless actually trained.

## GitHub repos (reference only — check licence, do not copy blindly)
- https://github.com/mohesh05/AI-ADAS-Computer-Vision-System — YOLOv8 ADAS, collision warning, pothole.
- https://github.com/collabdoor/road-anomaly-detection — YOLOv8 pothole/crack, Apache-2.0, trained weights + metrics (mAP50 0.733).
- shyamg090/Vision_Based_Accident_Detection — YOLOv8 single-class Accident, best.pt/ONNX (via DeepWiki summary; verify repo directly).
- hadi-ghnd/AccidentDetection — dataset from paper #2.
- 772003pranav/Accident-Detection — code from paper #5.

## 36h MVP scope (honest)
Video upload/CCTV sample → YOLO accident detection → incident pin on map → nearest hospital/ambulance (seeded data, labelled demo) → traffic-aware route (Google if key, else OSRM) → React dashboard alert. Seed/demo data must be labelled demo in pitch.
