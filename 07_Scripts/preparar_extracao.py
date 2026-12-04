#!/usr/bin/env python3
"""Prepara os estudos incluidos (d == I) em lotes para a extracao de dados (resumo inteiro e palavras-chave)."""
import json, math, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
inc = sorted([r for r in corpus if r["d"] == "I"], key=lambda r: r["id"])
os.makedirs(os.path.join(S, "extracao"), exist_ok=True)
n = 4
tam = math.ceil(len(inc) / n)
for i in range(n):
    parte = inc[i * tam:(i + 1) * tam]
    json.dump([{"id": r["id"], "title": r["title"], "year": r["year"], "venue": r["venue"], "keywords": r.get("keywords", ""),
                "abstract": r["abstract"] or "[RESUMO INDISPONÍVEL]"} for r in parte],
              open(os.path.join(S, "extracao", "chunk_x%d.json" % (i + 1)), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("chunk_x%d: %d estudos" % (i + 1, len(parte)))
print("total:", len(inc))
