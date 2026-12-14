import json, os, re, html, time, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
UA={"User-Agent":"Mozilla/5.0 (personal trip planning)","Content-Type":"application/json","Accept":"text/html,*/*"}
# świeża lista
req=urllib.request.Request("https://www.museum.nl/en/see-and-do/museums/search/json",data=b"{}",headers=UA,method="POST")
res=json.loads(urllib.request.urlopen(req,timeout=60).read())["results"]
print("search",len(res),flush=True)
out=json.load(open(os.path.join(HERE,"items.json"),encoding="utf-8")) if os.path.exists(os.path.join(HERE,"items.json")) else {}
for k,r in enumerate(res):
    if r["id"] in out: continue
    try:
        q=urllib.request.Request("https://www.museum.nl/en/see-and-do/museums/details",data=json.dumps({"ids":[r["id"]]}).encode(),headers=UA,method="POST")
        s=urllib.request.urlopen(q,timeout=40).read().decode("utf-8","replace")
        slug=re.search(r'href="(/en/[^"]+)"',s).group(1)
        g=lambda p:html.unescape(re.search(p,s,re.S).group(1).strip()) if re.search(p,s,re.S) else ""
        out[r["id"]]=dict(slug=slug,name=g(r'item-title">(.*?)</h3>'),type=g(r'item-type">(.*?)</span>'),
            addr=g(r'icon-location.*?small-label">(.*?)</component>'),ll=[r["lat"],r["lng"]])
    except Exception as e: print("FAIL",r["id"],e,flush=True)
    if k%50==0:
        print(k,flush=True); json.dump(out,open(os.path.join(HERE,"items.json"),"w",encoding="utf-8"),ensure_ascii=False)
    time.sleep(0.4)
json.dump(out,open(os.path.join(HERE,"items.json"),"w",encoding="utf-8"),ensure_ascii=False)
print("done",len(out))
