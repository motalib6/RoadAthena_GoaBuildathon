"""RoadAthena vision: accident detection + 5-tier severity grading.
Production path: Ultralytics YOLO11 (fine-tuned) if installed + weights given.
Fallback path (no weights/GPU): pure-python heuristic on detection boxes, so the
pipeline, severity logic and tests run anywhere. Heuristic != trained model -
never report its output as measured accuracy."""
def iou(a,b):
    x1,y1=max(a[0],b[0]),max(a[1],b[1]); x2,y2=min(a[2],b[2]),min(a[3],b[3])
    inter=max(0,x2-x1)*max(0,y2-y1)
    area=lambda r:max(0,r[2]-r[0])*max(0,r[3]-r[1])
    union=area(a)+area(b)-inter
    return inter/union if union else 0.0
def grade_severity(boxes,overturned=False,fire=False):
    """boxes: vehicle [x1,y1,x2,y2]. Returns (class 0-4, max pairwise IoU)."""
    if fire or overturned: return 4,1.0
    m=0.0
    for i in range(len(boxes)):
        for j in range(i+1,len(boxes)): m=max(m,iou(boxes[i],boxes[j]))
    if m>=0.20: return 3,m
    if m>=0.10: return 2,m
    if m>=0.03: return 1,m
    return 0,m
def detect_boxes(frame_path=None,weights=None):
    """Return list of vehicle boxes. Uses YOLO if available, else demo boxes."""
    if weights:
        from ultralytics import YOLO  # optional dependency
        model=YOLO(weights); res=model(frame_path,verbose=False)[0]
        return [list(map(float,b.xyxy[0])) for b in res.boxes]
    return [[100,100,220,200],[160,130,290,230]]  # DEMO boxes (overlap -> severe)
def analyse(frame_path=None,weights=None,**kw):
    boxes=detect_boxes(frame_path,weights); cls,score=grade_severity(boxes,**kw)
    return {"boxes":boxes,"severity":cls,"overlap_iou":round(score,3),
            "dispatch_required":cls>=3,"mode":"yolo" if weights else "demo-heuristic"}
if __name__=="__main__":
    import json,sys; print(json.dumps(analyse(sys.argv[1] if len(sys.argv)>1 else None),indent=2))
