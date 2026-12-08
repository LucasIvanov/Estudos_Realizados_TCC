#!/usr/bin/env python3
"""Registra os ajustes e as exclusoes da leitura do texto completo dos 16 estudos do snowballing refeito (lotes sb1 e sb2, 04/12/2026):
- ajustes_manuais.json: abordagens corrigidas (E0896, E0900 e E0901 usam prompts; o resumo nao informava);
- justificativas_texto_completo.json: E0891 e E0897 mantidos por decisao do autor (08/12/2026), sem exclusao. Idempotente. Depois: consolidar_texto_completo.py e aplicar_exclusoes_texto_completo.py."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
AJ = os.path.join(S, "extracao", "ajustes_manuais.json")
aj = json.load(open(AJ, encoding="utf-8"))
aj["abordagens"].update({"E0896": ["prompts"], "E0900": ["prompts"], "E0901": ["prompts"]})
json.dump(aj, open(AJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

JP = os.path.join(S, "justificativas_texto_completo.json")
J = json.load(open(JP, encoding="utf-8"))
# E0891 (CE-4) e E0897 (CE-5) foram propostos para exclusao pelo modelo, mas o autor decidiu MANTER os dois em 08/12/2026:
# nao entram em justificativas_texto_completo.json. A nota de ESCOPO da leitura fica como observacao (ajustes_manuais.json, sem_correcao_efetiva).
for i in ("E0891", "E0897"):
    J.pop(i, None)
json.dump(J, open(JP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("abordagens:", len(aj["abordagens"]), "| exclusoes por leitura:", len(J))
