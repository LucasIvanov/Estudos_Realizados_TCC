#!/usr/bin/env python3
"""Gera Pos_Textual/Apendices.tex: A (formulario de extracao) e B (lista dos estudos incluidos); as strings ficam no corpo do texto (Secao 3.4.2).
As strings sao lidas de Busca/INSTRUCOES_EXPORTACAO.md (IEEE e ACM) e de Conteudo/03_Metodologia.tex (Scopus),
para que o apendice fique identico ao protocolo."""
import json, os, re, ast

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
BS = chr(92)
corpus = {r["id"]: r for r in json.load(open(os.path.join(SAIDA, "corpus_unificado.json"), encoding="utf-8"))}
rot = {r["id"]: r["d"] for r in json.load(open(os.path.join(SAIDA, "corpus_rotulado.json"), encoding="utf-8"))}
final = [e for e in json.load(open(os.path.join(SAIDA, "extracao", "estudos_extraidos.json"), encoding="utf-8")) if rot[e["id"]] == "I"]
# E0063 (repeticao, CE-6) nao entra; os demais sao os incluidos
md = open(os.path.join(RAIZ, "Busca", "INSTRUCOES_EXPORTACAO.md"), encoding="utf-8").read()
blocos = re.findall(r"```\n(.*?)```", md, re.S)
ieee = next(b for b in blocos if "All Metadata" in b).strip()
acm = next(b for b in blocos if "Title:(" in b).strip()
met = open(os.path.join(RAIZ, "Conteudo", "03_Metodologia.tex"), encoding="utf-8").read()
scopus = re.search(r"TITLE-ABS-KEY \(.*?(?=" + re.escape(BS + "end{verbatim}") + ")", met, re.S).group(0).strip()


def reflow(txt, largura=78):
    """Quebra linhas longas das strings (bloco verbatim nao quebra sozinho) nos ' OR ', com recuo de 2 espacos."""
    out = []
    for ln in txt.splitlines():
        while len(ln) > largura and " OR " in ln[:largura]:
            corte = ln.rfind(" OR ", 0, largura)
            out.append(ln[:corte])
            ln = "  " + ln[corte + 1:]
        out.append(ln)
    return "\n".join(out)


ieee, acm, scopus = reflow(ieee), reflow(acm), reflow(scopus)

TRANSLIT = {"ă": "a", "ş": "s", "ț": "t", "’": "'", "–": "--"}


def esc(s):
    for a, b in TRANSLIT.items():
        s = s.replace(a, b)
    for a in ("&", "%", "_", "#", "$"):
        s = s.replace(a, BS + a)
    return s.replace("~", BS + "textasciitilde{}").replace("^", BS + "textasciicircum{}")


def autores(v):
    if isinstance(v, str):
        try:
            v = ast.literal_eval(v)
        except Exception:
            v = [v]
    v = [a.strip() for a in v if isinstance(a, str) and a.strip()]
    if not v:
        return "Autoria n" + BS + "~ao informada"
    primeiro = v[0].split(",")[0] if "," in v[0] else v[0].split()[-1]
    primeiro = {"Henrique Sachete Garcia": "Garcia", "蔡宛蓉": "Cai"}.get(primeiro, primeiro)  # o pdfLaTeX nao aceita ideogramas: nome romanizado (pinyin)  # a base trouxe o nome invertido (Pedro Henrique Sachete Garcia)
    return esc(primeiro) + (" et al." if len(v) > 1 else "")


linhas = []
ROT = {"Scopus": "Scopus", "IEEE Xplore": "IEEE", "ACM DL (via OpenAlex)": "ACM", "Snowballing (OpenAlex)": "Snowballing"}


def base(r):
    v = r.get("bases") or r.get("base") or []
    if isinstance(v, str):
        v = [x.strip() for x in re.split(r"[;,]", v) if x.strip()]
    return esc(", ".join(ROT.get(x, x) for x in v)) or "---"


for e in sorted(final, key=lambda x: x["id"]):
    r = corpus[e["id"]]
    linhas.append("%s & %s & %s & %s & %s & %s \\\\ \\hline" % (
        e["id"], autores(r.get("authors")), r["year"], esc(r["title"]).rstrip("."), BS + "textit{" + esc((r.get("venue") or "").rstrip(" .")) + "}", base(r)))

