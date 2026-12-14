import json, os, re, math
HERE=os.path.dirname(os.path.abspath(__file__)); G=os.path.join(HERE,"..","geo")
LON0,LON1,LAT0,LAT1=3.2,7.3,50.7,53.6
K=4000.0; CX=math.cos(math.radians(52.2))
W=(LON1-LON0)*CX*K; H=(LAT1-LAT0)*K
def proj(lon,lat): return ((lon-LON0)*CX*K,(LAT1-lat)*K)
def dp(pts,tol):
    if len(pts)<3: return pts
    keep=[False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop(); ax,ay=pts[a]; bx,by=pts[b]; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy); mi,md=-1,0
        for i in range(a+1,b):
            px,py=pts[i]; d=abs(dy*px-dx*py+bx*ay-by*ax)/L if L>1e-6 else math.hypot(px-ax,py-ay)
            if d>md: mi,md=i,d
        if md>tol: keep[mi]=True; st+=[(a,mi),(mi,b)]
    return [p for p,k in zip(pts,keep) if k]
def fmt(pts): return "L".join(f"{x:.1f},{y:.1f}".replace(".0,",",") for x,y in pts)
def rings(g):
    if g["type"]=="Polygon": yield from g["coordinates"]
    else:
        for p in g["coordinates"]: yield from p
def layer(feats,tol,bb=True):
    out=[]
    for f in feats:
        for r in rings(f["geometry"]):
            if bb and not any(LON0-1<x<LON1+1 and LAT0-1<y<LAT1+1 for x,y in r): continue
            pts=dp([proj(x,y) for x,y in r],tol)
            if len(pts)>=3: out.append("M"+fmt(pts)+"Z")
    return "".join(out)
prov=json.load(open(os.path.join(G,"prov.geojson"),encoding="utf-8"))["features"]
gem=json.load(open(os.path.join(G,"gem.geojson"),encoding="utf-8"))["features"]
world=json.load(open(os.path.join(G,"world.geojson"),encoding="utf-8"))["features"]
def nm(f):
    p=f["properties"]; return p.get("ADMIN") or p.get("name") or p.get("NAME") or ""
nb=[f for f in world if nm(f) in("Belgium","Germany","France","Luxembourg")]
print("neighbours",[nm(f) for f in nb])
# kontury prowincji: każda osobno (do podświetlania)
P=[]
for f in prov:
    P.append(dict(n=f["properties"]["statnaam"],d=layer([f],0.6)))
# etykiety prowincji: środek ciężkości bboxa największego pierścienia
for p,f in zip(P,prov):
    best=max(rings(f["geometry"]),key=len); xs=[x for x,y in best]; ys=[y for x,y in best]
    p["c"]=[round(sum(xs)/len(xs),4),round(sum(ys)/len(ys),4)]
geo=dict(w=round(W),h=round(H),lon0=LON0,lat1=LAT1,k=K,cx=CX,prov=P,gem=layer(gem,0.8),nb=layer(nb,1.0))
json.dump(geo,open(os.path.join(HERE,"geo.json"),"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print("KB gem",len(geo["gem"])//1024,"nb",len(geo["nb"])//1024,"prov",sum(len(p["d"]) for p in P)//1024,"W,H",round(W),round(H))
# rzeki i kanały (cały kraj) + drobne wody Amsterdamu
riv=json.load(open(os.path.join(G,"rivers_nl.json"),encoding="utf-8"))["elements"]
big=[]
for e in riv:
    if "geometry" not in e: continue
    pts=dp([proj(n["lon"],n["lat"]) for n in e["geometry"]],0.8)
    if len(pts)>=2: big.append("M"+fmt(pts))
osm=json.load(open(os.path.join(G,"osm.json"),encoding="utf-8"))["elements"]
small=[]
for e in osm:
    if e["type"]!="way" or "geometry" not in e: continue
    pts=[proj(n["lon"],n["lat"]) for n in e["geometry"]]
    Lm=sum(math.hypot(pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1))*111000/K
    if Lm<150: continue
    pts=dp(pts,0.08)
    small.append("M"+fmt(pts))
geo["big"]="".join(big); geo["small"]="".join(small)
json.dump(geo,open(os.path.join(HERE,"geo.json"),"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print("KB big",len(geo["big"])//1024,"small",len(geo["small"])//1024)
lk=[f for f in json.load(open(os.path.join(G,"lakes.geojson"),encoding="utf-8"))["features"] if f["properties"].get("name") in("IJsselmeer","Lauwerszee")]
lk+=[f for f in json.load(open(os.path.join(G,"lakes_eu.geojson"),encoding="utf-8"))["features"] if f["properties"].get("name") in("Heegermeer en Fluessen","Tjeukemeer")]
geo["lakes"]=layer(lk,0.3)
json.dump(geo,open(os.path.join(HERE,"geo.json"),"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print("lakes KB",len(geo["lakes"])//1024)
