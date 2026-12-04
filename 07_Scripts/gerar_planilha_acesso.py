#!/usr/bin/env python3
"""Gera Para_Conferir/12_Acesso_Texto_Completo.xlsx: lista dos estudos incluidos classificados so pelo resumo, com editora, DOI e link,
para o usuario baixar o PDF (pela rede da Unioeste ou pela CAFe/CAPES) e salvar em Artigos/Estudos_Primarios/ com o id no nome.
Abas: Instrucoes | 1 Links abertos | 2 Teste CAPES (5) | 3 Todos."""
import ast, json, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8")) if r["d"] == "I"}
ext = {e["id"]: e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8")) if e["id"] in corpus}
alvo = sorted(i for i, e in ext.items() if e.get("base_extracao") == "resumo")
_p = os.path.join(S, "extracao", "acesso_aberto_s2.json")
S2 = json.load(open(_p, encoding="utf-8")) if os.path.exists(_p) else {}

PREF = {"10.1109": "IEEE", "10.1145": "ACM", "10.1007": "Springer", "10.1016": "Elsevier", "10.3390": "MDPI (aberto)", "10.5220": "SCITEPRESS",
        "10.48550": "arXiv", "10.1002": "Wiley", "10.1117": "SPIE", "10.23919": "IEEE/IFIP", "10.4204": "EPTCS (aberto)"}


def primeiro_autor(a):
    try:
        v = ast.literal_eval(a) if isinstance(a, str) else list(a or [])
    except Exception:
        v = [a]
    v = [x for x in v if isinstance(x, str) and x.strip()]
    if not v:
        return "?"
    p = v[0].split(",")[0].strip() if "," in v[0] else v[0].split()[-1]
    return p + (" et al." if len(v) > 1 else "")


linhas = []
for i in alvo:
    r, e = corpus[i], ext[i]
    doi = (r.get("doi") or "").strip()
    editora = PREF.get(doi.split("/")[0], "Outra" if doi else "Sem DOI")
    pdf = (e.get("oa_pdf") or "").strip()
    fonte_link = "OpenAlex" if pdf else ""
    if not pdf and S2.get(i, {}).get("pdf"):
        pdf, fonte_link = S2[i]["pdf"], "Semantic Scholar"
    oa = str(e.get("oa")) == "True"
    if pdf:
        situ = "Link aberto: baixar"
    elif oa:
        situ = "OpenAlex diz aberto, sem link: procurar"
    else:
        situ = "Pela rede da Unioeste / CAFe"
    linhas.append(dict(id=i, estudo="%s (%s). %s" % (primeiro_autor(r.get("authors")), r.get("year"), r["title"]), venue=(r.get("venue") or "")[:90],
                       editora=editora, doi=("https://doi.org/" + doi) if doi else "", pdf=pdf, fonte=fonte_link, situ=situ, arquivo=i + ".pdf"))

# teste CAPES: 5 estudos fechados de editoras diferentes (IEEE x2, ACM, Springer, Elsevier)
teste = []
for ed, n in (("IEEE", 2), ("ACM", 1), ("Springer", 1), ("Elsevier", 1)):
    teste += [l for l in linhas if l["editora"] == ed and l["situ"].startswith("Pela rede")][:n]

wb = Workbook()
ws0 = wb.active
ws0.title = "Instruções"
txt = [
    "COMO USAR",
    "",
    "1. Baixe o PDF de cada estudo e salve em Artigos/Estudos_Primarios/ com o id no nome (ex.: E0013.pdf). Um arquivo por estudo.",
    "2. Para os fechados, entre pela rede da Unioeste (no campus ou VPN) ou pelo Portal de Periódicos da CAPES, em 'Acesso CAFe', com o login da universidade.",
    "3. Baixe em ritmo humano, de poucos em poucos. Download em massa pode fazer a editora bloquear o IP da Unioeste.",
    "4. Marque 'Baixado?' como Sim, Não ou Sem acesso, e anote qualquer problema em 'Observação'.",
    "5. Avise quando terminar um lote. Eu leio os PDFs, reclassifico os campos e atualizo as tabelas.",
    "",
    "ORDEM SUGERIDA",
    "Aba '1 Links abertos': os PDFs abertos que meu download automático não conseguiu baixar (as editoras bloqueiam robôs).",
    "Aba '2 Teste CAPES': 5 estudos fechados para testar o acesso (IEEE x2, ACM, Springer, Elsevier). Se abrirem, o resto da aba 3 também deve abrir.",
    "Aba '3 Todos': os %d estudos classificados só pelo resumo, por editora." % len(alvo),
]
for k, t in enumerate(txt, 1):
    ws0.cell(k, 1, t)
ws0["A1"].font = Font(bold=True)
ws0["A9"].font = Font(bold=True)
ws0.column_dimensions["A"].width = 140

COLS = ["Id", "Estudo", "Veículo", "Editora", "Situação", "DOI", "Link do PDF aberto", "Fonte do link", "Salvar como", "Baixado?", "Observação"]
LARG = [8, 70, 38, 14, 30, 34, 40, 16, 14, 11, 30]


def aba(nome, rows):
    ws = wb.create_sheet(nome)
    ws.append(COLS)
    for c in range(1, len(COLS) + 1):
        x = ws.cell(1, c)
        x.font = Font(bold=True, color="FFFFFF")
        x.fill = PatternFill("solid", fgColor="305496")
    for l in rows:
        ws.append([l["id"], l["estudo"], l["venue"], l["editora"], l["situ"], l["doi"], l["pdf"], l["fonte"], l["arquivo"], "Sim" if os.path.exists(os.path.join(RAIZ, "Artigos", "Estudos_Primarios", l["arquivo"])) else "", ""])
        n = ws.max_row
        for col, key in ((6, "doi"), (7, "pdf")):
            if l[key]:
                ws.cell(n, col).hyperlink = l[key]
                ws.cell(n, col).font = Font(color="0563C1", underline="single")
    for c, w in enumerate(LARG, 1):
        ws.column_dimensions[chr(64 + c)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type="list", formula1='"Sim,Não,Sem acesso"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("J2:J%d" % max(ws.max_row, 2))
    return ws


aba("1 Links abertos", [l for l in linhas if l["situ"].startswith("Link aberto")])
aba("2 Teste CAPES", teste)
ordem = {"Link aberto: baixar": 0, "OpenAlex diz aberto, sem link: procurar": 1, "Pela rede da Unioeste / CAFe": 2}
aba("3 Todos", sorted(linhas, key=lambda l: (ordem[l["situ"]], l["editora"], l["id"])))
out = os.path.join(RAIZ, "Para_Conferir", "12_Acesso_Texto_Completo.xlsx")
wb.save(out)
import collections
print(len(linhas), "estudos |", collections.Counter(l["situ"] for l in linhas), "| teste:", [l["id"] for l in teste], "|", out)
