#!/usr/bin/env python3
"""Gera Conteudo/estudos_primarios.bib com as entradas s_E#### citadas nos .tex (ou todas, com --todos)
a partir de corpus_unificado.json. Uso: python gerar_bib_estudos.py [--todos]"""
import json, os, re, sys, ast

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = {r["id"]: r for r in json.load(open(os.path.join(SAIDA, "corpus_unificado.json"), encoding="utf-8"))}
final = {r["id"]: r for r in json.load(open(os.path.join(SAIDA, "extracao", "estudos_extraidos.json"), encoding="utf-8"))}
todos = "--todos" in sys.argv
usadas = set()
for d, _, fs in os.walk(RAIZ):
    if "Busca" in d or "Artigos" in d or "Para_Conferir" in d:
        continue
    for f in fs:
        if f.endswith(".tex"):
            t = open(os.path.join(d, f), encoding="utf-8").read()
            usadas |= set(re.findall(r"s_(E\d{4})", t))
ids = sorted(final) if todos else sorted(usadas)
BS = chr(92)


def esc(s):
    for a in ("&", "%", "_", "#"):
        s = s.replace(a, BS + a)
    return s


def norm_unicode(t):
    for a, b in (("‐", "-"), ("‑", "-"), ("’", "'"), ("–", "--"), ("ă", "a"), ("ş", "s"), ("ț", "t")):
        t = t.replace(a, b)
    return t


def lista_autores(v):
    if not v:
        return []
    if isinstance(v, str):
        try:
            v = ast.literal_eval(v)
        except Exception:
            v = [v]
    if isinstance(v, str):
        v = [v]
    return [a.strip() for a in v if isinstance(a, str) and a.strip()]


_ACENTOS = {"á": "'a", "é": "'e", "í": "'i", "ó": "'o", "ú": "'u", "à": "`a", "â": "^a", "ê": "^e", "ô": "^o", "ã": "~a", "õ": "~o", "ü": '"u', "ö": '"o', "ä": '"a', "ñ": "~n", "ç": "c{c}",
            "Á": "'A", "É": "'E", "Í": "'I", "Ó": "'O", "Ú": "'U", "Â": "^A", "Ê": "^E", "Ô": "^O", "Ã": "~A", "Õ": "~O", "Ü": '"U', "Ö": '"O', "Ä": '"A', "Ç": "c{C}"}
_SUFIXOS = {"júnior", "junior", "filho", "neto", "sobrinho", "jr.", "jr"}


def formatar_autor(a):
    """'Nome Sobrenome' vira 'Sobrenome, Nome' (com sufixo Júnior/Filho no sobrenome) e as letras acentuadas
    viram acentos LaTeX entre chaves, para que o BibTeX coloque o sobrenome em maiúsculas sem quebrar o acento."""
    if "," not in a:
        t = a.split()
        if len(t) >= 3 and t[-1].lower() in _SUFIXOS:
            a = " ".join(t[-2:]) + ", " + " ".join(t[:-2])
        elif len(t) >= 2:
            a = t[-1] + ", " + " ".join(t[:-1])
    if "," in a:
        sob, nomes = a.split(",", 1)
        tk = nomes.split()
        if any(t.lower() in ("de", "da", "do", "dos", "das") for t in tk):
            # o estilo abreviaria a particula ("d. S."); abrevio os nomes e mantenho a particula por extenso
            tk = [t[0] + "." for t in tk if t.lower() not in ("de", "da", "do", "dos", "das")]  # o estilo abreviaria a particula ("d."), entao ela sai
            a = sob + ", " + " ".join(tk)
    for k, v in _ACENTOS.items():
        a = a.replace(k, "{" + BS + v + "}")
    return a


saida, faltam = [], []
for i in ids:
    r = corpus.get(i)
    if not r:
        faltam.append(i)
        continue
    autores = [formatar_autor(a) for a in lista_autores(r.get("authors"))]
    tipo = r.get("tipo_bib", "")
    entrada = "article" if tipo == "article" else ("incollection" if tipo in ("incollection", "inbook") else "inproceedings")
    v = r.get("venue") or ""
    if re.search(r"proceedings|conference|symposium|workshop|congress", v, re.I) and not re.search(r"proceedings of the acm on", v, re.I):
        entrada = "inproceedings"
    campos = [
        ("author", " and ".join(autores) if autores else "Autoria n" + BS + "~ao informada"),
        ("title", "{" + esc(r["title"]) + "}"),
        ("journal" if entrada == "article" else "booktitle", esc((r.get("venue") or "").rstrip(" ."))),
        ("year", r["year"]),
    ]
    if r.get("doi"):
        campos.append(("doi", r["doi"]))
    campos = [(k, norm_unicode(str(v))) for k, v in campos]
    corpo =",\n".join("  %s = {%s}" % (k, v) for k, v in campos)
    saida.append("@%s{s_%s,\n%s\n}\n" % (entrada, i, corpo))
rotulo = "todos os incluidos" if todos else "apenas citados"
open(os.path.join(RAIZ, "Conteudo", "estudos_primarios.bib"), "w", encoding="utf-8").write(
    "%% Gerado por Busca/scripts/gerar_bib_estudos.py (" + rotulo + "). Nao editar a mao.\n\n" + "\n".join(saida))
print("entradas:", len(saida), "| sem registro:", faltam, "| ids:", ids if not todos else len(ids))
