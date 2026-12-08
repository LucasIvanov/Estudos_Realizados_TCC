import re, sys, glob, os
sys.stdout.reconfigure(encoding="utf-8")
root = sys.argv[1]
bib = open(os.path.join(root, "Bibliografia.bib"), encoding="utf-8").read() + "\n" + open(os.path.join(root, "Conteudo", "estudos_primarios.bib"), encoding="utf-8").read()
keys = re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", bib)
dups = {k for k in keys if keys.count(k) > 1}
print(f"bib: {len(keys)} entradas; chaves duplicadas: {sorted(dups) or 'nenhuma'}")
files = [os.path.join(root, "Conteudo", f) for f in ("01_Introducao.tex", "02_ReferencialTeorico.tex", "03_Metodologia.tex", "04_Conducao.tex", "05_Resultados.tex", "06_Discussao.tex", "07_ConsideracoesFinais.tex")] + [os.path.join(root, "Pre_Textual", "Resumo.tex"), os.path.join(root, "Pre_Textual", "Epigrafe.tex"), os.path.join(root, "Pos_Textual", "Apendices.tex")]
files += sorted(glob.glob(os.path.join(root, "Conteudo", "tabelas", "*_tab.tex")))  # tabelas geradas (rótulos)
cited = {}
labels, refs = set(), []
problems = 0
for f in files:
    t = open(f, encoding="utf-8").read()
    t = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", "", t, flags=re.S)  # ignora blocos verbatim
    body = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in t.splitlines())  # ignora comentários (% não escapado)
    body = re.sub(r"\\begin\{lstlisting\}.*?\\end\{lstlisting\}", "", body, flags=re.S)  # codigo em lstlisting nao e LaTeX
    # citações
    for m in re.finditer(r"\\(?:citeonline|cite|citeauthoronline|citeyear)\*?(?:\[[^\]]*\])?\{([^}]*)\}", body):
        for k in m.group(1).split(","):
            k = k.strip(); cited.setdefault(k, set()).add(os.path.basename(f))
            if k not in keys:
                print(f"  [ERRO] chave ausente no .bib: {k} ({os.path.basename(f)})"); problems += 1
    labels |= set(re.findall(r"\\label\{([^}]*)\}", body)); refs += [(r, os.path.basename(f)) for r in re.findall(r"\\(?:ref|autoref|pageref)\{([^}]*)\}", body)]
    # ambientes
    begins = re.findall(r"\\begin\{([^}]*)\}", body); ends = re.findall(r"\\end\{([^}]*)\}", body)
    for env in set(begins + ends):
        if begins.count(env) != ends.count(env):
            print(f"  [ERRO] ambiente desbalanceado '{env}' em {os.path.basename(f)}: begin={begins.count(env)} end={ends.count(env)}"); problems += 1
    # chaves
    depth = 0
    for i, ch in enumerate(body):
        if ch == "{" and (i == 0 or body[i-1] != "\\"): depth += 1
        elif ch == "}" and (i == 0 or body[i-1] != "\\"): depth -= 1
        if depth < 0: print(f"  [ERRO] '}}' sobrando perto de: {body[max(0,i-60):i+10]!r} ({os.path.basename(f)})"); problems += 1; depth = 0
    if depth != 0: print(f"  [ERRO] chaves desbalanceadas em {os.path.basename(f)} (saldo {depth})"); problems += 1
    # caracteres especiais sem escape
    for ln, line in enumerate(body.splitlines(), 1):
        s = re.sub(r"\\[%&_#$]", "", line)
        s = re.sub(r"\\(?:citeonline|cite|label|ref|includegraphics|url|href)(?:\[[^\]]*\])?\{[^}]*\}", "", s)
        if re.search(r"(?<!\\)&", s) and "tabular" not in body[:body.find(line)+len(line)][-3000:] and "longtable" not in body: print(f"  [AVISO] '&' sem escape {os.path.basename(f)}:{ln}: {line.strip()[:80]}"); problems += 1
        if re.search(r"(?<!\\)%", s.replace("\\%", "")): pass
        if re.search(r"(?<![\\$\w])_(?![^$]*\$)", re.sub(r"\$[^$]*\$", "", s)): print(f"  [AVISO] '_' sem escape {os.path.basename(f)}:{ln}: {line.strip()[:80]}"); problems += 1
for r, f in refs:
    if r not in labels and r not in ("tab:cronograma",): print(f"  [AVISO] \\ref sem \\label: {r} ({f})")
unused = [k for k in keys if k not in cited]
print(f"citadas nos .tex: {len(cited)} chaves; no .bib e não citadas: {len(unused)}")
# macros de numeros.tex usadas e nao definidas (quebrariam a compilacao)
defs = set()
for _n in ("numeros.tex", "numeros_facetas.tex", "numeros_sensibilidade.tex"):
    _p = os.path.join(root, "Conteudo", _n)
    if os.path.exists(_p):
        defs |= set(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", open(_p, encoding="utf-8").read()))
usadas = {}
for f in files:
    corpo = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", "", open(f, encoding="utf-8").read(), flags=re.S)
    corpo = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in corpo.splitlines())
    for m in re.findall(r"\\([np][A-Z][A-Za-z]+)", corpo):
        usadas.setdefault(m, set()).add(os.path.basename(f))
for m, fs in sorted(usadas.items()):
    if m not in defs:
        print(f"  [ERRO] macro nao definida em numeros.tex: \\{m} ({', '.join(sorted(fs))})"); problems += 1
print("problemas encontrados:", problems)

# caracteres que o pdfLaTeX (inputenc utf8) nao compila: ideogramas chineses, japoneses e coreanos
_cjk = re.compile(r"[⺀-鿿가-힯豈-﫿]")
_ruins = 0
for _f in files + [os.path.join(root, "main.tex")]:
    for _n, _l in enumerate(open(_f, encoding="utf-8").read().splitlines(), 1):
        if _cjk.search(_l):
            print(f"  [ERRO] ideograma nao suportado pelo pdfLaTeX em {os.path.relpath(_f, root)}, linha {_n}: {_l[:60]}"); _ruins += 1
print("caracteres nao suportados:", _ruins)
