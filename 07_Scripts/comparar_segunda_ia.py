#!/usr/bin/env python3
"""Compara a primeira e a segunda classificacao (IAs diferentes): triagem inicial (883) e resolucao das duvidas (187).
Le saida/segunda_ia/label_*.json (ou, para outra IA externa, saida/segunda_ia/externa_*.csv no formato id;d;r;n).
Gera saida/segunda_ia/comparacao.json e Para_Conferir/06_Divergencias_Segunda_IA.md."""
import collections, csv, glob, json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
SEG = os.path.join(S, "segunda_ia")
corpus = [r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8")) if r.get("origem") != "snowballing"]
por_id = {r["id"]: r for r in corpus}
dtri = lambda r: r.get("d_triagem") or r["d"]  # classificacao inicial da primeira IA (sem d_triagem: nunca foi duvida)


def carregar(padrao_json, padrao_csv):
    out = {}
    for p in sorted(glob.glob(os.path.join(SEG, padrao_json))):
        out.update({x["id"]: x for x in json.load(open(p, encoding="utf-8"))})
    for p in sorted(glob.glob(os.path.join(SEG, padrao_csv))):
        for row in csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"):
            out[row["id"]] = row
    return out


def kappa(pares):
    n = len(pares)
    if not n:
        return 0.0
    cats = sorted({a for a, _ in pares} | {b for _, b in pares})
    po = sum(1 for a, b in pares if a == b) / n
    ca, cb = collections.Counter(a for a, _ in pares), collections.Counter(b for _, b in pares)
    pe = sum(ca[c] * cb[c] for c in cats) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


tri2 = carregar("label_[0-9].json", "externa_triagem*.csv")
duv2 = carregar("label_d[0-9].json", "externa_duvidas*.csv")
R = {"triagem": {}, "duvidas": {}}
md = ["# Divergências entre a primeira e a segunda IA", "",
      "A primeira classificação foi feita por um modelo Claude (sessão do Claude Code) e a segunda, de forma independente e sem ver a primeira, por outro modelo (Claude Haiku 4.5). A decisão final é do autor: abaixo estão os casos em que as duas IAs divergem de modo que mude a inclusão.", ""]

# ---------------- triagem inicial (I/E/D)
if tri2:
    pares = [(dtri(por_id[i]), tri2[i]["d"]) for i in tri2 if i in por_id]
    conf = collections.Counter(pares)
    bin_ = [("I" if a == "I" else "N", "I" if b == "I" else "N") for a, b in pares]
    R["triagem"] = dict(n=len(pares), concordancia=round(sum(1 for a, b in pares if a == b) / len(pares), 4), kappa3=round(kappa(pares), 3),
                        concordancia_bin=round(sum(1 for a, b in bin_ if a == b) / len(bin_), 4), kappa_bin=round(kappa(bin_), 3),
                        matriz={"%s>%s" % k: v for k, v in sorted(conf.items())},
                        i_primeira_e_segunda=sum(1 for a, b in pares if a == "I" and b == "I"), i_so_primeira=sum(1 for a, b in pares if a == "I" and b != "I"),
                        i_so_segunda=sum(1 for a, b in pares if a != "I" and b == "I"))
    md += ["## Triagem inicial por título e resumo (%d registros)" % len(pares), "",
           "Concordância %.1f%%, kappa de Cohen %.2f nas três classes (incluir, dúvida, excluir); %.1f%% e kappa %.2f para incluído contra não incluído." % (
               100 * R["triagem"]["concordancia"], R["triagem"]["kappa3"], 100 * R["triagem"]["concordancia_bin"], R["triagem"]["kappa_bin"]), "",
           "Matriz (primeira IA > segunda IA): " + ", ".join("%s: %d" % (k, v) for k, v in R["triagem"]["matriz"].items()), ""]
    # a) estudos hoje incluidos pela primeira IA na triagem direta (I) que a segunda excluiu (E)
    a = [i for i in tri2 if i in por_id and dtri(por_id[i]) == "I" and tri2[i]["d"] == "E"]
    md += ["### A primeira IA incluiu e a segunda excluiu (%d)" % len(a), ""]
    md += ["- **%s** (%s) %s | 1ª: %s | 2ª: %s %s" % (i, por_id[i]["year"], por_id[i]["title"], por_id[i]["n"], tri2[i].get("r", ""), tri2[i].get("n", "")) for i in a] + [""]
    b = [i for i in tri2 if i in por_id and dtri(por_id[i]) == "E" and tri2[i]["d"] == "I"]
    md += ["### A primeira IA excluiu e a segunda incluiu (%d)" % len(b), "(possíveis estudos perdidos pela primeira classificação)", ""]
    md += ["- **%s** (%s) %s | 1ª: %s %s | 2ª: %s" % (i, por_id[i]["year"], por_id[i]["title"], por_id[i].get("r_", ""), por_id[i]["n"], tri2[i].get("n", "")) for i in b] + [""]
    R["triagem"]["lista_i_vs_e"] = a
    R["triagem"]["lista_e_vs_i"] = b

# ---------------- resolucao das duvidas (I/E/T)
if duv2:
    def primeira(r):
        return "T" if r["r_"] == "DECISAO-AUTOR" or (r["r_"] == "CE-2" and "decisao do autor" in r.get("n", "")) else r["d"]
    pares = [(primeira(por_id[i]), duv2[i]["d"]) for i in duv2 if i in por_id]
    conf = collections.Counter(pares)
    R["duvidas"] = dict(n=len(pares), concordancia=round(sum(1 for a, b in pares if a == b) / len(pares), 4), kappa3=round(kappa(pares), 3),
                        matriz={"%s>%s" % k: v for k, v in sorted(conf.items())})
    md += ["## Resolução dos %d casos em dúvida" % len(pares), "",
           "Concordância %.1f%%, kappa %.2f (T = precisa de texto completo, ou seja, decidido pelo autor)." % (100 * R["duvidas"]["concordancia"], R["duvidas"]["kappa3"]), "",
           "Matriz (primeira IA > segunda IA): " + ", ".join("%s: %d" % (k, v) for k, v in R["duvidas"]["matriz"].items()), ""]
    c = [i for i in duv2 if i in por_id and por_id[i]["d"] == "I" and duv2[i]["d"] != "I"]
    md += ["### Incluídos após a dúvida pela primeira IA (ou pelo autor) e não incluídos pela segunda IA (%d)" % len(c),
           "São os que mais precisam de justificativa no Apêndice E.", ""]
    md += ["- **%s** (%s) %s | 1ª: %s | 2ª (%s): %s" % (i, por_id[i]["year"], por_id[i]["title"], por_id[i]["n"], duv2[i]["d"], duv2[i].get("n", "")) for i in c] + [""]
    d = [i for i in duv2 if i in por_id and por_id[i]["d"] == "E" and duv2[i]["d"] == "I"]
    md += ["### Excluídos após a dúvida pela primeira IA e incluídos pela segunda (%d)" % len(d), ""]
    md += ["- **%s** (%s) %s | 1ª: %s %s | 2ª: %s" % (i, por_id[i]["year"], por_id[i]["title"], por_id[i].get("r_", ""), por_id[i]["n"], duv2[i].get("n", "")) for i in d] + [""]
    R["duvidas"]["lista_i_vs_naoi"] = c
    R["duvidas"]["lista_e_vs_i"] = d

json.dump(R, open(os.path.join(SEG, "comparacao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(RAIZ, "Para_Conferir", "06_Divergencias_Segunda_IA.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print(json.dumps({k: {x: y for x, y in v.items() if not x.startswith("lista")} for k, v in R.items()}, ensure_ascii=False, indent=1))
print({k: {x: len(y) for x, y in v.items() if x.startswith("lista")} for k, v in R.items()})
