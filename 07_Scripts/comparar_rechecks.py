#!/usr/bin/env python3
"""Compara: (a) lote 4 original x refeito (label_4b); (b) amostra de 100: triagem original x independente."""
import collections, json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
L = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "lotes")


def carregar(n):
    return {o["id"]: o for o in json.load(open(os.path.join(L, n), encoding="utf-8"))}


def kappa(a, b):
    n = len(a)
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


corpus = {r["id"]: r for r in json.load(open(os.path.join(RAIZ, "Busca", "exportacoes", "saida", "corpus_unificado.json"), encoding="utf-8"))}
orig = {}
for n in (1, 2, 3, 4, 5):
    orig.update(carregar("label_%d.json" % n))

# (a) lote 4
b4 = carregar("label_4b.json")
a = [orig[i]["d"] for i in b4]
b = [b4[i]["d"] for i in b4]
M = collections.Counter(zip(a, b))
print("== LOTE 4: original (linhas) x refeito (colunas)")
for x in "IDE":
    print(" ", x, [M[(x, y)] for y in "IDE"])
po, k = kappa(a, b)
print("  concordancia %.2f | kappa %.2f" % (po, k))
print("  originalmente E e agora I:", [i for i in b4 if orig[i]["d"] == "E" and b4[i]["d"] == "I"])

# (b) amostra
rc = carregar("label_recheck.json")
a = [orig[i]["d"] for i in rc]
b = [rc[i]["d"] for i in rc]
M = collections.Counter(zip(a, b))
print("\n== AMOSTRA (100): original (linhas) x independente (colunas)")
for x in "IDE":
    print(" ", x, [M[(x, y)] for y in "IDE"])
po, k = kappa(a, b)
print("  3 classes: concordancia %.2f | kappa %.2f" % (po, k))
a2 = ["I" if x == "I" else "N" for x in a]
b2 = ["I" if x == "I" else "N" for x in b]
po2, k2 = kappa(a2, b2)
print("  incluido x nao incluido: concordancia %.2f | kappa %.2f" % (po2, k2))
a3 = ["E" if x == "E" else "P" for x in a]
b3 = ["E" if x == "E" else "P" for x in b]
po3, k3 = kappa(a3, b3)
print("  excluido x (incluido ou duvida): concordancia %.2f | kappa %.2f" % (po3, k3))
graves = [i for i in rc if {orig[i]["d"], rc[i]["d"]} == {"I", "E"}]
print("  divergencias I<->E:", len(graves))
for i in graves:
    print("   ", i, "orig=%s novo=%s | %s" % (orig[i]["d"], rc[i]["d"], corpus[i]["title"][:90]))
