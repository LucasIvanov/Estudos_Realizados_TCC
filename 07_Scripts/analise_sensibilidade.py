#!/usr/bin/env python3
"""Analise de sensibilidade: refaz as distribuicoes das facetas sem os estudos de fronteira mantidos no corpus (microsservicos periféricos
ou LLM como componente de uma aplicacao de dominio) e compara com o corpus completo. Saida: Conteudo/numeros_sensibilidade.tex (macros)
e Busca/exportacoes/saida/sensibilidade.json. Os estudos que nao estiverem mais no corpus sao ignorados."""
import collections, json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
PERIFERICOS = ["E0112", "E0881", "E0145", "E0368", "E0150", "E0006", "E0092", "E0105", "E0139", "E0142", "E0144", "E0153", "E0207", "E0419", "E0434", "E0469", "E0513", "E0898", "E0892", "E0902", "E0891", "E0897"]
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
est = [e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8")) if corpus[e["id"]]["d"] == "I"]
per = [e["id"] for e in est if e["id"] in PERIFERICOS]
sem = [e for e in est if e["id"] not in PERIFERICOS]
FACETAS = [("tipo_pesquisa", False), ("fase", False), ("tarefa", False), ("abordagens", True), ("modelo_categoria", False), ("desafios", True)]


def dist(lista, campo, multi):
    c = collections.Counter()
    for e in lista:
        v = e.get(campo)
        for x in (v if multi else [v]) if v else []:
            c[x] += 1
    return {k: 100.0 * n / len(lista) for k, n in c.items()}


saida, difmax, top_igual, ordem_igual = {}, 0.0, 0, 0
for campo, multi in FACETAS:
    a, b = dist(est, campo, multi), dist(sem, campo, multi)
    ks = set(a) | set(b)
    dif = max(abs(a.get(k, 0) - b.get(k, 0)) for k in ks)
    difmax = max(difmax, dif)
    ra = [k for k, _ in sorted(a.items(), key=lambda t: (-t[1], t[0]))]
    rb = [k for k, _ in sorted(b.items(), key=lambda t: (-t[1], t[0]))]
    top_igual += ra[0] == rb[0]
    ordem_igual += ra[:4] == rb[:4]
    saida[campo] = {"dif_max_pp": round(dif, 2), "top_igual": ra[0] == rb[0], "ordem_igual": ra[:4] == rb[:4], "ordem_com": ra[:4], "ordem_sem": rb[:4]}
saida["_resumo"] = {"perifericos": per, "n_com": len(est), "n_sem": len(sem), "dif_max_pp": round(difmax, 2), "facetas_top_igual": top_igual, "facetas_ordem_igual": ordem_igual}
json.dump(saida, open(os.path.join(S, "sensibilidade.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
vir = lambda x: ("%.1f" % x).replace(".", ",")
M = {"nSensPerifericos": len(per), "nSensSem": len(sem), "pSensDifMax": vir(difmax), "nSensTopIgual": top_igual, "nSensOrdemIgual": ordem_igual, "nSensFacetas": len(FACETAS)}
open(os.path.join(RAIZ, "Conteudo", "numeros_sensibilidade.tex"), "w", encoding="utf-8", newline="").write(
    "% gerado por Busca/scripts/analise_sensibilidade.py\n" + "".join("\\newcommand{\\%s}{%s\\xspace}\n" % (k, v) for k, v in M.items()))
print(json.dumps(saida, ensure_ascii=False, indent=1))
