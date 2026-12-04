import json, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
sp=sys.argv[1]
pool=json.load(open(sp+"\\pool.json",encoding="utf-8"))
lab={}
for i in range(1,9):
    for o in json.load(open(f"{sp}\\label_{i}.json",encoding="utf-8")): lab[o["id"]]=o
print("pool:",len(pool),"rotulados:",len(lab),"faltando:",len([p for p in pool if p["id"] not in lab]))
for p in pool:
    l=lab.get(p["id"],{}); p["d"]=l.get("d","?"); p["r"]=l.get("r",""); p["n"]=l.get("n","")
json.dump(pool,open(sp+"\\pool_labeled.json","w",encoding="utf-8"),ensure_ascii=False,indent=0)
C=collections.Counter
print("decisão:",C(p["d"] for p in pool))
print("motivos E:",C(p["r"] for p in pool if p["d"]=="E"))
print("motivos D:",C(p["r"] for p in pool if p["d"]=="D"))
# --- variantes da string (emulação regex sobre título+resumo)
def T(p): return (p["title"] or "")+" . "+(p["abstract"] or "")
MSre=re.compile(r"microservic\w*|microrvic\w*|micro[\s-]servic\w*",re.I)
def rx(s,flags=re.I): return re.compile(s,flags)
V0=[rx(r"large language model\w*"),rx(r"\bLLMs?\b",0),rx(r"\bLLMs?\b",re.I),rx(r"generative[\s-]AI\b"),rx(r"\bgen[\s-]AI\b"),rx(r"\bgenAI\b"),rx(r"\btransformer\w*"),rx(r"\bGPT\w*",0)]
V0=[rx(r"large language model\w*"),rx(r"\bLLMs?\b"),rx(r"generative[\s-]AI\b"),rx(r"\bgen[\s-]AI\b"),rx(r"\bgenAI\b"),rx(r"\btransformer\w*"),rx(r"\bGPT\w*")]
core_noT=[V0[i] for i in (0,1,2,3,4,6)]
ext=[rx(r"\bLLM\w*"),rx(r"\blanguage model\w*"),rx(r"generative artificial intelligence"),rx(r"\bchatgpt\b"),rx(r"foundation model\w*"),
     rx(r"\bagentic\b"),rx(r"\bAI[\s-]agent\w*"),rx(r"\bLLM[\s-]based agent\w*"),rx(r"retrieval[\s-]augmented"),rx(r"\bcopilot\b"),rx(r"generative model\w*")]
def any_(rs,t): return any(r.search(t) for r in rs)
variants={
 "V0 atual (com transformer*, GPT*)":V0,
 "V1 = V0 sem transformer*":core_noT,
 "V2 = V1 + LLM*, language model*, ChatGPT":core_noT+ext[0:2]+[ext[3]],
 "V3 = V2 + agentic AI/AI agent*, RAG, foundation model*":core_noT+ext[0:2]+[ext[3]]+[ext[4],ext[5],ext[6],ext[7],ext[8]],
 "V4 = V3 + generative artificial intelligence, copilot, generative model*":core_noT+ext,
}
I=[p for p in pool if p["d"]=="I"]; D=[p for p in pool if p["d"]=="D"]; E=[p for p in pool if p["d"]=="E"]
print(f"\nI={len(I)} D={len(D)} E={len(E)}")
print(f"{'variante':64s} {'recup':>6s} {'I':>4s} {'D':>4s} {'E':>4s} {'prec(I)':>8s} {'rec(I)':>7s} {'rec(I+D)':>9s}")
for name,rs in variants.items():
    got=[p for p in pool if MSre.search(T(p)) and any_(rs,T(p))]
    gi=sum(1 for p in got if p["d"]=="I"); gd=sum(1 for p in got if p["d"]=="D"); ge=len(got)-gi-gd
    print(f"{name:64s} {len(got):6d} {gi:4d} {gd:4d} {ge:4d} {gi/len(got):8.2f} {gi/len(I):7.2f} {(gi+gd)/(len(I)+len(D)):9.2f}")
# I perdidos pela V0
miss=[p for p in I if not any_(V0,T(p))]
print(f"\nI que a V0 perde: {len(miss)}")
for p in miss[:15]: print("  -",p["year"],(p["title"] or "")[:110])
# I só recuperados por transformer*
onlyT=[p for p in I if V0[5].search(T(p)) and not any_([V0[i] for i in (0,1,2,3,4,6)],T(p))]
print("I recuperados só por transformer*:",len(onlyT)); [print("  -",(p["title"] or "")[:110]) for p in onlyT]
# I perdidos pela V2 (sem agentes) e recuperados só por agentes
onlyAg=[p for p in I if not any_(core_noT+ext[0:2]+[ext[3]],T(p)) and any_(ext[4:9],T(p))]
print("I que só entram com termos de agentes/RAG/foundation:",len(onlyAg)); [print("  -",(p["title"] or "")[:110]) for p in onlyAg]
