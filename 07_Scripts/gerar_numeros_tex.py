#!/usr/bin/env python3
"""Gera, a partir dos dados do mapeamento: Conteudo/numeros.tex (macros), Conteudo/tabelas/*.tex (corpo das tabelas),
Imagens/res_*.png (figuras dos resultados) e Busca/exportacoes/saida/estatisticas.json. Reexecutar apos qualquer decisao."""
import collections, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
plt.rcParams["font.family"] = "Times New Roman"
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
TAB = os.path.join(RAIZ, "Conteudo", "tabelas")
IMG = os.path.join(RAIZ, "Imagens")
os.makedirs(TAB, exist_ok=True)
corpus_full = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
import copy
# visao "antes da leitura dos textos completos": as exclusoes feitas depois dela (excl_texto) voltam a incluidas, para os macros da triagem nao mudarem
corpus_pre = copy.deepcopy(corpus_full)
for _r in corpus_pre:
    if _r.get("excl_texto") or _r.get("excl_acesso"):
        _r["d"] = "I"
corpus = [r for r in corpus_pre if r.get("origem") != "snowballing"]  # contagens da busca nas bases (ate a triagem)
N_EXCL_TEXTO = sum(1 for r in corpus_full if r.get("excl_texto"))
N_EXCL_ACESSO = sum(1 for r in corpus_full if r.get("excl_acesso"))  # estrategia A: sem texto completo, excluidos por CE-2
N_EXCL_ACESSO_BUSCA = sum(1 for r in corpus_full if r.get("excl_acesso") and r.get("origem") != "snowballing")
snow = json.load(open(os.path.join(S, "snowballing", "resumo.json"), encoding="utf-8")) if os.path.exists(os.path.join(S, "snowballing", "resumo.json")) else {}
decisoes_snow = json.load(open(os.path.join(S, "snowballing", "decisoes.json"), encoding="utf-8")) if snow else []
imp = json.load(open(os.path.join(S, "resumo_importacao.json"), encoding="utf-8"))
_ids_sb = os.path.join(S, "snowballing_refeito_2026-12-03", "ids_snowballing_refeito.json")
NOVOS_SNOW = set(json.load(open(_ids_sb, encoding="utf-8"))) if os.path.exists(_ids_sb) else set()
est = [e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8"))
       if next(r for r in corpus_full if r["id"] == e["id"])["d"] == "I"]
C = collections.Counter
N = len(est)
EXCLUIDOS = C(r["r_"] for r in corpus if r["d"] == "E")
fmt = lambda v: str(v).replace(".", ",")
pct = lambda n, d=None: fmt("%.1f" % (100.0 * n / (d or N)))

LBL = {
    "fase": {"design_decomposicao": "Design e decomposição", "desenvolvimento_testes": "Desenvolvimento e testes",
             "orquestracao_implantacao": "Orquestração e implantação", "monitoramento_autoadaptacao": "Monitoramento e autoadaptação"},
    "tipo_pesquisa": {"proposta_de_solucao": "Proposta de solução", "validacao": "Pesquisa de validação", "avaliacao": "Pesquisa de avaliação",
                      "visao_ou_opiniao": "Visão ou opinião", "relato_de_experiencia": "Relato de experiência", "outro": "Outro"},
    "tarefa": {"analise_causa_raiz": "Análise de causa-raiz", "arquitetura_para_servir_llm": "Arquitetura para servir LLM",
               "decomposicao_migracao": "Decomposição e migração", "projeto_de_arquitetura": "Projeto de arquitetura",
               "autorremediacao_incidentes": "Autorremediação de incidentes", "autoscaling_recursos": "Autoscaling e recursos",
               "iac_configuracao_implantacao": "IaC, configuração e implantação", "geracao_de_testes": "Geração de testes",
               "seguranca": "Segurança", "deteccao_anomalias_logs": "Detecção de anomalias em logs", "geracao_de_codigo": "Geração de código",
               "operacao_conversacional": "Operação conversacional", "geracao_de_apis_contratos": "Geração de APIs e contratos", "outra": "Outra"},
    "abordagem": {"prompts": "Engenharia de prompts", "rag": "RAG", "multiagente": "Sistemas multiagente", "ajuste_fino": "Ajuste fino",
                  "nao_informado": "Não informada"},
    "modelo": {"proprietario_api": "Proprietário via API", "aberto_local": "Aberto ou local", "ambos": "Ambos", "nao_informado": "Não informado"},
    "avaliacao": {"experimento_quantitativo": "Experimento quantitativo", "estudo_de_caso": "Estudo de caso", "prova_de_conceito": "Prova de conceito",
                  "sem_avaliacao": "Sem avaliação", "nao_informado": "Não informada"},
    "desafio": {"confiabilidade_alucinacao": "Confiabilidade e alucinação", "desempenho_latencia": "Desempenho e latência",
                "privacidade_seguranca": "Privacidade e segurança", "custo_recursos": "Custo e consumo de recursos", "outro": "Outros desafios"},
}
ST = {}


