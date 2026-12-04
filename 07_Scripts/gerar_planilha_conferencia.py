#!/usr/bin/env python3
"""Gera Busca/Planilha_Conferencia.xlsx para a revisao do autor sobre a pre-classificacao."""
import json, os, random
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
inc = sorted([r for r in corpus if r["d"] == "I"], key=lambda r: (-(r["year"] or 0), r["id"]))
pend = [r for r in corpus if r["d"] == "T"]
exc2 = [r for r in corpus if r["d"] == "E" and r.get("d_triagem") == "D"]   # excluidos na segunda leitura
exc1 = [r for r in corpus if r["d"] == "E" and r.get("d_triagem") != "D"]   # excluidos na triagem inicial
random.seed(20261005)
amostra = sorted(random.sample(exc2, 50) + random.sample(exc1, 50), key=lambda r: r["id"])

FINO = Side(style="thin", color="BBBBBB")
CAB = PatternFill("solid", fgColor="DCE6F2")
ENT = PatternFill("solid", fgColor="FFF2CC")


def aba(wb, nome, regs, decisao_lista, rotulo_decisao):
    ws = wb.create_sheet(nome)
    cols = ["ID", "Ano", "Título", "Veículo", "DOI", "Bases", "Critério (pré-classificação)", "Justificativa da pré-classificação",
            "Resumo", rotulo_decisao, "Observação"]
    ws.append(cols)
    for r in regs:
        ws.append([r["id"], r["year"], r["title"], r["venue"], r["doi"], "; ".join(r["bases"]), r["r_"], r["n"],
                   r["abstract"], None, None])
    larg = [8, 6, 48, 28, 26, 18, 14, 40, 90, 20, 36]
    for i, w in enumerate(larg, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = CAB
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for linha in ws.iter_rows(min_row=2):
        for c in linha:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = Border(top=FINO, bottom=FINO, left=FINO, right=FINO)
        linha[9].fill = ENT
        linha[10].fill = ENT
        ws.row_dimensions[linha[0].row].height = 120
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type="list", formula1='"%s"' % ",".join(decisao_lista), allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("J2:J%d" % (len(regs) + 1))
    return ws


wb = Workbook()
ws0 = wb.active
ws0.title = "Leia-me"
linhas = [
    "Planilha de conferência da pré-classificação (busca de 02/10/2026)",
    "",
    "Objetivo: permitir que o autor revise as decisões de inclusão e exclusão sugeridas na pré-classificação por título e resumo.",
    "Preencha a coluna amarela 'Sua decisão' em cada aba (lista suspensa) e, se quiser, a 'Observação'.",
    "",
    "Aba 'Incluídos': %d estudos que a pré-classificação indicou incluir. Marque Concordo, Discordo ou Dúvida." % len(inc),
    "Aba 'Pendentes': %d estudos que exigem leitura do texto completo. Marque Incluir ou Excluir (e o motivo na observação)." % len(pend),
    "Aba 'Amostra de excluídos': %d registros sorteados entre os excluídos (50 dos que estavam em dúvida e foram excluídos na segunda leitura; 50 da triagem inicial). Marque Concordo, Discordo ou Dúvida." % len(amostra),
    "",
    "Critérios: CI-1 (interseção LLM e microsserviços), CE-3 (não é estudo primário completo), CE-4 (IA tradicional), CE-5 (interseção tangencial).",
    "Se houver muitas discordâncias na amostra de excluídos, a triagem dos excluídos deve ser revista.",
    "Depois de preencher, salve o arquivo e avise para que as decisões sejam aplicadas ao corpus.",
]
for l in linhas:
    ws0.append([l])
ws0["A1"].font = Font(bold=True, size=13)
ws0.column_dimensions["A"].width = 130
for row in ws0.iter_rows():
    row[0].alignment = Alignment(wrap_text=True)
aba(wb, "Incluídos", inc, ["Concordo", "Discordo", "Dúvida"], "Sua decisão")
aba(wb, "Pendentes", pend, ["Incluir", "Excluir"], "Sua decisão")
aba(wb, "Amostra de excluídos", amostra, ["Concordo", "Discordo", "Dúvida"], "Sua decisão")
destino = os.path.join(RAIZ, "Busca", "Planilha_Conferencia.xlsx")
wb.save(destino)
print("gerada:", destino)
print("incluidos:", len(inc), "| pendentes:", len(pend), "| amostra de excluidos:", len(amostra))
