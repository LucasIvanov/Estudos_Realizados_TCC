#!/usr/bin/env python3
"""Prepara a segunda classificacao independente (outra IA) dos 883 registros triados e dos 187 casos em duvida.
Gera, em Busca/exportacoes/saida/segunda_ia/: chunk_1..5.json (triagem inicial), chunk_d1..d2.json (resolucao das duvidas)
e prompt_triagem_k.txt / prompt_duvidas_k.txt (o texto exato que o modelo recebe).
Os chunks NAO contem as decisoes nem as notas da primeira IA (independencia)."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
OUT = os.path.join(S, "segunda_ia")
os.makedirs(OUT, exist_ok=True)
corpus = [r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8")) if r.get("origem") != "snowballing"]
SEM = "[RESUMO INDISPONÍVEL]"

tri = [dict(id=r["id"], title=r["title"], year=r["year"], venue=r.get("venue", ""), abstract=(r.get("abstract") or "").strip() or SEM) for r in corpus]
duv = [dict(id=r["id"], title=r["title"], year=r["year"], venue=r.get("venue", ""), keywords=r.get("keywords", ""),
            abstract=(r.get("abstract") or "").strip() or SEM) for r in corpus if r.get("d_triagem") == "D"]


def partir(xs, n):
    k = -(-len(xs) // n)
    return [xs[i * k:(i + 1) * k] for i in range(n)]


CRIT_TRI = """TRIAGEM INICIAL (título + resumo) para um Mapeamento Sistemático da Literatura (TCC) sobre "Uso de LLMs / IA Generativa na Arquitetura de Microsserviços". Você é a SEGUNDA classificação, independente: decida só pelo que está nos dados.

ENTRADA: leia `{entrada}` (lista de objetos id, title, year, venue, abstract). Classifique CADA registro; não pule nenhum. É OBRIGATÓRIO ler o campo `abstract` INTEIRO de cada registro antes de decidir. Leia em partes de ~30 registros. Não procure outros arquivos.

CRITÉRIOS (literais):
CI-1: o estudo aborda de forma explícita o uso, aplicação, experimentação ou adaptação de LLMs ou IA Generativa no ecossistema da Arquitetura de Microsserviços.
CE-3: não é trabalho primário completo (resumo curto/pôster, tutorial, editorial, front matter de anais/workshop, chamada de evento, livro, tese) OU é estudo secundário/terciário (revisão sistemática, mapeamento, survey).
CE-4: IA tradicional (ML supervisionado, aprendizado por reforço clássico, redes neurais simples, GNN, LSTM, Transformers/atenção sobre séries temporais/métricas/traces numéricos) SEM foco em LLM/IA Generativa.
CE-5: LLMs e microsserviços mencionados de forma isolada ou tangencial (ex.: aplicação que só consome a API do ChatGPT e cita microsserviços como detalhe de implantação; ou o contrário).
CE-1: não está em inglês.
Regra da interseção: marque INCLUIR quando AMBOS forem substantivos: (a) componente LLM/IA Generativa (agentes baseados em LLM, RAG, prompts, fine-tuning, GPT/Claude/Gemini/LLaMA/CodeLlama/Mistral etc.) e (b) a arquitetura/ecossistema de microsserviços é objeto ou contexto arquitetural real (decomposição/migração monólito→microsserviços, geração de código/testes/APIs/IaC/manifestos, orquestração/implantação, RCA/detecção de anomalias/auto-remediação em microsserviços, agentes que gerenciam microsserviços, arquitetura de microsserviços para servir/orquestrar LLMs etc.). Modelos pré-treinados menores (BERT, CodeBERT, T5) sobre artefatos textuais de microsserviços: "D" com r="PLM". Só "agentic AI"/"AI agents" sem deixar claro haver LLM: "D" com r="AGENTIC". "D" também quando o resumo for insuficiente ([RESUMO INDISPONÍVEL]) ou o caso for limítrofe; na dúvida entre E por CE-5 e I, prefira "D". Não seja frouxo: LLM como plug-in trivial ou "microsserviços" só como "contêineres" = E/CE-5.

