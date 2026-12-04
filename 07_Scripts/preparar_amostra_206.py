#!/usr/bin/env python3
"""Amostra aleatoria (semente 2026) de 50 dos registros que a 1a IA excluiu e a 2a IA incluiu (decisao final), em 4 lotes,
para classificacao por um terceiro modelo (Opus), sem mostrar decisoes anteriores. Estima a taxa de estudos que a 1a IA teria perdido.
Gera saida/segunda_ia/amostra206_ids.json (populacao e amostra), chunk_amostra_k.json e prompt_amostra_k.txt."""
import json, os, random

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
SEG = os.path.join(S, "segunda_ia")
c = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8")) if r.get("origem") != "snowballing"}
tri, duv = {}, {}
for k in range(1, 6):
    tri.update({x["id"]: x["d"] for x in json.load(open(os.path.join(SEG, "label_%d.json" % k), encoding="utf-8"))})
for k in (1, 2):
    duv.update({x["id"]: x["d"] for x in json.load(open(os.path.join(SEG, "label_d%d.json" % k), encoding="utf-8"))})
dtri = lambda r: r.get("d_triagem") or r["d"]
seg_final = lambda i: duv[i] if dtri(c[i]) == "D" and i in duv else tri[i]
pop = sorted(i for i, r in c.items() if r["d"] == "E" and r["r_"] != "CE-6" and seg_final(i) == "I")
rnd = random.Random(2026)
amostra = sorted(rnd.sample(pop, 50))
SEM = "[RESUMO INDISPONÍVEL]"
base = open(os.path.join(SEG, "prompt_opus.txt"), encoding="utf-8").read()
lotes = [amostra[0::4], amostra[1::4], amostra[2::4], amostra[3::4]]
for k, ids in enumerate(lotes, 1):
    chunk = [dict(id=i, title=c[i]["title"], year=c[i]["year"], venue=c[i].get("venue", ""), keywords=c[i].get("keywords", ""),
                  abstract=(c[i].get("abstract") or "").strip() or SEM) for i in ids]
    json.dump(chunk, open(os.path.join(SEG, "chunk_amostra_%d.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(SEG, "prompt_amostra_%d.txt" % k), "w", encoding="utf-8").write(
        base.replace(os.path.join(SEG, "chunk_opus.json"), os.path.join(SEG, "chunk_amostra_%d.json" % k)).replace(os.path.join(SEG, "label_opus.json"), os.path.join(SEG, "label_amostra_%d.json" % k)))
json.dump(dict(populacao=pop, amostra=amostra, lotes=lotes, semente=2026), open(os.path.join(SEG, "amostra206_ids.json"), "w", encoding="utf-8"))
print("populacao:", len(pop), "| amostra:", len(amostra), "| lotes:", [len(x) for x in lotes])
