#!/usr/bin/env python3
"""Extrai dos logs das conversas do Claude Code os prompts enviados aos subagentes (triagem, extracao, leitura) e junta os prompts
da segunda IA (arquivos em saida/segunda_ia). Grava Busca/prompts/registro_prompts.json, usado no Apendice de prompts.
Os logs ficam em ~/.claude/projects/<projeto>/*.jsonl; o script so precisa rodar uma vez (o JSON fica no repositorio)."""
import glob, json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LOGS = os.path.expanduser("~/.claude/projects/C--Users-Ebcon-Desktop-LucasIvanovCosta/*.jsonl")
SEG = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "segunda_ia")
OUT = os.path.join(RAIZ, "Busca", "prompts")
os.makedirs(OUT, exist_ok=True)

# descricao do agente -> (id, etapa, lotes que usaram o mesmo texto, incluir no apendice com o texto integral?)
ETAPAS = {
    "Triagem título/resumo - lote 1": ("P1", "Triagem preliminar por título e resumo (avaliação da string, via OpenAlex)", "lotes 1 a 8, mesmo texto, com outro arquivo de entrada e de saída", True),
    "Re-triagem independente (amostra)": ("P2", "Segunda classificação independente da triagem preliminar (amostra de 100)", "uma amostra", True),
    "Fichamento: microsserviços (arquitetura)": ("P3", "Leitura dos artigos do referencial teórico (fichamento)", "7 fichamentos, com o mesmo roteiro e listas diferentes de artigos; aqui, o primeiro", True),
    "Triagem oficial - lote 1": ("P4", "Triagem inicial oficial por título e resumo (busca nas bases)", "lotes 1 a 3, mesmo texto, com outro arquivo", True),
    "Triagem oficial - lote 4": ("P5", "Triagem inicial oficial, lotes 4 e 5 (variação do texto)", "lotes 4 e 5, mesmo texto", True),
    "Refazer triagem do lote 4": ("P6", "Retrabalho do lote 4, com leitura integral do resumo", "lote 4", True),
    "Checagem independente em amostra": ("P7", "Segunda classificação independente da triagem oficial (amostra de 100)", "uma amostra", True),
    "Resolver dúvidas - lote d1": ("P8", "Segunda leitura dos casos em dúvida (regra de desempate)", "lotes d1 a d3, mesmo texto", True),
    "Extração de dados - lote x1": ("P9", "Extração dos dados a partir do resumo", "lotes x1 a x4, mesmo texto", True),
    "Leitura de texto completo - grupo a": ("P10", "Leitura do texto completo dos estudos de acesso aberto", "grupos a e b (o grupo c tem pequena variação)", True),
}
vistos = {}
for f in sorted(glob.glob(LOGS)):
    for ln in open(f, encoding="utf-8"):
        try:
            o = json.loads(ln)
        except Exception:
            continue
        c = (o.get("message") or {}).get("content")
        if not isinstance(c, list):
            continue
        for it in c:
            if isinstance(it, dict) and it.get("type") == "tool_use" and it.get("name") in ("Agent", "Task"):
                d = it["input"].get("description")
                if d in ETAPAS and d not in vistos:
                    vistos[d] = dict(data=o.get("timestamp", "")[:10], texto=it["input"]["prompt"])
reg = []
for d, (pid, etapa, lotes, incl) in ETAPAS.items():
    if d in vistos:
        reg.append(dict(id=pid, etapa=etapa, lotes=lotes, data=vistos[d]["data"], executor="subagente do Claude Code, Claude Sonnet 5.5 (claude-sonnet-5-5, modelo herdado da sessão), Anthropic", texto=vistos[d]["texto"]))
for pid, arq, etapa in (("P11", "prompt_triagem_1.txt", "Segunda IA: triagem inicial independente dos 883 registros"),
                        ("P13", "prompt_opus.txt", "Terceira IA: releitura das divergências (43 incluídos pela primeira IA e não pela segunda; 206 excluídos pela primeira e incluídos pela segunda)"),
                        ("P12", "prompt_duvidas_1.txt", "Segunda IA: resolução independente dos 187 casos em dúvida")):
    p = os.path.join(SEG, arq)
    if os.path.exists(p):
        reg.append(dict(id=pid, etapa=etapa, lotes=("43 registros em 1 lote e 206 em 4 lotes de 52, 52, 52 e 50 (38 já classificados foram reaproveitados); mesmo texto, outro arquivo" if pid == "P13" else "triagem: 5 lotes; dúvidas: 2 lotes (mesmo texto, outro arquivo)"), data="2026-10-05",
                        executor=("subagente do Claude Code, Claude Opus 5.5 (claude-opus-5-5), Anthropic, diferente dos anteriores" if pid == "P13" else "subagente do Claude Code, Claude Haiku 4.5 (claude-haiku-4-5-20251001), Anthropic, diferente do usado na primeira classificação"), texto=open(p, encoding="utf-8").read()))
pf = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "facetas_2a_ia", "prompt_facetas_1.txt")
if os.path.exists(pf):
    reg.append(dict(id="P14", etapa="Segunda IA: classificação independente das facetas em 100 estudos (amostra sorteada)", lotes="2 lotes de 50 estudos (mesmo texto, outro arquivo)", data="2026-10-09",
                    executor="subagente do Claude Code, Claude Haiku 5.5 (claude-haiku-5-5), Anthropic, diferente do usado na extração original", texto=open(pf, encoding="utf-8").read()))
pd = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "extracao", "prompt_texto_completo_d1.txt")
if os.path.exists(pd):
    reg.append(dict(id="P15", etapa="Leitura do texto completo de mais 72 estudos (PDFs obtidos pelo autor)", lotes="10 lotes (d1 a d6, e1, e2, f1 e f2) de 5 a 9 estudos, mesmo texto, com outra lista de estudos e outro arquivo de saída", data="2026-10-13 e 2026-10-14",
                    executor="subagente do Claude Code, Claude Sonnet 5.5 (claude-sonnet-5-5, modelo herdado da sessão), Anthropic", texto=open(pd, encoding="utf-8").read()))
pg = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "extracao", "prompt_texto_completo_g1.txt")
if os.path.exists(pg):
    reg.append(dict(id="P16", etapa="Leitura do texto completo dos 142 estudos da IEEE obtidos em novembro (PDFs do autor), com verificação de escopo", lotes="15 lotes (g1 a g15), 14 de 10 ou 11 estudos e o último com 1 estudo (o PDF correto do E0537 só chegou depois), mesmo texto, com outra lista de estudos e outro arquivo de saída; igual ao P15, mais o item 7 (escopo)", data="2026-11-05",
                    executor="subagente do Claude Code, Claude Sonnet 5.5 (claude-sonnet-5-5, modelo herdado da sessão), Anthropic", texto=open(pg, encoding="utf-8").read()))
reg.sort(key=lambda r: int(r["id"][1:]))
json.dump(reg, open(os.path.join(OUT, "registro_prompts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("prompts registrados:", [r["id"] for r in reg])
