#!/usr/bin/env python3
"""Prepara a leitura de texto completo dos PDFs novos em Artigos/Estudos_Primarios/E####.pdf que ainda nao foram lidos.
Uso: python preparar_leitura_lote.py <letra> <tamanho> [<tamanho> ...]   (ex.: e 5 5)
Extrai o texto com marcadores de pagina, guarda copia da extracao anterior (estudos_extraidos_antes_<letra>.json), grava lotes_<letra>.json
e prompt_texto_completo_<letra><n>.txt (o prompt P10). Os estudos sao os incluidos (d = I) com PDF e sem base_extracao = texto_completo."""
import glob, json, os, re, shutil, subprocess, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
E = os.path.join(S, "extracao")
PDFS = os.path.join(RAIZ, "Artigos", "Estudos_Primarios")
letra, tam = sys.argv[1], [int(x) for x in sys.argv[2:]]
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
est = {e["id"]: e for e in json.load(open(os.path.join(E, "estudos_extraidos.json"), encoding="utf-8"))}
ids = sorted(m.group(1) for m in (re.match(r"(E\d{4})\.pdf$", os.path.basename(p)) for p in glob.glob(os.path.join(PDFS, "E????.pdf")))
             if corpus.get(m.group(1), {}).get("d") == "I" and est.get(m.group(1), {}).get("base_extracao") != "texto_completo")
assert sum(tam) == len(ids), (sum(tam), len(ids), ids)
bk = os.path.join(E, "estudos_extraidos_antes_%s.json" % letra)
if not os.path.exists(bk):
    shutil.copy(os.path.join(E, "estudos_extraidos.json"), bk)
os.makedirs(os.path.join(E, "textos"), exist_ok=True)
for i in ids:
    txt = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", os.path.join(PDFS, i + ".pdf"), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    with open(os.path.join(E, "textos", i + ".txt"), "w", encoding="utf-8") as f:
        for n, p in enumerate(txt.split("\f"), 1):
            if p.strip():
                f.write("\n=== PÁGINA %d ===\n%s" % (n, p))
p10 = next(x for x in json.load(open(os.path.join(RAIZ, "Busca", "prompts", "registro_prompts.json"), encoding="utf-8")) if x["id"] == "P10")["texto"]
lotes, k = [], 0
for t in tam:
    lotes.append(ids[k:k + t])
    k += t
for n, l in enumerate(lotes, 1):
    p = re.sub(r"Seus estudos: [^.]*\.", "Seus estudos: " + ", ".join(l) + ".", p10, count=1)
    p = re.sub(r"texto_completo_[abc]\.json", "texto_completo_%s%d.json" % (letra, n), p)
    p = p.replace("os 8 ids", "os %d ids" % len(l))
    open(os.path.join(E, "prompt_texto_completo_%s%d.txt" % (letra, n)), "w", encoding="utf-8").write(p)
json.dump(lotes, open(os.path.join(E, "lotes_%s.json" % letra), "w"), indent=1)
print(len(ids), "pdfs |", lotes)
