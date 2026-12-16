#!/usr/bin/env python3
"""Lettura ottica di un PDF fatto di sole immagini.

Uso: python3 -I lettura_ottica.py <file.pdf> <uscita.txt>
Richiede pdftoppm (poppler) e tesseract con la lingua italiana. Le pagine sono separate
da un salto pagina, come nei testi in text/. Il risultato va in text_ocr/: è un testo
letto da un programma di riconoscimento, può contenere errori di lettura e non va
usato come citazione senza confronto con l'immagine.
"""
import os, subprocess, sys, tempfile
pdf, out = sys.argv[1], sys.argv[2]
with tempfile.TemporaryDirectory() as d:
    subprocess.run(["pdftoppm", "-r", "300", "-gray", pdf, os.path.join(d, "p")], check=True)
    pagine = []
    for f in sorted(os.listdir(d)):
        r = subprocess.run(["tesseract", os.path.join(d, f), "-", "-l", "ita", "--psm", "4"], capture_output=True, text=True, check=True)
        pagine.append(r.stdout.strip() + "\n")
open(out, "w", encoding="utf-8").write("\f".join(pagine))
print(len(pagine), "pagine,", sum(len(p) for p in pagine), "caratteri")
