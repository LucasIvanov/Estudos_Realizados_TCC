"""Capitulos de apendice sobre o uso de IA: D (prompts na integra) e E (justificativa das inclusoes vindas de duvida).
Usado por gerar_apendices.py. Le Busca/prompts/registro_prompts.json e, se existirem, os rotulos da segunda IA."""
import ast, json, os, re

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
BS = chr(92)


def esc(s, quebras=True):
    s = s.replace(BS, "\x00")
    for a in ("&", "%", "_", "#", "$", "{", "}"):
        s = s.replace(a, BS + a)
    s = s.replace("~", BS + "textasciitilde{}").replace("^", BS + "textasciicircum{}").replace("<", BS + "textless{}").replace(">", BS + "textgreater{}").replace("|", BS + "textbar{}")
    s = s.replace("\x00", BS + "textbackslash{}")
    for a, b in (("\u2010", "-"), ("\u2011", "-"), ("\u2019", "'"), ("\u2013", "\x03"), ("\u2192", BS + "ensuremath{" + BS + "rightarrow}"), ("\u2264", BS + "ensuremath{" + BS + "leq}")):
        s = s.replace(a, b)
    s = s.replace("--", "-{}-").replace("`", BS + "textasciigrave{}").replace("\x03", "--")
    s = s.replace('âncora: "trecho literal de até 12 palavras do original" "', 'âncora: \x01trecho literal de até 12 palavras do original\x02"')
    s = re.sub(r'"([^"]*)"', r"``\1''", s)
    s = s.replace("\x01", BS + "textquoteleft{}").replace("\x02", BS + "textquoteright{}")
    if quebras:
        s = s.replace("/", "/" + BS + "allowbreak{}").replace(BS + "_", BS + "_" + BS + "allowbreak{}").replace(BS + "textbackslash{}", BS + "textbackslash{}" + BS + "allowbreak{}")
    return s


def capitulo_prompts():
    reg = json.load(open(os.path.join(RAIZ, "Busca", "prompts", "registro_prompts.json"), encoding="utf-8"))
    t = [BS + "chapter{Prompts utilizados com os modelos de linguagem}", BS + "label{ap_prompts}", "",
         "Este apêndice reproduz, na íntegra, os \\textit{prompts} enviados aos modelos de linguagem em cada etapa do trabalho. Os textos foram copiados dos arquivos de registro da ferramenta utilizada (Claude Code, da Anthropic). Quando o mesmo texto foi usado em vários lotes, com outro arquivo de entrada, o \\textit{prompt} é apresentado uma vez e os lotes são indicados. Os caminhos de arquivo são os do computador usado no trabalho. O arquivo \\texttt{registro\\_prompts.json} traz o mesmo conteúdo em formato legível por programas. Os dados, as saídas dos modelos em cada etapa e os \\textit{scripts} estão disponíveis em \\url{https://github.com/LucasIvanov/Estudos_Realizados_TCC}, sem os PDFs dos estudos.", "",
         "Em todas as etapas, o modelo recebeu os critérios do protocolo, que foram definidos previamente e sobre os quais ele não decidiu. Os critérios e a regra de desempate foram definidos em conjunto com o orientador, e os resultados foram interpretados e a decisão final foi tomada fora do modelo. As etapas P11 a P14 foram feitas com modelos diferentes do das demais, como classificações independentes (Seção " + BS + "ref{sec_segunda_ia}).", ""]
    for r in reg:
        t.append(BS + "section*{" + r["id"] + ": " + esc(r["etapa"].replace("obtidos pelo autor", "obtidos manualmente").replace("PDFs do autor", "PDFs obtidos manualmente"), False) + "}")
        t.append(BS + "textbf{Executor:} " + esc(r["executor"], False) + ". " + BS + "textbf{Uso:} " + esc(r["lotes"], False) + ".")
        t.append("")
        t.append(BS + "begin{small}" + BS + "begin{quote}" + BS + "raggedright" + BS + "sloppy")
        for ln in r["texto"].splitlines():
            if ln.strip():
                t.append(BS + "noindent " + esc(ln.strip()) + BS + "par" + BS + "smallskip")
        t.append(BS + "end{quote}" + BS + "end{small}")
        t.append("")
    return "\n".join(t)


