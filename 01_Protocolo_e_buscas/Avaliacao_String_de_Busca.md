# Avaliação da string de busca

Execução preliminar de 29 de setembro de 2026, antes das buscas nas bases. A string avaliada é a da Seção 3.4 do trabalho. O texto abaixo resume o que foi medido, como e com quais limites.

## Resultado

A string inicial precisava de ajustes: tinha um erro de digitação, um termo que gerava ruído sem recuperar estudos relevantes e lacunas de vocabulário que a faziam perder estudos do grupo de controle do piloto.

| Problema | Evidência | Ajuste |
|---|---|---|
| `"microrvic*"` é erro de digitação | 0 resultados no OpenAlex | Removido; mantidos `"micro-servic*"` e `"micro servic*"` |
| `"transformer*"` gera ruído | Removê-lo reduziu de 632 para 505 os registros a triar (20%), e nenhum dos 215 estudos relevantes era recuperado só por ele. Os registros exclusivos tratavam de detecção de anomalias com Transformers em séries temporais (IA tradicional, CE-4), transformadores elétricos e sistemas de energia | Removido |
| Faltavam termos de agentes | O estudo de Esposito et al. (2025), do piloto, tem "agentic AI" no resumo e nenhum termo de LLM da string, e não era recuperado | Incluídos `"agentic AI"` e `"AI agent*"` |
| `"GPT*"` não captura `ChatGPT` | O curinga só casa termos que começam por GPT | Incluído `"ChatGPT"` |
| Faltavam variações de LLM e IA Generativa | 10 estudos relevantes escapavam da string (revocação de 95%) | Incluídos `"LLM*"`, `"language model*"`, `"generative artificial intelligence"`, `"foundation model*"` e `"retrieval-augmented"` |
| Filtros fora da consulta | CE-1, CE-3 e CE-7 não estavam na string | `PUBYEAR`, `LANGUAGE` e `DOCTYPE` passaram para a consulta |

A string final está em `Strings_de_busca.md`. Para o IEEE Xplore e a ACM, as consultas usam os termos por extenso ou a sintaxe própria de cada base, porque os curingas dentro de aspas se comportam de forma diferente da Scopus. A sintaxe dessas duas interfaces não pôde ser testada de forma automatizada, já que as duas bloqueiam esse acesso.

Alguns termos ficaram de fora de propósito. `"multi-agent"` trouxe 117 registros novos e só 2 relevantes. `"BERT"` trouxe 44 e nenhum relevante. `"prompt*"` trouxe 6, com 2 relevantes. `"language model*"` também recupera modelos de linguagem pré-neurais, o que é intencional, e os estudos fora do escopo caem em CE-4 ou CE-7.

## Como foi medido

A Scopus exige login institucional e o IEEE Xplore e a ACM bloqueiam acesso automatizado (respostas HTTP 418 e 403). Por isso a avaliação usou o OpenAlex, que é aberto e indexa os veículos dessas bases, com resumo, DOI e tipo de documento.

1. Foi coletado um conjunto amplo de 1.902 registros, combinando `microservice` com mais de 20 termos de LLM e IA Generativa.
2. Como o OpenAlex não aceita curingas e aplica *stemming*, os operadores da Scopus foram reproduzidos localmente com expressões regulares sobre título e resumo.
3. Os filtros objetivos (CE-7, CE-3, CI-2) e a remoção de duplicatas deixaram 915 registros únicos.
4. Os 915 foram triados por título e resumo (CI-1, CE-1, CE-3, CE-4 e CE-5): 215 incluídos, 224 em dúvida e 476 excluídos. Depois de remover 2 duplicatas (um capítulo de livro que repete um artigo do IEEE Access e uma versão em ucraniano de outro artigo), o saldo é de 214 incluídos, 223 em dúvida e 478 excluídos. O par MonoX/PulseX tem o mesmo resumo e foi sinalizado na coluna `alerta`, sem ser removido.
5. Esses rótulos serviram de referência para calcular precisão e revocação de cada variante.

Resultado, em registros recuperados, com os relevantes (I), em dúvida (D) e excluídos (E):

| Variante | Recuperados | I | D | E | Precisão (I) | Revocação (I) |
|---|---:|---:|---:|---:|---:|---:|
| Inicial (com `transformer*` e `GPT*`) | 632 | 205 | 135 | 292 | 0,32 | 0,95 |
| Inicial sem `transformer*` | 505 | 205 | 123 | 177 | 0,41 | 0,95 |
| Com `LLM*`, `language model*` e `ChatGPT` | 536 | 209 | 135 | 192 | 0,39 | 0,97 |
| String final | 608 | 211 | 171 | 226 | 0,35 | 0,98 |

No piloto, a string inicial recuperava 4 dos 5 artigos, e a final recupera os 5.

## Limitações

- A revocação é relativa ao conjunto coletado. Um estudo sem nenhum dos mais de 20 termos da coleta ampla não está no universo da medida.
- As palavras-chave de autor não foram avaliadas, porque o OpenAlex não as expõe. O campo `KEY` da Scopus pode recuperar registros a mais.
- Os rótulos vêm de uma triagem assistida por modelo de linguagem. Uma segunda triagem independente, sobre 100 registros sorteados, deu concordância de 0,90 e kappa de Cohen de 0,83 nas três classes (I, D e E). Para incluído contra não incluído, deu 0,96 e 0,88, sem nenhuma discordância entre incluir e excluir.
- Quase todo o conjunto é de 2025 e 2026 (185 dos 215 incluídos), o que é esperado para o tema.
- 69 dos 214 incluídos estão em veículos fora das grandes editoras, e a indexação e a revisão por pares desses veículos precisam ser confirmadas (CI-2).
- Em 6 registros incluídos faltava o resumo, e a triagem usou só o título.
