#!/usr/bin/env python3
"""Aplica a regra 'o terceiro modelo (Opus) decide as divergencias entre a 1a e a 2a IA' (decisao do autor, 06/10/2026):
- entram os registros que a 1a IA excluiu, a 2a incluiu e o Opus incluiria (51), exceto os que o proprio autor ja decidiu (E0444, E0106);
- saem os incluidos pela 1a IA que o Opus excluiria (E0614, E0719, E0746);
- decisoes do autor (E0216, E0223, E0262, E0556 incluidos; E0106, E0444 excluidos) nao sao alteradas.
Guarda a decisao anterior em d_antes_reav. Prepara a extracao dos novos incluidos (chunk_x5.json e prompt_x5.txt). Idempotente."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
SEG = os.path.join(S, "segunda_ia")
AUTOR = {"E0216", "E0223", "E0262", "E0556", "E0106", "E0444"}
corp_p = os.path.join(S, "corpus_rotulado.json")
corpus = json.load(open(corp_p, encoding="utf-8"))
por_id = {r["id"]: r for r in corpus}
op206 = json.load(open(os.path.join(SEG, "opus_206.json"), encoding="utf-8"))
op43 = {x["id"]: x for x in json.load(open(os.path.join(SEG, "label_opus.json"), encoding="utf-8"))}

entram = sorted(i for i, x in op206.items() if x["d"] == "I" and i not in AUTOR)
saem = sorted(i for i, x in op43.items() if x["d"] == "E" and i not in AUTOR)
for i in entram:
    r = por_id[i]
    if "d_antes_reav" in r:
        continue
    r.setdefault("d_triagem", r["d"])
    r["d_antes_reav"], r["r_antes_reav"] = r["d"], r.get("r_", "")
    r["d"] = r["d_final"] = "I"
    r["r_"] = "REAVALIACAO-OPUS"
    r["reav"] = "incluir"
    r["n"] = r.get("n", "") + " | reavaliacao (Opus decide divergencias): incluir. " + op206[i]["n"]
for i in saem:
    r = por_id[i]
    if "d_antes_reav" in r:
        continue
    r.setdefault("d_triagem", r["d"])
    r["d_antes_reav"], r["r_antes_reav"] = r["d"], r.get("r_", "")
    r["d"] = r["d_final"] = "E"
    r["r_"] = "CE-5"
    r["reav"] = "excluir"
    r["n"] = r.get("n", "") + " | reavaliacao (Opus decide divergencias): excluir. " + op43[i]["n"]
json.dump(corpus, open(corp_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# extracao dos novos incluidos (resumo)
ext = os.path.join(S, "extracao")
SEM = "[RESUMO INDISPONÍVEL]"
chunk = [dict(id=i, title=por_id[i]["title"], year=por_id[i]["year"], venue=por_id[i].get("venue", ""), keywords=por_id[i].get("keywords", ""),
              abstract=(por_id[i].get("abstract") or "").strip() or SEM) for i in entram]
json.dump(chunk, open(os.path.join(ext, "chunk_x5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
reg = json.load(open(os.path.join(RAIZ, "Busca", "prompts", "registro_prompts.json"), encoding="utf-8"))
base = next(x for x in reg if x["id"] == "P9")["texto"]
cam = os.path.join(ext, "chunk_x1.json")
saida = os.path.join(ext, "dados_x1.json")
assert cam in base and saida in base
open(os.path.join(ext, "prompt_x5.txt"), "w", encoding="utf-8").write(base.replace(cam, os.path.join(ext, "chunk_x5.json")).replace(saida, os.path.join(ext, "dados_x5.json")))
print("entram:", len(entram), "| saem:", saem, "| incluidos agora:", sum(1 for r in corpus if r["d"] == "I"))
