#!/usr/bin/env python3
"""Estrategia A (decidida em 21/10/2026, apos orientacao do orientador): o mapeamento fica so com os estudos cujo texto completo foi lido.
Os incluidos sem texto completo (base_extracao = resumo) passam a excluidos por CE-2 (texto completo nao obtido). Marca d = E, r_ = CE-2,
excl_acesso = True e guarda a nota em n. Idempotente: se um estudo ganhar texto completo depois, volta a incluido.
Atualiza corpus_rotulado.json e corpus_unificado.json. Rodar depois de aplicar_exclusoes_texto_completo.py e consolidar_texto_completo.py."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
est = {e["id"]: e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8"))}
NOTA = " | excluido por texto completo nao obtido (21/10/2026): CE-2. O estudo cumpria os criterios pelo resumo, mas o texto completo nao foi obtido para leitura."
for nome in ("corpus_rotulado.json", "corpus_unificado.json"):
    p = os.path.join(S, nome)
    dados = json.load(open(p, encoding="utf-8"))
    marcados = restaurados = 0
    for r in dados:
        i = r["id"]
        lido = est.get(i, {}).get("base_extracao") == "texto_completo"
        if r.get("excl_acesso") and lido:
            r["d"] = "I"
            r["r_"] = r.get("r_antes_acesso", "CI-1")
            r["excl_acesso"] = False
            r["n"] = (r.get("n") or "").split(NOTA)[0]
            if "d_final" in r:
                r["d_final"] = "I"
            restaurados += 1
        elif r.get("d") == "I" and not r.get("excl_texto") and not lido and i in est:
            r["r_antes_acesso"] = r.get("r_")
            r["d"] = "E"
            r["r_"] = "CE-2"
            r["excl_acesso"] = True
            r["n"] = (r.get("n") or "").split(NOTA)[0] + NOTA
            if "d_final" in r:
                r["d_final"] = "E"
            marcados += 1
    json.dump(dados, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(nome, "| marcados:", marcados, "| restaurados:", restaurados, "| incluidos agora:", sum(1 for r in dados if r.get("d") == "I"))
