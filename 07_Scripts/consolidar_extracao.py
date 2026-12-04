#!/usr/bin/env python3
"""Junta dados_x*.json ao corpus, grava Busca/exportacoes/saida/extracao/estudos_extraidos.json e imprime as distribuicoes."""
import collections, glob, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
dados = {}
for f in sorted(glob.glob(os.path.join(S, "extracao", "dados_x*.json"))):
    for o in json.load(open(f, encoding="utf-8")):
        dados[o["id"]] = o
inc = [r for r in corpus.values() if r["d"] == "I"]
faltam = [r["id"] for r in inc if r["id"] not in dados]
print("incluidos:", len(inc), "| extraidos:", len(dados), "| sem extracao:", faltam)
out = []
for r in inc:
    d = dados.get(r["id"])
    if not d:
        continue
    tipo_veiculo = "periodico" if (r.get("tipo_bib") == "article" or "journal" in (r.get("document_type") or "")) else "conferencia_ou_capitulo"
    if "book" in (r.get("document_type") or "") or r.get("tipo_bib") in ("incollection", "inbook"):
        tipo_veiculo = "capitulo"
    out.append({**{k: r[k] for k in ("id", "title", "year", "venue", "doi", "bases", "keywords", "abstract")}, "tipo_veiculo": tipo_veiculo,
                "tipo_bib": r.get("tipo_bib"), "document_type": r.get("document_type"), **{k: v for k, v in d.items() if k != "id"}})
json.dump(out, open(os.path.join(S, "extracao", "estudos_extraidos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
C = collections.Counter
def dist(titulo, valores):
    c = C(valores)
    print("\n%s (n=%d)" % (titulo, sum(c.values())))
    for k, v in c.most_common():
        print("  %-34s %4d  %5.1f%%" % (k, v, 100 * v / len(out)))
dist("Ano", [o["year"] for o in out])
dist("Tipo de veiculo", [o["tipo_veiculo"] for o in out])
dist("Tipo de pesquisa", [o["tipo_pesquisa"] for o in out])
dist("Fase (principal)", [o["fase"] for o in out])
dist("Tarefa", [o["tarefa"] for o in out])
dist("Abordagem (multirrotulo)", [a for o in out for a in o["abordagens"]])
dist("Categoria do modelo", [o["modelo_categoria"] for o in out])
dist("Avaliacao", [o["avaliacao"] for o in out])
dist("Desafios relatados no resumo (multirrotulo)", [a for o in out for a in o["desafios"]] )
print("\nestudos sem nenhum desafio no resumo:", sum(1 for o in out if not o["desafios"]))
print("modelos mais citados:", C(m for o in out for m in o["modelos"]).most_common(12))
print("\nCasos sinalizados:")
for i in ("E0105", "E0045", "E0426", "E0466"):
    o = next((x for x in out if x["id"] == i), None)
    if o:
        print(" ", i, "|", o["title"][:80], "|", o["fase"], o["tarefa"], o["abordagens"], o["modelos"], "|\n     ", o["abstract"][:380].replace("\n", " "))
