"""Apendices E (justificativa das inclusoes que nao passaram direto pela triagem) e F (justificativa das exclusoes decididas na conferencia),
escritos em voz impessoal e de acordo com o criterio de cada decisao (CI-1, CE-2, CE-4, CE-5). Usado por gerar_apendices.py."""
import json, os
from apendices_ia import BS, S, _autor, _rotulos, esc

NOMES = {"I": "incluir", "E": "excluir", "T": "texto completo"}
# descricao do resumo dos casos decididos sem texto completo (o texto abaixo so descreve o que o resumo diz)
EVIDENCIA = {
    "E0262": "o resumo descreve agentes de IA que migram monólitos Java para microsserviços, mas não indica que sejam baseados em LLM",
    "E0556": "o resumo descreve um microsserviço que categoriza requisições a um assistente de IA, sem informar se a categorização usa LLM",
    "E0106": "o título cita IA generativa (AIGC), mas o resumo descreve uma fusão multimodal de atributos de acervo em um sistema de microsserviços, sem mostrar o componente generativo",
}
INCLUSAO_AUTOR = {
    "E0216": "Atende ao CI-1 pela regra da interseção: o resumo descreve agentes de IA, com interface em linguagem natural, que operam microsserviços analíticos via MCP para monitorar e analisar uma infraestrutura de IA. O estudo foi incluído sem o texto completo, e o resumo não cita um LLM de forma explícita.",
    "E0223": "Atende ao CI-1: o resumo propõe usar LLMs (geração de roteiros Ansible por \\textit{prompts} \\textit{zero-shot} e \\textit{few-shot}) para autorremediar anomalias em arquiteturas de microsserviços. É uma proposta de tese, ainda sem resultados.",
    "E0444": "Atende ao CI-1: o resumo descreve um \\textit{pipeline} que orquestra análises de garantia de qualidade sobre uma topologia de microsserviços, incluindo a geração de testes por IA (AITest). O estudo foi incluído sem o texto completo, e o resumo não detalha o papel do LLM.",
}


def _opus():
    out = {}
    for pad in ("label_opus.json", "label_amostra_[123].json", "label_l206_*.json", "label_dopus_*.json"):
        out.update(_rotulos(pad))
    return out


def capitulo_justificativas():
    corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
    haiku_tri, haiku_duv, opus = _rotulos("label_[0-9].json"), _rotulos("label_d[0-9].json"), _opus()
    itens = sorted((r for r in corpus.values() if (r["d"] == "I" or r.get("excl_acesso")) and r.get("origem") != "snowballing" and (r.get("d_triagem") == "D" or r.get("d_antes_reav") == "E")), key=lambda r: r["id"])
    linhas, cont = [], {"duvida": 0, "autor": 0}
    for r in itens:
        i = r["id"]
        if r.get("r_antes_acesso", r["r_"]) == "DECISAO-AUTOR":
            cont["autor"] += 1
            origem = "decisão sem texto completo"
            j = INCLUSAO_AUTOR.get(i, "Atende ao CI-1; o estudo foi incluído por decisão tomada sem o texto completo.")
        else:
            cont["duvida"] += 1
            origem = "dúvida"
            j = "Atende ao CI-1, com LLM e microsserviços como partes substantivas. Evidência no resumo: " + esc(r["n"].split(" | ")[0], False).rstrip(".") + "."
        h = haiku_duv.get(i) if r.get("d_triagem") == "D" else haiku_tri.get(i)
        outras = origem + "; Haiku: " + (NOMES[h["d"]] if h else "n" + BS + "~ao rodada") + ("; Opus: " + NOMES[opus[i]["d"]] if i in opus else "") + ("; exclu" + BS + "'ido depois por texto completo n" + BS + "~ao obtido (CE-2)" if r.get("excl_acesso") else "")
        linhas.append("%s & %s (%s). %s & %s & %s " % (i, _autor(r.get("authors", "[]")), r["year"], esc(r["title"], False).rstrip("."), j, outras) + BS * 2 + " " + BS + "hline")
    cab = BS + "textbf{Id.} & " + BS + "textbf{Estudo} & " + BS + "textbf{Justificativa da inclusão (CI-1)} & " + BS + "textbf{Origem e outras IAs} " + BS * 2 + " " + BS + "hline"
    t = [BS + "chapter{Justificativa das inclusões decididas em casos de dúvida}", BS + "label{ap_justificativas}", "",
         "A Tabela " + BS + "ref{tab_ap_justificativas} justifica, um a um, os estudos incluídos que a triagem inicial deixou em dúvida: %d foram incluídos na segunda leitura e %d foram decididos sem o texto completo (E0216, E0223 e E0444). Todos satisfazem o critério de inclusão CI-1, e a justificativa indica o que o resumo mostra. Quando o Opus discordou, mas a primeira classificação e o Haiku incluíram o estudo, a inclusão foi mantida pela maioria dos modelos. A última coluna informa a origem da inclusão e o que os outros dois modelos (Haiku e Opus) decidiram, quando fizeram a leitura (Seção " % (cont["duvida"], cont["autor"]) + BS + "ref{sec_segunda_ia}). Dos %d estudos da tabela, %d foram exclu" % (len(itens), sum(1 for r in itens if r.get("excl_acesso"))) + BS + "'idos depois, porque o texto completo n" + BS + "~ao p" + BS + "^ode ser obtido (Ap" + BS + "^endice " + BS + "ref{ap_excl_acesso}).", "",
         "% PENDENTE: conferir as justificativas dos tres casos decididos sem texto completo (E0216, E0223, E0444), escritas em Busca/scripts/apendices_just.py (INCLUSAO_AUTOR).",
         BS + "begin{footnotesize}", BS + "begin{longtable}{|p{1.0cm}|p{4.6cm}|p{5.0cm}|p{3.0cm}|}",
         BS + "caption{Inclusões decididas em casos de dúvida" + BS + "label{tab_ap_justificativas}} " + BS * 2 + " " + BS + "hline",
         cab, BS + "endfirsthead", BS + "hline", cab, BS + "endhead"]
    return "\n".join(t + linhas + [BS + "end{longtable}", BS + "end{footnotesize}", ""])


