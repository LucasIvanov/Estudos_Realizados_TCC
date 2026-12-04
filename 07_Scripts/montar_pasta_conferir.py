#!/usr/bin/env python3
"""Monta a pasta Para_Conferir/ com tudo que depende da conferencia do autor."""
import collections, json, os, shutil, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
DEST = os.path.join(RAIZ, "Para_Conferir")
os.makedirs(DEST, exist_ok=True)
corpus = json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))
por_id = {r["id"]: r for r in corpus}
inc = [r for r in corpus if r["d"] == "I"]

# 1) planilha
subprocess.run([sys.executable, os.path.join(RAIZ, "Busca", "scripts", "gerar_planilha_conferencia.py")], check=True)
origem = os.path.join(RAIZ, "Busca", "Planilha_Conferencia.xlsx")
shutil.move(origem, os.path.join(DEST, "01_Planilha_Conferencia.xlsx"))


def link(r):
    return "https://doi.org/" + r["doi"] if r["doi"] else "(sem DOI)"


# 2) pendentes
L = ["# Pendentes de texto completo", "",
     "Estes registros não puderam ser decididos pelo resumo. Abra cada um (acesso institucional) e responda **Incluir** ou **Excluir**, com o motivo.",
     "Se nenhum dos seis for conferido, eles serão registrados como excluídos por falta de acesso ao texto completo (CE-2).", ""]
for r in [x for x in corpus if x["d"] == "T"]:
    L += ["## %s — %s (%s)" % (r["id"], r["title"], r["year"]), "- Veículo: %s" % r["venue"], "- Link: %s" % link(r),
          "- Dúvida: %s" % r["n"], "- Decisão: ______  Motivo: ______", ""]
open(os.path.join(DEST, "02_Pendentes_Texto_Completo.md"), "w", encoding="utf-8").write("\n".join(L))

# 3) possiveis repeticoes: grupos de autores com varios estudos incluidos
def chave(r):
    a = (r.get("authors") or [""])[0]
    return a.split(",")[0].strip().lower() if "," in a else (a.split()[-1].lower() if a.split() else "")
grupos = collections.defaultdict(list)
for r in inc:
    grupos[chave(r)].append(r)
L = ["# Possíveis repetições (mesma pesquisa em mais de uma publicação)", "",
     "O detector automático compara título, resumo e autores. Só pega repetições parecidas. Abaixo estão os **primeiros autores com 2 ou mais estudos incluídos**: confira se algum par é a mesma pesquisa (por exemplo, conferência e versão estendida em periódico). Se for, o CE-6 manda manter a mais completa.", "",
     "Já decidido: E0063 (conferência) excluído em favor de E0175 (IEEE Access).", ""]
n = 0
for k, g in sorted(grupos.items(), key=lambda x: -len(x[1])):
    if len(g) < 2 or not k:
        continue
    n += 1
    L.append("## %s (%d estudos)" % (k.title(), len(g)))
    for r in sorted(g, key=lambda x: x["year"] or 0):
        L.append("- %s | %s | %s | %s | %s" % (r["id"], r["year"], r["title"][:90], (r["venue"] or "")[:40], link(r)))
    L.append("- Mesma pesquisa? ______")
    L.append("")
open(os.path.join(DEST, "03_Possiveis_Repeticoes.md"), "w", encoding="utf-8").write("\n".join(L))

# 4) casos de fronteira
fut = [r for r in inc if (r["year"] or 0) >= 2027]
L = ["# Casos de fronteira e dados a conferir", "",
     "## Estudos com ano de publicação 2027 (provável early access; conferir o ano real)", ""]
for r in fut:
    L.append("- %s | %s | %s | %s" % (r["id"], r["year"], r["title"][:90], link(r)))
L += ["", "## Incluídos que merecem atenção", ""]
casos = {
    "E0105": "IA generativa que não é LLM (GAN e VAE) com microsserviços e agentes. Cabe no CI-1 (que fala em LLMs ou IA Generativa)? Confirmar.",
    "E0045": "LLM para verificação de conformidade de descritores de produtos de dados (YAML). Microsserviços explícitos? Confirmar.",
    "E0466": "Framework de ataque a microsserviços com LLM para descoberta de caminhos semânticos (segurança ofensiva). Mantido.",
    "E0426": "Modelo GPT-4 só aparece nas palavras-chave, não no resumo.",
}
for i, t in casos.items():
    r = por_id[i]
    L.append("- %s | %s | %s\n  %s\n  Link: %s\n  Decisão: ______" % (i, r["year"], r["title"][:90], t, link(r)))
open(os.path.join(DEST, "04_Casos_de_Fronteira.md"), "w", encoding="utf-8").write("\n".join(L))

LEIA = """# Para conferir

Tudo que depende da sua revisão está nesta pasta, em ordem de prioridade.

| Arquivo | O que fazer |
|---|---|
| `01_Planilha_Conferencia.xlsx` | Revisar a pré-classificação: 272 incluídos, 6 pendentes e uma amostra de 100 excluídos. Preencha a coluna amarela. |
| `02_Pendentes_Texto_Completo.md` | Abrir 6 artigos na IEEE e decidir incluir ou excluir. |
| `03_Possiveis_Repeticoes.md` | Conferir se algum par de estudos do mesmo grupo de autores é a mesma pesquisa (CE-6). |
| `04_Casos_de_Fronteira.md` | Confirmar alguns casos limite e o ano de 3 estudos. |

Depois de conferir, avise para que as decisões sejam aplicadas ao corpus e aos números do texto.
"""
open(os.path.join(DEST, "00_LEIA-ME.md"), "w", encoding="utf-8").write(LEIA)
print("grupos de autores com 2+ estudos:", n, "| estudos 2027:", len(fut))
print(sorted(os.listdir(DEST)))
