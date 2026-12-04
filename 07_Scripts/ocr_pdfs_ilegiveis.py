#!/usr/bin/env python3
"""OCR (motor nativo do Windows) dos PDFs cujo texto interno e ilegivel (fonte sem mapeamento Unicode): E0257, E0365, E0523.
Renderiza cada pagina com pdftoppm (200 dpi), faz o OCR com ocr_windows.ps1 e regrava extracao/textos/<ID>.txt com os mesmos marcadores de pagina.
Uso: python ocr_pdfs_ilegiveis.py E0257 E0365 E0523"""
import os, re, subprocess, sys, tempfile

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PDFS = os.path.join(RAIZ, "Artigos", "Estudos_Primarios")
TXT = os.path.join(RAIZ, "Busca", "exportacoes", "saida", "extracao", "textos")
PS = os.path.join(RAIZ, "Busca", "scripts", "ocr_windows.ps1")
for i in sys.argv[1:]:
    pdf = os.path.join(PDFS, i + ".pdf")
    npg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True).stdout.decode("utf-8", "ignore")).group(1))
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "200", "-png", pdf, os.path.join(tmp, "p")], capture_output=True)
        saida = []
        for n in range(1, npg + 1):
            img = [f for f in os.listdir(tmp) if re.fullmatch(r"p-0*%d\.png" % n, f)][0]
            alvo = os.path.join(tmp, "p%d.txt" % n)
            subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", PS, os.path.join(tmp, img), alvo], capture_output=True)
            t = open(alvo, encoding="utf-8").read()
            saida.append("\n=== PÁGINA %d ===\n%s" % (n, t))
    open(os.path.join(TXT, i + ".txt"), "w", encoding="utf-8").write("".join(saida))
    print(i, npg, "paginas |", sum(len(s) for s in saida), "caracteres")