def capitulo_exclusoes():
    corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
    op206 = json.load(open(os.path.join(S, "segunda_ia", "opus_206.json"), encoding="utf-8"))
    op43 = {x["id"]: x for x in json.load(open(os.path.join(S, "segunda_ia", "label_opus.json"), encoding="utf-8"))}
    ids = sorted(i for i, r in corpus.items() if r["d"] == "E" and "planilha 10" in r.get("n", ""))
    linhas, cont = [], {"CE-5": 0, "CE-4": 0, "CE-2": 0}
    for i in ids:
        r = corpus[i]
        crit = r["r_"]
        cont[crit] = cont.get(crit, 0) + 1
        if i in EVIDENCIA:
            ev = EVIDENCIA[i]
        elif r.get("reav") == "incluir":
            ev = op206[i]["n"]
        elif i in op43 and op43[i]["d"] == "E":
            ev = op43[i]["n"]
        else:
            ev = op206[i]["n"] if i in op206 else r["n"].split(" | ")[0]
        ev = esc(ev, False).rstrip(".")
        if crit == "CE-5":
            j = "Exclusão por CE-5. Evidência no resumo: " + ev + ". Os microsserviços aparecem como arquitetura de implantação ou como contexto, e não como objeto do estudo, e por isso a interseção com o LLM é apenas tangencial."
        elif crit == "CE-4":
            j = "Exclusão por CE-4. Evidência no resumo: " + ev + ". O resumo não mostra um LLM ou IA generativa como componente central."
        else:
            j = "Exclusão por CE-2. Evidência no resumo: " + ev + ". O texto completo não pôde ser acessado para confirmar a interseção."
        linhas.append("%s & %s (%s). %s & %s & %s " % (i, _autor(r.get("authors", "[]")), r["year"], esc(r["title"], False).rstrip("."), crit, j) + BS * 2 + " " + BS + "hline")
    cab = BS + "textbf{Id.} & " + BS + "textbf{Estudo} & " + BS + "textbf{Critério} & " + BS + "textbf{Justificativa da exclusão} " + BS * 2 + " " + BS + "hline"
    t = [BS + "chapter{Justificativa das exclusões decididas na conferência}", BS + "label{ap_exclusoes}", "",
         "A Tabela " + BS + "ref{tab_ap_exclusoes} justifica as %d exclusões decididas na conferência das divergências entre os modelos (Seção " % len(ids) + BS + "ref{sec_segunda_ia}): %d por CE-5, %d por CE-4 e %d por CE-2. São os estudos que o terceiro modelo propôs incluir e que foram excluídos, os que ele pediu para ler no texto completo, os que ele propôs excluir e os casos decididos sem texto completo e depois revistos. Cada justificativa indica o critério e o que o resumo mostra.  " % (cont.get("CE-5", 0), cont.get("CE-4", 0), cont.get("CE-2", 0)), "",
         "% PENDENTE: conferir estas justificativas, escritas a partir do criterio indicado na planilha 10 e das notas dos modelos.",
         BS + "begin{footnotesize}", BS + "begin{longtable}{|p{1.0cm}|p{4.2cm}|p{1.2cm}|p{7.2cm}|}",
         BS + "caption{Exclusões decididas na conferência" + BS + "label{tab_ap_exclusoes}} " + BS * 2 + " " + BS + "hline",
         cab, BS + "endfirsthead", BS + "hline", cab, BS + "endhead"]
    return "\n".join(t + linhas + [BS + "end{longtable}", BS + "end{footnotesize}", ""])


