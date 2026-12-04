#!/usr/bin/env python3
"""Aplica o CE-6 (repeticao: versao mais antiga ou menos completa da mesma pesquisa) aos pares confirmados na conferencia manual."""
import collections, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
# id excluido -> (id mantido, justificativa)
PARES = {"E0063": ("E0175", "Versao anterior em conferencia da pesquisa estendida em E0175 (IEEE Access); mesma equipe e tema")}
for r in corpus:
    if r["id"] in PARES and r["d"] == "I":
        r["d_antes_ce6"] = r["d"]
        r["d"], r["r_"], r["n"] = "E", "CE-6", PARES[r["id"]][1]
        r["repeticao_de"] = PARES[r["id"]][0]
    r["d_final"] = r["d"]
json.dump(corpus, open(os.path.join(S, "corpus_rotulado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("decisao:", dict(collections.Counter(r["d"] for r in corpus)))
print("exclusoes:", dict(collections.Counter(r["r_"] for r in corpus if r["d"] == "E")))
