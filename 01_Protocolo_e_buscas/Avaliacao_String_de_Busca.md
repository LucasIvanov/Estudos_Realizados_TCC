# Avaliação da string de busca

Data da execução: 29/09/2026. Escopo: string da Seção "Strings de busca" de `Conteudo/03_Metodologia.tex`.

## 1. Conclusão

A string precisa de ajuste. Há um erro de digitação, um termo que gera ruído sem recuperar nenhum estudo relevante e lacunas de vocabulário que fazem a string perder estudos do próprio grupo de controle do piloto.

| Problema | Evidência medida | Ajuste |
|---|---|---|
| `"microrvic*"` é erro de digitação | 0 resultados no OpenAlex | Remover; manter `"micro-servic*"` e `"micro servic*"` |
| `"transformer*"` gera ruído | Na amostra coletada, removê-lo reduziu de 632 para 505 os registros a triar (-20%) e **nenhum** dos 215 estudos relevantes era recuperado somente por ele. Os registros exclusivos são detecção de anomalias com Transformers sobre séries temporais (IA tradicional, CE-4), transformadores elétricos e sistemas de energia | Remover |
| Faltam termos de agentes | O `esposito2025autonomic` (um dos 5 artigos do piloto) tem resumo com "agentic AI" e sem nenhum termo LLM da string; a string atual **não o recupera** | Incluir `"agentic AI"` e `"AI agent*"` |
| `"GPT*"` não captura `ChatGPT` | O curinga só casa termos que *começam* por GPT | Incluir `"ChatGPT"` |
| Faltam variações de LLM e IA Generativa | 10 estudos relevantes escapam da string atual (recall 95%) | Incluir `"LLM*"`, `"language model*"`, `"generative artificial intelligence"`, `"foundation model*"`, `"retrieval-augmented"` |
| Filtros ausentes | CE-1, CE-3 e CE-7 não estão na string | Aplicar `PUBYEAR`, `LANGUAGE` e `DOCTYPE` na própria consulta |

## 2. String proposta

**Scopus**

```
TITLE-ABS-KEY (
  ( "microservic*" OR "micro-servic*" OR "micro servic*" )
  AND
  ( "large language model*" OR "LLM*" OR "language model*"
    OR "generative AI" OR "generative artificial intelligence" OR "gen AI" OR "genAI"
    OR "GPT*" OR "ChatGPT" OR "foundation model*"
    OR "agentic AI" OR "AI agent*"
    OR "retrieval-augmented" OR "retrieval augmented" )
)
AND PUBYEAR > 2017
AND LANGUAGE ( "english" )
AND ( LIMIT-TO ( DOCTYPE , "ar" ) OR LIMIT-TO ( DOCTYPE , "cp" ) OR LIMIT-TO ( DOCTYPE , "ch" ) )
```

**IEEE Xplore e ACM Digital Library.** Os motores dessas bases tratam curingas dentro de aspas de forma diferente do Scopus. Por isso, o bloco booleano abaixo não usa curingas: os plurais e variações estão escritos por extenso. Deve ser aplicado nos campos título, resumo e palavras-chave do construtor de busca de cada base (Command Search no IEEE; busca avançada no ACM). **Não testei a sintaxe dessas duas interfaces**, pois ambas bloqueiam acesso automatizado; convém conferir na própria base se a contagem é coerente antes de exportar.

```
("microservice" OR "microservices" OR "micro-service" OR "micro-services" OR "micro service" OR "micro services")
AND
("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model" OR "language models"
 OR "generative AI" OR "generative artificial intelligence" OR "gen AI" OR "genAI"
 OR "GPT" OR "ChatGPT" OR "foundation model" OR "foundation models"
 OR "agentic AI" OR "AI agent" OR "AI agents"
 OR "retrieval-augmented" OR "retrieval augmented")
```

Observações sobre a string:

- `"language model*"` também recupera modelos de linguagem pré-neurais e "pre-trained language models". Isso é intencional (o protocolo lista BERT na Faceta 3); os estudos fora do escopo caem em CE-4 ou CE-7.
- `"GPT*"` pode casar com a sigla de tabela de partição (GPT) em textos de sistemas operacionais, mas a combinação com `microservic*` torna isso raro.
- Não incluí `"multi-agent"` (117 registros novos, só 2 relevantes), `"BERT"` (44 novos, nenhum relevante) nem `"prompt*"` (6 novos, 2 relevantes). Se quiser revocação máxima, `"prompt pattern*"` e `"language agent*"` recuperam mais 2 estudos de título explícito, ao custo de poucos registros.

