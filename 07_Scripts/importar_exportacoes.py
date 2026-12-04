#!/usr/bin/env python3
"""
Importa as exportacoes oficiais (Scopus, IEEE Xplore, ACM DL) para o mapeamento sistematico.

Entrada : arquivos em Busca/exportacoes/  (scopus.bib | scopus.csv, ieee.bib | ieee.csv, acm.bib)
          Pode haver varios arquivos por base (ex.: scopus_2018_2022.bib, scopus_2023_2026.bib):
          todo arquivo cujo nome comece por scopus, ieee ou acm e termine em .bib/.csv e lido.
Saida   : Busca/exportacoes/saida/
            corpus_unificado.json / .csv   registros unicos que seguem para a triagem
            descartes_objetivos.csv        registros descartados por filtros objetivos (com motivo)
            resumo_importacao.json         contagens para o diagrama de fluxo (PRISMA)
            lotes/chunk_N.json             registros ainda sem rotulo, prontos para triagem por titulo e resumo

Filtros objetivos aplicados (criterios do protocolo): CE-7 (ano < 2018), CE-1 (idioma nao ingles),
CE-3 (tipo de documento: so artigo, trabalho de conferencia e capitulo), duplicatas (CE-6).
Rotulos de triagem ja existentes (Busca/dados/pool_rotulado.json) sao reaproveitados por DOI ou titulo.

Uso: python importar_exportacoes.py [--sem-rede] [--lote 115]
"""
import argparse, csv, glob, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXP = os.path.join(RAIZ, "Busca", "exportacoes")
SAIDA = os.path.join(EXP, "saida")
ROTULOS = os.path.join(RAIZ, "Busca", "dados", "pool_rotulado.json")
BASES = ("scopus", "ieee", "acm")
NOME_BASE = {"scopus": "Scopus", "ieee": "IEEE Xplore", "acm": "ACM DL"}


# ----------------------------------------------------------------------------- utilitarios
def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", t)


def limpa(t):
    t = re.sub(r"\\[a-zA-Z]+\s*", " ", t or "") if "\\" in (t or "") else (t or "")
    t = t.replace("{", "").replace("}", "").replace("\\", "")
    return re.sub(r"\s+", " ", t).strip()


def norm_doi(d):
    d = (d or "").strip().lower()
    d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", d)
    return d


# ----------------------------------------------------------------------------- BibTeX
def ler_bibtex(caminho):
    txt = open(caminho, encoding="utf-8", errors="replace").read()
    txt = txt.lstrip("\ufeff")
    regs, i, n = [], 0, len(txt)
    while True:
        m = re.compile(r"@(\w+)\s*([{(])").search(txt, i)
        if not m:
            break
        tipo = m.group(1).lower()
        j = m.end()
        prof, k = 1, j
        aberto = m.group(2)
        fecha = "}" if aberto == "{" else ")"
        while k < n and prof > 0:
            c = txt[k]
            if c == "\\":
                k += 2
                continue
            if c == aberto:
                prof += 1
            elif c == fecha:
                prof -= 1
            k += 1
        corpo = txt[j:k - 1]
        i = k
        if tipo in ("comment", "string", "preamble"):
            continue
        regs.append((tipo, corpo))
    out = []
    for tipo, corpo in regs:
        mchave = re.match(r"\s*([^,\s]*)\s*,", corpo)
        chave = mchave.group(1) if mchave else ""
        resto = corpo[mchave.end():] if mchave else corpo
        campos = {}
        p = 0
        while p < len(resto):
            mc = re.compile(r"\s*([A-Za-z_\-]+)\s*=\s*").match(resto, p)
            if not mc:
                p += 1
                continue
            nome = mc.group(1).lower()
            q = mc.end()
            if q >= len(resto):
                break
            if resto[q] == "{":
                prof, r = 1, q + 1
                while r < len(resto) and prof > 0:
                    if resto[r] == "\\":
                        r += 2
                        continue
                    prof += (resto[r] == "{") - (resto[r] == "}")
                    r += 1
                valor = resto[q + 1:r - 1]
            elif resto[q] == '"':
                r = q + 1
                while r < len(resto) and resto[r] != '"':
                    r += 2 if resto[r] == "\\" else 1
                valor = resto[q + 1:r]
                r += 1
            else:
                r = q
                while r < len(resto) and resto[r] not in ",\n":
                    r += 1
                valor = resto[q:r].strip()
            campos[nome] = valor
            p = r
            mv = re.compile(r"\s*,").match(resto, p)
            if mv:
                p = mv.end()
        out.append(registro_de_campos(tipo, chave, campos))
    return out


