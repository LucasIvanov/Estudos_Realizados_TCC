#!/usr/bin/env python3
"""Valida os arquivos texto_completo_<x>.json: ids do lote presentes, campos obrigatorios, categorias validas e ancoras literais
(presentes na pagina indicada do .txt, ignorando espacos e hifenizacao). Uso: python verificar_texto_completo.py d1 [d2 ...]"""
import json, os, re, sys, unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "extracao")
CAT = {"confiabilidade_alucinacao", "desempenho_latencia", "privacidade_seguranca", "custo_recursos", "outro"}


def norm(t):
    t = unicodedata.normalize("NFKC", t)
    t = t.replace("­", "").replace("-\n", "")
    return re.sub(r"[\s\-‐-―]+", "", t).lower()


def paginas(i):
    txt = open(os.path.join(S, "textos", i + ".txt"), encoding="utf-8").read()
    partes = re.split(r"\n=== PÁGINA (\d+) ===\n", txt)
    return {int(partes[k]): partes[k + 1] for k in range(1, len(partes) - 1, 2)}, txt


tot_ruim = 0
for arg in sys.argv[1:]:
    _m = re.match(r"([a-z]+)([0-9]+)$", arg)
    letra, n = _m.group(1), int(_m.group(2))
    esperado = json.load(open(os.path.join(S, "lotes_%s.json" % letra)))[n - 1]
    dados = json.load(open(os.path.join(S, "texto_completo_%s%d.json" % (letra, n)), encoding="utf-8"))
    ids = [o["id"] for o in dados]
    print("lote %s%d: %d estudos | ids ok: %s" % (letra, n, len(dados), sorted(ids) == sorted(esperado)))
    for o in dados:
        pg, todo = paginas(o["id"])
        tn = norm(todo)
        for k in ("id", "modelos", "ferramentas", "avaliacao", "desafios_declarados", "trabalhos_futuros", "correcao_da_classificacao"):
            if k not in o:
                print("  FALTA CAMPO", o["id"], k)
                tot_ruim += 1
        for d in o.get("desafios_declarados", []):
            if d.get("categoria") not in CAT:
                print("  CATEGORIA INVALIDA", o["id"], d.get("categoria"))
                tot_ruim += 1
            a = norm(d.get("ancora", ""))
            if len(d.get("ancora", "").split()) > 14:
                print("  ANCORA LONGA", o["id"], d["ancora"][:60])
            if not a or a not in tn:
                print("  ANCORA AUSENTE NO TEXTO", o["id"], "p.%s" % d.get("pagina"), d.get("ancora", "")[:70])
                tot_ruim += 1
            elif d.get("pagina") not in pg or a not in norm(pg[d["pagina"]]):
                print("  ANCORA EM OUTRA PAGINA", o["id"], "p.%s" % d.get("pagina"), d["ancora"][:60])
print("problemas:", tot_ruim)
