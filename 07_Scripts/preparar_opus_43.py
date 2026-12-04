#!/usr/bin/env python3
"""Seleciona os registros em que a 1a IA incluiu (decisao final) e a 2a IA nao incluiu, e prepara a classificacao por um terceiro
modelo (Opus), sem mostrar as decisoes anteriores. Gera saida/segunda_ia/chunk_opus.json, prompt_opus.txt e ids_opus.json."""
import json, os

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


def seg_final(i):
    return duv[i] if dtri(c[i]) == "D" and i in duv else tri[i]


ids = sorted(i for i, r in c.items() if r["d"] == "I" and r["r_"] != "CE-6" and seg_final(i) != "I")
SEM = "[RESUMO INDISPONÍVEL]"
chunk = [dict(id=i, title=c[i]["title"], year=c[i]["year"], venue=c[i].get("venue", ""), keywords=c[i].get("keywords", ""),
              abstract=(c[i].get("abstract") or "").strip() or SEM) for i in ids]
json.dump(chunk, open(os.path.join(SEG, "chunk_opus.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(ids, open(os.path.join(SEG, "ids_opus.json"), "w", encoding="utf-8"))
t = open(os.path.join(SEG, "prompt_duvidas_1.txt"), encoding="utf-8").read()
t = t.replace("Você é a SEGUNDA classificação, independente", "Você é a TERCEIRA classificação (um modelo diferente dos anteriores), independente")
t = t.replace(os.path.join(SEG, "chunk_d1.json"), os.path.join(SEG, "chunk_opus.json")).replace(os.path.join(SEG, "label_d1.json"), os.path.join(SEG, "label_opus.json"))
open(os.path.join(SEG, "prompt_opus.txt"), "w", encoding="utf-8").write(t)
print("registros para o terceiro modelo:", len(ids))