def registro_de_campos(tipo, chave, c):
    doc_type = (c.get("document_type") or c.get("type") or "").strip().lower()
    return {
        "chave_original": chave, "tipo_bib": tipo,
        "title": limpa(c.get("title")), "year": c.get("year", ""),
        "venue": limpa(c.get("journal") or c.get("booktitle") or c.get("series") or c.get("publisher")),
        "doi": norm_doi(c.get("doi")), "abstract": limpa(c.get("abstract")),
        "authors": [limpa(a) for a in re.split(r"\s+and\s+", c.get("author", "")) if a.strip()][:12],
        "keywords": limpa(c.get("keywords") or c.get("author_keywords")),
        "document_type": doc_type, "language": (c.get("language") or "").strip().lower(),
        "url": c.get("url", ""),
    }


# ----------------------------------------------------------------------------- CSV (Scopus / IEEE)
def ler_csv(caminho):
    with open(caminho, encoding="utf-8-sig", errors="replace", newline="") as f:
        amostra = f.read(4096)
        f.seek(0)
        delim = ";" if amostra.count(";") > amostra.count(",") else ","
        leitor = csv.DictReader(f, delimiter=delim)
        out = []
        for l in leitor:
            g = lambda *ks: next((l[k] for k in ks if k in l and l[k]), "")
            out.append({
                "chave_original": g("EID", "Article Number"), "tipo_bib": "csv",
                "title": limpa(g("Title", "Document Title")), "year": g("Year", "Publication Year"),
                "venue": limpa(g("Source title", "Publication Title")), "doi": norm_doi(g("DOI")),
                "abstract": limpa(g("Abstract")),
                "authors": [a.strip() for a in re.split(r"[;,]\s*(?=[A-Z])", g("Authors", "Author Names"))][:12],
                "keywords": limpa(g("Author Keywords")),
                "document_type": g("Document Type", "Content Type").strip().lower(),
                "language": g("Language of Original Document").strip().lower(), "url": g("Link", "PDF Link"),
            })
        return out


# ----------------------------------------------------------------------------- filtros
TIPOS_OK = ("article", "conference paper", "book chapter", "journal article", "journals", "conferences",
            "inproceedings", "conference", "inbook", "incollection", "proceedings paper", "article in press", "")
TIPOS_BIB_OK = ("article", "inproceedings", "conference", "incollection", "inbook", "csv")
PALAVRAS = {"pt": " de da do para com uma que dos nas pelo uso em ", "es": " de la el para con una que los las por ",
            "fr": " de la le pour avec une que des les par ", "de": " der die das und mit für eine von "}


def idioma_provavel(titulo, resumo):
    t = " " + norm_espacos((titulo + " " + resumo[:200]).lower()) + " "
    if re.search(r"[\u0400-\u04ff\u4e00-\u9fff\u3040-\u30ff]", t):
        return "nao-latino"
    for lg, ps in PALAVRAS.items():
        if sum(1 for w in set(ps.split()) if f" {w} " in t) >= 4:
            return lg
    return "en"


def norm_espacos(t):
    return re.sub(r"\s+", " ", t)


