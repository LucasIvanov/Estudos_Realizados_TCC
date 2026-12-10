#!/usr/bin/env python3
"""Monta a pasta Material_Suplementar/ (para publicar e linkar no Apendice de prompts).
Copia dados, saidas dos modelos, prompts e scripts; NAO copia PDFs nem textos completos de terceiros,
nem arquivos intermediarios de trabalho. Gera tambem Estudos_incluidos.csv e o README.md."""
import csv, json, os, shutil, ast

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
B = os.path.join(RAIZ, "Busca")
S = os.path.join(B, "exportacoes", "saida")
D = os.path.join(RAIZ, "Material_Suplementar")
PRESERVA = (".git", ".gitattributes", ".gitignore", "LICENSE")  # a pasta e o repositorio git publicado: nunca apagar
if os.path.isdir(D):
    for nome in os.listdir(D):
        if nome in PRESERVA:
            continue
        alvo = os.path.join(D, nome)
        shutil.rmtree(alvo) if os.path.isdir(alvo) else os.remove(alvo)
else:
    os.makedirs(D)


def copia(orig, dest, ignora=()):
    destino = os.path.join(D, dest)
    if os.path.isdir(orig):
        shutil.copytree(orig, destino, ignore=shutil.ignore_patterns(*ignora, "__pycache__", "*.pyc"))
    else:
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        shutil.copy2(orig, destino)


# 01 protocolo
copia(os.path.join(B, "INSTRUCOES_EXPORTACAO.md"), "01_Protocolo_e_buscas/INSTRUCOES_EXPORTACAO.md")
copia(os.path.join(B, "Avaliacao_String_de_Busca.md"), "01_Protocolo_e_buscas/Avaliacao_String_de_Busca.md")
copia(os.path.join(B, "exportacoes", "LEIA-ME.txt"), "01_Protocolo_e_buscas/exportacoes_das_bases/LEIA-ME.txt")
for f in sorted(os.listdir(os.path.join(B, "exportacoes"))):
    if f.endswith(".bib"):
        copia(os.path.join(B, "exportacoes", f), "01_Protocolo_e_buscas/exportacoes_das_bases/" + f)
# 02 triagem
for f in ("corpus_unificado.csv", "corpus_unificado.json", "corpus_rotulado.json", "descartes_objetivos.csv", "resumo_importacao.json",
          "justificativas_autor.json", "sensibilidade.json", "estatisticas.json"):
    copia(os.path.join(S, f), "02_Triagem_por_titulo_e_resumo/" + f)
copia(os.path.join(B, "triagem_completa.csv"), "02_Triagem_por_titulo_e_resumo/triagem_completa.csv")
copia(os.path.join(S, "lotes"), "02_Triagem_por_titulo_e_resumo/saidas_1a_classificacao_lotes")
copia(os.path.join(S, "duvidas"), "02_Triagem_por_titulo_e_resumo/saidas_casos_em_duvida")
copia(os.path.join(S, "segunda_ia"), "02_Triagem_por_titulo_e_resumo/saidas_segunda_IA_e_terceira_IA")
copia(os.path.join(S, "facetas_2a_ia"), "03_Extracao_de_dados/saidas_segunda_IA_facetas")
# 03 extracao (sem textos completos nem versoes intermediarias)
copia(os.path.join(S, "extracao"), "03_Extracao_de_dados/extracao",
      ignora=("textos", "estudos_extraidos_antes_*", "download_resultado.json", "acesso_aberto_s2.json"))
copia(os.path.join(S, "justificativas_texto_completo.json"), "03_Extracao_de_dados/justificativas_texto_completo.json")
# 04 snowballing
copia(os.path.join(S, "snowballing_refeito_2026-12-03"), "04_Snowballing/snowballing_refeito_2026-12-03")
copia(os.path.join(S, "snowballing"), "04_Snowballing/snowballing_anterior")
# 05 prompts e registro no Parsifal
copia(os.path.join(B, "prompts"), "05_Prompts")
copia(os.path.join(B, "Parsifal"), "06_Registro_no_Parsifal")
# 07 scripts
copia(os.path.join(B, "scripts"), "07_Scripts")

