#!/usr/bin/env python3
"""Figuras esquematicas do Capitulo 2, redesenhadas com base nas descricoes das fontes (nao sao copias das figuras originais):
Imagens/Transformer_Arquitetura.png (Vaswani et al., 2017) e Imagens/CloudMAS_Arquitetura.png (estudo E0356, CloudMAS)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "Times New Roman"
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMG = os.path.join(RAIZ, "Imagens")
AZ, VD, LJ, CZ = "#DCE6F2", "#E3F1E1", "#FBE9D0", "#EEEEEE"


def caixa(ax, x, y, w, h, t, fc=AZ, fs=8.4, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec="#2B2B2B", lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, linespacing=1.2, fontweight="bold" if bold else "normal")


def seta(ax, x1, y1, x2, y2, estilo="-|>", cor="#2B2B2B"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=estilo, mutation_scale=9, lw=1, color=cor))


# ---------------- Transformer (ordem de baixo para cima, como em Vaswani et al., 2017)
fig, ax = plt.subplots(figsize=(6.4, 6.8))
ax.set_xlim(0, 10)
ax.set_ylim(0.4, 10.6)
ax.axis("off")
ax.text(2.4, 10.25, "Codificador", ha="center", fontsize=10, fontweight="bold")
ax.text(7.6, 10.25, "Decodificador", ha="center", fontsize=10, fontweight="bold")
# codificador
caixa(ax, 0.6, 1.9, 3.6, 0.9, '"Embeddings" de entrada\n+ codificação posicional', LJ)
caixa(ax, 0.6, 3.5, 3.6, 0.85, "Atenção de múltiplas cabeças\n(autoatenção)", AZ)
caixa(ax, 0.6, 4.65, 3.6, 0.55, "Soma e normalização", CZ, fs=8.0)
caixa(ax, 0.6, 5.5, 3.6, 0.85, 'Rede alimentada adiante\n("feed-forward")', VD)
caixa(ax, 0.6, 6.65, 3.6, 0.55, "Soma e normalização", CZ, fs=8.0)
ax.text(2.4, 1.0, "Entrada (tokens)", ha="center", fontsize=9)
seta(ax, 2.4, 1.3, 2.4, 1.9)
for y1, y2 in ((2.8, 3.5), (4.35, 4.65), (5.2, 5.5), (6.35, 6.65)):
    seta(ax, 2.4, y1, 2.4, y2)
ax.add_patch(FancyBboxPatch((0.35, 3.3), 4.1, 4.1, boxstyle="round,pad=0,rounding_size=0.1", fc="none", ec="#777", lw=1, ls="--"))
ax.text(4.3, 7.6, "N camadas iguais", ha="right", fontsize=8.5, style="italic")
# decodificador
caixa(ax, 5.8, 1.9, 3.6, 0.9, '"Embeddings" de saída\n+ codificação posicional', LJ)
caixa(ax, 5.8, 3.5, 3.6, 0.7, "Atenção mascarada\n(autoatenção)", AZ, fs=8.2)
caixa(ax, 5.8, 4.5, 3.6, 0.55, "Soma e normalização", CZ, fs=8.0)
caixa(ax, 5.8, 5.35, 3.6, 0.8, "Atenção sobre a saída\ndo codificador", AZ, fs=8.2)
caixa(ax, 5.8, 6.45, 3.6, 0.55, "Soma e normalização", CZ, fs=8.0)
caixa(ax, 5.8, 7.3, 3.6, 0.7, "Rede alimentada adiante", VD, fs=8.2)
caixa(ax, 5.8, 8.3, 3.6, 0.55, "Soma e normalização", CZ, fs=8.0)
caixa(ax, 5.8, 9.3, 3.6, 0.6, "Camada linear e softmax", CZ, fs=8.2)
ax.text(7.6, 1.0, "Saída deslocada (tokens)", ha="center", fontsize=9)
seta(ax, 7.6, 1.3, 7.6, 1.9)
seta(ax, 7.6, 2.8, 7.6, 3.5)
for y1, y2 in ((4.2, 4.5), (5.05, 5.35), (6.15, 6.45), (7.0, 7.3), (8.0, 8.3), (8.85, 9.3)):
    seta(ax, 7.6, y1, 7.6, y2)
ax.add_patch(FancyBboxPatch((5.55, 3.3), 4.1, 5.8, boxstyle="round,pad=0,rounding_size=0.1", fc="none", ec="#777", lw=1, ls="--"))
ax.text(5.45, 9.2, "N camadas iguais", ha="right", fontsize=8.5, style="italic")
# saida do codificador -> atencao do decodificador
ax.plot([4.2, 5.0, 5.0], [6.92, 6.92, 5.75], color="#2B2B2B", lw=1)
seta(ax, 5.0, 5.75, 5.8, 5.75)
fig.savefig(os.path.join(IMG, "Transformer_Arquitetura.png"), dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------------- CloudMAS
fig, ax = plt.subplots(figsize=(7.2, 4.8))
ax.set_xlim(-0.4, 10.4)
ax.set_ylim(0, 7.4)
ax.axis("off")
caixa(ax, 0.2, 5.8, 2.6, 1.1, "Requisitos em\nlinguagem natural", LJ, bold=True)
caixa(ax, 7.2, 5.8, 2.6, 1.1, "Aplicação\ncloud-native\nimplantável", VD, bold=True)
caixa(ax, 3.1, 4.4, 3.8, 1.1, "Agente orquestrador\nfluxo de execução e resolução\nde conflitos", AZ, fs=8.2, bold=True)
ag = ["Agente\narquiteto\n(serviços\ne APIs)", "Programador\nde\nbackend", "Programador\nde\nfrontend", "Programador\nde infra-\nestrutura\ncomo código", "Agente\nde testes", "Agente de\noperações\n(contêineres e\nKubernetes)"]
for k, t in enumerate(ag):
    x = k * 1.7 - 0.1
    caixa(ax, x, 1.4, 1.5, 1.9, t, "#EAF0F7", fs=7.2)
    seta(ax, x + 0.75, 3.85, x + 0.75, 3.3, estilo="<|-|>")
ax.plot([5.0, 5.0], [4.4, 3.85], color="#2B2B2B", lw=1)
ax.plot([0.65, 9.15], [3.85, 3.85], color="#2B2B2B", lw=1)
seta(ax, 2.8, 6.35, 3.9, 5.5)
seta(ax, 6.1, 5.5, 7.2, 6.35)
ax.text(5.0, 0.7, "Ciclos de refinamento com retorno estruturado\nentre o orquestrador e os agentes", ha="center", fontsize=8.2, style="italic")
fig.savefig(os.path.join(IMG, "CloudMAS_Arquitetura.png"), dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("figuras geradas")
