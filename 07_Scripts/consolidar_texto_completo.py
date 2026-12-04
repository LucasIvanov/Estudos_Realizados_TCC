#!/usr/bin/env python3
"""Consolida a leitura de texto completo (texto_completo_a/b/c.json) nos estudos extraidos."""
import collections, glob, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "extracao")
est = json.load(open(os.path.join(S, "estudos_extraidos.json"), encoding="utf-8"))
tc = {}
for f in sorted(glob.glob(os.path.join(S, "texto_completo_*.json"))):
    for o in json.load(open(f, encoding="utf-8")):
        tc[o["id"]] = o
C = collections.Counter
n_corr = 0
for e in est:
    t = tc.get(e["id"])
    e["base_extracao"] = "texto_completo" if t else "resumo"
    if not t:
        continue
    e["texto_completo"] = t
    ms = t.get("modelos") or []
    api = any(m.get("acesso") == "api_proprietaria" for m in ms)
    aberto = any(m.get("acesso") == "aberto_local" for m in ms)
    if ms:
        e["modelos"] = [m["nome"] for m in ms]
        e["modelo_categoria"] = "ambos" if (api and aberto) else "proprietario_api" if api else "aberto_local" if aberto else e["modelo_categoria"]
    e["desafios_texto_completo"] = sorted({d["categoria"] for d in t.get("desafios_declarados", [])})
    if t.get("correcao_da_classificacao"):
        n_corr += 1
# ajustes manuais do autor (fase, abordagens, recorte de desafios): ver ajustes_manuais.json
aj_p = os.path.join(S, "ajustes_manuais.json")
if os.path.exists(aj_p):
    aj = json.load(open(aj_p, encoding="utf-8"))
    for e in est:
        i = e["id"]
        if i in aj.get("abordagens", {}):
            e.setdefault("abordagens_resumo", e.get("abordagens"))
            e["abordagens"] = aj["abordagens"][i]
        if i in aj.get("tipo_pesquisa", {}):
            e.setdefault("tipo_pesquisa_resumo", e.get("tipo_pesquisa"))
            e["tipo_pesquisa"] = aj["tipo_pesquisa"][i]
        if i in aj.get("avaliacao", {}):
            e.setdefault("avaliacao_resumo", e.get("avaliacao"))
            e["avaliacao"] = aj["avaliacao"][i]
        if i in aj.get("fase", {}):
            e.setdefault("fase_resumo", e.get("fase"))
            e["fase"] = aj["fase"][i]
        if i in aj.get("sem_correcao_efetiva", []) and e.get("texto_completo") and e["texto_completo"].get("correcao_da_classificacao"):
            e["texto_completo"]["observacao_leitor"] = e["texto_completo"]["correcao_da_classificacao"]
            e["texto_completo"]["correcao_da_classificacao"] = ""
        if i in aj.get("desafios_paginas_manter", {}) and e.get("texto_completo"):
            ds = e["texto_completo"].get("desafios_declarados", [])
            e["texto_completo"].setdefault("desafios_declarados_completos", ds)
            e["texto_completo"]["desafios_declarados"] = [d for d in e["texto_completo"]["desafios_declarados_completos"] if d["pagina"] in aj["desafios_paginas_manter"][i]]
            e["desafios_texto_completo"] = sorted({d["categoria"] for d in e["texto_completo"]["desafios_declarados"]})
json.dump(est, open(os.path.join(S, "estudos_extraidos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
lidos = [e for e in est if e["base_extracao"] == "texto_completo"]
decl = [d for e in lidos for d in e["texto_completo"].get("desafios_declarados", [])]
print("lidos na integra:", len(lidos), "| com correcao da classificacao por resumo:", n_corr)
print("desafios declarados:", len(decl), dict(C(d["categoria"] for d in decl).most_common()))
print("estudos que declaram ao menos 1 desafio:", sum(1 for e in lidos if e["texto_completo"].get("desafios_declarados")), "de", len(lidos))
print("estudos por categoria (prevalencia):", dict(C(c for e in lidos for c in e["desafios_texto_completo"]).most_common()))
print("categoria do modelo (24 lidos, apos texto completo):", dict(C(e["modelo_categoria"] for e in lidos).most_common()))
antes = {"nao_informado": sum(1 for e in lidos if e.get("modelos") == [] )}
print("modelos nomeados (24 lidos):", C(m for e in lidos for m in e["modelos"]).most_common(14))
print("ferramentas mais citadas:", C(f for e in lidos for f in e["texto_completo"].get("ferramentas", [])).most_common(12))
casos = [(i, tc[i]["correcao_da_classificacao"]) for i in ("E0465", "E0881", "E0112", "E0200")]
# acrescenta os casos de escopo a pasta Para_Conferir
alvo = os.path.join(RAIZ, "Para_Conferir", "04_Casos_de_Fronteira.md")
extra = ["", "## Dúvidas de escopo levantadas pela leitura do texto completo", "",
         "A leitura dos textos completos sugere rever a inclusão destes estudos. Decida Manter ou Excluir.", ""]
por_id = {e["id"]: e for e in est}
for i, txt in casos:
    e = por_id[i]
    extra += ["- %s | %s | %s\n  Motivo: %s\n  Link: https://doi.org/%s\n  Decisão: ______" % (i, e["year"], e["title"][:90], txt[:400], e["doi"])]
if "Dúvidas de escopo levantadas" not in (open(alvo, encoding="utf-8").read() if os.path.exists(alvo) else ""):
    open(alvo, "a", encoding="utf-8").write("\n".join(extra) + "\n")
print("casos de escopo adicionados a", alvo)