# lista dos incluidos, com os dados extraidos
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_unificado.json"), encoding="utf-8"))}
rot = {r["id"]: r["d"] for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
ext = [e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8")) if rot[e["id"]] == "I"]


def lista(v):
    if isinstance(v, list):
        return "; ".join(str(x) for x in v)
    return "" if v is None else str(v)


def autores(v):
    if isinstance(v, str):
        try:
            v = ast.literal_eval(v)
        except Exception:
            v = [v]
    return "; ".join(a for a in v or [] if isinstance(a, str))


with open(os.path.join(D, "Estudos_incluidos.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["id", "autores", "ano", "titulo", "veiculo", "doi", "bases", "tipo_pesquisa", "fase", "tarefa", "abordagens", "modelo_categoria", "modelos", "avaliacao", "desafios"])
    for e in sorted(ext, key=lambda x: x["id"]):
        r = corpus[e["id"]]
        w.writerow([e["id"], autores(r.get("authors")), r.get("year"), r.get("title"), r.get("venue"), e.get("doi") or r.get("doi"), lista(e.get("bases")),
                    lista(e.get("tipo_pesquisa")), lista(e.get("fase")), lista(e.get("tarefa")), lista(e.get("abordagens")),
                    lista(e.get("modelo_categoria")), lista(e.get("modelos")), lista(e.get("avaliacao")), lista(e.get("desafios"))])
print("incluidos no CSV:", len(ext))

readme = """# Material suplementar: Uso de LLMs no Ciclo de Vida da Arquitetura de Microsserviços (mapeamento sistemático)

Este material reúne os dados, as saídas dos modelos de linguagem, os *prompts* e os *scripts* usados no mapeamento sistemático
descrito no trabalho de conclusão de curso de Lucas Ivanov Costa (Unioeste, Cascavel, 2026; orientador: Ivonei Freitas da Silva).
Ele corresponde ao Apêndice C do trabalho (Prompts utilizados com os modelos de linguagem) e permite refazer o processo a partir dos arquivos de origem.

Estado: 3 de dezembro de 2026. Conjunto final: 223 estudos incluídos.

## O que NÃO está aqui
- Os PDFs e os textos completos dos estudos (direitos autorais das editoras). Os estudos são identificados pelo DOI no arquivo `Estudos_incluidos.csv`.
- Arquivos intermediários de trabalho e cópias de versões anteriores.

## Estrutura
| Pasta ou arquivo | Conteúdo | Seção do trabalho |
|---|---|---|
| `Estudos_incluidos.csv` | Os 223 estudos incluídos, com os dados extraídos (separador `;`, UTF-8) | Apêndice B, Cap. 5 |
| `01_Protocolo_e_buscas/` | Strings de busca, avaliação da string e as exportações brutas de cada base (Scopus, IEEE Xplore, ACM via OpenAlex), buscas de 2 de outubro de 2026 | 3.4, 4.1 |
| `02_Triagem_por_titulo_e_resumo/` | Registros unificados (1.206 para 889 únicos), decisão de cada registro (`corpus_rotulado.json`), saídas dos modelos por lote (primeira classificação, casos em dúvida, segunda e terceira IA) | 4.2 a 4.6 |
| `03_Extracao_de_dados/` | Dados extraídos por estudo (`extracao/estudos_extraidos.json`), justificativas das exclusões após a leitura do texto completo, ajustes manuais e a classificação independente das facetas em 100 estudos | 4.8, 5 |
| `04_Snowballing/` | Candidatos do snowballing no OpenAlex: a execução anterior e a refeita a partir dos estudos aprovados | 3.6, 4.7 |
| `05_Prompts/registro_prompts.json` | Os *prompts* P1 a P16 enviados aos modelos, em formato legível por programas | Apêndice C |
| `06_Registro_no_Parsifal/` | Arquivos usados para registrar o protocolo e as decisões no Parsifal | 3.5 |
| `07_Scripts/` | *Scripts* em Python usados em cada etapa (importação, triagem, conferência de trechos, números e figuras) | Apêndice de código |

## Como as etapas se ligam aos arquivos
1. Busca: `01_Protocolo_e_buscas/exportacoes_das_bases/*.bib`.
2. Unificação e remoção de duplicatas: `02_Triagem.../corpus_unificado.csv` e `resumo_importacao.json`.
3. Triagem por título e resumo: `02_Triagem.../saidas_1a_classificacao_lotes/` e `corpus_rotulado.json` (campo `d`: I = incluído, E = excluído).
4. Casos em dúvida e segunda IA: `saidas_casos_em_duvida/` e `saidas_segunda_IA_e_terceira_IA/`.
5. Extração e leitura do texto completo: `03_Extracao_de_dados/`.
6. Lista final: `Estudos_incluidos.csv`.

## Observações
- Os modelos usados foram da família Claude (Anthropic). O modelo foi uma ferramenta de apoio; os critérios foram definidos no protocolo e a decisão final foi do pesquisador.
- Os caminhos de arquivo que aparecem nos *prompts* e nos *scripts* são os do computador usado no trabalho.
- Repetir as buscas hoje pode dar contagens diferentes das registradas, porque as bases são atualizadas.

## Como citar
Repositório: https://github.com/LucasIvanov/Estudos_Realizados_TCC

Falta definir: licença dos dados e dos *scripts* (por exemplo, CC BY 4.0 e MIT) e, se desejado, um DOI permanente (por exemplo, pelo Zenodo).
"""
with open(os.path.join(D, "README.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(readme)

# documentos de texto do repositorio: versoes proprias para publicacao (Busca/docs_repositorio),
# no lugar das notas de trabalho
DOCS = os.path.join(B, "docs_repositorio")
os.remove(os.path.join(D, "01_Protocolo_e_buscas", "INSTRUCOES_EXPORTACAO.md"))
copia(os.path.join(DOCS, "Strings_de_busca.md"), "01_Protocolo_e_buscas/Strings_de_busca.md")
shutil.copy2(os.path.join(DOCS, "Avaliacao_String_de_Busca.md"), os.path.join(D, "01_Protocolo_e_buscas", "Avaliacao_String_de_Busca.md"))
shutil.copy2(os.path.join(DOCS, "exportacoes_LEIA-ME.txt"), os.path.join(D, "01_Protocolo_e_buscas", "exportacoes_das_bases", "LEIA-ME.txt"))
shutil.copy2(os.path.join(DOCS, "README.md"), os.path.join(D, "README.md"))
shutil.copy2(os.path.join(DOCS, "LICENSE"), os.path.join(D, "LICENSE"))
shutil.copy2(os.path.join(DOCS, "LICENSE_SCRIPTS_MIT"), os.path.join(D, "07_Scripts", "LICENSE"))
pars = os.path.join(D, "06_Registro_no_Parsifal")
os.remove(os.path.join(pars, "00_COMO_USAR.md"))
shutil.copy2(os.path.join(DOCS, "Parsifal_LEIA-ME.md"), os.path.join(pars, "LEIA-ME.md"))
ant = os.path.join(pars, "protocolo_para_colar.md")
novo = os.path.join(pars, "protocolo_no_parsifal.md")
t = open(ant, encoding="utf-8").read()
a = "# Protocolo para colar no Parsifal"
assert a in t
t = t.replace(a, "# Protocolo registrado no Parsifal")
t = t.replace("Cada bloco abaixo corresponde a uma tela do Parsifal (Planning). Copie o texto e cole no campo indicado.",
              "Cada bloco abaixo corresponde a uma tela do Parsifal (Planning) e reproduz o que foi registrado no campo.")
open(novo, "w", encoding="utf-8", newline="\n").write(t)
os.remove(ant)
# scripts avulsos de trabalho, sem papel no processo
for f in os.listdir(os.path.join(D, "07_Scripts")):
    if f.startswith("_") or f == "gerar_kit_parsifal.py":
        os.remove(os.path.join(D, "07_Scripts", f))

# resumo
n = 0
tam = 0
for raiz, _, arqs in os.walk(D):
    for a in arqs:
        n += 1
        tam += os.path.getsize(os.path.join(raiz, a))
print("arquivos:", n, "| %.1f MB" % (tam / 1e6))
