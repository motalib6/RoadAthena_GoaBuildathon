import React,{useEffect,useState} from "react";
const API=import.meta.env.VITE_API||"http://localhost:8000";
// Dispatcher console: live crash alerts (WebSocket), severity, baseline vs dynamic route.
// Falls back to labelled demo data when the backend is offline.
const DEMO={id:0,severity:3,severity_label:"severe",confidence:0.92,node:"N22",
 ambulance:{id:"A-7"},route:{eta_min:6.4,path:["N00","N10","N20","N21","N22"]},
 baseline:{eta_min:9.1,path:["N00","N01","N11","N12","N22"]}};
function RouteMap({inc}){
 const pts=p=>p.map(n=>[40+ +n[2]*90,250- +n[1]*70].join(",")).join(" ");
 return(<svg viewBox="0 0 360 300" style={{background:"#eef3f8",borderRadius:12,width:"100%"}}>
  {[0,1,2,3].map(i=><g key={i} stroke="#c9d6e4"><line x1={40+i*90} y1="20" x2={40+i*90} y2="260"/><line x1="20" y1={250-i*70} x2="330" y2={250-i*70}/></g>)}
  {inc.baseline&&<polyline points={pts(inc.baseline.path)} fill="none" stroke="#e5392e" strokeWidth="4" strokeDasharray="7 5"/>}
  {inc.route&&<polyline points={pts(inc.route.path)} fill="none" stroke="#58a832" strokeWidth="5"/>}
  <text x="215" y="95" fontSize="22">⚠</text><text x="25" y="275" fontSize="13">🚑 {inc.ambulance?.id}</text>
  <text x="20" y="22" fontSize="12" fill="#e5392e">- - baseline (into jam)</text>
  <text x="190" y="22" fontSize="12" fill="#58a832">— RoadAthena route</text></svg>);}
export default function App(){
 const[inc,setInc]=useState(DEMO);const[live,setLive]=useState(false);
 useEffect(()=>{let ws;try{ws=new WebSocket(API.replace("http","ws")+"/ws/alerts");
  ws.onopen=()=>setLive(true);ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.type==="incident")setInc(m.incident);};
  ws.onclose=()=>setLive(false);}catch{} return()=>ws&&ws.close();},[]);
 const simulate=async()=>{try{const r=await fetch(API+"/demo/crash",{method:"POST"});setInc(await r.json());}
  catch{setInc({...DEMO,id:Date.now()});}};
 return(<main style={{fontFamily:"system-ui",maxWidth:980,margin:"24px auto",padding:16}}>
  <h1>RoadAthena AI — Dispatcher Console</h1>
  <p>{live?"🟢 Live (WebSocket)":"🟡 Demo data — start backend: uvicorn backend.main:app --reload"}</p>
  <button onClick={simulate} style={{padding:"10px 18px",fontSize:16}}>▶ Simulate crash (Class 3)</button>
  <section style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:16,marginTop:16}}>
   <div style={{border:"2px solid #e5392e",borderRadius:12,padding:16}}>
    <h2>⚠ Crash — Severity Class {inc.severity} ({inc.severity_label})</h2>
    <p>Node {inc.node} · confidence {(inc.confidence*100).toFixed(0)}% · ambulance {inc.ambulance?.id||"-"}</p>
    <p>RoadAthena ETA <b>{inc.route?.eta_min} min</b> vs baseline {inc.baseline?.eta_min} min</p>
    <p>Route: {inc.route?.path?.join(" → ")}</p></div>
   <RouteMap inc={inc}/></section></main>);}
