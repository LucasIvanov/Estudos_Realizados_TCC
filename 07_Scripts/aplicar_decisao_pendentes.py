#!/usr/bin/env python3
"""Aplica a decisao do autor sobre os 6 registros pendentes de texto completo (05/10/2026):
incluir E0216, E0223, E0262, E0556; excluir E0106 e E0444 (registrados como CE-2, texto completo inacessivel).
Os 4 incluidos recebem extracao feita a partir do resumo (base_extracao = resumo). Idempotente."""
import ast, json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
INCLUIR = ["E0216", "E0223", "E0262", "E0556"]
EXCLUIR = ["E0106", "E0444"]

# classificacao pelo resumo (mesmo esquema dos demais estudos); "nao_informado" quando o resumo nao permite saber
EXTRACAO = {
    "E0216": dict(tipo_pesquisa="proposta_de_solucao", fase="monitoramento_autoadaptacao", fase_secundaria="", tarefa="operacao_conversacional",
                  abordagens=["multiagente"], modelo_categoria="nao_informado", modelos=[], avaliacao="nao_informado", desafios=[],
                  obs="Conversational multi-agent framework for ML infrastructure monitoring and RCA, agents call analytical microservices via MCP. O resumo nao cita LLM de forma explicita (decisao de inclusao do autor)."),
    "E0223": dict(tipo_pesquisa="proposta_de_solucao", fase="monitoramento_autoadaptacao", fase_secundaria="", tarefa="autorremediacao_incidentes",
                  abordagens=["prompts"], modelo_categoria="nao_informado", modelos=[], avaliacao="sem_avaliacao", desafios=[],
                  obs="Proposta de tese: LLMs para autorremediacao (geracao de runbooks Ansible) em microsservicos, zero-shot e few-shot; ainda sem resultados."),
    "E0262": dict(tipo_pesquisa="avaliacao", fase="design_decomposicao", fase_secundaria="", tarefa="decomposicao_migracao",
                  abordagens=["multiagente"], modelo_categoria="nao_informado", modelos=[], avaliacao="estudo_de_caso", desafios=["outro"],
                  obs="Pipeline de agentes de IA para migrar monolitos Java com conformidade regulatoria; duas implantacoes de campo. O resumo nao informa se os agentes usam LLM (decisao de inclusao do autor)."),
    "E0556": dict(tipo_pesquisa="proposta_de_solucao", fase="orquestracao_implantacao", fase_secundaria="", tarefa="arquitetura_para_servir_llm",
                  abordagens=["nao_informado"], modelo_categoria="nao_informado", modelos=[], avaliacao="nao_informado", desafios=[],
                  obs="Microsservico que categoriza requisicoes a um assistente de IA e gera estatisticas de uso. O resumo nao informa se a categorizacao usa LLM (decisao de inclusao do autor)."),
}

corp_p = os.path.join(S, "corpus_rotulado.json")
corpus = json.load(open(corp_p, encoding="utf-8"))
por_id = {r["id"]: r for r in corpus}
for i in INCLUIR:
    r = por_id[i]
    r["d"] = r["d_final"] = "I"
    r["r_"] = "DECISAO-AUTOR"
    r["n"] = (r.get("n", "").split(" | decisao do autor")[0]) + " | decisao do autor (05/10/2026): incluir"
for i in EXCLUIR:
    r = por_id[i]
    r["d"] = r["d_final"] = "E"
    r["r_"] = "CE-2"
    r["n"] = (r.get("n", "").split(" | decisao do autor")[0]) + " | decisao do autor (05/10/2026): excluir (sem texto completo)"
json.dump(corpus, open(corp_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ext_p = os.path.join(S, "extracao", "estudos_extraidos.json")
est = json.load(open(ext_p, encoding="utf-8"))
ids = {e["id"] for e in est}
modelo = next(e for e in est if not e.get("texto_completo"))
for i in INCLUIR:
    if i in ids:
        continue
    r = por_id[i]
    reg = {k: modelo.get(k) for k in modelo}  # mesmas chaves dos demais
    reg.update(id=i, title=r["title"], year=int(r["year"]), venue=r.get("venue"), doi=r.get("doi"), keywords=r.get("keywords", ""),
               abstract=r.get("abstract", ""), tipo_veiculo=r.get("tipo_veiculo", "conferencia"), tipo_bib=r.get("tipo_bib", "conference"),
               document_type=r.get("document_type", ""), bases=ast.literal_eval(r["bases"]) if isinstance(r.get("bases"), str) else r.get("bases", []),
               oa=False, oa_pdf="", base_extracao="resumo", **EXTRACAO[i])
    est.append(reg)
est.sort(key=lambda e: e["id"])
json.dump(est, open(ext_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("incluidos:", INCLUIR, "| excluidos:", EXCLUIR, "| extracao total:", len(est))
