#!/usr/bin/env python3
"""Prepara a leitura de texto completo dos 16 estudos do snowballing refeito (PDFs em Artigos/E0886.pdf ... E0902.pdf, exceto E0895, sem texto).
Uso: python preparar_leitura_sb.py <tamanho> [<tamanho> ...]  (ex.: 8 8)
Extrai o texto com marcadores de pagina, testa a legibilidade e a correspondencia com o titulo, e grava os prompts P16
(derivados do P15, com o item de escopo) em extracao/prompt_texto_completo_sb<n>.txt e os lotes em extracao/lotes_sb.json."""
import json, os, re, subprocess, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
E = os.path.join(S, "extracao")
PDFS = os.path.join(RAIZ, "Artigos")
tam = [int(x) for x in sys.argv[1:]]
chunk = json.load(open(os.path.join(E, "chunk_sb.json"), encoding="utf-8"))
ids = [c["id"] for c in chunk]
assert sum(tam) == len(ids), (sum(tam), len(ids))
COMUNS = re.compile(r"\b(the|and|of|to|in|for|is|that|with|we|are|this)\b", re.I)
os.makedirs(os.path.join(E, "textos"), exist_ok=True)


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).split()


alertas = []
for c in chunk:
    i = c["id"]
    txt = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", os.path.join(PDFS, i + ".pdf"), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    dens = len(COMUNS.findall(txt)) / max(1, len(txt)) * 1000
    paginas = [p for p in txt.split("\f") if p.strip()]
    with open(os.path.join(E, "textos", i + ".txt"), "w", encoding="utf-8") as f:
        for n, p in enumerate(txt.split("\f"), 1):
            if p.strip():
                f.write("\n=== PÁGINA %d ===\n%s" % (n, p))
    pal = norm(" ".join(txt.split("\f")[:2]))
    juntas = " " + " ".join(pal) + " "
    tit = norm(c["title"])
    seqs = [" ".join(tit[k:k + 4]) for k in range(max(1, len(tit) - 3))]
    frac_seq = sum(1 for s in seqs if (" " + s + " ") in juntas) / len(seqs)
    palavras = {w for w in tit if len(w) > 3}
    frac_pal = sum(1 for w in palavras if w in set(pal)) / max(1, len(palavras))
    legivel = len(txt.strip()) >= 3000 and dens >= 8
    ok_tit = frac_seq >= 0.6 and frac_pal >= 0.85
    print(i, "paginas:", len(paginas), "| caracteres:", len(txt.strip()), "| densidade:", round(dens, 1), "| titulo seq/pal:", round(frac_seq, 2), round(frac_pal, 2),
          "" if legivel and ok_tit else "  <-- CONFERIR")
    if not (legivel and ok_tit):
        alertas.append(i)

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
    p = re.sub(r"texto_completo_d1\.json", "texto_completo_sb%d.json" % n, p)
    p = re.sub(r"os \d+ ids", "os %d ids" % len(l), p)
    p = p.replace("\nSAÍDA:", EXTRA + "\n\nSAÍDA:")
    open(os.path.join(E, "prompt_texto_completo_sb%d.txt" % n), "w", encoding="utf-8").write(p)
json.dump(lotes, open(os.path.join(E, "lotes_sb.json"), "w"), indent=1)
print("lotes:", [len(l) for l in lotes], "| a conferir:", alertas)
