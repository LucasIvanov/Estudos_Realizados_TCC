#!/usr/bin/env python3
"""Confere se o texto extraido de cada PDF (extracao/textos/<ID>.txt) corresponde ao titulo do estudo: fracao das palavras do titulo
presentes nas 2 primeiras paginas, em ordem de proximidade (sequencia de 4 palavras seguidas do titulo). Uso: python conferir_titulos_pdfs.py E0003 E0004 ... (sem argumentos: todos os lotes g)."""
import json, os, re, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
E = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "extracao")
est = {e["id"]: e for e in json.load(open(os.path.join(E, "estudos_extraidos.json"), encoding="utf-8"))}
ids = sys.argv[1:] or sorted({i for l in json.load(open(os.path.join(E, "lotes_g.json"))) for i in l})


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).split()


ruins = []
for i in ids:
    txt = open(os.path.join(E, "textos", i + ".txt"), encoding="utf-8").read()
    ini = txt.split("=== PÁGINA 3 ===")[0]
    pal = norm(ini)
    juntas = " " + " ".join(pal) + " "
    tit = norm(est[i]["title"])
    seqs = [" ".join(tit[k:k + 4]) for k in range(max(1, len(tit) - 3))]
    achou = sum(1 for s in seqs if (" " + s + " ") in juntas)
    frac_seq = achou / len(seqs)
    palavras = {w for w in tit if len(w) > 3}
    frac_pal = sum(1 for w in palavras if w in set(pal)) / max(1, len(palavras))
    if frac_seq < 0.6 or frac_pal < 0.85:
        ruins.append((i, round(frac_seq, 2), round(frac_pal, 2), est[i]["title"][:70]))
print("conferidos:", len(ids), "| suspeitos:", len(ruins))
for r in ruins:
    print(" ", r)
