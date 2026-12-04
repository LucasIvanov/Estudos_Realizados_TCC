#!/usr/bin/env python3
"""Prepara os registros em duvida (d == D) para a segunda leitura: resumo INTEIRO e palavras-chave."""
import json, math, os, re, time, urllib.parse, urllib.request

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
duvida = [r for r in corpus if r["d"] == "D"]
print("em duvida:", len(duvida), "| sem resumo:", sum(1 for r in duvida if not r["abstract"]))


def abstract_oa(w):
    ii = w.get("abstract_inverted_index")
    if not ii:
        return ""
    pos = {}
    for p, idxs in ii.items():
        for k in idxs:
            pos[k] = p
    return " ".join(pos[k] for k in sorted(pos))


faltam = [r for r in duvida if not r["abstract"] and r["doi"]]
for k in range(0, len(faltam), 40):
    lote = faltam[k:k + 40]
    filtro = "doi:" + "|".join("https://doi.org/" + r["doi"] for r in lote)
    url = "https://api.openalex.org/works?filter=" + urllib.parse.quote(filtro, safe=":|/.") + "&per-page=50&select=doi,abstract_inverted_index"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "tcc-msl/1.0"}), timeout=60) as resp:
            mapa = {(w.get("doi") or "").replace("https://doi.org/", "").lower(): abstract_oa(w) for w in json.load(resp)["results"]}
        for r in lote:
            r["abstract"] = mapa.get(r["doi"], "") or r["abstract"]
    except Exception as e:
        print("aviso:", str(e)[:60])
    time.sleep(0.5)
print("ainda sem resumo apos completar:", sum(1 for r in duvida if not r["abstract"]))

os.makedirs(os.path.join(S, "duvidas"), exist_ok=True)
slim = [{"id": r["id"], "title": r["title"], "year": r["year"], "venue": r["venue"], "keywords": r.get("keywords", ""),
         "abstract": r["abstract"] or "[RESUMO INDISPONÍVEL]", "motivo_da_duvida": r["r_"], "nota_da_triagem": r["n"]} for r in duvida]
n = 3
tam = math.ceil(len(slim) / n)
for i in range(n):
    json.dump(slim[i * tam:(i + 1) * tam], open(os.path.join(S, "duvidas", "chunk_d%d.json" % (i + 1)), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("chunk_d%d: %d registros" % (i + 1, len(slim[i * tam:(i + 1) * tam])))
json.dump(corpus, open(os.path.join(S, "corpus_rotulado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
