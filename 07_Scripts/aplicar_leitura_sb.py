#!/usr/bin/env python3
"""Registra os ajustes e as exclusoes da leitura do texto completo dos 16 estudos do snowballing refeito (lotes sb1 e sb2, 04/12/2026):
- ajustes_manuais.json: abordagens corrigidas (E0896, E0900 e E0901 usam prompts; o resumo nao informava);
- justificativas_texto_completo.json: E0891 (CE-4) e E0897 (CE-5), escopo nao sustentado pelo texto completo, marcados como provisorios
  ate o autor confirmar. Idempotente. Depois: consolidar_texto_completo.py e aplicar_exclusoes_texto_completo.py."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
AJ = os.path.join(S, "extracao", "ajustes_manuais.json")
aj = json.load(open(AJ, encoding="utf-8"))
aj["abordagens"].update({"E0896": ["prompts"], "E0900": ["prompts"], "E0901": ["prompts"]})
json.dump(aj, open(AJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

JP = os.path.join(S, "justificativas_texto_completo.json")
J = json.load(open(JP, encoding="utf-8"))
J["E0891"] = {"criterio": "CE-4", "provisorio": True, "data": "04/12/2026",
              "evidencia": "O estudo propõe e avalia um arcabouço determinístico de decisão para análise de causa-raiz, com um conjunto de árvores Extra Trees sobre métricas do RE1-OB (p. 12), sem modelo de linguagem em execução. Os autores dizem que o experimento avaliou o arcabouço e o registro, e não LLMs generativos nomeados (p. 12). O LLM aparece só como o agente que poderia chamar a camada proposta."}
J["E0897"] = {"criterio": "CE-5", "provisorio": True, "data": "04/12/2026",
              "evidencia": "O estudo trata de análise de causa-raiz agêntica com LLM sobre defeitos de negócio de comércio eletrônico (custo, qualidade, estoque), e não de microsserviços ou arquitetura de serviços. Os microsserviços aparecem só como contexto (p. 1) e os autores dizem mirar defeitos de negócio, e não incidentes de infraestrutura (p. 2)."}
json.dump(J, open(JP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("abordagens:", len(aj["abordagens"]), "| exclusoes por leitura:", len(J))
