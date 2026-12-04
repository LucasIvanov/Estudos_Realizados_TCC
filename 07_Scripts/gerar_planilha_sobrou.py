#!/usr/bin/env python3
"""Planilha com o que sobrou depois de o Opus decidir as divergencias (06/10/2026):
1) texto completo (o Opus nao conseguiu decidir pelo resumo), 2) casos do autor (4 incluidos sem texto completo + E0444/E0106),
3) retirados pelo Opus (excluidos por ele, incluidos pela 1a IA), 4) incluidos pelo Opus (50), para conferencia e justificativa."""
import glob, json, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
SEG = os.path.join(S, "segunda_ia")
c = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}


def rot(padroes):
    out = {}
    for pad in padroes:
        for p in sorted(glob.glob(os.path.join(SEG, pad))):
            out.update({x["id"]: x for x in json.load(open(p, encoding="utf-8"))})
    return out


opus = rot(["label_opus.json", "label_amostra_[123].json", "label_l206_*.json", "label_dopus_*.json"])
hai = rot(["label_[0-9].json"])
hai_d = rot(["label_d[0-9].json"])
for i, x in hai_d.items():
    hai[i] = x  # a releitura das duvidas prevalece sobre a triagem inicial do Haiku

texto_completo = sorted(i for i, x in opus.items() if x["d"] == "T" and c[i].get("origem") != "snowballing")
autor = ["E0216", "E0223", "E0262", "E0556", "E0106", "E0444"]
retirados = sorted(i for i, r in c.items() if r.get("reav") == "excluir")
entraram = sorted(i for i, r in c.items() if r.get("reav") == "incluir")
texto_completo = [i for i in texto_completo if i not in autor]

COLS = [("Id", 8), ("Ano", 6), ("Título", 42), ("Veículo", 26), ("Resumo (abstract)", 70), ("Situação atual no corpus", 24), ("1ª IA", 34), ("Haiku (2ª IA)", 30), ("Opus (3ª IA)", 38),
        ("SUA DECISÃO", 16), ("SUA JUSTIFICATIVA (vai para o apêndice)", 50)]
wb = Workbook()
wb.remove(wb.active)
cab = PatternFill("solid", fgColor="1F3864")
amar = PatternFill("solid", fgColor="FFF2CC")


def aba(nome, ids, opcoes):
    ws = wb.create_sheet(nome)
    for j, (t, w) in enumerate(COLS, 1):
        cel = ws.cell(row=1, column=j, value=t)
        cel.font, cel.fill, cel.alignment = Font(bold=True, color="FFFFFF"), cab, Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[cel.column_letter].width = w
    dv = DataValidation(type="list", formula1='"%s"' % ",".join(opcoes), allow_blank=True)
    ws.add_data_validation(dv)
    for i, id_ in enumerate(ids, 2):
        r = c[id_]
        h, o = hai.get(id_, {}), opus.get(id_, {})
        atual = "Incluído" if r["d"] == "I" else "Excluído"
        if r.get("r_") == "DECISAO-AUTOR" or (r.get("r_") == "CE-2" and "decisao do autor" in r.get("n", "")):
            atual += " (decisão sua)"
        elif r.get("reav"):
            atual += " (reavaliação pelo Opus)"
        primeira = "%s %s: %s" % ("Incluiu" if r.get("d_antes_reav", r["d"]) == "I" else "Excluiu", r.get("r_antes_reav", r.get("r_", "")), r.get("n", "").split(" | ")[0])
        vals = [id_, r["year"], r["title"], r.get("venue", ""), r.get("abstract") or "[sem resumo]", atual, primeira,
                "%s %s: %s" % (h.get("d", ""), h.get("r", ""), h.get("n", "")), "%s %s: %s" % (o.get("d", ""), o.get("r", ""), o.get("n", "")), None, None]
        for j, v in enumerate(vals, 1):
            ws.cell(row=i, column=j, value=v).alignment = Alignment(wrap_text=True, vertical="top")
        for j in (10, 11):
            ws.cell(row=i, column=j).fill = amar
        dv.add(ws.cell(row=i, column=10))
        ws.row_dimensions[i].height = 150
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = ws.dimensions


aba("1 Texto completo (%d)" % len(texto_completo), texto_completo, ["Incluir", "Excluir", "Texto completo"])
aba("2 Seus casos (%d)" % len(autor), autor, ["Manter", "Mudar para incluir", "Mudar para excluir"])
aba("3 Retirados pelo Opus (%d)" % len(retirados), retirados, ["Confirmar exclusão", "Voltar a incluir"])
aba("4 Entraram pelo Opus (%d)" % len(entraram), entraram, ["Manter incluído", "Excluir", "Texto completo"])
ws = wb.create_sheet("Como usar")
for k, t in enumerate([
        "O corpus já foi atualizado com a regra 'o Opus decide as divergências' (325 incluídos). Esta planilha reúne o que ficou para você.",
        "Aba 1: o Opus não conseguiu decidir pelo resumo. Decida pelo resumo ou abra o artigo.",
        "Aba 2: os 4 que você incluiu sem texto completo (E0216, E0223, E0262, E0556) e os 2 que excluiu (E0106, E0444). Escreva a SUA justificativa; as dos incluídos vão ao Apêndice E.",
        "Aba 3: os 3 que o Opus excluiu e que já saíram do corpus. Confirme ou volte a incluir.",
        "Aba 4: os 50 que entraram pela leitura do Opus. Confira e, se discordar, marque Excluir ou Texto completo.",
        "Salve como 10_Planilha_O_que_Sobrou_preenchida.xlsx na mesma pasta e me avise."], 1):
    ws.cell(row=k, column=1, value=t).alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 130
out = os.path.join(RAIZ, "Para_Conferir", "10_Planilha_O_que_Sobrou.xlsx")
wb.save(out)
print("planilha:", out, "| abas:", len(texto_completo), len(autor), len(retirados), len(entraram), "| texto completo:", texto_completo)
