p="Busca/scripts/gerar_numeros_tex.py"
s=open(p,encoding="utf-8").read()
BS=chr(92)
a='''for k, v in M.items():
    # percentuais (prefixo p) são sempre seguidos de \%, então não levam \xspace (evita "73,5 %")
    linhas.append("\\newcommand{\\%s}{%s%s}" % (k, v, "" if k.startswith("p") else "\\xspace"))'''
assert a in s, "loop"
b='''def _ptbr(k, v):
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
        linhas.append("\\newcommand{\\%sEn}{%s\\xspace}" % (k, "{:,}".format(v)))'''
s=s.replace(a,b,1)
# tabelas completas
a='''def tabela(nome, c, rotulos, cab1, ordem=None, base=None):
    itens = [(k, c[k]) for k in (ordem or [k for k, _ in c.most_common()]) if k in c]
    corpo = ["%s & %d & %s \\\\ \\hline" % (rotulos.get(k, k), n, pct(n, base)) for k, n in itens]
    open(os.path.join(TAB, nome + ".tex"), "w", encoding="utf-8").write("\n".join(corpo) + "\n")'''
assert a in s, "tabela"
b='''TAB_META = {  # nome: (rotulo, legenda, cabecalho da 1a coluna)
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
    if nome in TAB_META:  # ambiente completo (evita a linha vazia que o \\input dentro do tabular deixava no fim)
        rot, leg, col = TAB_META[nome]
        env = ["\\begin{table}[htbp]", "\\centering", "\\caption{%s}" % leg, "\\label{%s}" % rot, "\\small", "\\begin{tabular}{|l|c|c|}", "\\hline",
               "\\textbf{%s} & \\textbf{Estudos} & \\textbf{\\%%} \\\\ \\hline" % col] + corpo + ["\\end{tabular}", "",
               "\\vspace{0.2cm}", "{\\footnotesize Fonte: elaborado pelo autor (2026), a partir dos resumos.}", "\\end{table}"]
        open(os.path.join(TAB, nome + "_tab.tex"), "w", encoding="utf-8").write("\n".join(env) + "\n")'''
s=s.replace(a,b,1)
open(p,"w",encoding="utf-8").write(s)
print("ok")
