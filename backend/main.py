"""RoadAthena AI backend - FastAPI ingestion, severity dispatch, dynamic routing, WebSocket alerts.
Run: uvicorn backend.main:app --reload  (from repo root)
Demo seed data is labelled demo; replace in-memory store with MongoDB (2dsphere +
Change Streams) and RoadGraph with OSRM for production."""
import itertools, time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
try:
    from backend.routing import RoadGraph, demo_graph, haversine_km
except ImportError:  # running inside backend/
    from routing import RoadGraph, demo_graph, haversine_km

app=FastAPI(title="RoadAthena AI",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"])
graph=demo_graph()
# Seeded DEMO ambulances/hospitals (Panaji area) - not real fleet data.
AMBULANCES=[{"id":"A-7","node":"N00","lat":15.4909,"lon":73.8278,"available":True},
            {"id":"A-3","node":"N03","lat":15.4909,"lon":73.8578,"available":True},
            {"id":"A-9","node":"N30","lat":15.5209,"lon":73.8278,"available":True}]
incidents=[]; _ids=itertools.count(1); clients=set()
SEVERITY={0:"normal",1:"minor",2:"moderate",3:"severe",4:"critical"}
class IncidentIn(BaseModel):
    lat:float; lon:float; severity:int=Field(ge=0,le=4); confidence:float=Field(ge=0,le=1)
    node:str="N22"; source:str="cctv-demo"
def nearest_ambulance(lat,lon):
    avail=[a for a in AMBULANCES if a["available"]]
    return min(avail,key=lambda a:haversine_km((lat,lon),(a["lat"],a["lon"]))) if avail else None
def dispatch(inc):
    amb=nearest_ambulance(inc["lat"],inc["lon"])
    if not amb: return {"ambulance":None,"route":None,"baseline":None}
    # Dynamic: penalise the crash node heavily; baseline: no penalties (into the jam).
    dynamic=graph.route(amb["node"],inc["node"],penalties={inc["node"]:1.0})
    # route TO incident: penalise intermediate jam nodes around incident instead
    jam={n:6.0 for n in graph.nodes if n!=inc["node"] and haversine_km(graph.nodes[n],graph.nodes[inc["node"]])<1.6}
    dynamic=graph.route(amb["node"],inc["node"],penalties=jam)
    baseline=graph.route(amb["node"],inc["node"])
    return {"ambulance":amb,"route":dynamic,"baseline":baseline}
@app.get("/health")
def health(): return {"status":"ok","service":"roadathena","incidents":len(incidents)}
@app.get("/ambulances")
def ambulances(): return {"demo_data":True,"ambulances":AMBULANCES}
@app.get("/incidents")
def list_incidents(): return {"incidents":incidents}
@app.post("/incidents",status_code=201)
async def create_incident(payload:IncidentIn):
    if payload.node not in graph.nodes: raise HTTPException(422,f"unknown node {payload.node}")
    inc={"id":next(_ids),"ts":time.time(),"severity_label":SEVERITY[payload.severity],
         "dispatch_required":payload.severity>=3,**payload.model_dump()}
    inc.update(dispatch(inc) if inc["dispatch_required"] else {"ambulance":None,"route":None,"baseline":None})
    incidents.append(inc)
    for ws in list(clients):
        try: await ws.send_json({"type":"incident","incident":inc})
        except Exception: clients.discard(ws)
    return inc
@app.post("/demo/crash",status_code=201)
async def demo_crash():
    return await create_incident(IncidentIn(lat=15.5109,lon=73.8478,severity=3,confidence=0.92,node="N22"))
@app.websocket("/ws/alerts")
async def alerts(ws:WebSocket):
    await ws.accept(); clients.add(ws)
    try:
        await ws.send_json({"type":"connected","incidents":len(incidents)})
        while True: await ws.receive_text()
    except WebSocketDisconnect: clients.discard(ws)
