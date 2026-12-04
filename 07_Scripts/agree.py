import json, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
sp=sys.argv[1]
pool={p["id"]:p for p in json.load(open(sp+"\\pool_labeled.json",encoding="utf-8"))}
re_={o["id"]:o for o in json.load(open(sp+"\\label_recheck.json",encoding="utf-8"))}
a=[pool[i]["d"] for i in re_]; b=[re_[i]["d"] for i in re_]
def kappa(a,b):
    n=len(a); cats=sorted(set(a)|set(b)); po=sum(x==y for x,y in zip(a,b))/n
    pe=sum((a.count(c)/n)*(b.count(c)/n) for c in cats); return po,(po-pe)/(1-pe)
po,k=kappa(a,b); print(f"3 classes (I/E/D): concordância={po:.2f} kappa={k:.2f}")
a2=["I" if x=="I" else "N" for x in a]; b2=["I" if x=="I" else "N" for x in b]
po,k=kappa(a2,b2); print(f"I vs não-I:        concordância={po:.2f} kappa={k:.2f}")
a3=["E" if x=="E" else "P" for x in a]; b3=["E" if x=="E" else "P" for x in b]
po,k=kappa(a3,b3); print(f"E vs (I ou D):     concordância={po:.2f} kappa={k:.2f}")
print("matriz (linhas=1ª rodada, colunas=re-triagem):")
M=collections.Counter(zip(a,b))
for x in "IDE": print(x,[M[(x,y)] for y in "IDE"])
print("\nDiscordâncias I<->E (as mais graves):")
for i in re_:
    x,y=pool[i]["d"],re_[i]["d"]
    if {x,y}=={"I","E"}: print(f" 1ª={x} 2ª={y} | {(pool[i]['title'] or '')[:95]} | 1ª:{pool[i]['n']} | 2ª:{re_[i]['n']}")
