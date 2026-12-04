# Material suplementar: Uso de Large Language Models na Arquitetura de Microsserviços (mapeamento sistemático)

Este material reúne os dados, as saídas dos modelos de linguagem, os *prompts* e os *scripts* usados no mapeamento sistemático
descrito no trabalho de conclusão de curso de Lucas Ivanov Costa (Unioeste, Cascavel, 2026; orientador: Ivonei Freitas da Silva).
Ele corresponde ao Apêndice C do trabalho (Prompts utilizados com os modelos de linguagem) e permite refazer o processo a partir dos arquivos de origem.

Estado: 3 de dezembro de 2026. Conjunto final: 223 estudos incluídos.

## O que NÃO está aqui
- Os PDFs e os textos completos dos estudos (direitos autorais das editoras). Os estudos são identificados pelo DOI no arquivo `Estudos_incluidos.csv`.
- Arquivos intermediários de trabalho e cópias de versões anteriores.

## Estrutura
| Pasta ou arquivo | Conteúdo | Seção do trabalho |
|---|---|---|
| `Estudos_incluidos.csv` | Os 223 estudos incluídos, com os dados extraídos (separador `;`, UTF-8) | Apêndice B, Cap. 5 |
| `01_Protocolo_e_buscas/` | Strings de busca, avaliação da string e as exportações brutas de cada base (Scopus, IEEE Xplore, ACM via OpenAlex), buscas de 2 de outubro de 2026 | 3.4, 4.1 |
| `02_Triagem_por_titulo_e_resumo/` | Registros unificados (1.206 para 889 únicos), decisão de cada registro (`corpus_rotulado.json`), saídas dos modelos por lote (primeira classificação, casos em dúvida, segunda e terceira IA) | 4.2 a 4.6 |
| `03_Extracao_de_dados/` | Dados extraídos por estudo (`extracao/estudos_extraidos.json`), justificativas das exclusões após a leitura do texto completo, ajustes manuais e a classificação independente das facetas em 100 estudos | 4.8, 5 |
| `04_Snowballing/` | Candidatos do snowballing no OpenAlex: a execução anterior e a refeita a partir dos estudos aprovados | 3.6, 4.7 |
| `05_Prompts/registro_prompts.json` | Os *prompts* P1 a P16 enviados aos modelos, em formato legível por programas | Apêndice C |
| `06_Registro_no_Parsifal/` | Arquivos usados para registrar o protocolo e as decisões no Parsifal | 3.5 |
| `07_Scripts/` | *Scripts* em Python usados em cada etapa (importação, triagem, conferência de trechos, números e figuras) | Apêndice de código |

## Como as etapas se ligam aos arquivos
1. Busca: `01_Protocolo_e_buscas/exportacoes_das_bases/*.bib`.
2. Unificação e remoção de duplicatas: `02_Triagem.../corpus_unificado.csv` e `resumo_importacao.json`.
3. Triagem por título e resumo: `02_Triagem.../saidas_1a_classificacao_lotes/` e `corpus_rotulado.json` (campo `d`: I = incluído, E = excluído).
4. Casos em dúvida e segunda IA: `saidas_casos_em_duvida/` e `saidas_segunda_IA_e_terceira_IA/`.
5. Extração e leitura do texto completo: `03_Extracao_de_dados/`.
6. Lista final: `Estudos_incluidos.csv`.

## Observações
- Os modelos usados foram da família Claude (Anthropic). O modelo foi uma ferramenta de apoio; os critérios foram definidos no protocolo e a decisão final foi do pesquisador.
- Os caminhos de arquivo que aparecem nos *prompts* e nos *scripts* são os do computador usado no trabalho.
- Repetir as buscas hoje pode dar contagens diferentes das registradas, porque as bases são atualizadas.

## Como citar
Repositório: https://github.com/LucasIvanov/Estudos_Realizados_TCC

Falta definir: licença dos dados e dos *scripts* (por exemplo, CC BY 4.0 e MIT) e, se desejado, um DOI permanente (por exemplo, pelo Zenodo).
