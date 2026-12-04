#!/usr/bin/env python3
"""Confere os PDFs novos em Artigos/Estudos_Primarios/ (arquivos E####.pdf): abre, conta paginas, extrai texto e compara o titulo esperado
com o texto das 3 primeiras paginas. Lista os ausentes da aba '1 Links abertos'. Saida: tabela no terminal e saida/extracao/conferencia_pdfs.json."""
import json, os, re, subprocess, unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
PDFS = os.path.join(RAIZ, "Artigos", "Estudos_Primarios")
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8")) if r["d"] == "I"}
from openpyxl import load_workbook
ws = load_workbook(os.path.join(RAIZ, "Para_Conferir", "12_Acesso_Texto_Completo.xlsx"))["1 Links abertos"]
esperados = [r[0] for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]


def palavras(t):
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.findall(r"[a-z0-9]{3,}", t)


res = {}
for i in esperados:
    p = os.path.join(PDFS, i + ".pdf")
    if not os.path.exists(p):
        res[i] = dict(estado="AUSENTE")
        continue
    try:
        info = subprocess.run(["pdfinfo", p], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        pag = int(re.search(r"Pages:\s+(\d+)", info).group(1)) if "Pages:" in info else 0
        txt = subprocess.run(["pdftotext", "-l", "3", p, "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    except Exception as e:
        res[i] = dict(estado="ERRO " + str(e)[:40])
        continue
    tw = [w for w in palavras(corpus[i]["title"]) if len(w) > 3]
    pw = set(palavras(txt))
    cob = (sum(1 for w in tw if w in pw) / len(tw)) if tw else 0
    est = "OK" if cob >= 0.7 and len(txt) > 1500 else ("SEM TEXTO (escaneado?)" if len(txt) < 1500 else "TITULO NAO CONFERE")
    res[i] = dict(estado=est, paginas=pag, kb=os.path.getsize(p) // 1024, cobertura_titulo=round(cob, 2), chars=len(txt))
json.dump(res, open(os.path.join(S, "extracao", "conferencia_pdfs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(v["estado"] for v in res.values()))
for i, v in res.items():
    if v["estado"] != "OK":
        print(i, v, "|", corpus[i]["title"][:80])