SAÍDA: grave com Write `{saida}`, array JSON com um objeto por registro: {{"id":"<id>","d":"I"|"E"|"D","r":"CI-1"|"CE-1"|"CE-3"|"CE-4"|"CE-5"|"SEM-RESUMO"|"PLM"|"AGENTIC","n":"nota curta em português (máx. 15 palavras)"}}. r="CI-1" para I. Depois confira com python que a contagem e os ids batem com a entrada. RESPOSTA FINAL: duas linhas com contagem I/E/D e motivos de exclusão.
"""
CRIT_DUV = """SEGUNDA LEITURA dos registros em DÚVIDA de um Mapeamento Sistemático da Literatura (TCC) sobre "Uso de LLMs / IA Generativa na Arquitetura de Microsserviços". Você é a SEGUNDA classificação, independente: decida só pelo que está nos dados. É OBRIGATÓRIO ler o título, as palavras-chave e o `abstract` INTEIRO de cada registro. Não pule nenhum e não procure outros arquivos.

ENTRADA: `{entrada}` (registros com id, title, year, venue, keywords, abstract). Leia em partes de ~20.

CRITÉRIOS: CI-1: o estudo aborda de forma explícita o uso, aplicação, experimentação ou adaptação de LLMs ou IA Generativa no ecossistema da Arquitetura de Microsserviços. Exclusões: CE-3 (não é trabalho primário completo ou é estudo secundário/survey); CE-4 (IA tradicional sem foco em LLM/IA Generativa: ML supervisionado, RL clássico, GNN, LSTM, Transformers sobre séries numéricas; também modelos pré-treinados menores, como BERT/CodeBERT/T5, usados só como classificadores/encoders); CE-5 (LLM e microsserviços de forma isolada ou tangencial); CE-1 (não inglês).

REGRA DE DESEMPATE (aplique a todos):
- INCLUIR (I) só se AMBAS as condições valem: (a) há componente LLM/IA Generativa substantivo (inclui agentes baseados em LLM, RAG, prompting, fine-tuning de LLM, GPT/Claude/Gemini/LLaMA/Mistral/DeepSeek etc.); (b) microsserviços aparecem de modo explícito no título, nas palavras-chave ou no resumo como arquitetura do sistema construído, analisado, gerado, gerenciado ou diagnosticado (inclui: migração/decomposição, geração de microsserviços/APIs/testes/IaC, RCA/anomalias/autorremediação/autoscaling/orquestração de microsserviços, agentes que operam microsserviços, arquitetura de microsserviços para servir ou orquestrar LLMs/RAG).
- EXCLUIR (E) quando microsserviços forem só detalhe de implantação genérico (contêineres, "cloud-native", "distribuído", "serverless" sem arquitetura de microsserviços explícita), ou o LLM for periférico/trivial. Informe r = CE-5 (ou CE-4/CE-3/CE-1 se for o caso).
- Casos de "agentic AI/AI agents": I só se o resumo/palavras-chave indicarem LLM (LLM, GPT, language model, foundation model etc.); caso contrário E (CE-4) ou, se realmente indeterminado, T.
- Casos "PLM" (BERT etc.): E (CE-4), exceto se o resumo mostrar uso generativo/LLM.
- Use "T" (precisa de texto completo) APENAS quando o resumo for insuficiente para decidir entre I e E mesmo após aplicar a regra; justifique em n. Procure manter T abaixo de 10% do lote.

SAÍDA: grave com Write `{saida}`, array com um objeto por registro: {{"id":"<id>","d":"I"|"E"|"T","r":"CI-1"|"CE-3"|"CE-4"|"CE-5"|"CE-1"|"TEXTO-COMPLETO","n":"justificativa de até 20 palavras citando o elemento do resumo"}}. r="CI-1" para I. Confira com python que contagem e ids batem com a entrada. RESPOSTA FINAL: 2 linhas: contagem I/E/T e ids marcados T.
"""
n = 0
for k, ch in enumerate(partir(tri, 5), 1):
    json.dump(ch, open(os.path.join(OUT, "chunk_%d.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(OUT, "prompt_triagem_%d.txt" % k), "w", encoding="utf-8").write(
        CRIT_TRI.format(entrada=os.path.join(OUT, "chunk_%d.json" % k), saida=os.path.join(OUT, "label_%d.json" % k)))
    n += len(ch)
for k, ch in enumerate(partir(duv, 2), 1):
    json.dump(ch, open(os.path.join(OUT, "chunk_d%d.json" % k), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(OUT, "prompt_duvidas_%d.txt" % k), "w", encoding="utf-8").write(
        CRIT_DUV.format(entrada=os.path.join(OUT, "chunk_d%d.json" % k), saida=os.path.join(OUT, "label_d%d.json" % k)))
print("triagem:", n, "registros em 5 lotes | duvidas:", len(duv), "em 2 lotes |", OUT)
