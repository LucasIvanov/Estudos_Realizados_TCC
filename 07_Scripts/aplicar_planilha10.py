#!/usr/bin/env python3
"""Aplica as decisoes do autor registradas em Para_Conferir/10_Planilha_O_que_Sobrou_preenchido.xlsx (06/10/2026).
Colunas: J = decisao, K = justificativa (o autor registrou o criterio: CI-1, CE-4, CE-5...). Abas: 1 texto completo, 2 casos do autor,
3 retirados pelo Opus, 4 entraram pelo Opus. Guarda a decisao anterior em d_antes_reav (se ainda nao existir) e as justificativas
dos incluidos por decisao do autor em saida/justificativas_autor.json. E0444 (incluido agora) recebe extracao pelo resumo. Idempotente."""
import json, os, re
from openpyxl import load_workbook

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
ARQ = os.path.join(RAIZ, "Para_Conferir", "10_Planilha_O_que_Sobrou_preenchido.xlsx")
corp_p = os.path.join(S, "corpus_rotulado.json")
corpus = json.load(open(corp_p, encoding="utf-8"))
por_id = {r["id"]: r for r in corpus}


def alvo(txt):
    t = (txt or "").strip().lower()
    if t.startswith(("incluir", "manter inclu", "voltar a incluir", "mudar para incluir")):
        return "I"
    if t.startswith(("excluir", "confirmar exclus", "mudar para excluir")):
        return "E"
    return None


decisoes = []
wb = load_workbook(ARQ)
for ws in wb.worksheets:
    if ws.title == "Como usar":
        continue
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0]:
            decisoes.append((row[0], alvo(row[9]), (row[10] or "").strip(), ws.title))

mudancas, justificativas = [], {}
for i, a, just, aba in decisoes:
    r = por_id[i]
    if a is None:
        continue
    atual = r["d"]
    if atual != a:
        r.setdefault("d_antes_reav", atual)
        r.setdefault("r_antes_reav", r.get("r_", ""))
        mudancas.append((i, atual, a, just))
    r["d"] = r["d_final"] = a
    cod = just if re.fullmatch(r"(CE|CI)-\d", just) else ""
    if a == "E":
        if r.get("r_") in ("REAVALIACAO-OPUS", "DECISAO-AUTOR") or atual != a:
            r["r_"] = cod if cod.startswith("CE") else (r.get("r_antes_reav") if str(r.get("r_antes_reav", "")).startswith("CE") else "CE-5")
    else:
        if atual != a or r.get("r_") == "REAVALIACAO-OPUS":
            r["r_"] = "DECISAO-AUTOR"
        if r.get("r_") == "DECISAO-AUTOR":
            justificativas[i] = cod or just
    nota = " | decisao do autor (planilha 10): %s%s" % ("incluir" if a == "I" else "excluir", " (%s)" % just if just else "")
    if "planilha 10" not in r.get("n", ""):
        r["n"] = r.get("n", "") + nota
json.dump(corpus, open(corp_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(justificativas, open(os.path.join(S, "justificativas_autor.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# extracao pelo resumo dos incluidos que ainda nao a tem
ext_p = os.path.join(S, "extracao", "estudos_extraidos.json")
est = json.load(open(ext_p, encoding="utf-8"))
ids = {e["id"] for e in est}
EXT = {"E0444": dict(tipo_pesquisa="proposta_de_solucao", fase="desenvolvimento_testes", fase_secundaria="", tarefa="outra", abordagens=["nao_informado"],
                     modelo_categoria="nao_informado", modelos=[], avaliacao="prova_de_conceito", desafios=[],
                     obs="Pipeline sem codigo que orquestra analises de garantia de microsservicos, com geracao de testes (AITest); demonstracao de fluxo, sem metricas. O resumo nao informa o modelo (decisao de inclusao do autor).")}
modelo = next(e for e in est if not e.get("texto_completo"))
for i, a, just, aba in decisoes:
    if a == "I" and i not in ids and i in EXT:
        r = por_id[i]
        reg = {k: modelo.get(k) for k in modelo}
        reg.update(id=i, title=r["title"], year=int(r["year"]), venue=r.get("venue"), doi=r.get("doi"), keywords=r.get("keywords", ""),
                   abstract=r.get("abstract", ""), tipo_veiculo=r.get("tipo_veiculo", "conferencia"), tipo_bib=r.get("tipo_bib", "conference"),
                   document_type=r.get("document_type", ""), bases=eval(r["bases"]) if isinstance(r.get("bases"), str) else r.get("bases", []),
                   oa=False, oa_pdf="", base_extracao="resumo", **EXT[i])
        est.append(reg)
est.sort(key=lambda e: e["id"])
json.dump(est, open(ext_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
faltam = [i for i, a, j, ab in decisoes if a == "I" and i not in {e["id"] for e in est}]
print("decisoes lidas:", len(decisoes), "| mudancas de estado:", mudancas, "| incluidos sem extracao:", faltam, "| incluidos agora:", sum(1 for r in corpus if r["d"] == "I"))
