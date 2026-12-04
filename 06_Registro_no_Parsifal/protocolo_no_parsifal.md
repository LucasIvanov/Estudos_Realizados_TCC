# Protocolo registrado no Parsifal

Cada bloco abaixo corresponde a uma tela do Parsifal (Planning) e reproduz o que foi registrado no campo.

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
TITLE-ABS-KEY (
  ( "microservic*" OR "micro-servic*" OR "micro servic*" )
  AND
  ( "large language model*" OR "LLM*" OR "language model*"
    OR "generative AI" OR "generative artificial intelligence"
    OR "gen AI" OR "genAI" OR "GPT*" OR "ChatGPT"
    OR "foundation model*" OR "agentic AI" OR "AI agent*"
    OR "retrieval-augmented" OR "retrieval augmented" )
)
AND PUBYEAR > 2017
AND LANGUAGE ( "english" )
AND ( LIMIT-TO ( DOCTYPE , "ar" ) OR LIMIT-TO ( DOCTYPE , "cp" )
      OR LIMIT-TO ( DOCTYPE , "ch" ) )
```

String no IEEE Xplore (Command Search):

```
("All Metadata":microservice* OR "All Metadata":"micro service" OR "All Metadata":"micro services"
 OR "All Metadata":"micro-service" OR "All Metadata":"micro-services")
AND
("All Metadata":"large language model" OR "All Metadata":"large language models"
 OR "All Metadata":LLM OR "All Metadata":LLMs OR "All Metadata":"language model"
 OR "All Metadata":"language models" OR "All Metadata":"generative AI"
 OR "All Metadata":"generative artificial intelligence" OR "All Metadata":"gen AI"
 OR "All Metadata":genAI OR "All Metadata":GPT OR "All Metadata":ChatGPT
 OR "All Metadata":"foundation model" OR "All Metadata":"foundation models"
 OR "All Metadata":"agentic AI" OR "All Metadata":"AI agent" OR "All Metadata":"AI agents"
 OR "All Metadata":"retrieval-augmented" OR "All Metadata":"retrieval augmented")
```

String na ACM Digital Library:

```
(Title:(microservice* OR "micro service" OR "micro-service")
 OR Abstract:(microservice* OR "micro service" OR "micro-service")
 OR Keyword:(microservice* OR "micro service" OR "micro-service"))
AND
(Title:("large language model*" OR LLM* OR "language model*" OR "generative AI"
        OR "generative artificial intelligence" OR "gen AI" OR genAI OR GPT* OR ChatGPT
        OR "foundation model*" OR "agentic AI" OR "AI agent*"
        OR "retrieval-augmented" OR "retrieval augmented")
 OR Abstract:("large language model*" OR LLM* OR "language model*" OR "generative AI"
        OR "generative artificial intelligence" OR "gen AI" OR genAI OR GPT* OR ChatGPT
        OR "foundation model*" OR "agentic AI" OR "AI agent*"
        OR "retrieval-augmented" OR "retrieval augmented")
 OR Keyword:("large language model*" OR LLM* OR "language model*" OR "generative AI"
        OR "generative artificial intelligence" OR "gen AI" OR genAI OR GPT* OR ChatGPT
        OR "foundation model*" OR "agentic AI" OR "AI agent*"
        OR "retrieval-augmented" OR "retrieval augmented"))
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
