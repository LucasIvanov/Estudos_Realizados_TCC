# Registro no Parsifal

O Parsifal serviu como registro do protocolo e das decisões. Ele não gerou as classificações, porque não permite aplicar os modelos de linguagem aos registros nem calcular a concordância entre eles. A seleção e a extração foram feitas com os *scripts* de `07_Scripts/` e planilhas, e o resultado foi registrado na plataforma.

Arquivos desta pasta:

- `protocolo_no_parsifal.md`: o texto registrado nas telas de Planning (objetivo, questões de pesquisa, fontes, string de busca, critérios e formulário de extração).
- `decisoes_para_parsifal.csv`: decisão de cada registro (coluna `status_parsifal`). Os 883 registros triados e os 2 do snowballing aparecem com `Accepted` ou `Rejected`, e os excluídos trazem o critério.
- `aceitar_no_parsifal_apos_leitura_IEEE.csv`: estudos da IEEE aceitos depois da leitura do texto completo.
- `parsifal_scopus_14_chaves_corrigidas.bib`: os 14 registros da Scopus que a primeira importação descartou por problema na chave BibTeX, com as chaves corrigidas.
- `parsifal_snowballing_2.bib`: os 2 estudos incluídos pelo snowballing na primeira execução, importados como uma quarta fonte (Snowballing, OpenAlex).
- `parsifal_snowballing_refeito.bib` e `decisoes_snowballing_refeito.csv`: os 17 estudos incluídos na triagem da segunda execução do snowballing (dezembro de 2026) e o status de cada um no Parsifal (16 `Accepted` e 1 `Rejected`, com o critério).

Fluxo registrado: os arquivos BibTeX de `01_Protocolo_e_buscas/exportacoes_das_bases/` foram importados um por fonte, e a plataforma identificou 1.206 registros e 889 únicos. No fim, o Parsifal tem 239 estudos aceitos (221 das bases e 18 do snowballing), o mesmo número do conjunto final.
