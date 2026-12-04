#!/usr/bin/env python3
"""Baixa os PDFs de acesso aberto (links indicados pelo OpenAlex) dos estudos incluidos para Artigos/Estudos_Primarios/ e extrai o texto."""
import json, os, re, subprocess, sys, time, unicodedata, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(RAIZ, "Busca", "exportacoes", "saida")
PDFS = os.path.join(RAIZ, "Artigos", "Estudos_Primarios")
TXT = os.path.join(S, "extracao", "textos")
os.makedirs(PDFS, exist_ok=True)
os.makedirs(TXT, exist_ok=True)
corpus = {r["id"]: r for r in json.load(open(os.path.join(S, "corpus_rotulado.json"), encoding="utf-8"))}
est = [e for e in json.load(open(os.path.join(S, "extracao", "estudos_extraidos.json"), encoding="utf-8")) if corpus[e["id"]]["d"] == "I"]
cand = [e for e in est if e.get("oa_pdf")]
print("incluidos:", len(est), "| com link de PDF aberto:", len(cand))


def slug(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_")[:40]


ok, falha = [], []
for e in cand:
    autor = (corpus[e["id"]].get("authors") or ["X"])[0]
    sob = autor.split(",")[0] if "," in autor else autor.split()[-1]
    nome = "%s_%s_%s_%s" % (e["id"], slug(sob), e["year"], slug(e["title"])[:28])
    caminho = os.path.join(PDFS, nome + ".pdf")
    try:
        req = urllib.request.Request(e["oa_pdf"], headers={"User-Agent": "Mozilla/5.0 (compatible; tcc-msl/1.0)", "Accept": "application/pdf,*/*"})
        with urllib.request.urlopen(req, timeout=60) as r:
            dados = r.read()
        if dados[:5] != b"%PDF-" or len(dados) < 40000:
            raise ValueError("nao e PDF valido")
        open(caminho, "wb").write(dados)
        txt = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", caminho, "-"], capture_output=True).stdout.decode("utf-8", "replace")
        paginas = txt.split("\f")
        with open(os.path.join(TXT, e["id"] + ".txt"), "w", encoding="utf-8") as f:
            for i, p in enumerate(paginas, 1):
                if p.strip():
                    f.write("\n=== PÁGINA %d ===\n%s" % (i, p))
        ok.append((e["id"], nome, len(dados) // 1024, len(paginas) - 1))
    except Exception as ex:
        falha.append((e["id"], str(ex)[:60], e["oa_pdf"]))
    time.sleep(0.5)
print("baixados:", len(ok), "| falhas:", len(falha))
for i, n, kb, p in ok:
    print("  OK ", i, n, "%d KB, %d pag" % (kb, p))
for f in falha:
    print("  FALHA", f[0], f[1], f[2][:80])
json.dump({"ok": ok, "falha": falha}, open(os.path.join(S, "extracao", "download_resultado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
