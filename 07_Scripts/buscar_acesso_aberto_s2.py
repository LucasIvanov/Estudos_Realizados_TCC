#!/usr/bin/env python3
"""Consulta o Semantic Scholar (lote por DOI) para achar PDF de acesso aberto (openAccessPdf) e versao no arXiv dos estudos
incluidos classificados so pelo resumo. Saida: Busca/exportacoes/saida/extracao/acesso_aberto_s2.json (id -> {pdf, status, arxiv})."""
import json, os, time, urllib.request, urllib.error

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8")) if r["d"] == "I"}
ext = {e["id"]: e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8")) if e["id"] in corpus}
alvo = [i for i, e in ext.items() if e.get("base_extracao") == "resumo" and corpus[i].get("doi")]
URL = "https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,openAccessPdf,externalIds,isOpenAccess"
res = {}
for k in range(0, len(alvo), 100):
    lote = alvo[k:k + 100]
    body = json.dumps({"ids": ["DOI:" + corpus[i]["doi"] for i in lote]}).encode()
    for tent in range(5):
        try:
            rq = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json", "User-Agent": "tcc-msl/1.0"})
            out = json.load(urllib.request.urlopen(rq, timeout=60))
            break
        except urllib.error.HTTPError as e:
            print("http", e.code, "tentativa", tent)
            time.sleep(10 * (tent + 1))
            out = None
        except Exception as e:
            print("erro", e)
            time.sleep(5)
            out = None
    for i, o in zip(lote, out or [None] * len(lote)):
        if not o:
            res[i] = dict(status="nao_encontrado", pdf="", arxiv="")
            continue
        oa = (o.get("openAccessPdf") or {})
        res[i] = dict(status=oa.get("status") or ("aberto" if o.get("isOpenAccess") else "fechado"), pdf=oa.get("url") or "", arxiv=(o.get("externalIds") or {}).get("ArXiv", ""))
    time.sleep(3)
json.dump(res, open(os.path.join(S, "extracao", "acesso_aberto_s2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(len(res), collections.Counter(v["status"] for v in res.values()), "| com pdf:", sum(1 for v in res.values() if v["pdf"]), "| com arxiv:", sum(1 for v in res.values() if v["arxiv"]))
