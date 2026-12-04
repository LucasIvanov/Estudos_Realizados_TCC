#!/usr/bin/env python3
"""Registra os ajustes e as exclusoes da leitura do texto completo dos 141 estudos da IEEE (lotes g1 a g14, 05/11/2026):
- ajustes_manuais.json: abordagens e avaliacao corrigidas conforme o que os leitores sustentam com pagina e trecho (so os casos em que a
  correcao cabe nas categorias existentes);
- justificativas_texto_completo.json: 5 estudos com escopo nao sustentado pelo texto completo (CE-5), marcados como PROVISORIOS ate o autor decidir.
Idempotente. Depois: consolidar_texto_completo.py, aplicar_exclusao_acesso.py, aplicar_exclusoes_texto_completo.py."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
AJ = os.path.join(S, "extracao", "ajustes_manuais.json")
aj = json.load(open(AJ, encoding="utf-8"))

ABORD = {
    "E0004": ["rag", "multiagente", "ajuste_fino"], "E0005": ["rag", "ajuste_fino"], "E0012": ["prompts"], "E0015": ["rag", "prompts"],
    "E0020": ["rag", "ajuste_fino"], "E0108": ["prompts"], "E0109": ["prompts"], "E0130": ["rag"], "E0138": ["rag"],
    "E0142": ["multiagente", "rag"], "E0178": ["prompts"], "E0193": ["multiagente", "rag"], "E0202": ["prompts"],
    "E0244": ["multiagente", "rag", "prompts"], "E0257": ["ajuste_fino"], "E0264": ["ajuste_fino"], "E0265": ["rag"],
    "E0280": ["prompts"], "E0374": ["multiagente", "prompts", "rag"], "E0412": ["rag"], "E0453": ["multiagente", "rag"],
    "E0458": ["rag"], "E0459": ["prompts", "ajuste_fino"], "E0468": ["ajuste_fino"], "E0473": ["multiagente", "rag"],
    "E0521": ["prompts", "rag", "ajuste_fino"], "E0543": ["prompts"], "E0628": ["prompts"], "E0744": ["ajuste_fino", "prompts"],
}
AVAL = {"E0139": "prova_de_conceito", "E0312": "sem_avaliacao", "E0371": "estudo_de_caso", "E0377": "estudo_de_caso",
        "E0385": "experimento_quantitativo", "E0401": "sem_avaliacao", "E0467": "prova_de_conceito", "E0675": "experimento_quantitativo"}
aj["abordagens"].update(ABORD)
aj["avaliacao"].update(AVAL)
json.dump(aj, open(AJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

JP = os.path.join(S, "justificativas_texto_completo.json")
J = json.load(open(JP, encoding="utf-8"))
NOVAS = {
    "E0010": "Os microsserviços aparecem só como motivação na introdução (p.1). O método é genérico para logs, e a avaliação usa os conjuntos BGL e Spirit do LogHub (p.3), sem sistema de microsserviços.",
    "E0165": "O texto trata de um gateway de segurança que protege aplicações de IA generativa; o modelo de linguagem é o ativo protegido, e não um componente que apoie o projeto, o desenvolvimento ou a operação de microsserviços. A única menção a microsserviços está no resumo (p.1), sem discussão no corpo.",
    "E0248": "Os microsserviços aparecem só no resumo. O corpo descreve um backend FastAPI em pilha unificada de Python e uma estrutura modular orientada a serviços (p.3), sem projeto, decomposição ou avaliação de microsserviços.",
    "E0532": "O estudo gera arquivos YAML de Deployment do Kubernetes, de implantação única, a partir de intenções (p.5). A palavra microsserviços só aparece como contexto de fundamentação (p.2), e o texto não trata de arquitetura de microsserviços.",
    "E0709": "O estudo trata do autoescalonamento de pods de uma única aplicação de exemplo no EKS (p.4). Microsserviços só aparecem em trabalhos relacionados (p.2) e nas referências, sem tratar de arquitetura de microsserviços ou de serviços.",
}
for i, ev in NOVAS.items():
    J[i] = {"criterio": "CE-5", "evidencia": ev, "provisorio": True}
json.dump(J, open(JP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("abordagens:", len(aj["abordagens"]), "| avaliacao:", len(aj["avaliacao"]), "| exclusoes por leitura:", len(J))
