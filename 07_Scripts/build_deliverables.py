import json, re, sys, csv, unicodedata, collections
sys.stdout.reconfigure(encoding="utf-8")
sp, out = sys.argv[1], sys.argv[2]
pool = json.load(open(sp+"\\pool_labeled.json", encoding="utf-8"))
# --- ajustes por duplicidade (CE-6) e idioma (CE-1), verificados manualmente
for p in pool:
    p["alerta"] = ""
    if p["id"] == "W7165518308": p["d"], p["r"], p["n"] = "E", "CE-6", "Capítulo de livro com o mesmo conteúdo do artigo IEEE Access W4409916700"
    if p["id"] == "W7166614137": p["d"], p["r"], p["n"] = "E", "CE-1", "Versão em ucraniano de W7166660634 (CE-1 e CE-6)"
    if p["id"] in ("W7165965391", "W7165691250"): p["alerta"] = "Possível duplicata (MonoX/PulseX: mesmo resumo e veículo); verificar no texto completo"
TRUST = ("10.1007","10.1016","10.1002","10.1111","10.3390","10.1080","10.1145","10.1109","10.23919","10.1201","10.3233","10.5220","10.1049","10.1186","10.1038","10.1093","10.1017","10.5753")
for p in pool:
    pref = (p["doi"] or "").split("/")[0]
    if p["base_provavel"] in ("IEEE Xplore", "ACM DL"): p["verif"] = "não (IEEE/ACM)"
    elif pref in TRUST: p["verif"] = "sim (confirmar indexação no Scopus)"
    else: p["verif"] = "sim, PRIORITÁRIO (editora/veículo fora das grandes editoras)"
    p["url"] = ("https://doi.org/"+p["doi"]) if p["doi"] else "https://openalex.org/"+p["id"]
ordem = {"I": 0, "D": 1, "E": 2}
pool.sort(key=lambda p: (ordem[p["d"]], -(p["year"] or 0), p["title"] or ""))
DEC = {"I": "INCLUÍDO (triagem inicial)", "D": "DÚVIDA (ler texto completo)", "E": "EXCLUÍDO"}
cols = ["id_openalex","decisao","criterio","nota_triagem","ano","titulo","veiculo","tipo","base_provavel","verificar_indexacao","doi","url","pdf_acesso_aberto","autores","resumo_disponivel","alerta"]
def row(p): return [p["id"],DEC[p["d"]],p["r"],p["n"],p["year"],p["title"],p["venue"],p["type"],p["base_provavel"],p["verif"],p["doi"],p["url"],p["oa_url"] or "","; ".join(p["authors"]),"sim" if p["has_abstract"] else "não",p["alerta"]]
def wcsv(path, items):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_MINIMAL); w.writerow(cols)
        for p in items: w.writerow(row(p))
wcsv(out+"\\triagem_completa.csv", pool)
I = [p for p in pool if p["d"] == "I"]; D = [p for p in pool if p["d"] == "D"]; E = [p for p in pool if p["d"] == "E"]
wcsv(out+"\\incluidos_triagem_inicial.csv", I); wcsv(out+"\\pendentes_texto_completo.csv", D)
# --- BibTeX para importar no Parsifal
def ascii_(s): return unicodedata.normalize("NFKD", s).encode("ascii","ignore").decode()
def esc(s): return re.sub(r"([&%#_$])", r"\\\1", (s or "").replace("{","").replace("}","").replace("\\","")).strip()
used = collections.Counter()
def bibkey(p):
    au = p["authors"][0].split()[-1] if p["authors"] else "Anon"
    w = next((x for x in re.findall(r"[A-Za-z]{4,}", ascii_(p["title"] or "")) if x.lower() not in ("large","language","models","model","using","based","microservices","microservice","towards","approach")), "estudo")
    k = re.sub(r"[^A-Za-z0-9]","",ascii_(au))+str(p["year"])+w.capitalize(); used[k]+=1
    return k if used[k]==1 else k+chr(96+used[k])
def authors(p):
    out=[]
    for a in p["authors"]:
        t=a.split(); out.append(f"{t[-1]}, {' '.join(t[:-1])}" if len(t)>1 else a)
    return " and ".join(out)
def bib(p):
    typ = {"article":"article","conference-paper":"inproceedings","book-chapter":"incollection"}[p["type"]]
    f = [("author", authors(p)), ("title", esc(p["title"])), ("year", str(p["year"]))]
    if p["venue"]: f.append(("journal" if typ=="article" else "booktitle", esc(p["venue"])))
    if p["doi"]: f.append(("doi", p["doi"]))
    f.append(("url", p["url"]))
    if p["abstract"]: f.append(("abstract", esc(p["abstract"])))
    f.append(("note", f"OpenAlex {p['id']}"))
    return "@%s{%s,\n%s\n}\n" % (typ, bibkey(p), ",\n".join(f"  {k} = {{{v}}}" for k,v in f if v))
for name, items in (("incluidos_triagem_inicial", I), ("pendentes_texto_completo", D)):
    open(out+f"\\{name}.bib","w",encoding="utf-8").write("\n".join(bib(p) for p in items))
json.dump(pool, open(out+"\\dados\\pool_rotulado.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("I:",len(I),"D:",len(D),"E:",len(E),"| total",len(pool))
print("verificar indexação (I):",collections.Counter(p["verif"] for p in I))
print("E por critério:",collections.Counter(p["r"] for p in E))