## 3. Como foi medido

O Scopus exige login institucional e o IEEE Xplore e a ACM DL bloqueiam acesso automatizado (HTTP 418 e 403). Usei o **OpenAlex** como substituto, por ser aberto e indexar os veículos dessas bases, com resumo, DOI e tipo de documento.

1. Coletei um conjunto amplo (1.902 registros) combinando `microservice` com mais de 20 termos de LLM/IA Generativa.
2. Como o OpenAlex não aceita curingas e aplica *stemming*, reproduzi localmente os operadores do Scopus com expressões regulares sobre título e resumo.
3. Apliquei os filtros objetivos (CE-7, CE-3, CI-2) e removi duplicatas, chegando a 915 registros únicos.
4. Triei os 915 por título e resumo segundo CI-1 e CE-1, CE-3, CE-4 e CE-5: 215 incluídos, 224 em dúvida, 476 excluídos. Depois de remover 2 duplicatas (um capítulo de livro que repete um artigo do IEEE Access e uma versão em ucraniano de outro artigo), o saldo final é 214 incluídos, 223 em dúvida e 478 excluídos. O par MonoX/PulseX tem o mesmo resumo e está sinalizado na coluna `alerta`, mas não foi removido.
5. Usei esses rótulos como referência para calcular precisão e revocação de cada variante.

Resultado (registros recuperados, dos quais relevantes (I), em dúvida (D) e excluídos (E)):

| Variante | Recuperados | I | D | E | Precisão (I) | Recall (I) |
|---|---:|---:|---:|---:|---:|---:|
| Atual (com `transformer*`, `GPT*`) | 632 | 205 | 135 | 292 | 0,32 | 0,95 |
| Atual sem `transformer*` | 505 | 205 | 123 | 177 | 0,41 | 0,95 |
| + `LLM*`, `language model*`, `ChatGPT` | 536 | 209 | 135 | 192 | 0,39 | 0,97 |
| **Proposta** (seção 2) | **608** | **211** | 171 | 226 | 0,35 | **0,98** |

Piloto: a string atual recupera 4 dos 5 artigos; a proposta recupera os 5.

## 4. Limitações

- **A revocação é relativa ao conjunto coletado.** Um estudo que não contenha nenhum dos mais de 20 termos usados na coleta ampla não está no universo de medida.
- **Palavras-chave de autor não foram avaliadas.** O OpenAlex não expõe as palavras-chave de autor; o campo `KEY` do Scopus pode recuperar registros adicionais.
- **Os rótulos vêm de triagem assistida por IA.** Uma segunda triagem independente sobre 100 registros sorteados deu concordância de 0,90 e kappa de Cohen de 0,83 em três classes (I/D/E); para incluído vs. não incluído, 0,96 e 0,88. Não houve nenhuma discordância entre incluir e excluir. A triagem não substitui a sua revisão: os 224 casos em dúvida e todos os incluídos precisam de conferência.
- **Quase todo o conjunto é de 2025 e 2026** (185 dos 215 incluídos), o que é esperado para o tema.
- **Indexação dos veículos.** 69 dos 214 incluídos estão em veículos fora das grandes editoras (coluna `verificar_indexacao` de `incluidos_triagem_inicial.csv`). Confirme no Scopus se esses veículos são revisados por pares e indexados antes de mantê-los (CI-2).
- Em 6 registros incluídos faltava o resumo; para esses, a triagem usou só o título.

## 5. Arquivos desta pasta

| Arquivo | Conteúdo |
|---|---|
| `triagem_completa.csv` | Os 915 registros com decisão, critério e nota da triagem |
| `incluidos_triagem_inicial.csv` / `.bib` | 214 estudos que passaram na triagem por título e resumo |
| `pendentes_texto_completo.csv` / `.bib` | 223 estudos em dúvida, que exigem leitura do texto completo |
| `dados/pool_rotulado.json` | Dados brutos (resumos e rótulos) |
| `scripts/` | Scripts da coleta, triagem e avaliação, para reprodução |

Os arquivos `.bib` podem ser importados no Parsifal (Conducting > Import studies > BibTeX).

## 6. O que falta para cumprir o protocolo

Esta execução é **preliminar**. O protocolo prevê Scopus, IEEE Xplore e ACM DL. Para a busca definitiva: executar a string da seção 2 em cada base com seu acesso institucional, exportar em BibTeX, importar no Parsifal (que remove duplicatas) e, então, conferir os resultados contra os arquivos desta pasta.