# o pdfLaTeX (inputenc) nao aceita ideogramas: nomes em escrita chinesa saem romanizados (pinyin)
TRANSLIT = {"蔡宛蓉": "Cai, Wanrong"}


def _autor(v):
    try:
        v = ast.literal_eval(v) if isinstance(v, str) else v
    except Exception:
        v = [str(v)]
    v = [a.strip() for a in v if isinstance(a, str) and a.strip()]
    if not v:
        return "Autoria n" + BS + "~ao informada"
    v[0] = TRANSLIT.get(v[0], v[0])
    return esc(v[0].split(",")[0] if "," in v[0] else v[0].split()[-1], False) + (" et al." if len(v) > 1 else "")


PROVISORIO = {
    "E0216": "Decisão sem texto completo. O resumo descreve agentes conversacionais que operam microsserviços analíticos via MCP, mas não cita LLM.",
    "E0223": "Decisão sem texto completo. O resumo propõe usar LLMs na autorremediação de anomalias em microsserviços, mas é uma proposta de tese, sem resultados.",
    "E0262": "Decisão sem texto completo. O resumo descreve agentes de IA que migram monólitos Java para microsserviços, mas não informa se usam LLM.",
    "E0556": "Decisão sem texto completo. O resumo descreve um microsserviço que categoriza requisições a um assistente de IA, sem informar se usa LLM.",
    "E0444": "Decisão sem texto completo. O resumo descreve um pipeline sem código que orquestra análises de garantia de microsserviços, incluindo geração de testes (AITest), sem deixar claro o papel do LLM.",
}


def _justificativas_antigo():
    corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
    seg = {}
    for k in (1, 2):
        p = os.path.join(S, "segunda_ia", "label_d%d.json" % k)
        if os.path.exists(p):
            seg.update({x["id"]: x for x in json.load(open(p, encoding="utf-8"))})
    opus = {}
    po = os.path.join(S, "segunda_ia", "label_opus.json")
    if os.path.exists(po):
        opus = {x["id"]: x["d"] for x in json.load(open(po, encoding="utf-8"))}
    nomes = {"I": "incluir", "E": "excluir", "T": "texto completo"}
    just_p = os.path.join(S, "justificativas_autor.json")
    just_autor = json.load(open(just_p, encoding="utf-8")) if os.path.exists(just_p) else {}
    itens = sorted((r for r in corpus.values() if r.get("d_triagem") == "D" and r["d"] == "I"), key=lambda r: r["id"])
    linhas = []
    for r in itens:
        if r["r_"] == "DECISAO-AUTOR":
            j = just_autor.get(r["id"]) or PROVISORIO.get(r["id"], "Decisão sem texto completo.")
            seg_txt = "decisão sem texto completo"
        else:
            j = esc(r["n"], False)
            s = seg.get(r["id"])
            seg_txt = {"I": "incluir", "E": "excluir", "T": "texto completo"}[s["d"]] if s else "n" + BS + "~ao rodada"
            j = j.rstrip(".") + "."
        if r["r_"] == "DECISAO-AUTOR" and r["id"] in just_autor:
            j = esc(just_autor[r["id"]], False)
        elif r["r_"] == "DECISAO-AUTOR":
            j = esc(j, False)
        if r["id"] in opus:
            seg_txt = seg_txt + "; Opus: " + nomes[opus[r["id"]]]
        linhas.append("%s & %s (%s). %s & %s & %s " % (r["id"], _autor(r.get("authors", "[]")), r["year"], esc(r["title"], False).rstrip("."), j, seg_txt) + BS * 2 + " " + BS + "hline")
    t = [BS + "chapter{Justificativa das inclusões decididas em casos de dúvida}", BS + "label{ap_justificativas}", "",
         "A Tabela " + BS + "ref{tab_ap_justificativas} registra, para cada estudo que a triagem inicial deixou em dúvida e que foi incluído, a justificativa da inclusão e o resultado da classificação independente por outros modelos de linguagem (Seção " + BS + "ref{sec_segunda_ia}). A justificativa dos casos decididos sem texto completo (E0216, E0223, E0262 e E0556) não é do modelo.", "",
         "% PENDENTE: escrever, em Busca/exportacoes/saida/justificativas_autor.json, a justificativa de cada um dos quatro casos (E0216, E0223, E0262, E0556), com a razão da decisão de incluir; hoje consta um texto provisório.",
         BS + "begin{footnotesize}", BS + "begin{longtable}{|p{1.1cm}|p{5.7cm}|p{5.2cm}|p{2.9cm}|}",
         BS + "caption{Inclusões decididas em casos de dúvida" + BS + "label{tab_ap_justificativas}} " + BS * 2 + " " + BS + "hline",
         BS + "textbf{Id.} & " + BS + "textbf{Estudo} & " + BS + "textbf{Justificativa da inclusão} & " + BS + "textbf{Outras IAs} " + BS * 2 + " " + BS + "hline", BS + "endfirsthead",
         BS + "hline", BS + "textbf{Id.} & " + BS + "textbf{Estudo} & " + BS + "textbf{Justificativa da inclusão} & " + BS + "textbf{Outras IAs} " + BS * 2 + " " + BS + "hline", BS + "endhead"]
    t += linhas
    t += [BS + "end{longtable}", BS + "end{footnotesize}", ""]
    return "\n".join(t)


