#!/usr/bin/env python3
"""Junta os rotulos novos (saida/lotes/label_N.json) aos reaproveitados e grava o corpus rotulado."""
import collections, glob, json, os, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = json.load(open(os.path.join(SAIDA, "corpus_unificado.json"), encoding="utf-8"))
novos = {}
for f in sorted(glob.glob(os.path.join(SAIDA, "lotes", "label_*.json"))):
    nome = os.path.basename(f)
    # o lote 4 foi refeito (label_4b.json) com leitura integral do resumo; as demais verificacoes nao entram aqui
    if nome in ("label_4.json", "label_recheck.json"):
        continue
    for o in json.load(open(f, encoding="utf-8")):
        novos[o["id"]] = o
for r in corpus:
    if not r.get("d") and r["id"] in novos:
        o = novos[r["id"]]
        r["d"], r["r_"], r["n"], r["rotulo_origem"] = o["d"], o["r"], o["n"], "triagem oficial (assistida por modelo de linguagem)"
sem = [r["id"] for r in corpus if not r.get("d")]
json.dump(corpus, open(os.path.join(SAIDA, "corpus_rotulado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
C = collections.Counter
print("registros:", len(corpus), "| sem rotulo:", len(sem))
print("decisao geral:", dict(C(r["d"] for r in corpus)))
for origem in sorted({r["rotulo_origem"] for r in corpus}):
    sub = [r for r in corpus if r["rotulo_origem"] == origem]
    print("  %-52s %4d  %s" % (origem, len(sub), dict(C(r["d"] for r in sub))))
print("motivos de exclusao:", dict(C(r["r_"] for r in corpus if r["d"] == "E")))
print("motivos de duvida:", dict(C(r["r_"] for r in corpus if r["d"] == "D")))
print("incluidos por base:", dict(C(b for r in corpus if r["d"] == "I" for b in r["bases"])))
print("incluidos por ano:", sorted(C(r["year"] for r in corpus if r["d"] == "I").items()))