def contar(campo, chave, multi=False):
    c = C(v for e in est for v in (e[campo] if multi else [e[campo]]))
    ST[chave] = dict(c)
    return c


TAB_META = {  # nome: (rótulo, legenda, cabeçalho da 1a coluna)
    "tipo_pesquisa": ("tab_tipo_pesquisa", "Estudos incluídos por tipo de pesquisa", "Tipo de pesquisa"),
    "avaliacao": ("tab_avaliacao", "Estudos incluídos por forma de avaliação", "Avaliação"),
    "fase": ("tab_fase", "Estudos incluídos por fase do ciclo de vida do microsserviço", "Fase"),
    "tarefa": ("tab_tarefa", "Estudos incluídos por tarefa apoiada pelo LLM", "Tarefa"),
    "abordagem": ("tab_abordagem", "Estudos incluídos por abordagem de integração (um estudo pode usar mais de uma)", "Abordagem"),
}


def tabela(nome, c, rotulos, cab1, ordem=None, base=None):
    itens = [(k, c[k]) for k in (ordem or [k for k, _ in c.most_common()]) if k in c]
    corpo = ["%s & %d & %s \\\\ \\hline" % (rotulos.get(k, k), n, pct(n, base)) for k, n in itens]
    open(os.path.join(TAB, nome + ".tex"), "w", encoding="utf-8").write("\n".join(corpo) + "\n")
    if nome in TAB_META:  # ambiente completo: evita a linha vazia que o \input dentro do tabular deixava no fim
        rot, leg, col = TAB_META[nome]
        env = ["\\begin{table}[htbp]", "\\centering", "\\caption{%s}" % leg, "\\label{%s}" % rot, "\\small", "\\begin{tabular}{|l|c|c|}", "\\hline",
               "\\textbf{%s} & \\textbf{Estudos} & \\textbf{\\%%} \\\\ \\hline" % col] + corpo + ["\\end{tabular}", "", "\\vspace{0.2cm}",
               "{\\footnotesize Fonte: Elaboração própria (2026), a partir dos resumos.}", "\\end{table}"]
        open(os.path.join(TAB, nome + "_tab.tex"), "w", encoding="utf-8").write("\n".join(env) + "\n")


