#!/usr/bin/env python3
"""Analizza il corpus scaricato: rimandi nei testi, grafo dei documenti, inventario.
Uso: analyze.py <cartella_corpus>"""
import sys, os, re, json, collections

OUT = sys.argv[1]
M = json.load(open(f"{OUT}/manifest.json", encoding="utf-8"))
notes, docs = M["notes"], M["docs"]

MESI = {"gennaio": 1, "febbraio": 2, "marzo": 3, "aprile": 4, "maggio": 5, "giugno": 6, "luglio": 7,
        "agosto": 8, "settembre": 9, "ottobre": 10, "novembre": 11, "dicembre": 12}


def norm(t):
    return re.sub(r"[ \t ]+", " ", t.replace("�", "").replace("\f", "\n"))


def parse_date(d):
    d = d.strip().lower().replace("°", "").replace("º", "")
    m = re.match(r"(\d{1,2})[\s./-]+(\d{1,2}|[a-z]+)[\s./-]+(\d{4})", d)
    if not m:
        return None
    g, mm, a = m.groups()
    mm = MESI.get(mm) if not mm.isdigit() else int(mm)
    if not mm or not (1 <= int(g) <= 31) or not (1 <= mm <= 12):
        return None
    return f"{a}-{mm:02d}-{int(g):02d}"


RE_GU = re.compile(r"(?:Gazzetta\s+Ufficiale|G\.\s?U\.|GU)\b[^.;\n]{0,90}?n\.?\s*°?\s*(\d{1,3})\s*(?:,\s*)?del(?:l['’])?\s*"
                   r"(\d{1,2}°?[\s./-]+(?:\d{1,2}|[A-Za-z]+)[\s./-]+\d{4})", re.I)
RE_DET = re.compile(r"[Dd]etermina(?:zione)?\s+(?:AIFA\s+|DG\s+|Pres(?:idenziale|\.)?\s+|direttoriale\s+)*n\.?\s*°?\s*"
                    r"((?:DG\s*/?\s*|PRES\s*/?\s*)?\d{1,5}(?:\s*/\s*\d{4})?)")
RE_NOTA = re.compile(r"\b[Nn]ot[ae]\s+(?:AIFA\s+)?(?:n\.\s*|numero\s+)?(N\d{2}|\d{1,3})\b(?:\s*(?:,|e|ed)\s*(N\d{2}|\d{1,3})\b)?")
RE_ALL = re.compile(r"\b[Aa]llegat[oi]\s+(\d{1,2}|[A-Z])\b")
RE_URL = re.compile(r"h?t?tps?://[^\s)>\]]+")
RE_LAW = re.compile(r"(?:legge|decreto[- ]legge|decreto legislativo|d\.\s?lgs\.?|d\.\s?l\.)\s+(?:\d{1,2}\s+\w+\s+\d{4},?\s*)?n\.?\s*(\d{1,4})(?:\s*/\s*(\d{2,4}))?", re.I)
KW = {
    "rcp": re.compile(r"\bRCP\b|scheda tecnica|schede tecniche|riassunto delle caratteristiche", re.I),
    "piano_terapeutico": re.compile(r"piano terapeutico|piani terapeutici|\bPT\b"),
    "scheda_prescrizione": re.compile(r"scheda di (?:valutazione e )?prescrizione", re.I),
    "registro": re.compile(r"registr[oi] (?:di monitoraggio|AIFA)", re.I),
    "legge_648": re.compile(r"\b648\s*/\s*(?:19)?96\b|legge\s+648", re.I),
    "centri_specialisti": re.compile(r"centri? (?:prescrittor|specialistic|ospedalier)|specialist[ai]", re.I),
    "regioni": re.compile(r"\bRegion[ei]\b|Province? autonom", re.I),
}
VALID = set(notes.keys())


def refs_of(text):
    t = norm(text)
    r = {}
    r["gu"] = sorted({(int(n), parse_date(d)) for n, d in RE_GU.findall(t) if parse_date(d)})
    r["determine"] = sorted({re.sub(r"\s+", "", x) for x in RE_DET.findall(t)})
    ns = set()
    for a, b in RE_NOTA.findall(t):
        for x in (a, b):
            if x:
                s = x.lower() if x.upper().startswith("N") else x.zfill(2)
                ns.add(s)
    r["note"] = sorted(ns)
    r["allegati"] = sorted(set(RE_ALL.findall(t)))
    r["url"] = sorted({u.rstrip(".,;") for u in RE_URL.findall(t)})
    r["norme"] = sorted({(a, b) for a, b in RE_LAW.findall(t)})
    r["kw"] = {k: len(rx.findall(t)) for k, rx in KW.items()}
    return r


def read(path):
    try:
        return open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


graph = {"nodes": [], "edges": []}
gu_all = collections.Counter()
for slug, n in notes.items():
    graph["nodes"].append({"id": f"pagina:nota-{slug}", "tipo": "pagina AIFA", "url": n["page_url"], "stato": n["status"]})
    n["refs_page"] = refs_of(read(f"{OUT}/text/page_nota-{slug}.txt"))
