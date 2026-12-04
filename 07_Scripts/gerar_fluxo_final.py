#!/usr/bin/env python3
"""Gera Imagens/FluxoSelecaoFinal.png (diagrama de fluxo do mapeamento) a partir de estatisticas.json."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "Times New Roman"
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
M = json.load(open(os.path.join(RAIZ, "Busca", "exportacoes", "saida", "estatisticas.json"), encoding="utf-8"))["macros"]
br = lambda n: "{:,}".format(n).replace(",", ".")
fig, ax = plt.subplots(figsize=(6.3, 13.9))
ax.set_xlim(0, 6.3)
ax.set_ylim(-8.0, 5.9)
ax.axis("off")


def box(x, y, w, h, t, fc="#EEF2F7", bold=False, fs=8.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec="#2B2B2B", lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", linespacing=1.25)


def seta(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, lw=1, color="#2B2B2B"))


x0, w, h = 0.2, 3.7, 0.62
y = 5.15
box(x0, y, w, h, "%s registros identificados\nScopus %s | IEEE Xplore %s | ACM DL (via OpenAlex) %s" % (br(M["nIdentificados"]), br(M["nScopus"]), br(M["nIEEE"]), br(M["nACM"])))
seta(x0 + w / 2, y, x0 + w / 2, y - 0.32)
ax.text(x0 + w + 0.15, y - 0.16, "− %s duplicatas" % br(M["nDuplicatas"]), fontsize=8, style="italic", va="center", color="#444")
y -= 0.95
box(x0, y, w, h, "%s registros únicos" % br(M["nUnicos"]))
seta(x0 + w / 2, y, x0 + w / 2, y - 0.32)
ax.text(x0 + w + 0.15, y - 0.16, "− %s por tipo de documento (CE-3)" % br(M["nDescartesObjetivos"]), fontsize=8, style="italic", va="center", color="#444")
y -= 0.95
box(x0, y, w, h, "%s registros triados por título e resumo\n(CI-1, CE-3, CE-4 e CE-5)" % br(M["nTriados"]), fc="#DCE6F2")
seta(x0 + w / 2, y, x0 + w / 2, y - 0.4)
y -= 1.05
inc0 = M["nIncluidosPrimeira"] - M["nDuvidasIncl"] + M["nCEseis"]
box(x0, y, 1.15, 0.65, "%d\nincluídos" % inc0, bold=True)
box(x0 + 1.27, y, 1.15, 0.65, "%d\nem dúvida" % M["nDuvidas"])
box(x0 + 2.54, y, 1.15, 0.65, "%d\nexcluídos" % (M["nExcluidosPrimeira"] - M["nDuvidasExcl"] - M["nCEseis"]))
for cx in (x0 + 0.575, x0 + 1.845, x0 + 3.115):
    seta(x0 + w / 2, y + 1.05 - 0.4 + 0.4, cx, y + 0.65)
# segunda leitura
seta(x0 + 1.845, y, x0 + 1.845, y - 0.45)
y -= 1.15
box(x0 + 0.6, y, 2.5, 0.65, "Segunda leitura das dúvidas\n+%d incluídos | %d excluídos" % (M["nDuvidasIncl"], M["nDuvidasExcl"]), fc="#DCE6F2", fs=7.6)
seta(x0 + 1.85, y, x0 + 1.85, y - 0.45)
ax.text(x0 + 2.05, y - 0.22, "− %d repetição (CE-6)" % M["nCEseis"], fontsize=8, style="italic", va="center", color="#444")
y -= 1.1
box(x0, y, 1.75, 0.8, "%d estudos incluídos\napós a segunda leitura" % M["nIncluidosPrimeira"], bold=True, fs=8.2, fc="#DCE6F2")
box(x0 + 1.95, y, 1.75, 0.8, "%d excluídos" % M["nExcluidosPrimeira"], fs=8.2)
# reavaliação das divergências por outros modelos
seta(x0 + 0.875, y, x0 + 0.875, y - 0.45)
y -= 1.3
box(x0, y, 3.7, 0.8, "Reavaliação das divergências entre a 1ª e a 2ª IA\n(3ª IA e minha conferência)\nSaldo: +%d incluído | −%d excluídos" % (M["nOpusIncl"], M["nOpusExcl"]), fc="#DCE6F2", fs=7.4)
seta(x0 + 1.85, y, x0 + 1.85, y - 0.45)
y -= 1.25
box(x0, y, 1.75, 0.8, "%d estudos incluídos\npela busca nas bases" % M["nIncluidosBusca"], bold=True, fs=8.2, fc="#DCE6F2")
box(x0 + 1.95, y, 1.75, 0.8, "%d excluídos\n(CE-5: %d | CE-4: %d\nCE-3: %d | CE-6: %d\nCE-2: %d)" % (M["nExcluidos"], M["nCEcinco"], M["nCEquatro"], M["nCEtres"], M["nCEseis"], M["nCEdois"]), fs=7.6)
# snowballing (OpenAlex): segundo caminho de identificação
seta(x0 + 0.875, y, x0 + 0.875, y - 0.45)
y2 = y - 1.3
box(x0, y2, 3.7, 0.85, "Snowballing (OpenAlex), a partir de %d estudos localizados\n%s referências e %s citações; %s após remover os já triados\ne aplicar ano, idioma e tipo; %d com termos de LLM e microsserviços\n→ +%d incluídos" % (M["nSnowLocalizados"], br(M["nSnowRefs"]), br(M["nSnowCit"]), br(M["nSnowFiltros"]), M["nSnowCand"], M["nSnowIncl"]), fc="#DCE6F2", fs=6.9)
seta(x0 + 1.85, y2, x0 + 1.85, y2 - 0.45)
y3 = y2 - 1.15
box(x0, y3, 1.75, 0.7, "%d estudos incluídos\nantes da leitura\ndos textos completos" % M["nIncluidosAntesTexto"], bold=True, fs=8.0, fc="#DCE6F2")
box(x0 + 1.95, y3, 1.75, 0.7, "%d excluídos na leitura\ndo texto completo\n(CE-5: %d | CE-4: %d\nCI-2: %d)" % (M["nExclTexto"], M["nExclTextoCEcinco"], M["nExclTextoCEquatro"], M["nExclTextoCIdois"]), fs=7.4)
seta(x0 + 0.875, y3, x0 + 0.875, y3 - 0.45)
y4 = y3 - 1.15
box(x0, y4, 1.75, 0.7, "%d estudos incluídos\napós as exclusões\nda leitura" % M["nIncluidosPosTexto"], bold=True, fs=8.0, fc="#DCE6F2")
box(x0 + 1.95, y4, 1.75, 0.7, "%d excluídos por texto\ncompleto não obtido\n(CE-2)" % M["nExclAcesso"], fs=7.6)
seta(x0 + 0.875, y4, x0 + 0.875, y4 - 0.45)
y5 = y4 - 1.15
box(x0 + 0.3, y5, 3.1, 0.7, "%d estudos incluídos no conjunto final" % M["nIncluidos"], bold=True, fs=9.5, fc="#C9D9EC")
fig.savefig(os.path.join(RAIZ, "Imagens", "FluxoSelecaoFinal.png"), dpi=300, bbox_inches="tight", facecolor="white")
print("gerada FluxoSelecaoFinal.png")
