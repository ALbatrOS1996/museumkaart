import json, os, shutil
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,"out"); os.makedirs(os.path.join(OUT,"img"),exist_ok=True)
d=json.load(open(os.path.join(HERE,"data.json"),encoding="utf-8"))
d["cardPrice"]=75; d["date"]="14 grudnia 2026"
tpl=open(os.path.join(HERE,"template.html"),encoding="utf-8").read()
open(os.path.join(OUT,"index.html"),"w",encoding="utf-8").write(tpl.replace("__DATA__",json.dumps(d,ensure_ascii=False,separators=(",",":"))))
for p in d["places"]:
    if p.get("img"): shutil.copy(os.path.join(HERE,p["img"]),os.path.join(OUT,p["img"]))
print("index KB",os.path.getsize(os.path.join(OUT,"index.html"))//1024,"img MB",sum(os.path.getsize(os.path.join(OUT,"img",f)) for f in os.listdir(os.path.join(OUT,"img")))//1048576)