def motivo_objetivo(r):
    try:
        ano = int(re.search(r"\d{4}", str(r["year"])).group(0))
    except Exception:
        ano = None
    r["year"] = ano
    if not r["title"]:
        return "sem titulo"
    if ano is not None and ano < 2018:
        return "CE-7 (publicado antes de 2018)"
    lg = r["language"]
    if lg and not lg.startswith("en"):
        return "CE-1 (idioma: %s)" % lg
    if not lg and idioma_provavel(r["title"], r["abstract"]) != "en":
        return "CE-1 (idioma provavel nao ingles)"
    dt = r["document_type"]
    if "review" in dt or "survey" in dt:
        return "CE-3 (estudo secundario: %s)" % dt
    if dt and not any(x in dt for x in ("article", "conference", "chapter", "proceedings paper", "journal", "early access")):
        return "CE-3 (tipo de documento: %s)" % dt
    if r["tipo_bib"] not in TIPOS_BIB_OK:
        return "CE-3 (tipo bibtex: %s)" % r["tipo_bib"]
    return ""


# ----------------------------------------------------------------------------- resumo via OpenAlex
def abstract_openalex(w):
    ii = w.get("abstract_inverted_index")
    if not ii:
        return ""
    pos = {}
    for palavra, idxs in ii.items():
        for k in idxs:
            pos[k] = palavra
    return " ".join(pos[k] for k in sorted(pos))


def completar_resumos(regs):
    faltam = [r for r in regs if not r["abstract"] and r["doi"]]
    for k in range(0, len(faltam), 40):
        lote = faltam[k:k + 40]
        filtro = "doi:" + "|".join("https://doi.org/" + r["doi"] for r in lote)
        url = ("https://api.openalex.org/works?filter=" + urllib.parse.quote(filtro, safe=":|/.")
               + "&per-page=50&select=doi,abstract_inverted_index")
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "tcc-msl/1.0"}), timeout=60) as resp:
                dados = json.load(resp)["results"]
        except Exception as e:
            print("  aviso: falha ao completar resumos (%s)" % str(e)[:60])
            continue
        mapa = {norm_doi(w.get("doi")): abstract_openalex(w) for w in dados}
        for r in lote:
            r["abstract"] = mapa.get(r["doi"], "") or r["abstract"]
        time.sleep(0.5)
    return sum(1 for r in faltam if r["abstract"])


