#!/usr/bin/env python3
"""Aplica as exclusoes decididas depois da leitura dos textos completos (justificativas_texto_completo.json): 10 de 13/10/2026 e, desde 05/11/2026,
os estudos da IEEE com escopo nao sustentado (E0010, E0165, E0248, E0532, E0709; marcados provisorio = True ate o autor decidir).
Marca d = E, r_ = criterio, excl_texto = True (para as contagens do fluxo nao misturarem com a triagem) e guarda a justificativa em n.
Reversivel: um estudo que sai do arquivo de justificativas volta a incluido (d = I) com o criterio anterior.
Atualiza corpus_rotulado.json e corpus_unificado.json. Idempotente."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
J = json.load(open(os.path.join(S, "justificativas_texto_completo.json"), encoding="utf-8"))
MARCA = " | exclusao na leitura do texto completo"
for nome in ("corpus_rotulado.json", "corpus_unificado.json"):
    p = os.path.join(S, nome)
    dados = json.load(open(p, encoding="utf-8"))
    n = rev = 0
    for r in dados:
        if r["id"] in J:
            j = J[r["id"]]
            if not r.get("excl_texto"):
                r["r_antes_texto"] = r.get("r_")
            r["d"] = "E"
            r["r_"] = j["criterio"]
            r["excl_texto"] = True
            r["excl_texto_provisoria"] = bool(j.get("provisorio"))
            base = (r.get("n") or "").split(MARCA)[0]
            r["n"] = base + MARCA + " (" + j.get("data", "13/10/2026") + (", provisória" if j.get("provisorio") else "") + "): " + j["criterio"] + ". " + j["evidencia"]
            if "d_final" in r:
                r["d_final"] = "E"
            n += 1
        elif r.get("excl_texto"):
            r["d"] = "I"
            r["r_"] = r.pop("r_antes_texto", "CI-1")
            r["excl_texto"] = False
            r["excl_texto_provisoria"] = False
            r["n"] = (r.get("n") or "").split(MARCA)[0]
            if "d_final" in r:
                r["d_final"] = "I"
            rev += 1
    json.dump(dados, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(nome, "| registros marcados:", n, "| revertidos:", rev)
