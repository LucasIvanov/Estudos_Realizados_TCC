# Avaliação da string de busca

Esta avaliação foi feita em 29 de setembro de 2026, antes das buscas nas bases. A string avaliada é a da Seção 3.4 do trabalho. O texto resume o que foi medido, como foi medido e quais são os limites da medida.

## O que mudou na string

A versão inicial tinha um erro de digitação, um termo que só gerava ruído e lacunas de vocabulário que a faziam perder estudos do grupo de controle do piloto.

O termo `"microrvic*"` era um erro de digitação e não devolvia nenhum resultado no OpenAlex. Saiu, e ficaram `"micro-servic*"` e `"micro servic*"`.

O termo `"transformer*"` também saiu. Sem ele, os registros a triar caíram de 632 para 505 (20%), e nenhum dos estudos relevantes dependia só dele. Os registros que só ele recuperava tratavam de detecção de anomalias com Transformers em séries temporais (IA tradicional, CE-4), de transformadores elétricos e de sistemas de energia.

Entraram `"agentic AI"` e `"AI agent*"`, porque o estudo de Esposito et al. (2025), do piloto, tem "agentic AI" no resumo e nenhum termo de LLM da string, e por isso não era recuperado. Entrou `"ChatGPT"`, já que `"GPT*"` só casa termos que começam por GPT. Entraram ainda `"LLM*"`, `"language model*"`, `"generative artificial intelligence"`, `"foundation model*"` e `"retrieval-augmented"`, pois 10 estudos relevantes escapavam da string (revocação de 95%).

Por último, os filtros de ano, idioma e tipo de documento (CE-7, CE-1 e CE-3) passaram para dentro da consulta, como `PUBYEAR`, `LANGUAGE` e `DOCTYPE`.

A string final está em `Strings_de_busca.md`. No IEEE Xplore e na ACM, as consultas usam os termos por extenso ou a sintaxe própria de cada base, porque curingas dentro de aspas se comportam de forma diferente da Scopus. Essa sintaxe não pôde ser testada de forma automatizada, já que as duas bases bloqueiam o acesso.

Alguns termos ficaram de fora de propósito. `"multi-agent"` trouxe 117 registros novos e só 2 relevantes. `"BERT"` trouxe 44 e nenhum relevante. `"prompt*"` trouxe 6, com 2 relevantes. `"language model*"` recupera também modelos de linguagem anteriores às redes neurais profundas, o que foi aceito, e os estudos fora do escopo caem em CE-4 ou CE-7.

## Como foi medido

A Scopus exige login institucional, e o IEEE Xplore e a ACM bloqueiam o acesso automatizado (respostas HTTP 418 e 403). Por isso a avaliação usou o OpenAlex, que é aberto e indexa os veículos dessas bases, com resumo, DOI e tipo de documento.

Primeiro foi coletado um conjunto amplo de 1.902 registros, combinando `microservice` com mais de 20 termos de LLM e IA Generativa. O OpenAlex não aceita curingas e aplica *stemming*, então os operadores da Scopus foram reproduzidos localmente, com expressões regulares sobre título e resumo. Os filtros objetivos (CE-7, CE-3 e CI-2) e a remoção de duplicatas deixaram 915 registros únicos.

Esses 915 foram triados por título e resumo (CI-1, CE-1, CE-3, CE-4 e CE-5): 215 incluídos, 224 em dúvida e 476 excluídos. Duas duplicatas saíram depois, um capítulo de livro que repete um artigo do IEEE Access e uma versão em ucraniano de outro artigo, e o saldo ficou em 214 incluídos, 223 em dúvida e 478 excluídos. O par MonoX/PulseX tem o mesmo resumo e foi sinalizado na coluna `alerta`, sem ser removido. Esses rótulos serviram de referência para calcular a precisão e a revocação de cada variante da string.

A tabela mostra os registros recuperados por variante, com quantos foram rotulados como relevantes (I), em dúvida (D) e excluídos (E). Os rótulos são os finais, depois da retirada das duas duplicatas, e por isso o total é de 214 relevantes, 223 em dúvida e 478 excluídos.

| Variante | Recuperados | I | D | E | Precisão (I) | Revocação (I) |
|---|---:|---:|---:|---:|---:|---:|
| Inicial (com `transformer*` e `GPT*`) | 632 | 204 | 134 | 294 | 0,32 | 0,95 |
| Inicial sem `transformer*` | 505 | 204 | 122 | 179 | 0,40 | 0,95 |
| Com `LLM*`, `language model*` e `ChatGPT` | 536 | 208 | 134 | 194 | 0,39 | 0,97 |
| String final | 608 | 210 | 170 | 228 | 0,35 | 0,98 |

No piloto, a string inicial recuperava 4 dos 5 artigos, e a final recupera os 5.

## Limitações

A revocação é relativa ao conjunto coletado. Um estudo que não tenha nenhum dos mais de 20 termos da coleta ampla fica fora do universo da medida. As palavras-chave de autor não foram avaliadas, porque o OpenAlex não as expõe, e o campo `KEY` da Scopus pode recuperar registros a mais.

Os rótulos vêm de uma triagem assistida por modelo de linguagem. Uma segunda triagem independente, sobre 100 registros sorteados, deu concordância de 0,90 e kappa de Cohen de 0,83 nas três classes (I, D e E). Para incluído contra não incluído, deu 0,96 e 0,88, sem nenhuma discordância entre incluir e excluir.

Quase todo o conjunto é de 2025 e 2026 (184 dos 214 incluídos), o que era esperado para o tema. Desses 214, 69 estão em veículos fora das grandes editoras, e a indexação e a revisão por pares desses veículos ainda precisam ser confirmadas (CI-2). Em 6 registros incluídos faltava o resumo, e a triagem usou só o título.