def capitulo_exclusoes_texto():
    """Apendice G: exclusoes decididas na leitura do texto completo (justificativas_texto_completo.json)."""
    corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
    J = json.load(open(os.path.join(S, "justificativas_texto_completo.json"), encoding="utf-8"))
    linhas = []
    for i in sorted(J):
        r = corpus[i]
        j = "Exclusão por %s. Evidência no texto completo: %s" % (J[i]["criterio"], esc(J[i]["evidencia"], False))
        linhas.append("%s & %s (%s). %s & %s & %s " % (i, _autor(r.get("authors", "[]")), r["year"], esc(r["title"], False).rstrip("."), J[i]["criterio"], j) + BS * 2 + " " + BS + "hline")
    cab = BS + "textbf{Id.} & " + BS + "textbf{Estudo} & " + BS + "textbf{Critério} & " + BS + "textbf{Justificativa da exclusão} " + BS * 2 + " " + BS + "hline"
    t = [BS + "chapter{Justificativa das exclusões decididas na leitura do texto completo}", BS + "label{ap_exclusoes_texto}", "",
         "A Tabela " + BS + "ref{tab_ap_exclusoes_texto} justifica as %d exclusões decididas depois da leitura dos textos completos (Seção " % len(J) + BS + "ref{sec_extracao_dados}). A leitura foi feita com o apoio de um modelo de linguagem (Apêndice " + BS + "ref{ap_prompts}), e a decisão de excluir foi tomada com base nos critérios do protocolo. O CI-2 exige artigo publicado em veículo revisado por pares.", "",
         BS + "begin{footnotesize}", BS + "begin{longtable}{|p{1.0cm}|p{4.2cm}|p{1.2cm}|p{7.2cm}|}",
         BS + "caption{Exclusões decididas na leitura do texto completo" + BS + "label{tab_ap_exclusoes_texto}} " + BS * 2 + " " + BS + "hline",
         cab, BS + "endfirsthead", BS + "hline", cab, BS + "endhead"]
    return "\n".join(t + linhas + [BS + "end{longtable}", BS + "end{footnotesize}", ""])


def capitulo_exclusoes_acesso():
    """Apendice: estudos que cumpriam os criterios pelo resumo, mas foram excluidos por texto completo nao obtido (CE-2, estrategia A)."""
    import collections
    pref = {"10.1109": "IEEE", "10.1145": "ACM", "10.1007": "Springer", "10.1016": "Elsevier", "10.23919": "IEEE/IFIP", "10.1002": "Wiley", "10.1117": "SPIE"}
    corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
    ex = sorted((r for r in corpus if r.get("excl_acesso")), key=lambda r: r["id"])
    ed = collections.Counter(pref.get((r.get("doi") or "").split("/")[0], "outras") if r.get("doi") else "sem DOI" for r in ex)
    resumo_ed = ", ".join("%d da %s" % (n, k) if k in pref.values() else "%d %s" % (n, k) for k, n in ed.most_common())
    linhas = []
    for r in ex:
        v = esc((r.get("venue") or "").rstrip(" ."), False)
        linhas.append("%s & %s (%s). %s & %s " % (r["id"], _autor(r.get("authors", "[]")), r["year"], esc(r["title"], False).rstrip("."), v) + BS * 2 + " " + BS + "hline")
    cab = BS + "textbf{Id.} & " + BS + "textbf{Estudo} & " + BS + "textbf{Ve" + BS + "'iculo} " + BS * 2 + " " + BS + "hline"
    t = [BS + "chapter{Estudos exclu" + BS + "'idos por texto completo n" + BS + "~ao obtido}", BS + "label{ap_excl_acesso}", "",
         "A Tabela " + BS + "ref{tab_ap_excl_acesso} lista os %d estudos que cumpriam os crit" % len(ex) + BS + "'erios pelo t" + BS + "'itulo e pelo resumo, mas cujo texto completo n" + BS + "~ao p" + BS + "^ode ser obtido para leitura. Esses estudos foram exclu" + BS + "'idos pelo CE-2 (Se" + BS + "c{c}" + BS + "~ao " + BS + "ref{sec_extracao_dados}). Por editora, s" + BS + "~ao " + resumo_ed + ". Os %d estudos mantidos s" % (len(corpus) and sum(1 for r in corpus if r.get("d") == "I")) + BS + "~ao os listados no Ap" + BS + "^endice " + BS + "ref{ap_estudos}.", "",
         BS + "begin{footnotesize}", BS + "begin{longtable}{|p{1.2cm}|p{9.0cm}|p{4.4cm}|}",
         BS + "caption{Estudos exclu" + BS + "'idos por texto completo n" + BS + "~ao obtido" + BS + "label{tab_ap_excl_acesso}} " + BS * 2 + " " + BS + "hline",
         cab, BS + "endfirsthead", BS + "hline", cab, BS + "endhead"]
    return "\n".join(t + linhas + [BS + "end{longtable}", BS + "end{footnotesize}", ""])
