#!/usr/bin/env python3
"""Procura repeticoes (CE-6) entre os estudos incluidos: mesma pesquisa em mais de uma publicacao (ex.: conferencia e versao
estendida em periodico). Gera candidatos a revisao manual; nao remove nada sozinho."""
import difflib, itertools, json, os, re, sys, unicodedata, collections

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
for r in corpus:                       # desfaz o filtro por tipo: conferencias entram
    r["d_final"] = r["d"]
json.dump(corpus, open(os.path.join(S, "corpus_rotulado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
inc = [r for r in corpus if r["d"] == "I"]


def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", t)).strip()


def sobrenome(a):
    a = (a or "").split(",")[0].strip() if "," in (a or "") else (a or "").split()[-1:] and (a or "").split()[-1]
    return norm(a or "")


def autores(r):
    return {sobrenome(a) for a in r.get("authors", []) if a}


def tipo(r):
    dt = (r.get("document_type") or "").lower()
    tb = (r.get("tipo_bib") or "").lower()
    return "conf" if ("conference" in dt or tb in ("inproceedings", "conference")) else ("cap" if ("chapter" in dt or tb in ("incollection", "inbook")) else "per")


cand = []
for a, b in itertools.combinations(inc, 2):
    ta, tb = norm(a["title"]), norm(b["title"])
    rt = difflib.SequenceMatcher(None, ta, tb).ratio()
    ra = difflib.SequenceMatcher(None, norm(a["abstract"])[:600], norm(b["abstract"])[:600]).ratio() if a["abstract"] and b["abstract"] else 0
    au, bu = autores(a), autores(b)
    ja = len(au & bu) / max(1, min(len(au), len(bu))) if au and bu else 0
    forte = rt >= 0.8 or ra >= 0.7 or (rt >= 0.65 and ja >= 0.5) or (ra >= 0.55 and ja >= 0.5) or ja >= 0.8
    if forte:
        cand.append((rt, ra, ja, a, b))
cand.sort(key=lambda x: -(x[0] + x[1]))
print("estudos incluidos:", len(inc), "| pares candidatos a repeticao:", len(cand))
vistos = set()
for rt, ra, ja, a, b in cand:
    print("\n- titulo %.2f | resumo %.2f | autores em comum %.2f" % (rt, ra, ja))
    for r in (a, b):
        print("   %s  %s  %-4s  %s | %s | doi:%s" % (r["id"], r["year"], tipo(r), r["title"][:78], (r["venue"] or "")[:34], r["doi"] or "-"))
    vistos |= {a["id"], b["id"]}
print("\nids envolvidos:", len(vistos))
