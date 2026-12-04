#!/usr/bin/env python3
"""Snowballing (backward e forward) a partir dos estudos incluidos, usando o OpenAlex (sem curingas; sem e-mail em cabecalhos).
Saidas em Busca/exportacoes/saida/snowballing/: candidatos.json (apos filtros) e resumo.json (contagens para o texto).
Etapas: (1) referencias e citacoes dos incluidos; (2) remover o que ja esta no corpus de 883 triados (incluidos ou excluidos);
(3) filtros objetivos: ano >= 2018, ingles, tipo (artigo, trabalho de conferencia, capitulo); (4) pre-filtro lexico amplo:
'microservic*' E (termo de LLM/IA generativa/agente) no titulo ou resumo. A triagem por titulo e resumo e feita depois."""
import json, os, re, sys, time, urllib.parse, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
OUT = os.path.join(S, "snowballing")
os.makedirs(OUT, exist_ok=True)
API = "https://api.openalex.org"
SEL = "id,doi,title,publication_year,type,language,abstract_inverted_index,primary_location,authorships"


def get(url, tent=4):
    for i in range(tent):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "tcc-snowballing"}), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(2 + 3 * i)
            ult = e
    raise ult


def lotes(xs, n):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def paginar(filtro):
    """Pagina por page= (a paginacao por cursor= exige chave de API; page= alcanca os 10.000 primeiros resultados, o bastante aqui)."""
    out, pg = [], 1
    while True:
        d = get("%s/works?filter=%s&select=%s&per-page=200&page=%d" % (API, filtro, SEL, pg))
        out += d["results"]
        if len(d["results"]) < 200 or len(out) >= d["meta"]["count"] or pg >= 50:
            break
        pg += 1
    return out


def resumo_texto(w):
    inv = w.get("abstract_inverted_index")
    if not inv:
        return ""
    pos = [(p, t) for t, ps in inv.items() for p in ps]
    return " ".join(t for _, t in sorted(pos))


norm = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
ndoi = lambda d: (d or "").lower().replace("https://doi.org/", "").strip()

corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
conhecidos_doi = {ndoi(r.get("doi")) for r in corpus if r.get("doi")}
conhecidos_tit = {norm(r["title"]) for r in corpus}
incl = [r for r in corpus if r["d"] == "I"]
print("incluidos:", len(incl))

# (1) obter o id OpenAlex, as referencias e os identificadores de cada incluido
ids, refs = {}, set()
dois = [ndoi(r["doi"]) for r in incl if r.get("doi")]
for lote in lotes(dois, 50):
    f = "doi:" + "|".join("https://doi.org/" + d for d in lote)
    d = get("%s/works?filter=%s&select=id,doi,referenced_works&per-page=100" % (API, f))
    for w in d["results"]:
        ids[w["id"]] = ndoi(w["doi"])
        refs |= set(w.get("referenced_works") or [])
print("incluidos localizados no OpenAlex:", len(ids), "| referencias unicas (backward):", len(refs))

# (2) backward: metadados das referencias; forward: trabalhos que citam algum incluido
back = []
for lote in lotes(sorted(refs), 50):
    back += get("%s/works?filter=openalex:%s&select=%s&per-page=100" % (API, "|".join(i.split("/")[-1] for i in lote), SEL))["results"]
fwd = []
for lote in lotes(sorted(ids), 50):
    fwd += paginar("cites:" + "|".join(i.split("/")[-1] for i in lote))
print("backward (metadados obtidos):", len(back), "| forward (citacoes):", len(fwd))

por_id = {}
for w in back:
    por_id.setdefault(w["id"], dict(w, direcao=set()))["direcao"].add("backward")
for w in fwd:
    por_id.setdefault(w["id"], dict(w, direcao=set()))["direcao"].add("forward")
resumo = {"incluidos_localizados": len(ids), "backward_referencias_unicas": len(refs), "backward_obtidos": len(back),
          "forward_citacoes": len(fwd), "unicos_back_fwd": len(por_id)}

# (3) remover o ja conhecido e aplicar filtros objetivos
LB = {"article", "proceedings-article", "book-chapter", "conference-paper"}
etapas = {"ja_no_corpus": 0, "ano_anterior_2018": 0, "idioma_nao_ingles": 0, "tipo_invalido": 0, "sem_titulo": 0}
cand = []
for w in por_id.values():
    t = w.get("title") or ""
    if not t:
        etapas["sem_titulo"] += 1
        continue
    if ndoi(w.get("doi")) in conhecidos_doi or norm(t) in conhecidos_tit:
        etapas["ja_no_corpus"] += 1
        continue
    if (w.get("publication_year") or 0) < 2018:
        etapas["ano_anterior_2018"] += 1
        continue
    if (w.get("language") or "en") != "en":
        etapas["idioma_nao_ingles"] += 1
        continue
    if w.get("type") not in LB:
        etapas["tipo_invalido"] += 1
        continue
    cand.append(w)
resumo["filtros_objetivos"] = etapas
resumo["apos_filtros_objetivos"] = len(cand)

# (4) pre-filtro lexico amplo (microsservicos E termo de LLM, IA generativa ou agente)
MS = re.compile(r"micro[- ]?servic", re.I)
LLM = re.compile(r"language model|\bLLMs?\b|\bGPT|generative|gen ?AI|foundation model|agentic|AI agent|LLM-|chatgpt|copilot|llama|claude|gemini|retrieval[- ]augmented|\bRAG\b|prompt", re.I)
final = []
for w in cand:
    txt = (w.get("title") or "") + " " + resumo_texto(w)
    if MS.search(txt) and LLM.search(txt):
        loc = (w.get("primary_location") or {}).get("source") or {}
        final.append({"oa_id": w["id"], "doi": ndoi(w.get("doi")), "title": w["title"], "year": w["publication_year"], "tipo": w["type"],
                      "venue": loc.get("display_name"), "authors": [a["author"]["display_name"] for a in w.get("authorships", [])],
                      "abstract": resumo_texto(w), "direcao": sorted(w["direcao"])})
resumo["apos_prefiltro_lexico"] = len(final)
resumo["sem_resumo"] = sum(1 for c in final if not c["abstract"])
json.dump(final, open(os.path.join(OUT, "candidatos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(resumo, open(os.path.join(OUT, "resumo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(resumo, ensure_ascii=False, indent=1))
