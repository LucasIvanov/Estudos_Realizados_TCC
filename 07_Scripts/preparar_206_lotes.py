#!/usr/bin/env python3
"""Divide os 206 registros (1a IA excluiu, 2a IA incluiu) em 4 lotes de 52/52/52/50 (ordem sorteada, semente 2026) para o terceiro modelo (Opus).
Registros ja classificados pelo Opus na amostra (label_amostra_*.json) sao reaproveitados e nao reenviados.
Gera saida/segunda_ia/lote206_k.json (composicao), chunk_l206_k.json (so os pendentes), prompt_l206_k.txt e label_l206_k.json (saida do agente)."""
import glob, json, os, random

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
SEG = os.path.join(S, "segunda_ia")
pop = json.load(open(os.path.join(SEG, "amostra206_ids.json"), encoding="utf-8"))["populacao"]
c = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
feitos = {}
for p in glob.glob(os.path.join(SEG, "label_amostra_*.json")):
    feitos.update({x["id"]: x for x in json.load(open(p, encoding="utf-8"))})
ordem = list(pop)
random.Random(2026).shuffle(ordem)
tam = [52, 52, 52, 50]
base = open(os.path.join(SEG, "prompt_opus.txt"), encoding="utf-8").read()
SEM = "[RESUMO INDISPONÍVEL]"
i0 = 0
for k, n in enumerate(tam, 1):
    ids = sorted(ordem[i0:i0 + n])
    i0 += n
    pend = [i for i in ids if i not in feitos]
    chunk = [dict(id=i, title=c[i]["title"], year=c[i]["year"], venue=c[i].get("venue", ""), keywords=c[i].get("keywords", ""),
                  abstract=(c[i].get("abstract") or "").strip() or SEM) for i in pend]
    json.dump(dict(ids=ids, pendentes=pend, reaproveitados=[i for i in ids if i in feitos]), open(os.path.join(SEG, "lote206_%d.json" % k), "w", encoding="utf-8"))
    json.dump(chunk, open(os.path.join(SEG, "chunk_l206_%d.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(SEG, "prompt_l206_%d.txt" % k), "w", encoding="utf-8").write(
        base.replace(os.path.join(SEG, "chunk_opus.json"), os.path.join(SEG, "chunk_l206_%d.json" % k)).replace(os.path.join(SEG, "label_opus.json"), os.path.join(SEG, "label_l206_%d.json" % k)))
    print("lote %d: %d registros | reaproveitados: %d | a enviar ao Opus: %d" % (k, len(ids), len(ids) - len(pend), len(pend)))
assert i0 == len(pop) == 206
