#!/usr/bin/env python3
"""Gera, para o Parsifal, o complemento da segunda execucao do snowballing (04/12/2026):
- Busca/Parsifal/parsifal_snowballing_refeito.bib: os 17 candidatos incluidos na triagem (E0886 a E0902), com chaves BibTeX simples,
  para importar na fonte 'Snowballing (OpenAlex)' (os dois estudos da primeira execucao, E0884 e E0885, ja estao la);
- Busca/Parsifal/decisoes_snowballing_refeito.csv: o status de cada um (14 Accepted e 3 Rejected, com o criterio)."""
import ast, csv, io, json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
ids = json.load(open(os.path.join(S, "snowballing_refeito_2026-12-03", "ids_snowballing_refeito.json"), encoding="utf-8"))


def autores(a):
    try:
        lst = ast.literal_eval(a) if isinstance(a, str) else list(a or [])
    except Exception:
        lst = [a]
    return " and ".join(x.replace("‐", "-") for x in lst)


bib, linhas = [], []
for i in sorted(ids):
    r = corpus[i]
    tipo = "inproceedings" if r.get("tipo_bib") == "conference" else "article"
    campo_v = "booktitle" if tipo == "inproceedings" else "journal"
    doi = r.get("doi") or ""
    campos = ["author = {%s}" % autores(r.get("authors")), "title = {%s}" % r["title"], "%s = {%s}" % (campo_v, r.get("venue") or ""),
              "year = {%s}" % r["year"], "abstract = {%s}" % (r.get("abstract") or "").replace("{", "(").replace("}", ")")]
    if doi:
        campos += ["doi = {%s}" % doi, "url = {https://doi.org/%s}" % doi]
    bib.append("@%s{Snowballing%s,\n  %s\n}\n" % (tipo, i, ",\n  ".join(campos)))
    if r.get("excl_acesso"):
        status, crit = "Rejected", "CE-2"
    elif r.get("excl_texto"):
        status, crit = "Rejected", r["r_"]
    else:
        status, crit = "Accepted", ""
    linhas.append([i, "Snowballing" + i, status, crit, r["year"], doi, r["title"]])

out = os.path.join(RAIZ, "Busca", "Parsifal")
io.open(os.path.join(out, "parsifal_snowballing_refeito.bib"), "w", encoding="utf-8", newline="").write("\n".join(bib))
with open(os.path.join(out, "decisoes_snowballing_refeito.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["id", "chave_bibtex", "status_parsifal", "criterio", "ano", "doi", "titulo"])
    w.writerows(linhas)
print("entradas:", len(bib), "| Accepted:", sum(1 for l in linhas if l[2] == "Accepted"), "| Rejected:", sum(1 for l in linhas if l[2] == "Rejected"))
