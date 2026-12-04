#!/usr/bin/env python3
"""Gera Imagens/FluxoPRISMA.png: diagrama de fluxo no formato do PRISMA 2020 (Page et al., 2021), com as fases Identificacao, Triagem e Incluidos,
e as etapas de triagem apoiadas por modelos de linguagem. Os numeros vem de estatisticas.json (macros), para acompanhar o corpus."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

plt.rcParams["font.family"] = "Times New Roman"
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
M = json.load(open(os.path.join(RAIZ, "Busca", "exportacoes", "saida", "estatisticas.json"), encoding="utf-8"))["macros"]
br = lambda n: "{:,}".format(n).replace(",", ".")
fig, ax = plt.subplots(figsize=(6.4, 9.0))
ax.set_xlim(0, 6.4)
ax.set_ylim(0, 9.0)
ax.axis("off")
AZUL, CLARO, BORDA = "#2F5D8C", "#EAF0F7", "#2B2B2B"


def box(x, y, w, h, t, fc=CLARO, fs=7.6, bold=False, ha="center"):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=BORDA, lw=0.9))
    tx = x + w / 2 if ha == "center" else x + 0.08
    ax.text(tx, y + h / 2, t, ha=ha, va="center", fontsize=fs, linespacing=1.3, fontweight="bold" if bold else "normal")


def seta(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, lw=1, color=BORDA))


def fase(y0, y1, rot):
    ax.add_patch(Rectangle((0.05, y0), 0.38, y1 - y0, fc=AZUL, ec=AZUL))
    ax.text(0.24, (y0 + y1) / 2, rot, rotation=90, ha="center", va="center", color="white", fontsize=9, fontweight="bold")


XL, WL = 0.65, 2.75   # coluna principal
XR, WR = 3.75, 2.55   # coluna de exclusoes
# ---------------- Identificacao
fase(6.95, 8.9, "Identificação")
box(XL, 7.9, WL, 0.95, "Registros identificados nas bases\n(n = %s)\nScopus: %s | IEEE Xplore: %s\nACM DL (via OpenAlex): %s" % (br(M["nIdentificados"]), br(M["nScopus"]), br(M["nIEEE"]), br(M["nACM"])))
box(XR, 7.9, WR, 0.95, "Registros removidos antes da triagem\nDuplicatas (n = %s)" % br(M["nDuplicatas"]), fc="white")
seta(XL + WL, 8.37, XR, 8.37)
seta(XL + WL / 2, 7.9, XL + WL / 2, 7.55)
box(XL, 7.0, WL, 0.55, "Registros únicos (n = %s)" % br(M["nUnicos"]))
box(XR, 7.0, WR, 0.55, "Tipo de documento, CE-3 (n = %s)" % br(M["nDescartesObjetivos"]), fc="white")
seta(XL + WL, 7.27, XR, 7.27)
seta(XL + WL / 2, 7.0, XL + WL / 2, 6.7)
# ---------------- Triagem
fase(2.0, 6.85, "Triagem")
box(XL, 5.75, WL, 0.95, "Registros triados por título e resumo,\ncom apoio de modelos de linguagem\n(n = %s)\n1ª classificação: Claude Sonnet 5.5" % br(M["nTriados"]), fc="#DCE6F2")
inc0 = M["nIncluidosPrimeira"] - M["nDuvidasIncl"] + M["nCEseis"]
box(XR, 5.45, WR, 1.25, "Resultado da 1ª classificação\nIncluídos (n = %d)\nEm dúvida (n = %d)\nExcluídos (n = %d)" % (inc0, M["nDuvidas"], M["nExcluidosPrimeira"] - M["nDuvidasExcl"] - M["nCEseis"]), fc="white")
seta(XL + WL, 6.22, XR, 6.22)
seta(XL + WL / 2, 5.75, XL + WL / 2, 5.4)
box(XL, 4.3, WL, 1.1, "Segunda leitura dos casos em dúvida\n(Claude Sonnet 5.5): +%d incluídos, −%d excluídos\nReavaliação das divergências entre a 1ª e a 2ª IA\n(Haiku 4.5; Opus 5.5; conferência): +%d, −%d" % (M["nDuvidasIncl"], M["nDuvidasExcl"], M["nOpusIncl"], M["nOpusExcl"]), fc="#DCE6F2", fs=7.0)
box(XR, 4.3, WR, 1.1, "Registros excluídos (n = %d)\nCE-5: %d | CE-4: %d | CE-3: %d\nCE-6: %d | CE-2: %d" % (M["nExcluidos"], M["nCEcinco"], M["nCEquatro"], M["nCEtres"], M["nCEseis"], M["nCEdois"]), fc="white")
seta(XL + WL, 4.85, XR, 4.85)
seta(XL + WL / 2, 4.3, XL + WL / 2, 3.95)
box(XL, 3.2, WL, 0.75, "Estudos para busca do texto completo\n(n = %d)\n%d das bases + %d do snowballing" % (M["nIncluidosAntesTexto"], M["nIncluidosBusca"], M["nIncluidosAntesTexto"] - M["nIncluidosBusca"]), fc="#DCE6F2")
box(XR, 3.2, WR, 0.75, "Textos completos não obtidos\n(CE-2) (n = %d)" % M["nExclAcesso"], fc="white")
seta(XL + WL, 3.57, XR, 3.57)
seta(XL + WL / 2, 3.2, XL + WL / 2, 2.85)
box(XL, 2.05, WL, 0.8, "Textos completos avaliados\nquanto à elegibilidade\n(n = %d)" % (M["nIncluidosAntesTexto"] - M["nExclAcesso"]), fc="#DCE6F2")
box(XR, 2.05, WR, 0.8, "Excluídos após a leitura (n = %d)\nCE-5: %d | CE-4: %d | CI-2: %d" % (M["nExclTexto"], M["nExclTextoCEcinco"], M["nExclTextoCEquatro"], M["nExclTextoCIdois"]), fc="white")
seta(XL + WL, 2.45, XR, 2.45)
seta(XL + WL / 2, 2.05, XL + WL / 2, 1.7)
# ---------------- Incluidos
fase(0.55, 1.85, "Incluídos")
box(XL, 0.7, WL, 0.95, "Estudos incluídos no mapeamento\n(n = %d)\nTodos lidos na íntegra" % M["nIncluidos"], fc="#C9D9EC", fs=8.2, bold=True)
fig.savefig(os.path.join(RAIZ, "Imagens", "FluxoPRISMA.png"), dpi=300, bbox_inches="tight", facecolor="white")
print("gerada FluxoPRISMA.png")
