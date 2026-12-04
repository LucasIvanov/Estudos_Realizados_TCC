# Como exportar a busca oficial (Scopus, IEEE Xplore e ACM DL)

Tempo estimado: 30 a 45 minutos, com o acesso institucional (portal de periódicos da CAPES ou VPN da Unioeste).
Objetivo: gerar três (ou mais) arquivos BibTeX que o script `scripts/importar_exportacoes.py` lê. Depois disso, eu faço a triagem, a extração e escrevo os capítulos de condução, resultados, discussão e conclusão.

> **Importante.** Eu não consegui testar a sintaxe de busca no IEEE Xplore e na ACM DL (as duas bloqueiam acesso automatizado). Use as strings abaixo como ponto de partida. O que importa é a **equivalência**: duas facetas ligadas por AND, buscadas no título, no resumo e nas palavras-chave, de 2018 em diante, em inglês, apenas artigos, trabalhos de conferência e capítulos. Se a interface recusar alguma sintaxe, adapte e anote o que mudou.

## 0. O que anotar durante a busca (necessário para o diagrama PRISMA e para a seção de condução)

| Item | Scopus | IEEE Xplore | ACM DL |
|---|---|---|---|
| Data da busca | | | |
| String exata (copie do histórico da base) | | | |
| Nº de resultados **antes** de aplicar filtros | | | |
| Nº de resultados **depois** dos filtros | | | |
| Filtros aplicados | | | |

Se puder, tire uma captura de tela da tela de resultados de cada base com a string visível.

## 1. Scopus

1. Acesse a Scopus pelo portal da CAPES. Menu **Search > Advanced document search**.
2. Cole a consulta abaixo e clique em **Search**:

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

3. Anote o número de resultados. Marque **todos** os documentos (*Select all*).
4. **Export** > **BibTeX**. Em *Citation information*, marque tudo; em *Bibliographical information*, marque tudo; **inclua Abstract e Keywords**. Clique em **Export**.
5. Salve como `scopus.bib` em `Busca/exportacoes/`. Se a interface limitar a quantidade por exportação, divida por ano de publicação e salve como `scopus_2018_2023.bib`, `scopus_2024_2026.bib` etc.

Para conferir, **antes** de exportar, olhe a contagem: na simulação preliminar, a estimativa foi de algo entre 500 e 900 resultados na Scopus. Se vier muito abaixo ou muito acima disso, confira a sintaxe.

## 2. IEEE Xplore

1. Acesse `ieeexplore.ieee.org` (pelo portal da CAPES, se necessário). Clique em **Advanced Search** e abra a aba **Command Search**.
2. Cole a consulta abaixo e execute:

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

   - *All Metadata* cobre título, resumo e palavras-chave, mas também autores e afiliações; o ruído é tratado na triagem (CI-1).
   - Se a IEEE recusar a consulta por excesso de termos, divida o segundo bloco em duas ou três consultas menores, exporte cada uma (`ieee_1.bib`, `ieee_2.bib`...) e o importador remove as duplicatas.
3. Filtros na lateral: **Year** de 2018 a 2026; **Content Type** = Journals e Conferences (e Early Access Articles, se aparecer). Anote a contagem antes e depois dos filtros.
4. Selecione todos os resultados. **Export** > aba **Citations** > formato **BibTeX** > **Citation and Abstract** (inclui o resumo) > **Download**.
5. Salve como `ieee.bib` em `Busca/exportacoes/`. Se houver limite por exportação (a interface costuma limitar a alguns milhares), exporte em lotes por ano.

Referência da simulação preliminar: cerca de 300 registros com DOI da IEEE.

## 3. ACM Digital Library

1. Acesse `dl.acm.org` e abra **Advanced Search**.
2. Use a consulta abaixo (ou monte no construtor da interface, com os campos *Title*, *Abstract* e *Keywords* ligados por OR em cada faceta):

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

3. Filtros: **Publication Date** de 2018 a 2026; tipos de conteúdo: artigos de pesquisa (*Research Article*), trabalhos de conferência e capítulos. Anote a contagem antes e depois dos filtros.
4. Selecione todos os resultados (a ACM limita a seleção por página; use a opção de selecionar tudo ou exporte em lotes por ano). **Export Citations** > **BibTeX** > baixar.
5. Salve como `acm.bib` (ou `acm_2018_2022.bib`, `acm_2023_2026.bib`...) em `Busca/exportacoes/`. O BibTeX da ACM costuma vir **sem resumo**; o importador completa os resumos pelo DOI, e a lista dos que ficarem sem resumo será informada.

Referência da simulação preliminar: de 70 a 150 registros com DOI da ACM.

## 4. O que fazer depois

1. Confira que os arquivos estão em `Busca/exportacoes/` com nomes que começam por `scopus`, `ieee` ou `acm` e terminam em `.bib` (ou `.csv`, no caso da Scopus e da IEEE).
2. Preencha a tabela da seção 0 (pode ser em qualquer arquivo de texto, ou me passar as informações na conversa).
3. Avise aqui que exportou. Eu rodo o importador, que:
   - lê os arquivos e conta os registros por base;
   - remove as duplicatas por DOI e por título;
   - completa os resumos ausentes pelo DOI;
   - aplica os filtros objetivos (CE-7, CE-1, CE-3) e registra cada descarte com o motivo;
   - reaproveita a triagem já feita nos registros em comum com a simulação preliminar e gera lotes só para o que for novo.
4. Em seguida, sigo com a triagem, a leitura dos casos em dúvida, a extração, as análises das cinco questões de pesquisa, as figuras e a redação dos capítulos finais.

Se preferir rodar o importador você mesmo: `python Busca/scripts/importar_exportacoes.py` (a saída fica em `Busca/exportacoes/saida/`).
