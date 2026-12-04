#!/usr/bin/env python3
"""Sorteia 100 registros dos lotes 1, 2, 3 e 5 (triagem oficial) para uma segunda triagem independente."""
import json, os, random

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
L = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "lotes")
ids = []
for n in (1, 2, 3, 5):
    ids += [o["id"] for o in json.load(open(os.path.join(L, "chunk_%d.json" % n), encoding="utf-8"))]
random.seed(20261002)
amostra = set(random.sample(ids, 100))
slim = []
for n in (1, 2, 3, 5):
    for o in json.load(open(os.path.join(L, "chunk_%d.json" % n), encoding="utf-8")):
        if o["id"] in amostra:
            slim.append(o)
json.dump(slim, open(os.path.join(L, "chunk_recheck.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(slim), "registros na amostra")
