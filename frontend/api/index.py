"""RoadAthena AI live API (Vercel serverless, FastAPI).

Same logic as backend/main.py, packaged inside the Vercel project root
(frontend/) so one deployment serves UI + API. Demo seed data is labelled;
in-memory store resets on cold start — swap for MongoDB in production.
Endpoints: /api/health /api/ambulances /api/incidents /api/demo/crash
"""
import heapq, itertools, math, time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

def haversine_km(a, b):
    R = 6371.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dphi = math.radians(b[0] - a[0]); dl = math.radians(b[1] - a[1])
    h = math.sin(dphi/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.asin(math.sqrt(h))

class RoadGraph:
    def __init__(self): self.nodes = {}; self.edges = {}
    def add_node(self, nid, lat, lon):
        self.nodes[nid] = (lat, lon); self.edges.setdefault(nid, [])
    def add_edge(self, a, b, speed_kmh=40.0):
        t = haversine_km(self.nodes[a], self.nodes[b]) / max(speed_kmh, 1) * 60.0
        self.edges[a].append((b, t)); self.edges[b].append((a, t))
    def route(self, start, goal, penalties=None):
        penalties = penalties or {}
        dist = {start: 0.0}; prev = {}; pq = [(0.0, start)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, 1e18): continue
            if u == goal: break
            for v, t in self.edges.get(u, []):
                nd = d + t * penalties.get(v, 1.0)
                if nd < dist.get(v, 1e18):
                    dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
        if goal not in dist: return None
        path = [goal]
        while path[-1] != start: path.append(prev[path[-1]])
        path.reverse()
        return {"path": path, "eta_min": round(dist[goal], 2),
                "coords": [self.nodes[n] for n in path]}

def demo_graph():
    g = RoadGraph(); base = (15.4909, 73.8278)  # Panaji, Goa demo grid
    for r in range(4):
        for c in range(4): g.add_node(f"N{r}{c}", base[0]+r*0.01, base[1]+c*0.01)
    for r in range(4):
        for c in range(4):
            if c < 3: g.add_edge(f"N{r}{c}", f"N{r}{c+1}", 40)
            if r < 3: g.add_edge(f"N{r}{c}", f"N{r+1}{c}", 35)
    return g

app = FastAPI(title="RoadAthena AI", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])
graph = demo_graph()
AMBULANCES = [
    {"id": "A-7", "node": "N00", "lat": 15.4909, "lon": 73.8278, "available": True},
    {"id": "A-3", "node": "N03", "lat": 15.4909, "lon": 73.8578, "available": False},
    {"id": "A-9", "node": "N30", "lat": 15.5209, "lon": 73.8278, "available": False},
]
incidents = []; _ids = itertools.count(1)
SEVERITY = {0: "normal", 1: "minor", 2: "moderate", 3: "severe", 4: "critical"}

class IncidentIn(BaseModel):
    lat: float; lon: float
    severity: int = Field(ge=0, le=4)
    confidence: float = Field(ge=0, le=1)
    node: str = "N22"; source: str = "cctv-demo"

def _path_eta(path,penalties=None):
    penalties=penalties or {}; total=0.0
    for a,b in zip(path,path[1:]):
        total+=dict(graph.edges[a])[b]*penalties.get(b,1.0)
    return round(total,2)

def dispatch(inc):
    avail=[a for a in AMBULANCES if a["available"]]
    if not avail: return {"ambulance":None,"route":None,"baseline":None}
    jam={"N01":2.0,"N11":2.0,"N12":2.0}  # demo congested corridor into crash node
    best=None
    for amb in avail:
        dyn=graph.route(amb["node"],inc["node"],penalties=jam)
        base=graph.route(amb["node"],inc["node"],penalties={"N10":1.01,"N20":1.01,"N21":1.01})  # static nav: main corridor
        if not dyn or not base: continue
        dyn={**dyn,"eta_min":_path_eta(dyn["path"],jam)}  # ETA incl. residual jam on chosen path
        base={**base,"eta_min":_path_eta(base["path"],jam)}  # baseline drives into the jam
        cand={"ambulance":amb,"route":dyn,"baseline":base}
        if best is None or dyn["eta_min"]<best["route"]["eta_min"]: best=cand
    return best or {"ambulance":None,"route":None,"baseline":None}

@app.get("/api/health")
@app.get("/health")
def health():
    return {"status": "ok", "service": "roadathena-api", "live": True,
            "incidents": len(incidents), "demo_seed_data": True}

@app.get("/api/ambulances")
def ambulances():
    return {"demo_data": True, "ambulances": AMBULANCES}

@app.get("/api/incidents")
def list_incidents():
    return {"incidents": incidents[-20:]}

@app.post("/api/incidents", status_code=201)
def create_incident(payload: IncidentIn):
    if payload.node not in graph.nodes:
        raise HTTPException(422, f"unknown node {payload.node}")
    inc = {"id": next(_ids), "ts": time.time(),
           "severity_label": SEVERITY[payload.severity],
           "dispatch_required": payload.severity >= 3, **payload.model_dump()}
    inc.update(dispatch(inc) if inc["dispatch_required"]
               else {"ambulance": None, "route": None, "baseline": None})
    incidents.append(inc)
    return inc

@app.post("/api/demo/crash", status_code=201)
def demo_crash(severity: int = 3):
    severity = min(max(severity, 0), 4)
    return create_incident(IncidentIn(lat=15.5109, lon=73.8478, severity=severity,
                                      confidence=0.92, node="N22"))
