#!/usr/bin/env python3
"""Aplica a triagem por titulo e resumo dos 9 candidatos do snowballing (ver snowballing_openalex.py).
Os incluidos recebem ids E0884 em diante, origem = 'snowballing' (ficam fora das contagens da busca) e extracao pelo resumo.
Os excluidos ficam so em snowballing/decisoes.json. Idempotente."""
import json, os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
SN = os.path.join(S, "snowballing")
cand = json.load(open(os.path.join(SN, "candidatos.json"), encoding="utf-8"))

# decisao por DOI: (decisao, criterio, nota). Triagem por titulo e resumo com apoio de modelo de linguagem; decisao final do autor.
DEC = {
    "10.1145/3501297": ("E", "CE-3", "Levantamento (estudo secundario) sem componente de LLM"),
    "10.1109/iwqos52092.2021.9521340": ("E", "CE-4", "Localizacao de causa-raiz por analise de traces, sem LLM"),
    "10.1007/978-3-031-15116-3_12": ("E", "CE-4", "Desenvolvimento generativo orientado a modelos (LEMMA); sem resumo no OpenAlex, sem indicio de LLM no titulo. CONFERIR"),
    "10.1145/3674726": ("E", "CE-4", "Analise de causa-raiz por correlacao de Spearman, sem LLM"),
    "10.1145/3660805": ("E", "CE-4", "Causa-raiz por deteccao de pontos de mudanca bayesiana, sem LLM"),
    "10.5220/0013391000003928": ("I", "", "LLMs geram microsservicos RESTful a partir de OpenAPI; avaliacao por entrevistas com 6 profissionais"),
    "10.1109/nca61908.2024.00034": ("E", "CE-4", "Diagnostico por gemeo digital parcial, sem LLM"),
    "10.21275/sr251102171820": ("E", "CE-4", "Artigo conceitual sobre IA agentica, sem LLM explicito no resumo (regra de desempate do protocolo). CONFERIR"),
    "10.5753/semish.2026.21828": ("I", "", "Agentes LLM orquestrados por MCP para analise de causa-raiz em Kubernetes; experimento controlado"),
}
EXT = {
    "10.5220/0013391000003928": dict(tipo_pesquisa="avaliacao", fase="desenvolvimento_testes", tarefa="geracao_de_codigo",
        abordagens=["prompts"], modelo_categoria="nao_informado", modelos=[], avaliacao="estudo_de_caso", desafios=["outro"],
        obs="LLMs geram especificacao OpenAPI e codigo de servidor com laco de realimentacao por logs; avaliado com 6 profissionais. Os profissionais citam limites em personalizacoes avancadas e projetos maiores."),
    "10.5753/semish.2026.21828": dict(tipo_pesquisa="avaliacao", fase="monitoramento_autoadaptacao", tarefa="analise_causa_raiz",
        abordagens=["multiagente"], modelo_categoria="proprietario_api", modelos=["Gemini 2.5 Flash"], avaliacao="experimento_quantitativo", desafios=["custo_recursos", "confiabilidade_alucinacao"],
        obs="Agentes LLM orquestrados por MCP; 360 execucoes; modelos menores com maior volatilidade de tokens e ciclos repetidos de chamadas de ferramenta."),
}
VENUE = {"10.5753/semish.2026.21828": "Anais do Seminário Integrado de Software e Hardware (SEMISH)"}

decisoes, novos = [], []
for c in cand:
    d, cr, nota = DEC[c["doi"]]
    decisoes.append(dict(doi=c["doi"], title=c["title"], year=c["year"], direcao=c["direcao"], decisao=d, criterio=cr, nota=nota))
    if d == "I":
        novos.append(c)
json.dump(decisoes, open(os.path.join(SN, "decisoes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

rot_p, uni_p, ext_p = (os.path.join(S, "corpus_rotulado.json"), os.path.join(S, "corpus_unificado.json"), os.path.join(S, "extracao", "estudos_extraidos.json"))
rot, uni, est = (json.load(open(p, encoding="utf-8")) for p in (rot_p, uni_p, ext_p))
ja = {r.get("doi") for r in rot}
prox = max(int(r["id"][1:]) for r in rot) + 1
modelo_est = next(e for e in est if not e.get("texto_completo"))
for c in novos:
    if c["doi"] in ja:
        continue
    i = "E%04d" % prox
    prox += 1
    venue = c["venue"] or VENUE.get(c["doi"], "")
    conf = c["tipo"] in ("conference-paper", "proceedings-article")
    base = dict(id=i, title=c["title"], year=str(c["year"]), venue=venue, doi=c["doi"], abstract=c["abstract"], keywords="",
                authors=repr(c["authors"]), tipo_bib="conference" if conf else "article", document_type="conference paper" if conf else "article",
                language="english", base="Snowballing", bases=repr(["Snowballing (OpenAlex)"]), origem="snowballing", direcao_snowballing=repr(c["direcao"]))
    uni.append(dict(base, chave_original=i))
    rot.append(dict(base, d="I", d_final="I", d_triagem="I", r_="SNOWBALLING", n=dict((x["doi"], x["nota"]) for x in decisoes)[c["doi"]],
                    rotulo_origem="snowballing (triagem por titulo e resumo assistida por modelo de linguagem)", has_abstract="True",
                    tipo_veiculo="conferencia" if conf else "periodico"))
    reg = {k: modelo_est.get(k) for k in modelo_est}
    reg.update(id=i, title=c["title"], year=c["year"], venue=venue, doi=c["doi"], keywords="", abstract=c["abstract"],
               tipo_veiculo="conferencia" if conf else "periodico", tipo_bib=base["tipo_bib"], document_type=base["document_type"],
               bases=["Snowballing (OpenAlex)"], fase_secundaria="", oa=False, oa_pdf="", base_extracao="resumo", **EXT[c["doi"]])
    est.append(reg)
est.sort(key=lambda e: e["id"])
for p, d in ((rot_p, rot), (uni_p, uni), (ext_p, est)):
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("candidatos:", len(cand), "| incluidos:", [c["doi"] for c in novos], "| total incluidos (d=I):", sum(1 for r in rot if r["d"] == "I"))
