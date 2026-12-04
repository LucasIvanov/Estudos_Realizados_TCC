#!/usr/bin/env python3
"""Prepara a leitura pelo Opus dos casos em duvida que ainda nao tem leitura dele (93 de 187), em 2 lotes (47 e 46).
Gera saida/segunda_ia/chunk_dopus_k.json, prompt_dopus_k.txt e (saida do agente) label_dopus_k.json. Sem decisoes anteriores no chunk."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
SEG = os.path.join(S, "segunda_ia")
c = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
falta = json.load(open(os.path.join(SEG, "duvidas_sem_opus.json")))
base = open(os.path.join(SEG, "prompt_opus.txt"), encoding="utf-8").read()
SEM = "[RESUMO INDISPONÍVEL]"
metade = 47
for k, ids in enumerate((falta[:metade], falta[metade:]), 1):
    chunk = [dict(id=i, title=c[i]["title"], year=c[i]["year"], venue=c[i].get("venue", ""), keywords=c[i].get("keywords", ""),
                  abstract=(c[i].get("abstract") or "").strip() or SEM) for i in ids]
    json.dump(chunk, open(os.path.join(SEG, "chunk_dopus_%d.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(SEG, "prompt_dopus_%d.txt" % k), "w", encoding="utf-8").write(
        base.replace(os.path.join(SEG, "chunk_opus.json"), os.path.join(SEG, "chunk_dopus_%d.json" % k)).replace(os.path.join(SEG, "label_opus.json"), os.path.join(SEG, "label_dopus_%d.json" % k)))
    print("lote %d: %d registros" % (k, len(ids)))
