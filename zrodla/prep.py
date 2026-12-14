import json, os, re, io, time, sys, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from pl import D, EXTRA
from pl2 import D2, EXTRA2
D={**D,**D2}; EXTRA={**EXTRA,**EXTRA2}
from PIL import Image
G=os.path.join(HERE,"..","geo"); IMG=os.path.join(HERE,"img")
UA={"User-Agent":"Mozilla/5.0 (personal trip planning)"}
prov=json.load(open(os.path.join(G,"prov.geojson"),encoding="utf-8"))["features"]
def pip(x,y,r):
    c=False; j=len(r)-1
    for i in range(len(r)):
        xi,yi=r[i]; xj,yj=r[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi+1e-15)+xi: c=not c
        j=i
    return c
def polys(g): return [g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]
def province(lon,lat):
    best=None; bd=9e9
    for f in prov:
        for pg in polys(f["geometry"]):
            if pip(lon,lat,pg[0]): return f["properties"]["statnaam"]
            for x,y in pg[0][::5]:
                d=(x-lon)**2+(y-lat)**2
                if d<bd: bd=d; best=f["properties"]["statnaam"]
    return best
sc=json.load(open(os.path.join(HERE,"scraped.json"),encoding="utf-8"))
def euro(s):
    m=re.search(r"(\d+)(?:,(\d+))?",s.replace("free of charge","0")); return float(m.group(1)+"."+(m.group(2) or "0")) if m else None
places=[]; missing=[]
for x in sc:
    if tuple(x["access"][:2])!=("Netherlands Museum Pass","valid"): continue
    slug=x["slug"].split("/")[-1]
    if slug not in D: missing.append(slug); continue
    cat,opis=D[slug]; ll=x["ll"]
    if not ll or ll[0] is None: print("NO COORD",slug); continue
    city=x["addr"].split(",")[-1].strip()
    acc=" ".join(x["access"][2:]).lower()
    res="req" if "book in advance" in acc else "rec" if "recommended" in acc else "no" if "not necessary" in acc else None
    note=None
    if slug in EXTRA:
        lvl,note=EXTRA[slug]
        if lvl in("req","rec","closed"): res=lvl
    cand=[]
    for lab,pr in x["prices"]:
        v=euro(pr)
        if v is None: continue
        if re.search(r"olwassen|dult|standaard|normaal|regulier|18|19|26|65|ntree",lab,re.I) and not re.search(r"kind|child|0 t/m|4 t/m|student|jonger|cjp|groep",lab,re.I): cand.append(v)
    adult=max(cand) if cand else (max([euro(p) for _,p in x["prices"] if euro(p)] or [0]) or None)
    fn=os.path.join(IMG,slug+".jpg")
    if not os.path.exists(fn) and x.get("og"):
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(x["og"],headers=UA),timeout=40).read())).convert("RGB")
            W,H=400,240; s=max(W/im.width,H/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
            l=(im.width-W)//2; t=(im.height-H)//2; im.crop((l,t,l+W,t+H)).save(fn,"JPEG",quality=58,optimize=True,progressive=True); time.sleep(0.15)
        except Exception as e: print("IMG FAIL",slug,e)
    en=[d for d in x["desc"] if len(d)>90][:2]
    places.append(dict(id=slug,n=x["name"],c=cat,a=province(ll[1],ll[0]),t=city,ad=x["addr"].strip(", "),ll=[round(ll[0],6),round(ll[1],6)],
        r=res,note=note,d=opis,en=" ".join(en)[:600],p=adult,u=x.get("web"),mn="https://www.museum.nl"+x["slug"],
        img=("img/"+slug+".jpg") if os.path.exists(fn) else None))
geo=json.load(open(os.path.join(HERE,"geo.json"),encoding="utf-8"))
json.dump(dict(places=places,geo=geo),open(os.path.join(HERE,"data.json"),"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
from collections import Counter
print("places",len(places),"missing PL",len(missing),"img",sum(1 for p in places if p["img"]))
print(Counter(p["a"] for p in places)); print(Counter(p["r"] for p in places))
json.dump(missing,open(os.path.join(HERE,"missing.json"),"w"))
