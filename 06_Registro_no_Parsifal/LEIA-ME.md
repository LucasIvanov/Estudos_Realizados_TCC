# Registro no Parsifal

O Parsifal serviu para registrar o protocolo e as decisões. Ele não gerou as classificações, porque não permite aplicar modelos de linguagem aos registros nem calcular a concordância entre eles. A seleção e a extração foram feitas com os *scripts* de `07_Scripts/` e com planilhas, e o resultado foi lançado na plataforma depois.

O texto registrado nas telas de Planning (objetivo, questões de pesquisa, fontes, string de busca, critérios e formulário de extração) está em `protocolo_no_parsifal.md`.

A decisão sobre cada registro está em `decisoes_para_parsifal.csv`, na coluna `status_parsifal`. Os 883 registros triados e os 2 do *snowballing* da primeira execução aparecem como `Accepted` ou `Rejected`, e os rejeitados trazem o critério. Os estudos da IEEE aceitos depois da leitura do texto completo estão em `aceitar_no_parsifal_apos_leitura_IEEE.csv`.

Dois arquivos `.bib` cobrem casos à parte. `parsifal_scopus_14_chaves_corrigidas.bib` tem os 14 registros da Scopus que a primeira importação descartou por problema na chave BibTeX, já com as chaves corrigidas. `parsifal_snowballing_2.bib` tem os 2 estudos incluídos pelo *snowballing* na primeira execução, importados como uma quarta fonte (Snowballing, OpenAlex).

A segunda execução do *snowballing*, de dezembro de 2026, gerou 17 estudos incluídos na triagem. Eles estão em `parsifal_snowballing_refeito.bib`, e `decisoes_snowballing_refeito.csv` traz o status de cada um: 16 `Accepted` e 1 `Rejected`, este com o critério.

Os arquivos BibTeX de `01_Protocolo_e_buscas/exportacoes_das_bases/` foram importados um por fonte, e a plataforma contou 1.206 registros. A remoção de duplicatas do script deixou 889 únicos; a do Parsifal marcou 311 como duplicados, 6 a menos que os 317 do script, e deixou 895 (mais os 19 do *snowballing*, o total é de 1.225 registros). Por isso a plataforma mostra 675 rejeitados, 6 a mais que os 669 do fluxo do trabalho. O número de aceitos coincide com o conjunto final: 239 estudos, 221 das bases e 18 do *snowballing*.