for u, d in docs.items():
    name = os.path.basename(d["file"])
    d["refs"] = refs_of(read(f"{OUT}/text/{name}.txt")) if d.get("kind") == "pdf" else None
    label = " | ".join(d.get("labels", []))
    low = (label + " " + name).lower()
    if re.search(r"determin|rettifica|modifica alla nota|g\.u\.|gazzetta", low):
        tipo = "atto"
    elif re.search(r"allegat|scheda|elenco", low):
        tipo = "allegato"
    elif re.search(r"q&a|q_a|faq|domande|chiariment|comunicat|lettera|social", low):
        tipo = "chiarimento o comunicazione"
    elif re.search(r"piano|pt[_ ]", low):
        tipo = "piano terapeutico"
    elif re.search(r"nota", low):
        tipo = "testo della Nota"
    else:
        tipo = "altro"
    d["tipo"] = tipo
    graph["nodes"].append({"id": u, "tipo": tipo, "file": d["file"], "sha256": d.get("sha256"),
                           "etichette": d.get("labels", [])})
    for s in d["linked_from"]:
        graph["edges"].append({"da": f"pagina:nota-{s}", "a": u, "tipo": "collega"})
    if d["refs"]:
        for g in d["refs"]["gu"]:
            gu_all[tuple(g)] += 1
            graph["edges"].append({"da": u, "a": f"gu:{g[1]}:n{g[0]}", "tipo": "cita Gazzetta"})
        for x in d["refs"]["note"]:
            if x in VALID:
                graph["edges"].append({"da": u, "a": f"pagina:nota-{x}", "tipo": "cita Nota"})
for slug, n in notes.items():
    for g in n["refs_page"]["gu"]:
        gu_all[tuple(g)] += 1
        graph["edges"].append({"da": f"pagina:nota-{slug}", "a": f"gu:{g[1]}:n{g[0]}", "tipo": "cita Gazzetta"})
    for e in n.get("external_links", []):
        graph["edges"].append({"da": f"pagina:nota-{slug}", "a": e["url"], "tipo": "collega esterno"})
for (num, date), c in gu_all.items():
    y, m, dd = date.split("-")
    graph["nodes"].append({"id": f"gu:{date}:n{num}", "tipo": "Gazzetta Ufficiale", "numero": num, "data": date,
                           "url_eli": f"https://www.gazzettaufficiale.it/eli/gu/{y}/{m}/{dd}/{num}/sg/html",
                           "risolto": False, "citazioni": c})
json.dump(graph, open(f"{OUT}/grafo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(M, open(f"{OUT}/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- inventario
order = sorted(notes.values(), key=lambda n: (n["status"] != "in vigore", len(n["slug"]), n["slug"]))
L = []
tot_pages = tot_bytes = 0
for d in docs.values():
    tot_bytes += d.get("bytes", 0)
    tot_pages += int(d.get("pdf", {}).get("Pages", 0) or 0)
L.append("| Nota | Stato | Documenti | Pagine PDF | Atti | Pagine solo immagine | Cita altre Note | RCP | Piano terap. | Regioni |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
summary = []
for n in order:
    ds = [docs[x["url"]] for x in n.get("documents", []) if x["url"] in docs]
    pages = sum(int(d.get("pdf", {}).get("Pages", 0) or 0) for d in ds)
    atti = sum(1 for d in ds if d.get("tipo") == "atto")
    img = sum(len(d.get("pdf", {}).get("pages_without_text", [])) for d in ds)
    cross, kw = set(n["refs_page"]["note"]), collections.Counter(n["refs_page"]["kw"])
    for d in ds:
        if d.get("refs") and d.get("tipo") != "atto":
            cross |= set(d["refs"]["note"]); kw.update(d["refs"]["kw"])
    cross = sorted(x for x in cross if x in VALID and x != n["slug"])
    row = {"nota": n["slug"], "stato": n["status"], "documenti": len(ds), "pagine": pages, "atti": atti,
           "pagine_solo_immagine": img, "cita_note": cross, "rcp": kw["rcp"], "pt": kw["piano_terapeutico"],
           "regioni": kw["regioni"], "testo_pagina": n.get("page_text_chars", 0)}
    summary.append(row)
    L.append(f"| {n['slug']} | {n['status']} | {len(ds)} | {pages} | {atti} | {img} | {', '.join(cross) or '–'} | "
             f"{kw['rcp']} | {kw['piano_terapeutico']} | {kw['regioni']} |")
json.dump(summary, open(f"{OUT}/inventario.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
errs = [u for u, d in docs.items() if "error" in d]
head = [f"# Inventario del corpus ufficiale delle Note AIFA", "",
        f"Generato il {M['generated_at']} da {M['source']}.", "",
        f"- Note in elenco: {len(notes)} (in vigore: {sum(1 for n in notes.values() if n['status']=='in vigore')})",
        f"- Documenti collegati dalle pagine: {len(docs)} (non scaricati: {len(errs)})",
        f"- Pagine PDF: {tot_pages}; dimensione: {tot_bytes/1e6:.1f} MB",
        f"- Numeri di Gazzetta Ufficiale citati (distinti): {len(gu_all)}", ""]
open(f"{OUT}/INVENTARIO.md", "w", encoding="utf-8").write("\n".join(head + L) + "\n")
print("\n".join(head + L))
print("errori:", errs)