def _rotulos(padrao):
    import glob
    out = {}
    for p in sorted(glob.glob(os.path.join(S, "segunda_ia", padrao))):
        out.update({x["id"]: x for x in json.load(open(p, encoding="utf-8"))})
    return out


def capitulo_justificativas():
    """Inclusoes vindas de duvida (segunda leitura), de decisao do autor ou da reavaliacao pelo terceiro modelo, com a justificativa de cada uma."""
    corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
    haiku_tri, haiku_duv = _rotulos("label_[0-9].json"), _rotulos("label_d[0-9].json")
    opus = {}
    for pad in ("label_opus.json", "label_amostra_[123].json", "label_l206_*.json", "label_dopus_*.json"):
        opus.update(_rotulos(pad))
    nomes = {"I": "incluir", "E": "excluir", "T": "texto completo"}
    just_p = os.path.join(S, "justificativas_autor.json")
    just_autor = json.load(open(just_p, encoding="utf-8")) if os.path.exists(just_p) else {}
    itens = sorted((r for r in corpus.values() if r["d"] == "I" and r.get("origem") != "snowballing" and (r.get("d_triagem") == "D" or r.get("reav") == "incluir")), key=lambda r: r["id"])
    linhas, cont = [], {"duvida": 0, "autor": 0, "reavaliacao": 0}
    for r in itens:
        i = r["id"]
        if r["r_"] == "DECISAO-AUTOR":
            origem, cont["autor"] = "decisão sem texto completo", cont["autor"] + 1
            j = esc(PROVISORIO.get(i, "Decisão sem texto completo."), False) + (" Critério indicado: " + esc(just_autor[i], False) + "." if just_autor.get(i) else "")
        elif r.get("reav") == "incluir":
            origem, cont["reavaliacao"] = "reavaliação", cont["reavaliacao"] + 1
            j = esc(opus[i]["n"], False).rstrip(".") + "."
        else:
            origem, cont["duvida"] = "dúvida", cont["duvida"] + 1
            j = esc(r["n"], False).rstrip(".") + "."
        h = haiku_duv.get(i) if r.get("d_triagem") == "D" else haiku_tri.get(i)
        outras = origem + "; Haiku: " + (nomes[h["d"]] if h else "n" + BS + "~ao rodada") + ("; Opus: " + nomes[opus[i]["d"]] if i in opus else "")
        linhas.append("%s & %s (%s). %s & %s & %s " % (i, _autor(r.get("authors", "[]")), r["year"], esc(r["title"], False).rstrip("."), j, outras) + BS * 2 + " " + BS + "hline")
    cab = BS + "textbf{Id.} & " + BS + "textbf{Estudo} & " + BS + "textbf{Justificativa da inclusão} & " + BS + "textbf{Origem e outras IAs} " + BS * 2 + " " + BS + "hline"
    t = [BS + "chapter{Justificativa das inclusões vindas de dúvida e da reavaliação}", BS + "label{ap_justificativas}", "",
         "A Tabela " + BS + "ref{tab_ap_justificativas} registra, para cada estudo incluído que não passou direto pela triagem inicial, a justificativa da inclusão. São %d estudos que a triagem deixou em dúvida e a segunda leitura incluiu e %d decididos sem texto completo (E0216, E0223 e E0444). A coluna da direita mostra a origem da inclusão e a decisão dos outros modelos (Haiku e Opus) quando houve (Seção " % (cont["duvida"], cont["autor"]) + BS + "ref{sec_segunda_ia}). Nos casos decididos sem texto completo, o critério não foi indicado pelo modelo.", "",
         "% PENDENTE: escrever, em Busca/exportacoes/saida/justificativas_autor.json, a justificativa, em frase, de cada um dos casos (E0216, E0223, E0444), com a razão da decisão de incluir; hoje constam o critério indicado na planilha 10 e uma descrição provisória do resumo.",
         BS + "begin{footnotesize}", BS + "begin{longtable}{|p{1.1cm}|p{5.2cm}|p{5.0cm}|p{3.3cm}|}",
         BS + "caption{Inclusões vindas de dúvida, de decisão sem texto completo e da reavaliação" + BS + "label{tab_ap_justificativas}} " + BS * 2 + " " + BS + "hline",
         cab, BS + "endfirsthead", BS + "hline", cab, BS + "endhead"]
    t += linhas
    t += [BS + "end{longtable}", BS + "end{footnotesize}", ""]
    return "\n".join(t)


