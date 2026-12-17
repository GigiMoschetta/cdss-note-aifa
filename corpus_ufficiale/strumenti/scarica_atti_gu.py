#!/usr/bin/env python3
"""Scarica dalla Gazzetta Ufficiale il testo integrale degli atti sulle Note individuati da resolve_gu.py.
Uso: scarica_atti_gu.py <cartella_corpus>
Per ogni atto: albero degli articoli, ogni articolo e allegato in HTML, testo riunito in gu_atti/<codice>.txt.
Aggiorna grafo.json e scrive gu_atti/indice.json. Ripartibile."""
import sys, os, re, json, html, time, hashlib, subprocess

OUT = sys.argv[1]
GU = "https://www.gazzettaufficiale.it"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
D = f"{OUT}/gu_atti"
os.makedirs(D, exist_ok=True)


def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 300:
        return True
    for i in range(3):
        r = subprocess.run(["curl", "-s", "-L", "-m", "90", "-A", UA, "-o", dest, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        time.sleep(1.2)
        if r.stdout.strip() == "200" and os.path.getsize(dest) > 300:
            return True
        time.sleep(3 * (i + 1))
    return False


def text_of(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
    m = re.search(r'(?s)<pre.*?</pre>', t)
    body = "\n".join(re.findall(r"(?s)<pre.*?</pre>", t)) if m else t
    body = re.sub(r"<br\s*/?>", "\n", body)
    return html.unescape(re.sub(r"<[^>]+>", "", body)).strip()


G = json.load(open(f"{OUT}/grafo.json", encoding="utf-8"))
idx = {}
# Atti recenti che nessun documento del corpus cita per numero di Gazzetta: aggiunti a mano, con la fonte.
EXTRA = [
    {"data": "2026-03-07", "numero": 55, "codice_redazionale": "26A01195",
     "titolo": "Istituzione della Nota AIFA N01 e contestuale abrogazione delle Note AIFA n. 1 e 48 (Determina Pres. 238/2026)"},
]
# Atti trovati dal controllo degli aggiornamenti nei numeri nuovi della Gazzetta
np_ = f"{OUT}/aggiornamenti/gazzetta_nuovi_atti.json"
if os.path.exists(np_):
    for cod, v in json.load(open(np_, encoding="utf-8")).items():
        if cod not in [e["codice_redazionale"] for e in EXTRA]:
            EXTRA.append({"data": v["data"], "numero": v["numero"], "codice_redazionale": cod, "titolo": v["titolo"]})
ids = {n["id"] for n in G["nodes"]}
for e in EXTRA:
    nid = f"gu:{e['data']}:n{e['numero']}"
    node = next((n for n in G["nodes"] if n["id"] == nid), None)
    if node is None:
        node = {"id": nid, "tipo": "Gazzetta Ufficiale", "numero": e["numero"], "data": e["data"],
                "url_eli": f"{GU}/eli/gu/{e['data'].replace('-', '/')}/{e['numero']}/sg/html", "risolto": True,
                "citazioni": 0, "indice_scaricato": False, "aggiunto_dal_controllo": True, "atti_sulle_note": []}
        G["nodes"].append(node)
    if e["codice_redazionale"] not in [a.get("codice_redazionale") for a in node.get("atti_sulle_note", [])]:
        node.setdefault("atti_sulle_note", []).append({"titolo": e["titolo"], "codice_redazionale": e["codice_redazionale"]})
        node["risolto"] = True
for n in G["nodes"]:
    if n.get("tipo") != "Gazzetta Ufficiale":
        continue
    for a in n.get("atti_sulle_note", []):
        cod = a.get("codice_redazionale")
        if not cod:
            continue
        ad = f"{D}/{cod}"
        os.makedirs(ad, exist_ok=True)
        q = f"atto.dataPubblicazioneGazzetta={n['data']}&atto.codiceRedazionale={cod}"
        albero = f"{ad}/albero.html"
        if not get(f"{GU}/atto/serie_generale/caricaAlberoArticoli/originario?{q}", albero):
            a["testo"] = None; print("ERRORE albero", cod, flush=True); continue
        hrefs = []
        for h in re.findall(r'href="(/atto/serie_generale/caricaArticolo\?[^"]+)"', open(albero, encoding="utf-8", errors="replace").read()):
            h = html.unescape(h).split("#")[0]
            if h not in hrefs:
                hrefs.append(h)
        parts = []
        if not hrefs:
            p = f"{ad}/articolo_default.html"
            if get(f"{GU}/atto/serie_generale/caricaArticoloDefault/originario?{q}", p):
                parts.append(text_of(p))
        for i, h in enumerate(hrefs):
            tipo = "allegato" if "flagTipoArticolo=1" in h else ("articolo" if "flagTipoArticolo=0" in h else "parte")
            p = f"{ad}/{i + 1:03d}_{tipo}.html"
            if get(GU + h, p):
                parts.append(f"===== {tipo} {i + 1} =====\n" + text_of(p))
        txt = "\n\n".join(parts)
        tp = f"{D}/{cod}.txt"
        open(tp, "w", encoding="utf-8").write(txt)
        a["testo"] = f"gu_atti/{cod}.txt"
        a["url_eli"] = f"{GU}/eli/id/{n['data'].replace('-', '/')}/{cod}/sg"
        idx[cod] = {"gazzetta": f"n. {n['numero']} del {n['data']}", "titolo": a.get("titolo"), "url": a["url_eli"],
                    "parti": len(hrefs) or 1, "caratteri": len(txt), "testo": a["testo"],
                    "sha256_testo": hashlib.sha256(txt.encode()).hexdigest()}
        print(cod, n["data"], "parti:", len(hrefs) or 1, "caratteri:", len(txt), flush=True)
json.dump(G, open(f"{OUT}/grafo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(idx, open(f"{D}/indice.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("FINE atti:", len(idx), "con testo:", sum(1 for v in idx.values() if v["caratteri"] > 500), flush=True)
