#!/usr/bin/env python3
"""Prepara a segunda classificacao independente das facetas (extracao pelo resumo) em uma amostra de 100 estudos incluidos.
Amostra: sorteio simples (semente fixa) entre os estudos cuja extracao foi feita so pelo resumo (base_extracao = resumo).
Os chunks NAO contem a classificacao da primeira extracao (independencia). O prompt e o da extracao original (P9), com outros arquivos.
Saida: Busca/exportacoes/saida/facetas_2a_ia/ (amostra_ids.json, chunk_f1.json, chunk_f2.json, prompt_facetas_1.txt, prompt_facetas_2.txt)."""
import json, os, random

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
OUT = os.path.join(S, "facetas_2a_ia")
os.makedirs(OUT, exist_ok=True)
SEMENTE, N = 20261008, 100

final = {r["id"] for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8")) if r["d"] == "I"}
ext = {e["id"]: e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8")) if e["id"] in final}
so_resumo = sorted(i for i, e in ext.items() if e.get("base_extracao") == "resumo")
random.seed(SEMENTE)
amostra = sorted(random.sample(so_resumo, N))
json.dump(dict(semente=SEMENTE, n=N, universo=len(so_resumo), ids=amostra), open(os.path.join(OUT, "amostra_ids.json"), "w"), indent=1)

base = open(os.path.join(S, "extracao", "prompt_x5.txt"), encoding="utf-8").read()
for k in (1, 2):
    ids = amostra[(k - 1) * 50:k * 50]
    regs = [dict(id=i, title=ext[i]["title"], year=ext[i]["year"], venue=ext[i].get("venue", ""), keywords=ext[i].get("keywords", ""),
                 abstract=(ext[i].get("abstract") or "").strip()) for i in ids]
    assert all(r["abstract"] for r in regs), "estudo sem resumo na amostra"
    json.dump(regs, open(os.path.join(OUT, "chunk_f%d.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    p = base.replace("chunk_x5.json", "chunk_f%d.json" % k).replace("dados_x5.json", "dados_f%d.json" % k)
    p = p.replace(os.path.join(S, "extracao"), OUT).replace("\\extracao\\", "\\facetas_2a_ia\\")
    open(os.path.join(OUT, "prompt_facetas_%d.txt" % k), "w", encoding="utf-8").write(p)
print("universo (so resumo):", len(so_resumo), "| amostra:", len(amostra), "| arquivos em", OUT)
