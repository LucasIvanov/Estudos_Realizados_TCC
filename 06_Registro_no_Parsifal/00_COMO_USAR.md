# Como usar o Parsifal neste TCC

O Parsifal nao e acessado por mim com a sua senha. Voce faz o login; os arquivos abaixo deixam tudo pronto.

1. Crie a revisao no Parsifal e cole o conteudo de `protocolo_para_colar.md` nas telas de Planning (objetivo, questoes, fontes, string, criterios, formulario).
2. Em Import Studies, importe os BibTeX de `Busca/exportacoes/`: `scopus.bib`, `IEEE_1.bib` a `IEEE_7.bib` e `acm_openalex.bib` (um por fonte; use a fonte correta em cada importacao).
3. Use a remocao de duplicatas do Parsifal (esperado: 1.206 registros identificados e 889 unicos).
4. Em Selection, marque o status de cada estudo conforme `decisoes_para_parsifal.csv` (coluna `status_parsifal`): 223 Accepted e 662 Rejected (o csv tem os 883 triados e os 2 do snowballing; os excluidos aparecem como Rejected, com o criterio).
5. Em Extraction, o formulario e o do apendice B do TCC. Os dados ja extraidos estao em `Busca/exportacoes/saida/extracao/estudos_extraidos.json`.
6. Depois, avise para eu ajustar o texto da Metodologia (secao Ferramentas de apoio) para dizer exatamente o que foi feito no Parsifal.

Observacao: o Parsifal nao reproduz o fluxo de scripts nem o apoio do modelo de linguagem, entao ele serve como registro do protocolo e das decisoes, e nao como a ferramenta que gerou as classificacoes.
