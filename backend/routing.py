"""Congestion-aware routing: Dijkstra over a road graph with dynamic segment weights.
Blocked/congested segments get penalty multipliers (GB-DWA style re-weighting);
topology is unchanged, only weights move. Pure stdlib - no external service needed.
Swap `RoadGraph` edges for OSRM/Mapbox responses in production."""
import heapq, math
def haversine_km(a,b):
    R=6371.0; p1,p2=math.radians(a[0]),math.radians(b[0])
    dphi=math.radians(b[0]-a[0]); dl=math.radians(b[1]-a[1])
    h=math.sin(dphi/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*R*math.asin(math.sqrt(h))
class RoadGraph:
    def __init__(self): self.nodes={}; self.edges={}
    def add_node(self,nid,lat,lon): self.nodes[nid]=(lat,lon); self.edges.setdefault(nid,[])
    def add_edge(self,a,b,speed_kmh=40.0):
        d=haversine_km(self.nodes[a],self.nodes[b]); t=d/max(speed_kmh,1)*60.0
        self.edges[a].append((b,t)); self.edges[b].append((a,t))
    def route(self,start,goal,penalties=None):
        """penalties: dict node_id->multiplier (>=1) applied entering that node (jam/crash)."""
        penalties=penalties or {}; dist={start:0.0}; prev={}; pq=[(0.0,start)]
        while pq:
            d,u=heapq.heappop(pq)
            if d>dist.get(u,1e18): continue
            if u==goal: break
            for v,t in self.edges.get(u,[]):
                nd=d+t*penalties.get(v,1.0)
                if nd<dist.get(v,1e18): dist[v]=nd; prev[v]=u; heapq.heappush(pq,(nd,v))
        if goal not in dist: return None
        path=[goal]
        while path[-1]!=start: path.append(prev[path[-1]])
        path.reverse()
        return {"path":path,"eta_min":round(dist[goal],2),
                "coords":[self.nodes[n] for n in path]}
def demo_graph():
    """Seeded demo grid around Panaji, Goa (labelled demo data)."""
    g=RoadGraph(); base=(15.4909,73.8278)
    for r in range(4):
        for c in range(4): g.add_node(f"N{r}{c}",base[0]+r*0.01,base[1]+c*0.01)
    for r in range(4):
        for c in range(4):
            if c<3: g.add_edge(f"N{r}{c}",f"N{r}{c+1}",40)
            if r<3: g.add_edge(f"N{r}{c}",f"N{r+1}{c}",35)
    return g
