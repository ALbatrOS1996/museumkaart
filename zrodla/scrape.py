import json, os, re, html, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
PG = os.path.join(HERE, "pages"); os.makedirs(PG, exist_ok=True)
items = [dict(v, id=k) for k, v in json.load(open(os.path.join(HERE, "items.json"), encoding="utf-8")).items()]
UA = {"User-Agent": "Mozilla/5.0 (personal trip planning)"}

def get(slug):
    fn = os.path.join(PG, slug.strip("/").split("/")[-1] + ".html")
    if not os.path.exists(fn):
        req = urllib.request.Request("https://www.museum.nl" + slug, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r: data = r.read()
        open(fn, "wb").write(data); time.sleep(0.35)
    return open(fn, encoding="utf-8", errors="replace").read()

def text(s):
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", "", s, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return [l.strip() for l in t.split("\n") if l.strip()]

out = []
for it in items:
    try: s = get(it["slug"])
    except Exception as e:
        print("FAIL", it["slug"], e); continue
    L = text(s)
    # opis: od pierwszej linii po "Plan route"/telefonie do "Read more"
    try: rm = L.index("Read more")
    except ValueError: rm = None
    try: acc = L.index("Access")
    except ValueError: acc = None
    notes, desc = [], []
    if rm:
        st = 0
        for i in range(rm):
            if L[i].startswith("Opens in a new tab"): st = i + 1
        blk = L[st:rm]
        j = 0
        while j < len(blk):
            if blk[j] == "Note" and j + 1 < len(blk):
                notes.append(blk[j+1].lstrip(": ").strip()); j += 2; continue
            j += 1
        paras = [b for b in blk if len(b) > 60 and not b.startswith(":")]
        desc = paras
    access = []
    if acc is not None:
        for l in L[acc+1:acc+12]:
            if l.startswith("Would you like") or l.startswith("Purchase"): break
            access.append(l)
    # ceny
    prices = []
    try:
        k = max(i for i, l in enumerate(L) if l.startswith("Standard tickets"))
        seg = L[k+1:k+40]
        for i in range(len(seg) - 1):
            if seg[i+1].startswith("€") or seg[i+1].startswith("€"):
                prices.append((seg[i], seg[i+1]))
    except ValueError: pass
    web = re.search(r'href="([^"]+)"[^>]*>\s*More information on the museum website', s, re.S)
    if not web:
        m = re.search(r'More information on the museum website', s)
        if m:
            seg = s[max(0, m.start()-600):m.start()]
            hs = re.findall(r'href="(https?://[^"]+)"', seg); web = hs[-1] if hs else None
    else: web = web.group(1)
    og = re.search(r'property="og:image" content="([^"]+)"', s)
    out.append(dict(it, notes=notes, desc=desc[:4], access=access, prices=prices[:8], web=web,
                    og=html.unescape(og.group(1)) if og else None))
json.dump(out, open(os.path.join(HERE, "scraped.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done", len(out))
