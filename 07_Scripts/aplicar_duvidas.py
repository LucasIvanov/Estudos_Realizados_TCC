#!/usr/bin/env python3
"""Aplica a segunda leitura dos casos em duvida (duvidas/label_d*.json) ao corpus rotulado."""
import collections, glob, json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
seg = {}
for f in sorted(glob.glob(os.path.join(S, "duvidas", "label_d*.json"))):
    for o in json.load(open(f, encoding="utf-8")):
        seg[o["id"]] = o
n = 0
for r in corpus:
    if r["d"] == "D" and r["id"] in seg:
        o = seg[r["id"]]
        r["d_triagem"], r["r_triagem"] = "D", r["r_"]
        r["d"], r["r_"], r["n"] = o["d"], o["r"], o["n"]
        r["rotulo_origem"] += " + segunda leitura das duvidas"
        n += 1
json.dump(corpus, open(os.path.join(S, "corpus_rotulado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
C = collections.Counter
print("duvidas resolvidas:", n)
print("decisao geral:", dict(C(r["d"] for r in corpus)))
print("das duvidas ->", dict(C(r["d"] for r in corpus if r.get("d_triagem") == "D")))
print("exclusoes por criterio:", dict(C(r["r_"] for r in corpus if r["d"] == "E")))
print("\nPara texto completo (T):")
for r in corpus:
    if r["d"] == "T":
        print(" ", r["id"], r["year"], "|", r["title"][:95], "| doi:", r["doi"] or "-", "|", r["n"][:80])
