import json, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
recs=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")]
extra_abs=json.load(open(sys.argv[2],encoding="utf-8"))
REPO=("10.5281","10.6084","10.2139","10.36227","10.20944","10.21203","10.48550","10.13140","10.31219","10.31234","10.22541")
def doi(w): return (w.get("doi") or "").replace("https://doi.org/","").lower()
def abstract(w):
    ii=w.get("abstract_inverted_index")
    if ii:
        pos={}
        for word,idxs in ii.items():
            for i in idxs: pos[i]=word
        return " ".join(pos[i] for i in sorted(pos))
    return extra_abs.get(doi(w),"")
def norm(t): return re.sub(r"[^a-z0-9]","",(t or "").lower())
MS=re.compile(r"microservic\w*|micro[\s-]servic\w*",re.I)
step=collections.OrderedDict()
step["1. OpenAlex (conjunto amplo, title+abstract)"]=len(recs)
r=[w for w in recs if (w.get("publication_year") or 0)>=2018]; step["2. Ano >= 2018 (CE-7)"]=len(r)
r=[w for w in r if w["type"] in ("article","conference-paper","book-chapter")]; step["3. Artigo de periódico/conferência/capítulo (CE-3)"]=len(r)
r=[w for w in r if not doi(w).startswith(REPO)]; step["4. Sem repositórios/preprints (Zenodo, arXiv, SSRN...) (CI-2)"]=len(r)
for w in r: w["_abs"]=abstract(w); w["_txt"]=(w.get("title") or "")+" . "+w["_abs"]
r=[w for w in r if MS.search(w["_txt"])]; step["5. Contém 'microservice*' em título/resumo"]=len(r)
# dedupe by title
seen={}; 
for w in sorted(r,key=lambda w:(0 if w["type"]=="article" else 1, -(w.get("cited_by_count") or 0))):
    k=norm(w["title"])
    if k in seen: continue
    seen[k]=w
r=list(seen.values()); step["6. Após remoção de duplicatas (título)"]=len(r)
for k,v in step.items(): print(f"{v:5d}  {k}")
def venue(w):
    l=w.get("primary_location") or {}; s=l.get("source") or {}
    return s.get("display_name") or "", s.get("type") or ""
out=[]
for w in r:
    v,vt=venue(w)
    pref=doi(w).split("/")[0]
    base="IEEE Xplore" if pref in("10.1109","10.23919") else "ACM DL" if pref=="10.1145" else "Scopus/outras"
    out.append({"id":w["id"].split("/")[-1],"doi":doi(w),"title":w["title"],"year":w["publication_year"],"type":w["type"],
      "venue":v,"venue_type":vt,"base_provavel":base,"authors":[a["author"]["display_name"] for a in w.get("authorships",[])][:12],
      "abstract":w["_abs"],"has_abstract":bool(w["_abs"]),"cited_by":w.get("cited_by_count"),
      "oa_url":(w.get("open_access") or {}).get("oa_url"),"language":w.get("language"),
      "biblio":w.get("biblio")})
json.dump(out,open(sys.argv[3],"w",encoding="utf-8"),ensure_ascii=False,indent=0)
print("sem resumo:",sum(1 for o in out if not o["has_abstract"]))
print(collections.Counter(o["base_provavel"] for o in out))

