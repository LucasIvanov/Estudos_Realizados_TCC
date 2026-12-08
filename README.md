# Estudos realizados no TCC

Dados, saídas dos modelos de linguagem, *prompts* e *scripts* do trabalho "Uso de LLMs no Ciclo de Vida da Arquitetura de Microsserviços: um Mapeamento Sistemático da Literatura Apoiado por LLMs", trabalho de conclusão de curso de Lucas Ivanov Costa (Unioeste, Cascavel, 2026), orientado por Ivonei Freitas da Silva. O material corresponde ao Apêndice C do trabalho e permite refazer o processo a partir dos arquivos de origem.

O conjunto final tem 239 estudos incluídos. As buscas nas bases foram feitas em 2 de outubro de 2026, e o *snowballing* foi refeito em dezembro de 2026.

Os PDFs e os textos completos dos estudos não estão aqui, por causa dos direitos autorais das editoras. Cada estudo é identificado pelo DOI em `Estudos_incluidos.csv`.

## Conteúdo

- `Estudos_incluidos.csv`: os 239 estudos e os dados extraídos de cada um (separador `;`, UTF-8).
- `01_Protocolo_e_buscas/`: strings de busca, avaliação da string e as exportações de cada base (Scopus, IEEE Xplore e ACM Digital Library via OpenAlex).
- `02_Triagem_por_titulo_e_resumo/`: registros unificados, decisão sobre cada registro e saídas dos modelos por lote (primeira classificação, casos em dúvida, segunda e terceira classificação).
- `03_Extracao_de_dados/`: dados extraídos por estudo, justificativas das exclusões depois da leitura do texto completo e classificação independente das facetas em 100 estudos.
- `04_Snowballing/`: candidatos encontrados no OpenAlex na primeira execução (a partir dos estudos incluídos na época) e na segunda, refeita a partir dos 223 estudos aprovados em todas as etapas, com a triagem dos candidatos.
- `05_Prompts/registro_prompts.json`: os *prompts* P1 a P16 enviados aos modelos.
- `06_Registro_no_Parsifal/`: arquivos usados para registrar o protocolo e as decisões no Parsifal.
- `07_Scripts/`: *scripts* em Python de cada etapa (importação, triagem, conferência dos trechos citados, números e figuras do texto).

## Como as etapas se ligam aos arquivos

1. Busca: `01_Protocolo_e_buscas/exportacoes_das_bases/*.bib`.
2. Unificação e remoção de duplicatas: `02_Triagem_por_titulo_e_resumo/corpus_unificado.csv` e `resumo_importacao.json`.
3. Triagem por título e resumo: `saidas_1a_classificacao_lotes/` e `corpus_rotulado.json`. No campo `d`, `I` indica incluído e `E`, excluído.
4. Casos em dúvida e segunda classificação: `saidas_casos_em_duvida/` e `saidas_segunda_IA_e_terceira_IA/`.
5. Extração e leitura do texto completo: `03_Extracao_de_dados/`.
6. Lista final: `Estudos_incluidos.csv`.

## Observações

Os modelos usados foram da família Claude, da Anthropic, como apoio à triagem e à extração. Os critérios foram definidos no protocolo, e a decisão final foi do pesquisador.

Os caminhos de arquivo que aparecem nos *prompts* e nos *scripts* são os do computador usado no trabalho. Repetir as buscas hoje pode dar contagens diferentes das registradas, porque as bases são atualizadas.

## Licença

A definir.
