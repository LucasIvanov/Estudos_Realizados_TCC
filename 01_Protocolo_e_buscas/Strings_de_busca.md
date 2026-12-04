# Strings de busca

As buscas foram feitas em 2 de outubro de 2026 na Scopus, no IEEE Xplore e na ACM Digital Library. As contagens por base estão na Seção 4.1 do trabalho (Tabela 11).

A string tem duas facetas ligadas por AND: microsserviços e LLMs ou IA Generativa. Dentro de cada faceta, os sinônimos e as grafias alternativas são ligados por OR. Os filtros de período (desde 2018), idioma (inglês) e tipo de documento (artigos, trabalhos de conferência e capítulos) correspondem aos critérios CE-7, CE-1 e CE-3.

## Scopus

Busca avançada de documentos, com os filtros na própria consulta:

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

Exportação em BibTeX, com resumo e palavras-chave.

## IEEE Xplore

Command Search, sobre todos os metadados. Filtros laterais: ano de 2018 a 2026 e tipo de conteúdo (periódicos e conferências).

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

Como "All Metadata" inclui autores e afiliações, parte do ruído foi tratada na triagem (CI-1). A exportação foi feita em BibTeX com resumo, em lotes (`IEEE_1.bib` a `IEEE_7.bib`).

## ACM Digital Library

Busca nativa em título, resumo e palavras-chave. O BibTeX da ACM não traz o resumo, que foi completado pelo DOI no OpenAlex (`acm_openalex.bib`).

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

Filtro: data de publicação de 2018 a 2026.
