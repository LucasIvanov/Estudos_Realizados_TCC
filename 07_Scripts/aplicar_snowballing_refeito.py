#!/usr/bin/env python3
"""Aplica o snowballing refeito a partir dos 223 aprovados (snowballing_refeito_2026-12-03).
- Move a pasta snowballing antiga para snowballing_anterior e coloca a refeita em snowballing (resumo.json, candidatos.json, decisoes.json),
  para que gerar_numeros_tex.py leia a execucao vigente.
- Os 17 candidatos com proposta de inclusao recebem os ids E0886 a E0902 (ids_snowballing_refeito.json), origem = 'snowballing'.
  O E0895 nao teve o texto completo obtido: entra como excluido por CE-2 (como os demais sem texto completo).
- Os 16 com texto vao para extracao/chunk_sb.json (extracao pelo resumo, prompt P9) e entram em estudos_extraidos.json depois (incorporar_extracao_sb.py).
Idempotente."""
import json, os, shutil

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
NOVO = os.path.join(S, "snowballing_refeito_2026-12-03")
SN = os.path.join(S, "snowballing")
ANT = os.path.join(S, "snowballing_anterior")
SEM_TEXTO = {"E0895"}

if not os.path.exists(ANT):
    shutil.move(SN, ANT)
os.makedirs(SN, exist_ok=True)
cand = json.load(open(os.path.join(NOVO, "candidatos.json"), encoding="utf-8"))
tri = json.load(open(os.path.join(NOVO, "triagem_proposta.json"), encoding="utf-8"))
ids = json.load(open(os.path.join(NOVO, "ids_snowballing_refeito.json"), encoding="utf-8"))
shutil.copy(os.path.join(NOVO, "resumo.json"), os.path.join(SN, "resumo.json"))
shutil.copy(os.path.join(NOVO, "candidatos.json"), os.path.join(SN, "candidatos.json"))
por_idx = {v["idx"]: k for k, v in ids.items()}
decisoes = []
for t in tri:
    d = dict(doi=t["doi"], title=t["title"], year=t["year"], direcao=t["direcao"], decisao=t["decisao"], criterio=t.get("criterio", ""), nota=t.get("nota", ""))
    if t["idx"] in por_idx:
        d["id"] = por_idx[t["idx"]]
    decisoes.append(d)
json.dump(decisoes, open(os.path.join(SN, "decisoes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

rot_p, uni_p = os.path.join(S, "corpus_rotulado.json"), os.path.join(S, "corpus_unificado.json")
rot, uni = (json.load(open(p, encoding="utf-8")) for p in (rot_p, uni_p))
ja = {r["id"] for r in rot}
chunk = []
for eid, v in ids.items():
    c = cand[v["idx"]]
    if eid in ja:
        if eid not in SEM_TEXTO:
            chunk.append(dict(id=eid, title=c["title"], year=c["year"], venue=c["venue"] or "", keywords="", abstract=c["abstract"]))
        continue
    conf = c["tipo"] in ("conference-paper", "proceedings-article")
    venue = c["venue"] or ("Simpósio Brasileiro de Componentes, Arquiteturas e Reutilização de Software (SBCARS)" if eid == "E0886" else "")
    base = dict(id=eid, title=c["title"], year=str(c["year"]), venue=venue, doi=c["doi"], abstract=c["abstract"] or "", keywords="",
                authors=repr(c["authors"]), tipo_bib="conference" if conf else "article", document_type="conference paper" if conf else "article",
                language="english", base="Snowballing", bases=repr(["Snowballing (OpenAlex)"]), origem="snowballing", direcao_snowballing=repr(c["direcao"]))
    uni.append(dict(base, chave_original=eid))
    extra = dict(d="I", d_final="I", d_triagem="I", r_="SNOWBALLING", n=v["nota_triagem"],
                 rotulo_origem="snowballing (triagem por titulo e resumo assistida por modelo de linguagem)",
                 has_abstract=str(bool(c["abstract"])), tipo_veiculo="conferencia" if conf else "periodico")
    if eid in SEM_TEXTO:
        extra.update(d="E", d_final="E", r_="CE-2", r_antes_acesso="CI-1", excl_acesso="True")
    rot.append(dict(base, **extra))
    if eid not in SEM_TEXTO:
        chunk.append(dict(id=eid, title=c["title"], year=c["year"], venue=venue, keywords="", abstract=c["abstract"]))
for p, d in ((rot_p, rot), (uni_p, uni)):
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(chunk, open(os.path.join(S, "extracao", "chunk_sb.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("novos no corpus:", len(ids), "| no chunk_sb:", len(chunk), "| corpus:", len(rot), "| incluidos (d=I):", sum(1 for r in rot if r["d"] == "I"))
