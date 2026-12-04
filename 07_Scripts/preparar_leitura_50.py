#!/usr/bin/env python3
"""Prepara a leitura de texto completo dos PDFs baixados pelo usuario (Artigos/Estudos_Primarios/E####.pdf):
extrai o texto com marcadores de pagina para saida/extracao/textos/<id>.txt, guarda uma copia da extracao pelo resumo
(estudos_extraidos_antes_50.json) e monta 6 lotes com o prompt P10 (arquivos prompt_texto_completo_d1..d6.txt)."""
import glob, json, os, re, shutil, subprocess

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "extracao")
PDFS = os.path.join(RAIZ, "Artigos", "Estudos_Primarios")
TXT = os.path.join(S, "textos")
os.makedirs(TXT, exist_ok=True)

bk = os.path.join(S, "estudos_extraidos_antes_50.json")
if not os.path.exists(bk):
    shutil.copy(os.path.join(S, "estudos_extraidos.json"), bk)

ids = sorted(re.match(r"(E\d{4})\.pdf$", os.path.basename(p)).group(1) for p in glob.glob(os.path.join(PDFS, "E????.pdf")))
sem_texto = []
for i in ids:
    txt = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", os.path.join(PDFS, i + ".pdf"), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    pag = txt.split("\f")
    with open(os.path.join(TXT, i + ".txt"), "w", encoding="utf-8") as f:
        for n, p in enumerate(pag, 1):
            if p.strip():
                f.write("\n=== PÁGINA %d ===\n%s" % (n, p))
    if len(txt) < 3000:
        sem_texto.append(i)

modelo = json.load(open(os.path.join(RAIZ, "Busca", "prompts", "registro_prompts.json"), encoding="utf-8"))
p10 = next(x for x in modelo if x["id"] == "P10")["texto"]
tam = [9, 9, 8, 8, 8, 8]
lotes, k = [], 0
for t in tam:
    lotes.append(ids[k:k + t])
    k += t
assert k == len(ids), (k, len(ids))
for n, l in enumerate(lotes, 1):
    p = re.sub(r"Seus estudos: [^.]*\.", "Seus estudos: " + ", ".join(l) + ".", p10, count=1)
    p = re.sub(r"texto_completo_[abc]\.json", "texto_completo_d%d.json" % n, p)
    p = p.replace("os 8 ids", "os %d ids" % len(l))
    open(os.path.join(S, "prompt_texto_completo_d%d.txt" % n), "w", encoding="utf-8").write(p)
json.dump(lotes, open(os.path.join(S, "lotes_d.json"), "w"), indent=1)
print(len(ids), "pdfs |", [len(l) for l in lotes], "| texto curto:", sem_texto)
