#!/usr/bin/env python3
"""Compara a classificacao das facetas feita na extracao original (1a) com a segunda classificacao independente (2a IA, Haiku 4.5)
nos 100 estudos sorteados. Facetas de rotulo unico: concordancia e kappa de Cohen. Facetas de varios rotulos (abordagem, desafios):
concordancia e kappa por rotulo (presente ou ausente) e concordancia exata do conjunto.
Saida: Busca/exportacoes/saida/facetas_2a_ia/comparacao.json e Conteudo/numeros_facetas.tex (macros)."""
import json, os, ast, collections

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
D = os.path.join(S, "facetas_2a_ia")
ids = json.load(open(os.path.join(D, "amostra_ids.json")))["ids"]
# a 1a classificacao e a extracao pelo resumo, guardada antes da leitura dos textos completos (estudos_extraidos_antes_50.json)
_f = os.path.join(S, "extracao", "estudos_extraidos_antes_50.json")
if not os.path.exists(_f):
    _f = os.path.join(S, "extracao", "estudos_extraidos.json")
ext = {e["id"]: e for e in json.load(open(_f, encoding="utf-8"))}
seg = {}
for k in (1, 2):
    for o in json.load(open(os.path.join(D, "dados_f%d.json" % k), encoding="utf-8")):
        seg[o["id"]] = o
assert set(seg) == set(ids), "ids da segunda classificacao diferem da amostra"


def lista(v):
    if isinstance(v, list):
        return v
    try:
        return ast.literal_eval(v) if v else []
    except Exception:
        return [v]


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[c] * cb[c] for c in set(a) | set(b)) / (n * n)
    return po, (1.0 if pe == 1 else (po - pe) / (1 - pe))


R = {}
for f in ("tipo_pesquisa", "fase", "tarefa", "modelo_categoria", "avaliacao"):
    a = [ext[i][f] for i in ids]
    b = [seg[i][f] for i in ids]
    po, k = kappa(a, b)
    R[f] = dict(concordancia=po, kappa=k, divergentes=[(i, ext[i][f], seg[i][f]) for i in ids if ext[i][f] != seg[i][f]])
for f, rotulos in (("abordagens", ["prompts", "rag", "multiagente", "ajuste_fino", "nao_informado"]),
                   ("desafios", ["confiabilidade_alucinacao", "desempenho_latencia", "privacidade_seguranca", "custo_recursos", "outro"])):
    A = {i: set(lista(ext[i][f])) for i in ids}
    B = {i: set(lista(seg[i][f])) for i in ids}
    por = {}
    for r in rotulos:
        a = [r in A[i] for i in ids]
        b = [r in B[i] for i in ids]
        po, k = kappa(a, b)
        por[r] = dict(concordancia=po, kappa=k, n1=sum(a), n2=sum(b))
    R[f] = dict(por_rotulo=por, conjunto_igual=sum(A[i] == B[i] for i in ids) / len(ids))
json.dump(R, open(os.path.join(D, "comparacao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def pt(x, d=2):
    return ("%.*f" % (d, x)).replace(".", ",")


def en(x, d=2):
    return "%.*f" % (d, x)


mac = []
nomes = dict(tipo_pesquisa="Tipo", fase="Fase", tarefa="Tarefa", modelo_categoria="Modelo", avaliacao="Avaliacao")
for f, nm in nomes.items():
    mac.append("\\newcommand{\\pConc%s}{%s}" % (nm, pt(100 * R[f]["concordancia"], 0)))
    mac.append("\\newcommand{\\kFac%s}{%s}" % (nm, pt(R[f]["kappa"])))
    mac.append("\\newcommand{\\kFac%sEn}{%s}" % (nm, en(R[f]["kappa"])))
mac.append("\\newcommand{\\pConcAbordagemConjunto}{%s}" % pt(100 * R["abordagens"]["conjunto_igual"], 0))
mac.append("\\newcommand{\\pConcDesafiosConjunto}{%s}" % pt(100 * R["desafios"]["conjunto_igual"], 0))
ks = [v["kappa"] for v in R["abordagens"]["por_rotulo"].values()]
mac.append("\\newcommand{\\kAbordagemMin}{%s}" % pt(min(ks)))
mac.append("\\newcommand{\\kAbordagemMax}{%s}" % pt(max(ks)))
ks = [v["kappa"] for v in R["desafios"]["por_rotulo"].values()]
mac.append("\\newcommand{\\kDesafiosMin}{%s}" % pt(min(ks)))
mac.append("\\newcommand{\\kDesafiosMax}{%s}" % pt(max(ks)))
mac.append("\\newcommand{\\kDesafiosOutro}{%s}" % pt(R["desafios"]["por_rotulo"]["outro"]["kappa"]))
dt = R["tarefa"]["divergentes"]
mac.append("\\newcommand{\\nTarefaDiverg}{%d}" % len(dt))
mac.append("\\newcommand{\\nTarefaDivergOutra}{%d}" % sum(1 for i, x, y in dt if "outra" in (x, y)))
open(os.path.join(RAIZ, "Conteudo", "numeros_facetas.tex"), "w", encoding="utf-8", newline="").write(
    "%% Gerado por Busca/scripts/comparar_facetas_2a_ia.py. Nao editar a mao.\n" + "\n".join(mac) + "\n")

for f in nomes:
    print("%-17s concordancia %.1f%%  kappa %.2f  divergencias %d" % (f, 100 * R[f]["concordancia"], R[f]["kappa"], len(R[f]["divergentes"])))
for f in ("abordagens", "desafios"):
    print(f, "conjunto igual: %.0f%%" % (100 * R[f]["conjunto_igual"]))
    for r, v in R[f]["por_rotulo"].items():
        print("   %-26s conc %.0f%%  kappa %.2f  (1a=%d, 2a=%d)" % (r, 100 * v["concordancia"], v["kappa"], v["n1"], v["n2"]))

# lista das divergencias para conferencia manual (Para_Conferir/11_Facetas_Divergencias.md)
tit = {i: ext[i]["title"] for i in ids}
md = ["# Facetas: divergências entre a extração original (1ª) e a segunda classificação (2ª IA)", "",
      "Amostra de 100 estudos sorteados (semente %d) entre os 250 classificados só pelo resumo. A tabela de resultados está no capítulo de Condução. " % json.load(open(os.path.join(D, "amostra_ids.json")))["semente"] +
      "Nenhuma divergência foi corrigida no corpus: as análises usam a classificação original. Marque abaixo, se quiser, qual das duas está certa.", ""]
for f in ("tipo_pesquisa", "fase", "tarefa", "modelo_categoria", "avaliacao"):
    md += ["## %s (%d divergências)" % (f, len(R[f]["divergentes"])), "", "| Id | Título | 1ª | 2ª |", "|---|---|---|---|"]
    for i, x, y in R[f]["divergentes"]:
        md.append("| %s | %s | %s | %s |" % (i, tit[i].replace("|", "/")[:90], x, y))
    md.append("")
os.makedirs(os.path.join(RAIZ, "Para_Conferir"), exist_ok=True)
open(os.path.join(RAIZ, "Para_Conferir", "11_Facetas_Divergencias.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
