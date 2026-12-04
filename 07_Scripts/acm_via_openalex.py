#!/usr/bin/env python3
"""
Complemento para a ACM DL: a exportacao nativa exige acesso premium.
Busca no OpenAlex os registros com DOI da ACM (prefixo 10.1145), aplica a MESMA string do protocolo
(emulada por expressoes regulares sobre titulo e resumo) e grava Busca/exportacoes/acm_openalex.bib.
O texto do TCC deve declarar que a ACM DL foi coberta por este meio (limitacao).
"""
import json, os, re, sys, time, urllib.parse, urllib.request

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "Busca", "exportacoes", "acm_openalex.bib")
UA = {"User-Agent": "tcc-msl/1.0"}

MS = re.compile(r"microservic\w*|micro[\s-]servic\w*", re.I)
LLM = [re.compile(p, re.I) for p in (
    r"large language model\w*", r"\bLLM\w*", r"\blanguage model\w*", r"generative[\s-]AI\b",
    r"generative artificial intelligence", r"\bgen[\s-]AI\b", r"\bgenAI\b", r"\bGPT\w*", r"\bChatGPT\b",
    r"foundation model\w*", r"agentic[\s-]AI", r"\bAI[\s-]agent\w*", r"retrieval[\s-]augmented")]
AMPLA = ('(microservice OR "micro service") AND ("large language model" OR LLM OR "language model" OR "generative AI" '
         'OR "generative artificial intelligence" OR "gen AI" OR genAI OR GPT OR ChatGPT OR "foundation model" '
         'OR "AI agent" OR "agentic AI" OR "retrieval-augmented")')


def get(url):
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return json.load(r)
        except Exception as e:
            err = e
            time.sleep(3 * (t + 1))
    raise err


def abstract(w):
    ii = w.get("abstract_inverted_index")
    if not ii:
        return ""
    pos = {}
    for palavra, idxs in ii.items():
        for k in idxs:
            pos[k] = palavra
    return " ".join(pos[k] for k in sorted(pos))


def esc(t):
    return re.sub(r"([&%#_$])", r"\\\1", (t or "").replace("{", "").replace("}", "").replace("\\", "")).strip()


filtro = "doi_starts_with:10.1145,title_and_abstract.search:" + AMPLA
base = ("https://api.openalex.org/works?filter=" + urllib.parse.quote(filtro, safe=":,") +
        "&per-page=200&select=id,doi,title,publication_year,type,primary_location,authorships,abstract_inverted_index")
cursor, regs, total = "*", [], 0
while cursor:
    d = get(base + "&cursor=" + urllib.parse.quote(cursor))
    total = d["meta"]["count"]
    regs += d["results"]
    cursor = d["meta"].get("next_cursor")
    if not d["results"]:
        break
print("candidatos com DOI da ACM (busca ampla):", total)

saida, tipos = [], {"conference-paper": "inproceedings", "article": "article", "book-chapter": "incollection"}
for w in regs:
    ab = abstract(w)
    txt = (w.get("title") or "") + " . " + ab
    if not MS.search(txt) or not any(p.search(txt) for p in LLM):
        continue
    t = tipos.get(w.get("type"), "misc")
    fonte = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    autores = " and ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:12])
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    campos = [("author", autores), ("title", esc(w.get("title"))), ("year", str(w.get("publication_year") or "")),
              ("journal" if t == "article" else "booktitle", esc(fonte)), ("doi", doi), ("abstract", esc(ab)),
              ("note", "ACM DL via OpenAlex " + w["id"].split("/")[-1])]
    saida.append("@%s{acmoa%04d,\n%s\n}\n" % (t, len(saida) + 1, ",\n".join("  %s = {%s}" % (k, v) for k, v in campos if v)))
open(SAIDA, "w", encoding="utf-8", newline="\n").write("\n".join(saida))
print("registros que atendem a string (titulo/resumo):", len(saida), "->", SAIDA)
