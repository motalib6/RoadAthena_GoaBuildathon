
import React, { useCallback, useEffect, useState } from "react";
const API = import.meta.env.VITE_API ||
  (location.hostname === "localhost" ? "http://localhost:8000" : "/api");
const DEMO = { id:0, severity:3, severity_label:"severe", confidence:0.92, node:"N22",
  ambulance:{id:"A-7"}, route:{eta_min:6.4,path:["N00","N10","N20","N21","N22"]},
  baseline:{eta_min:9.1,path:["N00","N01","N11","N12","N22"]} };
function RouteMap({inc}){
  const pts=p=>p.map(n=>[50+ +n[2]*95,270- +n[1]*75].join(",")).join(" ");
  const xy=n=>[50+ +n[2]*95,270- +n[1]*75];
  return (<svg viewBox="0 0 400 320" className="map" role="img" aria-label="Ambulance route map">
    {[0,1,2,3].map(i=>(<g key={i} stroke="#c7d7f2" strokeWidth="12" strokeLinecap="round">
      <line x1={50+i*95} y1="30" x2={50+i*95} y2="285"/><line x1="25" y1={270-i*75} x2="360" y2={270-i*75}/></g>))}
    {inc.baseline&&<polyline points={pts(inc.baseline.path)} fill="none" stroke="#ff2d55" strokeWidth="6" strokeDasharray="9 7" strokeLinecap="round"/>}
    {inc.route&&<polyline points={pts(inc.route.path)} fill="none" stroke="#00c853" strokeWidth="8" strokeLinecap="round" strokeLinejoin="round"/>}
    {inc.route?.path?.map(n=>{const[x,y]=xy(n);return <circle key={n} cx={x} cy={y} r="6" fill="#fff" stroke="#00c853" strokeWidth="4"/>;})}
    <text x="222" y="95" fontSize="30">⚠️</text>
    <text x="24" y="305" fontSize="16" fontWeight="800">🚑 {inc.ambulance?.id||"—"}</text>
    <text x="18" y="22" fontSize="13" fill="#ff2d55" fontWeight="800">- - BASELINE · INTO JAM</text>
    <text x="205" y="22" fontSize="13" fill="#008a3c" fontWeight="900">— ROADATHENA ROUTE</text>
  </svg>);
}
export default function App(){
  const[inc,setInc]=useState(DEMO);const[live,setLive]=useState(false);
  const[health,setHealth]=useState(null);const[ambulances,setAmbulances]=useState([]);
  const[feed,setFeed]=useState([]);const[busy,setBusy]=useState(false);
  const refresh=useCallback(async()=>{
    try{
      const h=await(await fetch(API+"/health")).json();
      setHealth(h);setLive(h.status==="ok");
      const a=await(await fetch(API+"/ambulances")).json();setAmbulances(a.ambulances||[]);
      const f=await(await fetch(API+"/incidents")).json();
      setFeed((f.incidents||[]).slice().reverse());
      if(f.incidents?.length)setInc(f.incidents[f.incidents.length-1]);
    }catch{setLive(false);}
  },[]);
  useEffect(()=>{refresh();const t=setInterval(refresh,6000);return()=>clearInterval(t);},[refresh]);
  const simulate=async(severity)=>{
    setBusy(true);
    try{
      const r=await fetch(`${API}/demo/crash?severity=${severity}`,{method:"POST"});
      if(!r.ok)throw new Error(r.status);
      setInc(await r.json());setLive(true);refresh();
    }catch{setInc({...DEMO,id:Date.now(),severity});setLive(false);}
    setBusy(false);
  };
  const saved=inc.route&&inc.baseline?(inc.baseline.eta_min-inc.route.eta_min).toFixed(1):null;
  return (<main>
    <div className="marquee" aria-hidden="true"><span>DETECT ✦ GRADE ✦ ALERT ✦ ROUTE ✦ GOLDEN HOUR ✦ DETECT ✦ GRADE ✦ ALERT ✦ ROUTE ✦ GOLDEN HOUR ✦&nbsp;</span></div>
    <header className="hero">
      <div className="hero-copy">
        <p className="eyebrow">★ GOA BUILDATHON · OPEN INNOVATION ★</p>
        <h1>ROAD<span>ATHENA</span><em>AI</em></h1>
        <p className="sub">CCTV crash detection. Severity grading. Congestion-aware ambulance routing.
          <b> Every minute of the golden hour, fought for.</b></p>
        <div className="chips"><span>YOLO VISION</span><span>FASTAPI</span><span>REACT</span><span>DYNAMIC ROUTING</span></div>
      </div>
      <div className={`badge ${live?"on":"off"}`} role="status">
        <strong>{live?"● LIVE API":"● DEMO MODE"}</strong>
        <small>{live?"Vercel serverless FastAPI · /api/health OK":"Backend unreachable — labelled demo data"}</small>
        <span className="sticker">{live?"ONLINE":"OFFLINE"}</span>
      </div>
    </header>
    <section className="kpis" aria-label="Key numbers">
      <div className="kpi pink"><b>{health?.incidents??feed.length}</b><span>INCIDENTS · LIVE API</span></div>
      <div className="kpi yellow"><b>{ambulances.length||3}</b><span>AMBULANCES TRACKED*</span></div>
      <div className="kpi cyan"><b>{inc.route?.eta_min??"—"}<small> min</small></b><span>ROADATHENA ETA</span></div>
      <div className="kpi green"><b>{saved?`−${saved}`:"—"}<small> min</small></b><span>SAVED VS JAM ROUTE</span></div>
    </section>
    <section className="actions">
      <span className="actions-label">SIMULATE CCTV CRASH →</span>
      <button disabled={busy} onClick={()=>simulate(2)}>CLASS 2 · MODERATE</button>
      <button disabled={busy} className="danger" onClick={()=>simulate(3)}>▶ CLASS 3 · SEVERE</button>
      <button disabled={busy} className="danger2" onClick={()=>simulate(4)}>CLASS 4 · CRITICAL</button>
    </section>
    <section className="grid">
      <article className="card alert">
        <span className="tag">⚠ LIVE ALERT</span>
        <h2>CRASH!<br/>Class {inc.severity} · {inc.severity_label}</h2>
        <p>Node <b>{inc.node}</b> · confidence <b>{(inc.confidence*100).toFixed(0)}%</b> ·
          ambulance <b>{inc.ambulance?.id||"not dispatched (below Class 3)"}</b></p>
        {inc.route?<>
          <p className="eta">{inc.route.eta_min} min <span>vs {inc.baseline?.eta_min} min baseline</span></p>
          <p><b>Route:</b> {inc.route.path.join(" → ")}</p>
          <p className="muted">Baseline: {inc.baseline?.path.join(" → ")}</p>
        </>:<p className="muted">Below dispatch threshold — logged for blackspot analysis, no ambulance sent.</p>}
        <h3>🚑 FLEET*</h3>
        <ul className="fleet">{(ambulances.length?ambulances:[{id:"A-7",node:"N00",available:true}]).map(a=>
          <li key={a.id}><b>{a.id}</b> · node {a.node} · {a.available?"available":"busy"}</li>)}</ul>
      </article>
      <article className="card mapcard"><span className="tag blue">ROUTE MAP</span><RouteMap inc={inc}/></article>
    </section>
    <section className="grid">
      <article className="card how">
        <h3>HOW IT WORKS</h3>
        <ol className="steps">
          <li><b>DETECT</b> — YOLO on existing CCTV spots collisions &amp; lane blockage</li>
          <li><b>GRADE</b> — severity Class 0–4 from damage / overlap heuristics</li>
          <li><b>ALERT</b> — FastAPI pushes the incident to the dispatcher console</li>
          <li><b>ROUTE</b> — Dijkstra re-weights jam segments; ambulance skips gridlock</li>
        </ol>
        <p className="muted">A perception layer above iRAD / RAMAS / ERSS 112 — not a replacement.</p>
      </article>
      <article className="card feedcard">
        <h3>LIVE INCIDENT FEED</h3>
        {feed.length===0?<p className="muted">No incidents yet — simulate a crash above.</p>:
          <ul className="feed">{feed.map(f=>(
            <li key={f.id}>#{f.id} · Class {f.severity} {f.severity_label} · node {f.node}
              {f.ambulance?` · 🚑 ${f.ambulance.id} · ETA ${f.route?.eta_min} min`:" · logged only"}</li>))}
          </ul>}
      </article>
    </section>
    <footer>*Seeded demo fleet/grid (Panaji) — labelled demo data, not real fleet telemetry.
      API: <a href="/api/health">/api/health</a> · <a href="/api/ambulances">/api/ambulances</a> ·
      Code: <a href="https://github.com/motalib6/RoadAthena_GoaBuildathon">github.com/motalib6/RoadAthena_GoaBuildathon</a>
    </footer>
  </main>);
}
