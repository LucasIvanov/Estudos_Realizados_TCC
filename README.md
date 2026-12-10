# Estudos realizados no TCC

Este repositório guarda os dados, os *prompts*, as saídas dos modelos de linguagem e os *scripts* do trabalho de conclusão de curso "Uso de LLMs no Ciclo de Vida da Arquitetura de Microsserviços: um Mapeamento Sistemático da Literatura Apoiado por LLMs", de Lucas Ivanov Costa (Unioeste, Cascavel, 2026), orientado pelo Prof. Dr. Ivonei Freitas da Silva. O material complementa o Apêndice C do trabalho e serve para refazer o processo a partir dos arquivos de origem.

O conjunto final tem 239 estudos. As buscas nas bases foram feitas em 2 de outubro de 2026 e o *snowballing* foi refeito em dezembro do mesmo ano.

Os PDFs e os textos completos dos estudos não estão aqui, por causa dos direitos autorais das editoras. Cada estudo pode ser localizado pelo DOI, que consta em `Estudos_incluidos.csv`.

## O que há em cada pasta

`Estudos_incluidos.csv` lista os 239 estudos com os dados extraídos de cada um (separador `;`, UTF-8).

`01_Protocolo_e_buscas/` traz as strings de busca, a avaliação da string e as exportações de cada base: Scopus, IEEE Xplore e ACM Digital Library, esta última obtida pelo OpenAlex.

`02_Triagem_por_titulo_e_resumo/` tem os registros unificados, a decisão sobre cada um e as saídas dos modelos em cada lote, da primeira à terceira classificação.

`03_Extracao_de_dados/` reúne os dados extraídos, as justificativas das exclusões feitas depois da leitura do texto completo e a classificação independente das facetas em 100 estudos.

`04_Snowballing/` guarda os candidatos encontrados no OpenAlex nas duas execuções. A primeira partiu dos estudos incluídos até então. A segunda foi refeita a partir dos 223 estudos aprovados em todas as etapas e inclui a triagem dos candidatos.

`05_Prompts/registro_prompts.json` contém os *prompts* P1 a P16 enviados aos modelos.

`06_Registro_no_Parsifal/` tem os arquivos usados para registrar o protocolo e as decisões no Parsifal.

`07_Scripts/` tem os *scripts* em Python de cada etapa: importação, triagem, conferência dos trechos citados, números e figuras do texto.

## Seguindo o processo pelos arquivos

As exportações das bases ficam em `01_Protocolo_e_buscas/exportacoes_das_bases/`, em arquivos `.bib`. A unificação e a remoção de duplicatas aparecem em `02_Triagem_por_titulo_e_resumo/corpus_unificado.csv` e em `resumo_importacao.json`. A triagem por título e resumo está em `saidas_1a_classificacao_lotes/` e em `corpus_rotulado.json`, onde o campo `d` vale `I` para incluído e `E` para excluído. Os casos em dúvida e a segunda classificação ficam em `saidas_casos_em_duvida/` e em `saidas_segunda_IA_e_terceira_IA/`. A extração e a leitura do texto completo estão em `03_Extracao_de_dados/`, e o resultado final é `Estudos_incluidos.csv`.

## Observações

Os modelos usados são da família Claude, da Anthropic, e serviram de apoio à triagem e à extração. Os critérios vieram do protocolo e a decisão final foi do pesquisador.

Os caminhos de arquivo que aparecem nos *prompts* e nos *scripts* são os do computador usado no trabalho. Se as buscas forem repetidas, as contagens podem sair diferentes das registradas, porque as bases são atualizadas.

## Licença

Os dados, as classificações, os *prompts*, as saídas dos modelos de linguagem e os textos deste repositório estão sob a licença Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), no arquivo `LICENSE`. Os *scripts* em Python de `07_Scripts/` estão sob a licença MIT, no arquivo `07_Scripts/LICENSE`.

Essas licenças valem só para o que é de autoria deste trabalho. Os títulos, os resumos e os demais metadados que vieram da Scopus, do IEEE Xplore e da ACM Digital Library, nas exportações de `01_Protocolo_e_buscas/exportacoes_das_bases/`, continuam sujeitos aos direitos das editoras e das bases e aos termos de uso delas.

Ao reutilizar o material, cite o TCC indicado no começo deste arquivo.
