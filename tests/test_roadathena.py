import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from backend.routing import demo_graph,haversine_km
from vision.detect import grade_severity,iou,analyse
def test_haversine(): assert 0.9<haversine_km((15.49,73.82),(15.50,73.82))<1.3
def test_route_avoids_penalty():
    g=demo_graph(); base=g.route("N00","N33"); jam=g.route("N00","N33",penalties={"N11":20,"N22":20})
    assert base and jam and jam["eta_min"]>=base["eta_min"] and jam["path"][0]=="N00" and jam["path"][-1]=="N33"
def test_severity():
    assert grade_severity([[0,0,10,10],[100,100,110,110]])[0]==0
    assert grade_severity([[0,0,100,100],[40,40,140,140]])[0]==3
    assert grade_severity([],fire=True)[0]==4
    assert iou([0,0,10,10],[0,0,10,10])==1.0
def test_analyse_demo():
    r=analyse(); assert r["severity"]>=2 and r["mode"]=="demo-heuristic"
def test_api():
    from fastapi.testclient import TestClient
    from backend.main import app
    c=TestClient(app); assert c.get("/health").json()["status"]=="ok"
    r=c.post("/demo/crash"); assert r.status_code==201
    body=r.json(); assert body["severity"]==3 and body["dispatch_required"] and body["ambulance"] and body["route"]["eta_min"]>0
    r2=c.post("/incidents",json={"lat":15.5,"lon":73.84,"severity":1,"confidence":0.5,"node":"N11"})
    assert r2.json()["dispatch_required"] is False
