#!/usr/bin/env python3
"""Gera Busca/Parsifal/: protocolo pronto para colar no Parsifal, instrucoes e CSV de decisoes (para marcar o status de cada estudo),
e Para_Conferir/05_Snowballing.md (relatorio dos candidatos do snowballing)."""
import csv, json, os, re

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
OUT = os.path.join(RAIZ, "Busca", "Parsifal")
os.makedirs(OUT, exist_ok=True)
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
dec = json.load(open(os.path.join(S, "snowballing", "decisoes.json"), encoding="utf-8"))
met = open(os.path.join(RAIZ, "Conteudo", "03_Metodologia.tex"), encoding="utf-8").read()
BS = chr(92)
scopus = re.search(r"TITLE-ABS-KEY \(.*?(?=" + re.escape(BS + "end{verbatim}") + ")", met, re.S).group(0).strip()
md = open(os.path.join(RAIZ, "Busca", "INSTRUCOES_EXPORTACAO.md"), encoding="utf-8").read()
blocos = re.findall(r"```\n(.*?)```", md, re.S)
ieee = next(b for b in blocos if "All Metadata" in b).strip()
acm = next(b for b in blocos if "Title:(" in b).strip()

protocolo = """# Protocolo para colar no Parsifal

Cada bloco abaixo corresponde a uma tela do Parsifal (Planning). Copie o texto e cole no campo indicado.

## Objetivo
Realizar um mapeamento sistematico da literatura para identificar, analisar, classificar e estruturar o conhecimento existente sobre a aplicacao de Large Language Models (LLMs) em Arquiteturas de Microsservicos, fornecendo um panorama do estado da arte e identificando lacunas.

## Questoes de pesquisa
- QP1: Quando e onde os estudos sobre o uso de LLMs em arquiteturas de microsservicos tem sido publicados?
- QP2: Quais tipos de pesquisa (proposta de solucao, avaliacao, validacao) tem sido realizados nesse dominio?
- QP3: Quais tipos de tarefas ou processos no ecossistema de microsservicos estao sendo otimizados ou automatizados pelos LLMs?
- QP4: Quais sao as abordagens, as tecnologias de LLMs e as ferramentas especificas empregadas para apoiar arquiteturas de microsservicos?
- QP5: Quais sao os principais desafios tecnicos e operacionais e as limitacoes relatados na integracao entre LLMs e microsservicos?

## Fontes (Search Strategy > Sources)
Scopus, IEEE Xplore, ACM Digital Library (esta, via OpenAlex pelo DOI, porque a exportacao exigia acesso premium). Snowballing complementar via OpenAlex.

## String de busca (Search String)
Faceta MSA: ("microservic*" OR "micro-servic*" OR "micro servic*")
Faceta LLM: ("large language model*" OR "LLM*" OR "language model*" OR "generative AI" OR "generative artificial intelligence" OR "gen AI" OR "genAI" OR "GPT*" OR "ChatGPT" OR "foundation model*" OR "agentic AI" OR "AI agent*" OR "retrieval-augmented" OR "retrieval augmented")

String completa na Scopus:

```
""" + scopus + """
```

String no IEEE Xplore (Command Search):

```
""" + ieee + """
```

String na ACM Digital Library:

```
""" + acm + """
```

## Criterios de inclusao
- CI-1: o estudo aborda de forma explicita o uso, a aplicacao, a experimentacao ou a adaptacao de LLMs ou de IA Generativa no ecossistema da Arquitetura de Microsservicos (ambos substantivos na contribuicao).
- CI-2: artigo primario publicado em veiculo cientifico revisado por pares (periodicos, anais de conferencias ou simposios).
- CI-3: o conteudo integral do artigo esta acessivel para analise.

## Criterios de exclusao
- CE-1: nao escrito em ingles.
- CE-2: texto completo indisponivel.
- CE-3: tipo de publicacao invalido (resumos curtos, posteres, tutoriais, editoriais, livros, teses, estudos secundarios ou terciarios).
- CE-4: fuga do escopo tecnologico (IA tradicional, sem foco em LLMs ou IA Generativa).
- CE-5: fuga da intersecao (LLM e microsservicos de forma isolada ou tangencial).
- CE-6: duplicidade (copia ou versao mais antiga de pesquisa ja incluida).
- CE-7: publicado antes de 2018.

## Formulario de extracao (Data Extraction)
Identificacao (titulo, autores, ano, veiculo, tipo, DOI, base); tipo de pesquisa (proposta de solucao, validacao, avaliacao, visao ou opiniao, relato de experiencia); fase do ciclo de vida (design e decomposicao, desenvolvimento e testes, orquestracao e implantacao, monitoramento e autoadaptacao); tarefa; abordagem de integracao (prompts, RAG, multiagente, ajuste fino); modelo (nome, tamanho, acesso); ferramentas; avaliacao (conjunto de dados, metricas, resultados); desafios e limitacoes (confiabilidade e alucinacao, desempenho e latencia, privacidade e seguranca, custo e recursos, outro).

## Avaliacao de qualidade
Nao realizada (pratica comum em mapeamentos sistematicos; o foco e a classificacao).
"""
open(os.path.join(OUT, "protocolo_para_colar.md"), "w", encoding="utf-8").write(protocolo)