# ----------------------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sem-rede", action="store_true", help="nao tenta completar resumos pelo OpenAlex")
    ap.add_argument("--lote", type=int, default=115)
    a = ap.parse_args()
    os.makedirs(os.path.join(SAIDA, "lotes"), exist_ok=True)

    todos, por_base = [], {}
    for base in BASES:
        arqs = sorted(glob.glob(os.path.join(EXP, base + "*.bib")) + glob.glob(os.path.join(EXP, base + "*.csv")))
        n = 0
        for arq in arqs:
            regs = ler_bibtex(arq) if arq.lower().endswith(".bib") else ler_csv(arq)
            rotulo = NOME_BASE[base] + (" (via OpenAlex)" if "openalex" in os.path.basename(arq).lower() else "")
            for r in regs:
                r["base"] = rotulo
                r["arquivo"] = os.path.basename(arq)
            todos += regs
            n += len(regs)
            por_base[rotulo] = por_base.get(rotulo, 0) + len(regs)
            print("%-22s %-32s %5d registros" % (rotulo, os.path.basename(arq), len(regs)))
        por_base.setdefault(NOME_BASE[base], 0)
    if not todos:
        sys.exit("Nenhum arquivo encontrado em %s (esperado: scopus*.bib, ieee*.bib, acm*.bib)." % EXP)

    # --- duplicatas (DOI; depois titulo normalizado + ano)
    vistos, unicos, dup = {}, [], 0
    for r in todos:
        k1 = r["doi"]
        k2 = norm(r["title"])
        achado = vistos.get("d:" + k1) if k1 else None
        achado = achado or vistos.get("t:" + k2)
        if achado:
            dup += 1
            if r["base"] not in achado["bases"]:
                achado["bases"].append(r["base"])
            for campo in ("abstract", "doi", "venue"):
                if not achado[campo] and r[campo]:
                    achado[campo] = r[campo]
            continue
        r["bases"] = [r["base"]]
        unicos.append(r)
        if k1:
            vistos["d:" + k1] = r
        vistos["t:" + k2] = r

    # --- resumos ausentes
    sem_resumo_antes = sum(1 for r in unicos if not r["abstract"])
    recuperados = 0 if a.sem_rede else completar_resumos(unicos)

    # --- filtros objetivos
    seguem, descartes = [], []
    for r in unicos:
        m = motivo_objetivo(r)
        (descartes if m else seguem).append((r, m))
    seguem = [r for r, _ in seguem]

    # --- rotulos ja existentes
    rot_doi, rot_tit = {}, {}
    if os.path.exists(ROTULOS):
        for p in json.load(open(ROTULOS, encoding="utf-8")):
            if p.get("d") in ("I", "D", "E"):
                if p.get("doi"):
                    rot_doi[norm_doi(p["doi"])] = p
                rot_tit[norm(p.get("title"))] = p
    for i, r in enumerate(seguem, 1):
        r["id"] = "E%04d" % i
        p = rot_doi.get(r["doi"]) or rot_tit.get(norm(r["title"]))
        if p:
            r.update(d=p["d"], r_=p.get("r", ""), n=p.get("n", ""), rotulo_origem="triagem preliminar (OpenAlex)")
        else:
            r.update(d="", r_="", n="", rotulo_origem="")
        r["has_abstract"] = bool(r["abstract"])
    pendentes = [r for r in seguem if not r["d"]]
    for k in range(0, len(pendentes), a.lote):
        parte = pendentes[k:k + a.lote]
        json.dump([{"id": r["id"], "title": r["title"], "year": r["year"], "venue": r["venue"],
                    "abstract": (r["abstract"] or "[RESUMO INDISPONÍVEL]")[:1400]} for r in parte],
                  open(os.path.join(SAIDA, "lotes", "chunk_%d.json" % (k // a.lote + 1)), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=0)

    json.dump(seguem, open(os.path.join(SAIDA, "corpus_unificado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    cols = ["id", "d", "r_", "year", "title", "venue", "doi", "bases", "document_type", "has_abstract", "rotulo_origem"]
    with open(os.path.join(SAIDA, "corpus_unificado.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(cols)
        for r in seguem:
            w.writerow([("; ".join(r[c]) if c == "bases" else r[c]) for c in cols])
    with open(os.path.join(SAIDA, "descartes_objetivos.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["motivo", "year", "title", "venue", "doi", "bases", "document_type"])
        for r, m in descartes:
            w.writerow([m, r["year"], r["title"], r["venue"], r["doi"], "; ".join(r["bases"]), r["document_type"]])

    motivos = {}
    for _, m in descartes:
        k = m.split(" (")[0]
        motivos[k] = motivos.get(k, 0) + 1
    resumo = {
        "registros_por_base": por_base, "total_identificado": len(todos), "duplicatas_removidas": dup,
        "registros_unicos": len(unicos), "resumos_ausentes_antes": sem_resumo_antes, "resumos_recuperados": recuperados,
        "descartes_objetivos_por_criterio": motivos, "seguem_para_triagem": len(seguem),
        "com_rotulo_reaproveitado": len(seguem) - len(pendentes), "pendentes_de_triagem": len(pendentes),
        "lotes": (len(pendentes) + a.lote - 1) // a.lote,
        "sobreposicao_entre_bases": sum(1 for r in unicos if len(r["bases"]) > 1),
    }
    json.dump(resumo, open(os.path.join(SAIDA, "resumo_importacao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n=== RESUMO ===")
    for k, v in resumo.items():
        print("%-36s %s" % (k, v))


if __name__ == "__main__":
    main()
