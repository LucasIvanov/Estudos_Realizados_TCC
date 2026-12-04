#!/usr/bin/env python3
"""Gera Busca/Parsifal/parsifal_snowballing_2.bib com os estudos incluidos por snowballing (origem = snowballing),
com chaves BibTeX simples (sem espaco nem acento), para importar no Parsifal como fonte 'Snowballing (OpenAlex)'."""
import ast, io, json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
corpus = json.load(open(os.path.join(RAIZ, "Busca", "exportacoes", "saida", "corpus_rotulado.json"), encoding="utf-8"))


def autores(a):
    try:
        lst = ast.literal_eval(a) if isinstance(a, str) else list(a or [])
    except Exception:
        lst = [a]
    return " and ".join(x.replace("‐", "-") for x in lst)


saida = []
for r in corpus:
    if r.get("origem") != "snowballing" or r["d"] != "I":
        continue
    tipo = "inproceedings" if r.get("tipo_bib") == "conference" else "article"
    campo_v = "booktitle" if tipo == "inproceedings" else "journal"
    linhas = ["author = {%s}" % autores(r.get("authors")), "title = {%s}" % r["title"], "%s = {%s}" % (campo_v, r.get("venue") or ""),
              "year = {%s}" % r["year"], "doi = {%s}" % r["doi"], "abstract = {%s}" % (r.get("abstract") or "").replace("{", "(").replace("}", ")"),
              "url = {https://doi.org/%s}" % r["doi"]]
    saida.append("@%s{Snowballing%s,\n  %s\n}\n" % (tipo, r["id"], ",\n  ".join(linhas)))
out = os.path.join(RAIZ, "Busca", "Parsifal", "parsifal_snowballing_2.bib")
io.open(out, "w", encoding="utf-8", newline="").write("\n".join(saida))
print("entradas:", len(saida), "|", out)
