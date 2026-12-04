#!/usr/bin/env python3
"""Gera Para_Conferir/08_Planilha_Decisoes_Opus.xlsx para o autor preencher:
abas (1) 51 que o Opus incluiria, (2) 9 que precisam de texto completo, (3) 5 casos em que o Opus discordou da inclusao da 1a IA, (4) criterios."""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
SEG = os.path.join(S, "segunda_ia")
c = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
op206 = json.load(open(os.path.join(SEG, "opus_206.json"), encoding="utf-8"))
op43 = {x["id"]: x for x in json.load(open(os.path.join(SEG, "label_opus.json"), encoding="utf-8"))}
hai = {}
for k in range(1, 6):
    hai.update({x["id"]: x for x in json.load(open(os.path.join(SEG, "label_%d.json" % k), encoding="utf-8"))})
for k in (1, 2):
    hai.update({x["id"]: dict(x, doc="duvida") for x in json.load(open(os.path.join(SEG, "label_d%d.json" % k), encoding="utf-8"))})

COLS = [("Id", 8), ("Ano", 6), ("Título", 42), ("Veículo", 28), ("Resumo (abstract)", 70), ("1ª IA (decisão e motivo)", 38), ("Haiku (2ª IA)", 30), ("Opus (3ª IA)", 38),
        ("SUA DECISÃO", 16), ("SUA JUSTIFICATIVA (vai para o apêndice)", 50)]
head_fill = PatternFill("solid", fgColor="1F3864")
fill_in = PatternFill("solid", fgColor="FFF2CC")
wb = Workbook()
wb.remove(wb.active)


def aba(nome, ids, opcoes, fonte_opus):
    ws = wb.create_sheet(nome)
    for j, (t, w) in enumerate(COLS, 1):
        cel = ws.cell(row=1, column=j, value=t)
        cel.font = Font(bold=True, color="FFFFFF")
        cel.fill = head_fill
        cel.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[cel.column_letter].width = w
    dv = DataValidation(type="list", formula1='"%s"' % ",".join(opcoes), allow_blank=True)
    ws.add_data_validation(dv)
    for i, id_ in enumerate(ids, 2):
        r = c[id_]
        h = hai.get(id_, {})
        o = fonte_opus[id_]
        primeira = "%s %s: %s" % ("Incluiu" if r["d"] == "I" else "Excluiu", r.get("r_", ""), r.get("n", ""))
        vals = [id_, r["year"], r["title"], r.get("venue", ""), r.get("abstract") or "[sem resumo]", primeira,
                "%s %s: %s" % (h.get("d", ""), h.get("r", ""), h.get("n", "")), "%s %s: %s" % (o["d"], o.get("r", ""), o.get("n", "")), None, None]
        for j, v in enumerate(vals, 1):
            cel = ws.cell(row=i, column=j, value=v)
            cel.alignment = Alignment(wrap_text=True, vertical="top")
        for j in (9, 10):
            ws.cell(row=i, column=j).fill = fill_in
        dv.add(ws.cell(row=i, column=9))
        ws.row_dimensions[i].height = 150
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = ws.dimensions
    return ws


ids_i = [i for i in sorted(op206) if op206[i]["d"] == "I"]
ids_t = [i for i in sorted(op206) if op206[i]["d"] == "T"]
ids_5 = ["E0262", "E0268", "E0614", "E0719", "E0746"]
aba("1 Opus incluiria (%d)" % len(ids_i), ids_i, ["Incluir", "Excluir", "Texto completo"], op206)
aba("2 Texto completo (%d)" % len(ids_t), ids_t, ["Incluir", "Excluir", "Texto completo"], op206)
aba("3 Casos 1a IA incluiu (5)", ids_5, ["Manter incluído", "Excluir", "Texto completo"], op43)
ws = wb.create_sheet("Critérios")
linhas = ["CI-1: o estudo aborda de forma explícita o uso, a aplicação, a experimentação ou a adaptação de LLMs ou IA Generativa no ecossistema da Arquitetura de Microsserviços.",
          "Regra da interseção: incluir só quando AMBOS são substantivos: (a) componente LLM/IA Generativa (agentes baseados em LLM, RAG, prompts, ajuste fino, GPT/Claude/Gemini/Llama etc.); (b) microsserviços são objeto ou contexto arquitetural real do sistema construído, analisado, gerado, gerenciado ou diagnosticado.",
          "CE-3: não é trabalho primário completo (pôster, tutorial, editorial, livro, tese) ou é estudo secundário/survey.",
          "CE-4: IA tradicional (ML supervisionado, RL clássico, GNN, LSTM, Transformers sobre séries numéricas) sem foco em LLM; modelos pré-treinados menores (BERT etc.) só como classificadores.",
          "CE-5: LLM e microsserviços de forma isolada ou tangencial (ex.: só consome a API do ChatGPT; ou 'microsserviços' só como detalhe de implantação, contêineres, cloud-native).",
          "Agentic AI / AI agents: incluir só se o resumo indicar LLM; caso contrário excluir (CE-4) ou texto completo.",
          "Texto completo: usar só quando o resumo for insuficiente para decidir.",
          "Sua justificativa: escreva a razão em uma ou duas frases, citando o elemento do resumo; ela vai literalmente para o Apêndice E do TCC."]
for k, t in enumerate(linhas, 1):
    ws.cell(row=k, column=1, value=t).alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 130
out = os.path.join(RAIZ, "Para_Conferir", "08_Planilha_Decisoes_Opus.xlsx")
wb.save(out)
print("planilha:", out, "| abas:", len(ids_i), len(ids_t), len(ids_5))