dupla = BS * 2
tex = r"""% Gerado por Busca/scripts/gerar_apendices.py. Nao editar a mao.
\begin{apendicesenv}

\partapendices

\chapter{Formulário de extração}
\label{ap_formulario}

A Tabela \ref{tab_ap_formulario} apresenta os campos extraídos de cada estudo incluído e os valores admitidos.

\begin{table}[htbp]
\centering
\caption{Campos do formulário de extração}
\label{tab_ap_formulario}
\footnotesize
\begin{tabular}{|p{3.2cm}|p{3.0cm}|p{7.9cm}|}
\hline
\textbf{Campo} & \textbf{Questão} & \textbf{Valores} \\ \hline
Identificação & --- & Título, autores, ano, veículo, tipo de publicação, DOI e base de origem \\ \hline
Tipo de pesquisa & QP2 & Proposta de solução; validação; avaliação; visão ou opinião; relato de experiência \\ \hline
Fase do ciclo de vida & QP3 & Design e decomposição; desenvolvimento e testes; orquestração e implantação; monitoramento e autoadaptação \\ \hline
Tarefa & QP3 & Análise de causa-raiz; arquitetura para servir LLMs; decomposição e migração; projeto de arquitetura; autorremediação; \textit{autoscaling}; infraestrutura como código; testes; segurança; geração de código; anomalias em logs; operação conversacional; APIs; outra \\ \hline
Abordagem de integração & QP4 & Engenharia de \textit{prompts}; RAG; sistemas multiagente; ajuste fino; não informada (um estudo pode ter mais de uma) \\ \hline
Modelo & QP4 & Nome, tamanho ou versão e acesso (proprietário por API, aberto ou local, ambos ou não informado) \\ \hline
Ferramentas e arcabouços & QP4 & Texto livre, a partir do texto completo \\ \hline
Avaliação & QP2 e QP4 & Experimento quantitativo; estudo de caso; prova de conceito; sem avaliação; não informada \\ \hline
Desafios & QP5 & Confiabilidade e alucinação; desempenho e latência; privacidade e segurança; custo e recursos; outro (com página e trecho nos estudos lidos na íntegra) \\ \hline
\end{tabular}

\vspace{0.2cm}
{\footnotesize Fonte: Elaboração própria (2026).}
\end{table}

\chapter{Estudos incluídos}
\label{ap_estudos}

A Tabela \ref{tab_ap_estudos} lista os \nIncluidos estudos incluídos, com o identificador usado neste trabalho (``E'' seguido de quatro dígitos), o primeiro autor, o ano, o título, o veículo e a base em que o estudo foi encontrado (Scopus, IEEE Xplore, ACM Digital Library ou \textit{snowballing}). Os estudos citados no texto constam também nas referências.

{\scriptsize
\begin{longtable}{|p{0.95cm}|p{1.7cm}|p{0.8cm}|p{4.8cm}|p{3.2cm}|p{1.7cm}|}
\caption{Estudos incluídos no mapeamento\label{tab_ap_estudos}} \\ \hline
\textbf{Id.} & \textbf{Primeiro autor} & \textbf{Ano} & \textbf{Título} & \textbf{Veículo} & \textbf{Base} \\ \hline
\endfirsthead
\hline
\textbf{Id.} & \textbf{Primeiro autor} & \textbf{Ano} & \textbf{Título} & \textbf{Veículo} & \textbf{Base} \\ \hline
\endhead
""" + "\n".join(linhas) + r"""
\end{longtable}
}

\end{apendicesenv}
"""
import sys
sys.path.insert(0, os.path.dirname(__file__))
import apendices_ia, apendices_just
tex = tex.replace(BS + "end{apendicesenv}", "\n" + apendices_ia.capitulo_prompts() + "\n\n" + apendices_just.capitulo_justificativas() + "\n\n" + apendices_just.capitulo_exclusoes() + "\n\n" + apendices_just.capitulo_exclusoes_texto() + "\n\n" + apendices_just.capitulo_exclusoes_acesso() + "\n\n" + apendices_ia.capitulo_codigo() + "\n" + BS + "end{apendicesenv}")
open(os.path.join(RAIZ, "Pos_Textual", "Apendices.tex"), "w", encoding="utf-8").write(tex)
print("apendices gerados | estudos:", len(linhas))
