#!/usr/bin/env python3
"""Incorpora dados_x5.json (extracao pelo resumo dos 50 incluidos na reavaliacao pelo Opus) em estudos_extraidos.json.
Convencao dos 276 anteriores: sistemas de dominio (educacao, saude, financas etc.) com LLM implementados como microsservicos
= tarefa 'arquitetura_para_servir_llm' e fase 'orquestracao_implantacao'. O agente de extracao usou 'outra' + 'design_decomposicao'
como padrao nesses casos; recodifico (exceto E0330, que e raciocinio sobre grafos de servicos, nao um sistema de dominio) e registro em obs. Idempotente."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
rot = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
dados = json.load(open(os.path.join(S, "extracao", "dados_x5.json"), encoding="utf-8"))
ext_p = os.path.join(S, "extracao", "estudos_extraidos.json")
est = json.load(open(ext_p, encoding="utf-8"))
ids = {e["id"] for e in est}
modelo = next(e for e in est if not e.get("texto_completo"))
SEM_RECODIFICAR = {"E0330"}
recod = 0
for d in dados:
    i = d["id"]
    if i in ids:
        continue
    r = rot[i]
    reg = {k: modelo.get(k) for k in modelo}
    reg.update(id=i, title=r["title"], year=int(r["year"]), venue=r.get("venue"), doi=r.get("doi"), keywords=r.get("keywords", ""),
               abstract=r.get("abstract", ""), tipo_veiculo=r.get("tipo_veiculo", "conferencia"), tipo_bib=r.get("tipo_bib", "conference"),
               document_type=r.get("document_type", ""), bases=eval(r["bases"]) if isinstance(r.get("bases"), str) else r.get("bases", []),
               oa=False, oa_pdf="", base_extracao="resumo", **{k: d[k] for k in ("tipo_pesquisa", "fase", "fase_secundaria", "tarefa", "abordagens", "modelo_categoria", "modelos", "avaliacao", "desafios", "obs")})
    if reg["tarefa"] == "outra" and reg["fase"] == "design_decomposicao" and i not in SEM_RECODIFICAR:
        reg["tarefa"], reg["fase"] = "arquitetura_para_servir_llm", "orquestracao_implantacao"
        reg["obs"] = (reg["obs"] + " [recodificado pela convencao: sistema de dominio com LLM em microsservicos]").strip()
        recod += 1
    est.append(reg)
est.sort(key=lambda e: e["id"])
json.dump(est, open(ext_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("incorporados:", len(dados), "| recodificados:", recod, "| total extracao:", len(est))
