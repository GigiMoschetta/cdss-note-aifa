#!/usr/bin/env python3
"""Riestrae il testo di un PDF correggendo le legature che il PDF dichiara male.

Alcuni PDF composti con Calibri dichiarano le legature «ti», «tt» e «tti» con un
carattere sbagliato: pdftotext restituisce U+FFFD al posto di «ti» e una sola «t»
al posto di «tt» («tra�amento», «rispeto»). L'errore sta nel PDF, non
nell'estrattore. Qui ogni carattere viene ricondotto al suo glifo e i glifi delle
legature vengono riscritti per esteso.

Uso: python3 -I ripara_legature.py <file.pdf> <uscita.txt>
Richiede PyMuPDF. Le pagine sono separate da un salto pagina, come nei testi in text/.
La legatura giusta per ogni glifo sospetto è scelta per confronto con le parole degli
altri testi del corpus; se nessuna candidata supera il 90% il programma si ferma.
"""
import sys, collections, re, glob, os, unicodedata
import pymupdf

def tabella_glifi(doc):
    """Per ogni (font, glifo): carattere dichiarato, occorrenze, larghezza media."""
    st = collections.defaultdict(lambda: [0, 0.0, None])
    for p in doc:
        for sp in p.get_texttrace():
            for u, gid, orig, bbox in sp["chars"]:
                k = (sp["font"], gid)
                st[k][0] += 1; st[k][1] += (bbox[2] - bbox[0]) / sp["size"]; st[k][2] = chr(u)
    return {k: (v[2], v[0], v[1] / v[0]) for k, v in st.items()}

CANDIDATE = ["ti", "tt", "tti", "ft", "fi", "fl", "ff", "ffi", "ffl", "tf", "t"]

def glifi_sospetti(tab):
    """Glifi dichiarati U+FFFD o U+019F, e glifi dichiarati «t» ma molto più larghi della «t» più frequente."""
    sosp = set()
    per_font = collections.defaultdict(dict)
    for (font, gid), v in tab.items(): per_font[font][gid] = v
    for font, g in per_font.items():
        ts = [(n, w, gid) for gid, (c, n, w) in g.items() if c == "t"]
        w_t = max(ts)[1] if ts else None
        for gid, (c, n, w) in g.items():
            if c in "\ufffd\u019f" or (c == "t" and w_t and w / w_t > 1.6): sosp.add((font, gid))
    return sosp

def correzioni(doc, tab, vocabolario):
    """Per ogni glifo sospetto prova tutte le legature candidate e sceglie quella che
    produce parole presenti nel vocabolario (le parole degli altri testi del corpus,
    estratti senza difetti). I glifi si risolvono dal più frequente al più raro, perché
    una parola può contenerne più d'uno. Sotto il 90% di parole riconosciute il
    programma si ferma: meglio nessun testo che un testo inventato."""
    sosp = glifi_sospetti(tab)
    corr, rapporto = {}, {}
    for k in sorted(sosp, key=lambda k: -tab[k][1]):
        parole = collections.Counter()
        for p in doc:
            gl = {}
            for sp in p.get_texttrace():
                for u, gid, orig, bbox in sp["chars"]:
                    gl[(round(orig[0], 1), round(orig[1], 1))] = (sp["font"], gid)
            for b in p.get_text("rawdict")["blocks"]:
                for l in b.get("lines", []):
                    seq = []
                    for sp in l["spans"]:
                        for ch in sp["chars"]:
                            g = gl.get((round(ch["origin"][0], 1), round(ch["origin"][1], 1)))
                            seq.append("\x00" if g == k else corr.get(g, "\x01" if g in sosp else ch["c"]))
                    for w in re.findall(r"[\w\x00\x01]+", "".join(seq)):
                        if "\x00" in w and "\x01" not in w: parole[w.lower()] += 1
        if not parole: raise SystemExit(f"glifo {k}: nessuna parola da verificare")
        esito = {c: sum(n for w, n in parole.items() if unicodedata.normalize("NFKC", w.replace("\x00", c)) in vocabolario) / sum(parole.values()) for c in CANDIDATE}
        migliore = max(esito, key=esito.get)
        if esito[migliore] < 0.9: raise SystemExit(f"glifo {k} non interpretato: {sorted(esito.items(), key=lambda x: -x[1])[:3]} {list(parole)[:5]}")
        corr[k] = migliore; rapporto[f"{k[0]}#{k[1]}"] = (migliore, sum(parole.values()), round(esito[migliore], 3))
    return corr, rapporto

def estrai(doc, corr):
    pagine = []
    for p in doc:
        gl = {}
        for sp in p.get_texttrace():
            for u, gid, orig, bbox in sp["chars"]:
                gl[(round(orig[0], 1), round(orig[1], 1))] = (sp["font"], gid)
        righe = []
        for b in p.get_text("rawdict")["blocks"]:
            for l in b.get("lines", []):
                s = ""
                for sp in l["spans"]:
                    for ch in sp["chars"]:
                        k = gl.get((round(ch["origin"][0], 1), round(ch["origin"][1], 1)))
                        s += corr.get(k, ch["c"])
                righe.append(s.rstrip())
            righe.append("")
        pagine.append("\n".join(righe).strip() + "\n")
    return "\f".join(pagine)

def vocabolario_corpus(escluso):
    """Parole dei testi estratti senza caratteri non interpretati, escluso il file in esame."""
    qui = os.path.dirname(os.path.abspath(__file__))
    voc = set()
    for f in glob.glob(os.path.join(qui, "..", "text", "*.txt")):
        if os.path.basename(f).startswith(escluso): continue
        t = unicodedata.normalize("NFKC", open(f, encoding="utf-8", errors="replace").read())
        if "\ufffd" in t: continue
        voc.update(w.lower() for w in re.findall(r"\w+", t))
    return voc

if __name__ == "__main__":
    doc = pymupdf.open(sys.argv[1])
    tab = tabella_glifi(doc)
    corr, rapporto = correzioni(doc, tab, vocabolario_corpus(os.path.basename(sys.argv[1])))
    testo = unicodedata.normalize("NFKC", estrai(doc, corr))
    assert "\ufffd" not in testo and "\u019f" not in testo, "restano caratteri non interpretati"
    open(sys.argv[2], "w", encoding="utf-8").write(testo)
    print("glifi corretti (legatura, occorrenze, quota di parole riconosciute):", rapporto, "| pagine:", len(doc), "| caratteri:", len(testo))
