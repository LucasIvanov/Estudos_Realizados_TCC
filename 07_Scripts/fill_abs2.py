import json, re, sys, time, urllib.request, html
sys.stdout.reconfigure(encoding="utf-8")
UA={"User-Agent":"tcc-msl/1.0"}
recs=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")]
REPO=("10.5281","10.6084","10.2139","10.36227","10.20944","10.21203","10.48550","10.13140","10.31219","10.31234","10.22541")
def doi(w): return (w.get("doi") or "").replace("https://doi.org/","").lower()
pool=[w for w in recs if w["type"] in ("article","conference-paper","book-chapter") and (w.get("publication_year") or 0)>=2018 and not doi(w).startswith(REPO)]
have=json.load(open(sys.argv[2],encoding="utf-8"))
miss=[doi(w) for w in pool if not w.get("abstract_inverted_index") and doi(w) and doi(w) not in have]
print("ainda sem resumo:", len(miss))
# Semantic Scholar again, slower, smaller batches
UA2=dict(UA); UA2["Content-Type"]="application/json"
for i in range(0,len(miss),50):
    chunk=miss[i:i+50]
    body=json.dumps({"ids":[f"DOI:{d}" for d in chunk]}).encode()
    for t in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request("https://api.semanticscholar.org/graph/v1/paper/batch?fields=abstract",data=body,headers=UA2,method="POST"),timeout=90) as r:
                res=json.load(r); break
        except Exception as e:
            res=None; time.sleep(15*(t+1))
    if res:
        for d,item in zip(chunk,res):
            if item and item.get("abstract"): have[d]=item["abstract"]
    time.sleep(8)
print("após S2:", len(have))
# Crossref for the remainder
rest=[d for d in miss if d not in have]
print("Crossref para:", len(rest))
for d in rest:
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/"+d,headers=UA),timeout=40) as r:
            a=json.load(r)["message"].get("abstract")
        if a:
            a=re.sub(r"<[^>]+>"," ",a); have[d]=html.unescape(re.sub(r"\s+"," ",a)).strip()
    except Exception as e: pass
    time.sleep(0.2)
print("total de resumos complementares:", len(have))
json.dump(have,open(sys.argv[2],"w",encoding="utf-8"))

