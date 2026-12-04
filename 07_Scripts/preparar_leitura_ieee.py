#!/usr/bin/env python3
"""Prepara a leitura de texto completo dos 142 estudos da IEEE que ganharam PDF em 05/11/2026 (eram excluidos por CE-2).
Uso: python preparar_leitura_ieee.py <letra> <tamanho> [<tamanho> ...]   (ex.: g 10 10 ... 11 11)
Extrai o texto de Artigos/Estudos_Primarios/E####.pdf com marcadores de pagina, testa se o texto e legivel (palavras comuns do ingles),
guarda copia da extracao anterior, grava lotes_<letra>.json e prompt_texto_completo_<letra><n>.txt (prompt P16, derivado do P15).
Os estudos sao os excluidos por CE-2 (excl_acesso) que agora tem PDF e ainda nao tem texto_completo."""
import glob, json, os, re, shutil, subprocess, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
E = os.path.join(S, "extracao")
PDFS = os.path.join(RAIZ, "Artigos", "Estudos_Primarios")
letra, tam = sys.argv[1], [int(x) for x in sys.argv[2:]]
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
est = {e["id"]: e for e in json.load(open(os.path.join(E, "estudos_extraidos.json"), encoding="utf-8"))}
ids = sorted(m.group(1) for m in (re.match(r"(E\d{4})\.pdf$", os.path.basename(p)) for p in glob.glob(os.path.join(PDFS, "E????.pdf")))
             if corpus.get(m.group(1), {}).get("excl_acesso") and est.get(m.group(1), {}).get("base_extracao") != "texto_completo")
assert sum(tam) == len(ids), (sum(tam), len(ids))
bk = os.path.join(E, "estudos_extraidos_antes_%s.json" % letra)
if not os.path.exists(bk):
    shutil.copy(os.path.join(E, "estudos_extraidos.json"), bk)
os.makedirs(os.path.join(E, "textos"), exist_ok=True)
COMUNS = re.compile(r"\b(the|and|of|to|in|for|is|that|with|we|are|this)\b", re.I)
ilegiveis = []
for i in ids:
    txt = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", os.path.join(PDFS, i + ".pdf"), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    dens = len(COMUNS.findall(txt)) / max(1, len(txt)) * 1000
    if len(txt.strip()) < 3000 or dens < 8:
        ilegiveis.append((i, len(txt.strip()), round(dens, 1)))
    with open(os.path.join(E, "textos", i + ".txt"), "w", encoding="utf-8") as f:
        for n, p in enumerate(txt.split("\f"), 1):
            if p.strip():
                f.write("\n=== PÁGINA %d ===\n%s" % (n, p))
p15 = next(x for x in json.load(open(os.path.join(RAIZ, "Busca", "prompts", "registro_prompts.json"), encoding="utf-8")) if x["id"] == "P15")["texto"]
EXTRA = ("\n7. escopo: se, pelo texto completo, o estudo NÃO tratar de LLM/IA generativa E de microsserviços ou arquitetura de serviços "
         "(intersecção exigida pelo protocolo), escreva em correcao_da_classificacao uma frase que comece com \"ESCOPO:\" e traga a evidência (página e trecho). "
         "Se estiver no escopo, não escreva \"ESCOPO:\".")
lotes, k = [], 0
for t in tam:
    lotes.append(ids[k:k + t])
    k += t
for n, l in enumerate(lotes, 1):
    p = re.sub(r"Seus estudos: [^.]*\.", "Seus estudos: " + ", ".join(l) + ".", p15, count=1)
    p = re.sub(r"texto_completo_d1\.json", "texto_completo_%s%d.json" % (letra, n), p)
    p = re.sub(r"os \d+ ids", "os %d ids" % len(l), p)
    p = p.replace("\nSAÍDA:", EXTRA + "\n\nSAÍDA:")
    open(os.path.join(E, "prompt_texto_completo_%s%d.txt" % (letra, n)), "w", encoding="utf-8").write(p)
json.dump(lotes, open(os.path.join(E, "lotes_%s.json" % letra), "w"), indent=1)
print(len(ids), "pdfs |", [len(l) for l in lotes])
print("texto possivelmente ilegivel (id, caracteres, densidade):", ilegiveis)