def barras(arq, c, rotulos, titulo_x, ordem=None, cor="#3B6EA5", largura=6.3, base=None):
    itens = [(rotulos.get(k, str(k)), c[k]) for k in (ordem or [k for k, _ in c.most_common()]) if k in c]
    itens = itens[::-1]
    fig, ax = plt.subplots(figsize=(largura, 0.42 * len(itens) + 0.9))
    ax.barh([i for i, _ in itens], [n for _, n in itens], color=cor, edgecolor="#222222", linewidth=0.6)
    for y, (_, n) in enumerate(itens):
        ax.text(n + max(1, max(v for _, v in itens) * 0.015), y, "%d (%s%%)" % (n, pct(n, base)), va="center", fontsize=8.5)
    ax.set_xlim(0, max(v for _, v in itens) * 1.28)
    ax.set_xlabel(titulo_x, fontsize=9)
    ax.tick_params(labelsize=9)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.savefig(os.path.join(IMG, arq), dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def bolhas(arq, pares, linhas, colunas, rl, rc, xlabel, ylabel):
    c = C(pares)
    fig, ax = plt.subplots(figsize=(6.3, 0.9 * len(linhas) + 1.6))
    mx = max(c.values())
    for i, l in enumerate(linhas):
        for j, k in enumerate(colunas):
            n = c.get((l, k), 0)
            if n:
                ax.scatter(j, len(linhas) - 1 - i, s=140 + 1900 * n / mx, color="#3B6EA5", alpha=0.75, edgecolor="#222222", linewidth=0.6)
                ax.text(j, len(linhas) - 1 - i, str(n), ha="center", va="center", fontsize=8.5, color="white" if n > mx * 0.35 else "#111111")
    ax.set_xticks(range(len(colunas)))
    ax.set_xticklabels([rc.get(k, k).replace(" ", "\n", 1) for k in colunas], fontsize=8.5)
    ax.set_yticks(range(len(linhas)))
    ax.set_yticklabels([rl.get(l, l) for l in linhas][::-1], fontsize=8.5)
    ax.set_xlim(-0.6, len(colunas) - 0.4)
    ax.set_ylim(-0.7, len(linhas) - 0.3)
    ax.grid(True, color="#DDDDDD", linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel(xlabel, fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9)
    fig.savefig(os.path.join(IMG, arq), dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- contagens
ano = contar("year", "ano")
import re
_SERIE = re.compile(r"lecture notes|communications in computer|advances in intelligent|studies in computational|smart innovation|springer proceedings", re.I)
_CONF = re.compile(r"proceedings|conference|symposium|workshop|congress|companion|international conf|\bicws\b|\bicsa\b", re.I)


def tipo_v(e):
    v = e.get("venue") or ""
    if _SERIE.search(v) or e.get("tipo_veiculo") == "capitulo":
        return "Capítulo de livro"
    if _CONF.search(v) or e.get("tipo_bib") in ("inproceedings", "conference"):
        return "Conferência"
    return "Periódico"


tv = C(tipo_v(e) for e in est)
ST["tipo_veiculo"] = dict(tv)
tp = contar("tipo_pesquisa", "tipo_pesquisa")
fa = contar("fase", "fase")
ta = contar("tarefa", "tarefa")
ab = contar("abordagens", "abordagem", multi=True)
mo = contar("modelo_categoria", "modelo_categoria")
av = contar("avaliacao", "avaliacao")
de = contar("desafios", "desafios_resumo", multi=True)
sem_desafio = sum(1 for e in est if not e["desafios"])
lidos = [e for e in est if e.get("base_extracao") == "texto_completo"]
dcat = C(c for e in lidos for c in e.get("desafios_texto_completo", []))
ddecl = C(d["categoria"] for e in lidos for d in e["texto_completo"].get("desafios_declarados", []))
ST["desafios_texto_completo_estudos"] = dict(dcat)
ST["desafios_texto_completo_declaracoes"] = dict(ddecl)
venues = C(e["venue"] for e in est if e["venue"])
ST["veiculos"] = venues.most_common(15)
ST["modelos_citados"] = C(m for e in est for m in e["modelos"]).most_common(20)
ST["ferramentas_texto_completo"] = C(f for e in lidos for f in e["texto_completo"].get("ferramentas", [])).most_common(15)
ST["bases_incluidos"] = dict(C(b for e in est for b in e["bases"]))

# ---------------------------------------------------------------- macros
corp_d = C(r["d"] for r in corpus)
dv = [r for r in corpus if r.get("d_triagem") == "D"]
M = {
    "nScopus": imp["registros_por_base"]["Scopus"], "nIEEE": imp["registros_por_base"]["IEEE Xplore"],
    "nACM": imp["registros_por_base"]["ACM DL (via OpenAlex)"], "nIdentificados": imp["total_identificado"],
    "nDuplicatas": imp["duplicatas_removidas"], "nUnicos": imp["registros_unicos"],
    "nDescartesObjetivos": sum(imp["descartes_objetivos_por_criterio"].values()), "nTriados": len(corpus),
    "nIncluidos": N, "nIncluidosBusca": corp_d["I"], "nSnowIncl": sum(1 for r in corpus_full if r.get("origem") == "snowballing" and (r["d"] == "I" or r.get("excl_texto") or r.get("excl_acesso"))),
    "nSnowNovos": sum(1 for d in decisoes_snow if d["decisao"] == "I"),
    "nSnowForaPeriodo": sum(1 for d in decisoes_snow if d.get("criterio") == "fora do periodo"),
    "nSnowAnteriores": sum(1 for d in decisoes_snow if str(d.get("nota", "")).startswith("decisao anterior")),
    "nSnowTriados": len(decisoes_snow) - sum(1 for d in decisoes_snow if d.get("criterio") == "fora do periodo") - sum(1 for d in decisoes_snow if str(d.get("nota", "")).startswith("decisao anterior")),
    "nSnowTriadosExcl": sum(1 for d in decisoes_snow if d["decisao"] == "E" and d.get("criterio") != "fora do periodo" and not str(d.get("nota", "")).startswith("decisao anterior")),
    "nSnowExclTexto": sum(1 for r in corpus_full if r.get("origem") == "snowballing" and r.get("excl_texto")),
    "nSnowExclAcesso": sum(1 for r in corpus_full if r.get("origem") == "snowballing" and r.get("excl_acesso")),
    "nSnowFinais": sum(1 for r in corpus_full if r.get("origem") == "snowballing" and r["d"] == "I" and not r.get("excl_texto") and not r.get("excl_acesso")),
    "nSnowSementes": N - sum(1 for r in corpus_full if r["id"] in NOVOS_SNOW and r["d"] == "I" and not r.get("excl_texto") and not r.get("excl_acesso")),
    "nSnowObtidos": snow.get("backward_obtidos", 0),
    "nSnowRefs": snow.get("backward_referencias_unicas", 0), "nSnowCit": snow.get("forward_citacoes", 0), "nSnowUnicos": snow.get("unicos_back_fwd", 0),
    "nSnowFiltros": snow.get("apos_filtros_objetivos", 0), "nSnowCand": snow.get("apos_prefiltro_lexico", 0), "nSnowLocalizados": snow.get("incluidos_localizados", 0),
    "nSnowJaCorpus": snow.get("filtros_objetivos", {}).get("ja_no_corpus", 0), "nExcluidos": corp_d["E"], "nPendentes": corp_d["T"],
    "nCEcinco": EXCLUIDOS.get("CE-5", 0), "nCEquatro": EXCLUIDOS.get("CE-4", 0), "nCEtres": EXCLUIDOS.get("CE-3", 0),
    "nCEseis": EXCLUIDOS.get("CE-6", 0), "nCEdois": EXCLUIDOS.get("CE-2", 0), "nReaproveitados": imp["com_rotulo_reaproveitado"], "nNovos": imp["pendentes_de_triagem"],
    "nDuvidas": len(dv), "nDuvidasIncl": sum(1 for r in dv if r.get("d_antes_reav", r["d"]) == "I"), "nDuvidasExcl": sum(1 for r in dv if r.get("d_antes_reav", r["d"]) == "E"),
    "nOpusIncl": sum(1 for r in corpus if r.get("d_antes_reav") == "E" and r["d"] == "I"), "nOpusExcl": sum(1 for r in corpus if r.get("d_antes_reav") == "I" and r["d"] == "E"),
    "nIncluidosPrimeira": corp_d["I"] - sum(1 for r in corpus if r.get("d_antes_reav") == "E" and r["d"] == "I") + sum(1 for r in corpus if r.get("d_antes_reav") == "I" and r["d"] == "E"),
    "nExcluidosPrimeira": corp_d["E"] + sum(1 for r in corpus if r.get("d_antes_reav") == "E" and r["d"] == "I") - sum(1 for r in corpus if r.get("d_antes_reav") == "I" and r["d"] == "E"),
    "nExclTexto": N_EXCL_TEXTO, "nExclTextoCEcinco": sum(1 for r in corpus_full if r.get("excl_texto") and r["r_"] == "CE-5"),
    "nExclTextoCEquatro": sum(1 for r in corpus_full if r.get("excl_texto") and r["r_"] == "CE-4"), "nExclTextoCIdois": sum(1 for r in corpus_full if r.get("excl_texto") and r["r_"] == "CI-2"),
    "nExclTextoCIum": sum(1 for r in corpus_full if r.get("excl_texto") and r["r_"] == "CI-1"), "nIncluidosAntesTexto": N + N_EXCL_TEXTO + N_EXCL_ACESSO, "nIncluidosPosTexto": N + N_EXCL_ACESSO, "nExclAcesso": N_EXCL_ACESSO, "pConjuntoFinalDePosTexto": pct(N, N + N_EXCL_ACESSO), "pSnowFinaisDoFinal": pct(sum(1 for r in corpus_full if r.get("origem") == "snowballing" and r["d"] == "I" and not r.get("excl_texto") and not r.get("excl_acesso")), N), "nExclAcessoIEEE": sum(1 for r in corpus_full if r.get("excl_acesso") and (r.get("doi") or "").startswith("10.1109")),
    "nIncluidosBuscaFinal": sum(1 for r in corpus_full if r["d"] == "I" and r.get("origem") != "snowballing" and not r.get("excl_texto") and not r.get("excl_acesso")),
    "nRejeitadosParsifal": corp_d["E"] + sum(imp["descartes_objetivos_por_criterio"].values()) + N_EXCL_TEXTO + N_EXCL_ACESSO,
    "nLidosIntegra": len(lidos), "nSemDesafioResumo": sem_desafio, "pLidosIntegra": pct(len(lidos)),
    "nLidosComDesafio": sum(1 for e in lidos if e["texto_completo"].get("desafios_declarados")), "nDeclaracoes": sum(ddecl.values()),
    "nTCOutro": dcat.get("outro", 0), "nTCConfiabilidade": dcat.get("confiabilidade_alucinacao", 0), "nTCCusto": dcat.get("custo_recursos", 0),
    "nTCDesempenho": dcat.get("desempenho_latencia", 0), "nTCPrivacidade": dcat.get("privacidade_seguranca", 0),
    "pTCOutro": pct(dcat.get("outro", 0), len(lidos)), "pTCConfiabilidade": pct(dcat.get("confiabilidade_alucinacao", 0), len(lidos)),
    "pTCCusto": pct(dcat.get("custo_recursos", 0), len(lidos)), "pTCDesempenho": pct(dcat.get("desempenho_latencia", 0), len(lidos)),
    "pTCPrivacidade": pct(dcat.get("privacidade_seguranca", 0), len(lidos)),
    "nDeclOutro": ddecl.get("outro", 0), "nDeclConfiabilidade": ddecl.get("confiabilidade_alucinacao", 0), "nDeclCusto": ddecl.get("custo_recursos", 0),
    "nDeclDesempenho": ddecl.get("desempenho_latencia", 0), "nDeclPrivacidade": ddecl.get("privacidade_seguranca", 0),
    "nCorrigidosTexto": sum(1 for e in lidos if e["texto_completo"].get("correcao_da_classificacao")),
    "nPeriodicos": tv.get("Periódico", 0), "nConferencias": tv.get("Conferência", 0), "nCapitulos": tv.get("Capítulo de livro", 0),
    "pConferencias": pct(tv.get("Conferência", 0)), "pPeriodicos": pct(tv.get("Periódico", 0)), "pCapitulos": pct(tv.get("Capítulo de livro", 0)),
    "nDoisMilVinteSeis": ano.get(2026, 0), "pDoisMilVinteSeis": pct(ano.get(2026, 0)),
    "nDoisMilVinteCinco": ano.get(2025, 0), "pDoisMilVinteCinco": pct(ano.get(2025, 0)),
    "nModeloNaoInformado": mo.get("nao_informado", 0), "pModeloNaoInformado": pct(mo.get("nao_informado", 0)),
}
# ---- familias de modelos (estudos que citam) e ferramentas (estudos lidos na integra que registram)
import re as _re
_FAM = [("GPT", r"gpt|chatgpt"), ("Llama", r"llama"), ("Claude", r"claude"), ("Qwen", r"qwen"), ("DeepSeek", r"deepseek"), ("Gemini", r"gemini")]
for _nome, _rx in _FAM:
    M["nFam" + _nome] = sum(1 for e in est if any(_re.search(_rx, m.lower()) for m in e["modelos"]))
_MOD = [("GPTQuatroO", r"^gpt-?4o$"), ("GPTQuatro", r"^gpt-?4$"), ("ChatGPT", r"^chatgpt$"), ("GPTCinco", r"^gpt-?5$"), ("DeepSeekVTres", r"^deepseek-?v3$")]
for _nome, _rx in _MOD:
    M["nMod" + _nome] = sum(1 for e in est if any(_re.search(_rx, m.lower().strip()) for m in e["modelos"]))
_FER = [("Kubernetes", r"\bkubernetes\b|\bk8s\b"), ("Prometheus", r"prometheus"), ("Docker", r"\bdocker\b"), ("LangGraph", r"langgraph"),
        ("OpenAI", r"openai"), ("MCP", r"\bmcp\b|model context protocol"), ("LoRA", r"\blora\b"), ("TrainTicket", r"train-?ticket")]
for _nome, _rx in _FER:
    M["nFer" + _nome] = sum(1 for e in lidos if any(_re.search(_rx, f.lower()) for f in e["texto_completo"].get("ferramentas", [])))

# ---- macros sistematicas por categoria: \n<Faceta><Categoria> (contagem) e \p<Faceta><Categoria> (percentual)
def _camel(k):
    return "".join(p.capitalize() for p in str(k).split("_"))


_ANOS = {2023: "DoisMilVinteTres", 2024: "DoisMilVinteQuatro", 2025: "DoisMilVinteCinco", 2026: "DoisMilVinteSeis", 2027: "DoisMilVinteSete"}
for facet, cnt in (("Fase", fa), ("Tarefa", ta), ("Tipo", tp), ("Modelo", mo), ("Aval", av), ("Abord", ab), ("Desafio", de)):
    for k, v in cnt.items():
        M["n" + facet + _camel(k)] = v
        M["p" + facet + _camel(k)] = pct(v)
for y, nome in _ANOS.items():
    M["nAno" + nome] = ano.get(y, 0)
    M["pAno" + nome] = pct(ano.get(y, 0))
for (f, a), v in C((e["fase"], x) for e in est for x in e["abordagens"]).items():
    M["nCruz" + _camel(f) + _camel(a)] = v
for (f, t), v in C((e["fase"], e["tipo_pesquisa"]) for e in est).items():
    M["nCruzTipo" + _camel(f) + _camel(t)] = v
_bases = C(b for e in est for b in e["bases"])
M.update(nBaseScopus=_bases.get("Scopus", 0), nBaseIEEE=_bases.get("IEEE Xplore", 0), nBaseACM=_bases.get("ACM DL (via OpenAlex)", 0))
M["nModeloInformado"] = N - mo.get("nao_informado", 0)
M["nModeloProprietarioTotal"] = mo.get("proprietario_api", 0) + mo.get("ambos", 0)
M["nMonitOrq"] = fa.get("monitoramento_autoadaptacao", 0) + fa.get("orquestracao_implantacao", 0)
M["pMonitOrq"] = pct(M["nMonitOrq"])
M["nSemAvalDesign"] = sum(1 for e in est if e["fase"] == "design_decomposicao" and e["avaliacao"] == "sem_avaliacao")
M["nAvalNaoExperimento"] = N - av.get("experimento_quantitativo", 0)
linhas = ["% Gerado por Busca/scripts/gerar_numeros_tex.py. Nao editar a mao.", "\\usepackage{xspace}"]
def _ptbr(k, v):
    # milhar com ponto (1.206) nas macros de contagem
    if k.startswith("n") and isinstance(v, int) and v >= 1000:
        return "{:,}".format(v).replace(",", ".")
    return v


for k, v in M.items():
    # percentuais (prefixo p) são sempre seguidos de \%, então não levam \xspace (evita "73,5 %")
    linhas.append("\\newcommand{\\%s}{%s%s}" % (k, _ptbr(k, v), "" if k.startswith("p") else "\\xspace"))
    # variantes para texto em inglês (Abstract): ponto decimal e vírgula de milhar
    if k.startswith("p"):
        linhas.append("\\newcommand{\\%sEn}{%s}" % (k, str(v).replace(",", ".")))
    elif isinstance(v, int) and v >= 1000:
        linhas.append("\\newcommand{\\%sEn}{%s\\xspace}" % (k, "{:,}".format(v)))
open(os.path.join(RAIZ, "Conteudo", "numeros.tex"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")

# ---------------------------------------------------------------- tabelas e figuras
tabela("ano", ano, {}, "Ano", ordem=sorted(ano))
tabela("tipo_pesquisa", tp, LBL["tipo_pesquisa"], "")
tabela("fase", fa, LBL["fase"], "")
tabela("tarefa", ta, LBL["tarefa"], "")
tabela("abordagem", ab, LBL["abordagem"], "")
tabela("modelo", mo, LBL["modelo"], "")
tabela("avaliacao", av, LBL["avaliacao"], "")
tabela("desafios_resumo", de, LBL["desafio"], "")
barras("res_ano.png", ano, {y: str(y) for y in ano}, "Número de estudos", ordem=sorted(ano))
barras("res_tipo_pesquisa.png", tp, LBL["tipo_pesquisa"], "Número de estudos")
barras("res_fase.png", fa, LBL["fase"], "Número de estudos")
barras("res_tarefa.png", ta, LBL["tarefa"], "Número de estudos")
barras("res_abordagem.png", ab, LBL["abordagem"], "Número de estudos (um estudo pode usar mais de uma abordagem)")
barras("res_desafios_texto_completo.png", dcat, LBL["desafio"], "Estudos lidos na íntegra que declaram o desafio (n = %d)" % len(lidos), cor="#8A5A44", base=len(lidos))
fases = ["design_decomposicao", "desenvolvimento_testes", "orquestracao_implantacao", "monitoramento_autoadaptacao"]
abords = ["prompts", "rag", "multiagente", "ajuste_fino", "nao_informado"]
bolhas("res_bolhas_fase_abordagem.png", [(e["fase"], a) for e in est for a in e["abordagens"]], fases, abords, LBL["fase"], LBL["abordagem"],
       "Abordagem de integração", "Fase do ciclo de vida")
tipos = ["proposta_de_solucao", "validacao", "avaliacao", "visao_ou_opiniao", "relato_de_experiencia"]
bolhas("res_bolhas_fase_tipo.png", [(e["fase"], e["tipo_pesquisa"]) for e in est], fases, tipos, LBL["fase"], LBL["tipo_pesquisa"],
       "Tipo de pesquisa", "Fase do ciclo de vida")
json.dump({"n": N, "macros": M, **ST}, open(os.path.join(S, "estatisticas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("n =", N, "| macros:", len(M), "| tabelas:", len(os.listdir(TAB)), "| figuras res_*.png geradas")
print("veiculos mais frequentes:", venues.most_common(8))
print("bases (um estudo pode estar em mais de uma):", ST["bases_incluidos"])
print("desafios no resumo:", dict(de), "| sem desafio:", sem_desafio)