def capitulo_codigo():
    """Apendice: codigo do script que confere as ancoras da leitura dos textos completos (le Busca/scripts/verificar_texto_completo.py).
    Usa o ambiente codigo do modelo da Unioeste (Codigo N, com lista de codigos), em duas partes para caber em uma pagina cada."""
    codigo = open(os.path.join(RAIZ, "Busca", "scripts", "verificar_texto_completo.py"), encoding="utf-8").read()
    codigo = "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in codigo).rstrip()
    corte = codigo.index("tot_ruim = 0")
    partes = [codigo[:corte].rstrip(), codigo[corte:]]

    def bloco(txt, titulo, rotulo):
        return [BS + "begin{codigo}[!htbp]", BS + "caption{" + titulo + "}", BS + "label{" + rotulo + "}",
                BS + "begin{lstlisting}[language=Python, basicstyle=" + BS + "ttfamily" + BS + "scriptsize]", txt, BS + "end{lstlisting}",
                BS + "legend{Fonte: Elabora" + BS + "c{c}" + BS + "~ao pr" + BS + "'opria (2026).}", BS + "end{codigo}", ""]

    t = [BS + "chapter{C" + BS + "'odigo de confer" + BS + "^encia dos trechos citados}", BS + "label{ap_codigo}", "",
         "A leitura dos textos completos pelo modelo de linguagem (Se" + BS + "c{c}" + BS + "~ao " + BS + "ref{sec_extracao_dados}) registra, para cada desafio ou limita" + BS + "c{c}" + BS + "~ao, a p" + BS + "'agina e um trecho literal do texto. O " + BS + "textit{script} em Python dos C" + BS + "'odigos " + BS + "ref{cod_verif_funcoes} e " + BS + "ref{cod_verif_laco} confere tr" + BS + "^es coisas em cada lote: se todos os estudos do lote est" + BS + "~ao no arquivo de resultado, se os campos obrigat" + BS + "'orios est" + BS + "~ao preenchidos e t" + BS + "^em categoria v" + BS + "'alida, e se cada trecho existe no texto extra" + BS + "'ido do PDF, na p" + BS + "'agina indicada, sem contar espa" + BS + "c{c}os, hifeniza" + BS + "c{c}" + BS + "~ao nem mai" + BS + "'usculas. Ele n" + BS + "~ao avalia se o desafio foi interpretado corretamente, s" + BS + "'o se o trecho citado existe. O " + BS + "textit{script} foi escrito com o apoio do Claude Code e executado depois de cada lote. Os caracteres n" + BS + "~ao ASCII aparecem como sequ" + BS + "^encias " + BS + "texttt{" + BS + "textbackslash{}u}.", ""]
    t += bloco(partes[0], "Leitura e normaliza" + BS + "c{c}" + BS + "~ao dos textos", "cod_verif_funcoes")
    t += bloco(partes[1], "Verifica" + BS + "c{c}" + BS + "~ao dos lotes e dos trechos citados", "cod_verif_laco")
    return "\n".join(t)