with open(os.path.join(OUT, "decisoes_para_parsifal.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["id", "status_parsifal", "criterio", "origem", "ano", "doi", "titulo"])
    for r in corpus:
        st = "Accepted" if r["d"] == "I" else "Rejected"
        w.writerow([r["id"], st, r.get("r_", "") if st == "Rejected" else "", r.get("origem", "busca"), r.get("year", ""), r.get("doi", ""), r["title"]])

instr = """# Como usar o Parsifal neste TCC

O Parsifal nao e acessado por mim com a sua senha. Voce faz o login; os arquivos abaixo deixam tudo pronto.

1. Crie a revisao no Parsifal e cole o conteudo de `protocolo_para_colar.md` nas telas de Planning (objetivo, questoes, fontes, string, criterios, formulario).
2. Em Import Studies, importe os BibTeX de `Busca/exportacoes/`: `scopus.bib`, `IEEE_1.bib` a `IEEE_7.bib` e `acm_openalex.bib` (um por fonte; use a fonte correta em cada importacao).
3. Use a remocao de duplicatas do Parsifal (esperado: 1.206 registros identificados e 889 unicos).
4. Em Selection, marque o status de cada estudo conforme `decisoes_para_parsifal.csv` (coluna `status_parsifal`): %d Accepted e %d Rejected (o csv tem os 883 triados e os 2 do snowballing; os excluidos aparecem como Rejected, com o criterio).
5. Em Extraction, o formulario e o do apendice B do TCC. Os dados ja extraidos estao em `Busca/exportacoes/saida/extracao/estudos_extraidos.json`.
6. Depois, avise para eu ajustar o texto da Metodologia (secao Ferramentas de apoio) para dizer exatamente o que foi feito no Parsifal.

Observacao: o Parsifal nao reproduz o fluxo de scripts nem o apoio do modelo de linguagem, entao ele serve como registro do protocolo e das decisoes, e nao como a ferramenta que gerou as classificacoes.
"""
NA = sum(1 for r in corpus if r["d"] == "I")
open(os.path.join(OUT, "00_COMO_USAR.md"), "w", encoding="utf-8").write(instr % (NA, len(corpus) - NA))

linhas = ["# Snowballing: candidatos e decisoes", "",
          "Candidatos que passaram nos filtros objetivos e no pre-filtro lexical (microservic* E termo de LLM/IA generativa/agente). Triagem por titulo e resumo com apoio de modelo de linguagem; **a decisao final e sua**. Os marcados com CONFERIR dependem de mais atencao.", ""]
for d in dec:
    linhas.append("- **%s** (%s, %s) | decisao: **%s** %s | %s | https://doi.org/%s" % (d["title"], d["year"], "+".join(d["direcao"]), "Incluir" if d["decisao"] == "I" else "Excluir", d["criterio"], d["nota"], d["doi"]))
open(os.path.join(RAIZ, "Para_Conferir", "05_Snowballing.md"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
print("kit Parsifal e relatorio gerados |", sum(1 for r in corpus if r["d"] == "I"), "aceitos")
