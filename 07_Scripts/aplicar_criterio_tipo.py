#!/usr/bin/env python3
"""Aplica o criterio de tipo de publicacao decidido pelo autor com o orientador: conferencias sao descartadas.
Grava d_final e tipo_veiculo em corpus_rotulado.json e imprime o impacto na selecao e na extracao."""
import collections, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
C = collections.Counter


def tipo(r):
    dt = (r.get("document_type") or "").lower()
    tb = (r.get("tipo_bib") or "").lower()
    if "conference" in dt or tb in ("inproceedings", "conference", "proceedings"):
        return "conferencia"
    if "chapter" in dt or tb in ("incollection", "inbook"):
        return "capitulo"
    if tb == "article" or "article" in dt or "journal" in dt:
        return "periodico"
    return "outro"


for r in corpus:
    r["tipo_veiculo"] = tipo(r)
    r["d_final"] = "E-TIPO" if r["tipo_veiculo"] == "conferencia" else r["d"]
json.dump(corpus, open(os.path.join(S, "corpus_rotulado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Tipo de publicacao dos 883 registros:", dict(C(r["tipo_veiculo"] for r in corpus)))
nao_conf = [r for r in corpus if r["tipo_veiculo"] != "conferencia"]
print("Sem as conferencias:", len(nao_conf), "registros ->", dict(C(r["d"] for r in nao_conf)))
print("Incluidos antes:", sum(1 for r in corpus if r["d"] == "I"), "| depois:", sum(1 for r in corpus if r["d_final"] == "I"))
print("  por tipo:", dict(C(r["tipo_veiculo"] for r in corpus if r["d_final"] == "I")))
print("  por ano :", sorted(C(r["year"] for r in corpus if r["d_final"] == "I").items()))
print("  por base:", dict(C(b for r in corpus if r["d_final"] == "I" for b in r["bases"])))
print("Pendentes (T) que sao conferencia:", [r["id"] for r in corpus if r["d"] == "T" and r["tipo_veiculo"] == "conferencia"],
      "| que nao sao:", [r["id"] for r in corpus if r["d"] == "T" and r["tipo_veiculo"] != "conferencia"])
# impacto na extracao
ext = {e["id"]: e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8"))}
fin = [ext[r["id"]] for r in corpus if r["d_final"] == "I" and r["id"] in ext]
print("\nDistribuicao nos %d estudos restantes:" % len(fin))
for campo in ("tipo_pesquisa", "fase", "tarefa", "avaliacao", "modelo_categoria"):
    print(" ", campo, dict(C(e[campo] for e in fin).most_common()))
print("  abordagens", dict(C(a for e in fin for a in e["abordagens"]).most_common()))
print("  desafios  ", dict(C(a for e in fin for a in e["desafios"]).most_common()), "| sem desafio:", sum(1 for e in fin if not e["desafios"]))
print("  com PDF aberto:", sum(1 for e in fin if e.get("oa_pdf")), "| acesso aberto:", sum(1 for e in fin if e.get("oa")))
print("  periodicos mais frequentes:", C(e["venue"] for e in fin).most_common(8))
print("\nPilot (5 artigos de controle): periodicos = Hebbar (Future Technology) e Chaplia (BJMC); conferencias = Guan e Garcia; Esposito = preprint/LNCS")
