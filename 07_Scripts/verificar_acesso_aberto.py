#!/usr/bin/env python3
"""Consulta o OpenAlex (por DOI) e registra, para cada estudo incluido, se ha copia de acesso aberto e o link do PDF."""
import json, os, sys, time, urllib.parse, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "extracao")
est = json.load(open(os.path.join(S, "estudos_extraidos.json"), encoding="utf-8"))
com_doi = [e for e in est if e["doi"]]
mapa = {}
for k in range(0, len(com_doi), 40):
    lote = com_doi[k:k + 40]
    filtro = "doi:" + "|".join("https://doi.org/" + e["doi"] for e in lote)
    url = ("https://api.openalex.org/works?filter=" + urllib.parse.quote(filtro, safe=":|/.") +
           "&per-page=50&select=doi,open_access,best_oa_location,locations")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "tcc-msl/1.0"}), timeout=60) as r:
            for w in json.load(r)["results"]:
                pdfs = [l.get("pdf_url") for l in ([w.get("best_oa_location")] if w.get("best_oa_location") else []) + w.get("locations", []) if l and l.get("pdf_url")]
                mapa[(w.get("doi") or "").replace("https://doi.org/", "").lower()] = {"is_oa": (w.get("open_access") or {}).get("is_oa", False), "pdf": pdfs[0] if pdfs else ""}
    except Exception as e:
        print("aviso:", str(e)[:70])
    time.sleep(0.4)
n_oa = n_pdf = 0
for e in est:
    m = mapa.get(e["doi"], {})
    e["oa"] = bool(m.get("is_oa"))
    e["oa_pdf"] = m.get("pdf", "")
    n_oa += e["oa"]
    n_pdf += bool(e["oa_pdf"])
json.dump(est, open(os.path.join(S, "estudos_extraidos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("incluidos:", len(est), "| marcados como acesso aberto:", n_oa, "| com link de PDF:", n_pdf)
por_fase = {}
for e in est:
    if e["oa_pdf"]:
        por_fase[e["fase"]] = por_fase.get(e["fase"], 0) + 1
print("com PDF aberto por fase:", por_fase)
e = next(x for x in est if x["id"] == "E0466")
print("\nE0466:", e["title"], "\n", e["abstract"][380:900])
