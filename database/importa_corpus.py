#!/usr/bin/env python3
"""Carica nel database la copia del corpus che sta in corpus_ufficiale/. E' il primo carico: da li' in poi
il database viene tenuto aggiornato dall'ingestion.

Uso: python3 database/importa_corpus.py "<stringa di connessione>" corpus_ufficiale
Richiede: pip install "psycopg[binary]". Il database deve avere lo schema di database/schema.sql ed essere vuoto."""
import sys, os, re, json, glob, hashlib
import psycopg

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ingestione"))
import adattatori as A   # le impronte si calcolano come le calcola l'ingestion

DSN, C = sys.argv[1], sys.argv[2].rstrip("/")


def rawb(p):
    return open(p, "rb").read()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def read(p):
    return open(p, encoding="utf-8", errors="replace").read().replace("\x00", "")


def pieces(txt, by_page):
    """Divide il testo in pezzi: per pagina nei PDF, altrimenti a blocchi di circa 20.000 caratteri."""
    out = []
    if by_page:
        for i, pg in enumerate(txt.split("\f")):
            if pg.strip():
                out.append((i + 1, None, pg))
        return out
    buf, size = [], 0
    for line in txt.split("\n"):
        buf.append(line); size += len(line) + 1
        if size > 20000:
            out.append((None, None, "\n".join(buf))); buf, size = [], 0
    if "".join(buf).strip():
        out.append((None, None, "\n".join(buf)))
    return out


con = psycopg.connect(DSN)
cur = con.cursor()
SRC = {}


def source(kind, publisher, url, title, adapter, every="1 day", meta=None, index=False):
    if url in SRC:
        return SRC[url]
    cur.execute("INSERT INTO source (kind, publisher, url, title, adapter, check_every, meta, is_index) "
                "VALUES (%s,%s,%s,%s,%s,%s::interval,%s,%s) RETURNING id",
                (kind, publisher, url, title, adapter, every, json.dumps(meta or {}), index))
    SRC[url] = cur.fetchone()[0]
    return SRC[url]


def version(sid, sha, nbytes, at, text=None, by_page=False, pages=None, no_text=None, meta=None, file_sha=None):
    """Registra il primo controllo tramite register_check, poi completa la versione con testo e metadati.
    sha e' l'impronta del contenuto; file_sha quella del file originale, con cui e' indirizzato nell'archivio."""
    cur.execute("SELECT register_check(%s, 'new', %s, %s, %s, 200, 'primo carico dal corpus', %s::timestamptz)",
                (sid, sha, nbytes, "sha256/" + (file_sha or sha), at))
    cur.execute("SELECT id FROM document_version WHERE source_id=%s AND sha256=%s", (sid, sha))
    vid = cur.fetchone()[0]
    cur.execute("UPDATE document_version SET pages=%s, pages_without_text=%s, meta=%s WHERE id=%s",
                (pages, no_text or [], json.dumps(meta or {}), vid))
    if text:
        for i, (pg, lab, body) in enumerate(pieces(text, by_page)):
            cur.execute("INSERT INTO document_chunk (version_id, seq, page, label, body) VALUES (%s,%s,%s,%s,%s)",
                        (vid, i + 1, pg, lab, body))
    return vid


# ------------------------------------------------------------------ Note, pagine e documenti
M = json.load(open(f"{C}/manifest.json", encoding="utf-8"))
T0 = M["generated_at"]
prof = {os.path.basename(f)[5:-5]: json.load(open(f, encoding="utf-8")) for f in glob.glob(f"{C}/profili/nota-*.json")}
NOTE, DOCV = {}, {}
lid = source("aifa_note_list", "AIFA", M["source"], "Elenco Note AIFA", "aifa_elenco")
p = f"{C}/pages/elenco-note-aifa.html"
version(lid, A.leggi_pagina(rawb(p))[0], os.path.getsize(p), T0, file_sha=sha_file(p))
for slug, n in M["notes"].items():
    sid = source("aifa_note_page", "AIFA", n["page_url"], n["label"], "aifa_pagina")
    hp = f"{C}/pages/nota-{slug}.html"
    imp, testo, _, _ = A.leggi_pagina(rawb(hp))
    version(sid, imp, os.path.getsize(hp), n.get("fetched_at", T0), text=testo, file_sha=sha_file(hp))
    pr = prof.get(slug, {})
    code = "N01" if slug == "n01" else slug
    cur.execute("INSERT INTO note (code, title, area, legal_status, page_source_id, complexity, meta) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id",
                (code, n["label"], pr.get("area_terapeutica"), "in_vigore" if n["status"] == "in vigore" else "abolita",
                 sid, pr.get("complessita"), json.dumps({"slug": slug})))
    NOTE[slug] = cur.fetchone()[0]
    cur.execute("INSERT INTO note_source VALUES (%s,%s,'pagina',true)", (NOTE[slug], sid))
    cur.execute("INSERT INTO note_state (note_id, state, since, reason) VALUES (%s,'sola_consultazione',%s,%s)",
                (NOTE[slug], T0, "primo carico: nessuna regola firmata"))
for url, d in M["docs"].items():
    sid = source("aifa_document", "AIFA", url, (d.get("labels") or [None])[0], "documento", meta={"tipo": d.get("tipo")})
    tp = f"{C}/text/{os.path.basename(d['file'])}.txt"
    pdf = d.get("pdf", {})
    DOCV[url] = version(sid, d["sha256"], d["bytes"], d.get("fetched_at", T0),
                        text=read(tp) if os.path.exists(tp) else None, by_page=True,
                        pages=int(pdf["Pages"]) if str(pdf.get("Pages", "")).isdigit() else None,
                        no_text=pdf.get("pages_without_text"), meta={"file": d["file"], "tipo": d.get("tipo")})
    for slug in d["linked_from"]:
        if slug in NOTE:
            cur.execute("INSERT INTO note_source VALUES (%s,%s,'collegato dalla pagina',true) ON CONFLICT DO NOTHING",
                        (NOTE[slug], sid))
            cur.execute("INSERT INTO edge (from_source_id, to_source_id, relation, binding, discovered_by) "
                        "VALUES (%s,%s,'collega',true,'crawl.py') ON CONFLICT DO NOTHING", (SRC[M["notes"][slug]["page_url"]], sid))

# versione vigente di ogni Nota in vigore: le date certe sono solo quelle verificate in Gazzetta
KNOWN = {"97": ("2026-07-09", "26A03203"), "99": ("2026-07-09", "26A03204")}
for slug, n in M["notes"].items():
    if n["status"] != "in vigore":
        continue
    texts = [u for u, d in M["docs"].items() if slug in d["linked_from"] and d.get("tipo") == "testo della Nota"]
    start = KNOWN.get(slug, (None,))[0]
    cur.execute("INSERT INTO note_version (note_id, valid, text_version_id, dates_verified, remark) "
                "VALUES (%s, daterange(%s::date, NULL), %s, %s, %s)",
                (NOTE[slug], start, DOCV.get(texts[0]) if texts else None, bool(start),
                 None if start else "data di inizio da verificare sull'atto in Gazzetta"))

# ------------------------------------------------------------------ farmaci e interpretazioni dalle schede
ING = {}
for slug, pr in prof.items():
    for f in pr.get("farmaci") or []:
        raw = f if isinstance(f, str) else json.dumps(f, ensure_ascii=False)
        name = re.sub(r"\s*\(.*$", "", raw).strip().lower()[:120]
        if not name:
            continue
        if name not in ING:
            cur.execute("INSERT INTO active_ingredient (name) VALUES (%s) RETURNING id", (name,))
            ING[name] = cur.fetchone()[0]
        cur.execute("INSERT INTO note_active_ingredient VALUES (%s,%s,%s) ON CONFLICT DO NOTHING", (NOTE[slug], ING[name], raw))
    code = "N01" if slug == "n01" else slug
    for i, x in enumerate(pr.get("incoerenze_o_ambiguita") or []):
        point = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
        cur.execute("INSERT INTO interpretation (note_id, code, point) VALUES (%s,%s,%s)", (NOTE[slug], f"{code}-{i + 1:02d}", point))

# ------------------------------------------------------------------ Gazzetta: numeri, atti, rimandi
G = json.load(open(f"{C}/grafo.json", encoding="utf-8"))
I = json.load(open(f"{C}/gu_atti/indice.json", encoding="utf-8"))
GUS = {}
for n in G["nodes"]:
    if n.get("tipo") != "Gazzetta Ufficiale":
        continue
    sid = source("gazzetta_issue", "Gazzetta Ufficiale", n["url_eli"], f"Gazzetta Ufficiale n. {n['numero']} del {n['data']}",
                 "gazzetta_numero", every="1 year", index=True)
    GUS[n["id"]] = sid
    ip = f"{C}/gu/gu_{n['data']}_n{n['numero']}.html"
    if os.path.exists(ip):
        version(sid, A.sha(repr(sorted(A.leggi_sommario(rawb(ip))[0])).encode()), os.path.getsize(ip), T0, file_sha=sha_file(ip))
    for a in n.get("atti_sulle_note", []):
        cod = a.get("codice_redazionale")
        if not cod or cod not in I:
            continue
        v = I[cod]
        aid = source("gazzetta_act", "Gazzetta Ufficiale", v["url"], v["titolo"], "gazzetta_atto", every="30 days")
        txt = read(f"{C}/{v['testo']}")
        version(aid, v["sha256_testo"], len(txt.encode()), T0, text=txt)
        num = re.search(r"[Dd]etermina(?:zione)? n\. ([A-Za-z/0-9]+)", v["titolo"])
        cur.execute("INSERT INTO act (kind, issuer, number, title, gazzetta_number, gazzetta_date, gazzetta_code, source_id) "
                    "VALUES ('determina','AIFA',%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                    (num.group(1) if num else None, v["titolo"], n["numero"], n["data"], cod, aid))
        cur.execute("INSERT INTO edge (from_source_id, to_source_id, relation, discovered_by) VALUES (%s,%s,'collega','resolve_gu.py') "
                    "ON CONFLICT DO NOTHING", (sid, aid))
for slug, (start, cod) in KNOWN.items():
    cur.execute("UPDATE act SET effective_from=%s WHERE gazzetta_code=%s RETURNING id", (start, cod))
    r = cur.fetchone()
    if r:
        cur.execute("UPDATE note_version SET act_id=%s WHERE note_id=%s", (r[0], NOTE[slug]))
        cur.execute("INSERT INTO note_source SELECT %s, source_id, 'atto vigente', true FROM act WHERE id=%s ON CONFLICT DO NOTHING",
                    (NOTE[slug], r[0]))
# rimandi del grafo: pagina -> documento (gia' inseriti sopra) e documento -> numero di Gazzetta citato
url_of = {n["id"]: n["url_eli"] for n in G["nodes"] if n["id"] in GUS}
for slug, n in M["notes"].items():
    url_of[f"pagina:nota-{slug}"] = n["page_url"]
edges = 0
for e in G["edges"]:
    a, b = url_of.get(e["da"], e["da"]), url_of.get(e["a"], e["a"])
    if a in SRC and b in SRC and a != b:
        cur.execute("INSERT INTO edge (from_source_id, to_source_id, relation, discovered_by) VALUES (%s,%s,%s,'analyze.py') "
                    "ON CONFLICT DO NOTHING", (SRC[a], SRC[b], "cita" if e["tipo"] != "collega" else "collega"))
        edges += cur.rowcount

# ------------------------------------------------------------------ norme
N = json.load(open(f"{C}/norme/indice.json", encoding="utf-8"))
for sigla, v in N.items():
    if "errore" in v:
        continue
    sid = source("norm", "Normattiva", v["url"], v["titolo"], "normattiva", every="7 days",
                 meta={"sigla": sigla, "perche": v["perche"], "data_gazzetta": v["data_gazzetta"],
                       "codice_redazionale": v["codice_redazionale"]})
    txt = read(f"{C}/{v['testo']}")
    version(sid, A.impronta_norma(rawb(f"{C}/{v['file']}")), os.path.getsize(f"{C}/{v['file']}"), T0, text=txt, file_sha=v["sha256"])
    kind = ("decreto_legge" if sigla.startswith("dl-") else "decreto_legislativo" if sigla.startswith("dlgs-")
            else "legge" if sigla.startswith("l-") else "decreto")
    m = re.search(r"(\d{1,2}) (\w+) (\d{4}), n\. (\d+)", v["titolo"])
    cur.execute("INSERT INTO act (kind, issuer, number, title, source_id, meta) VALUES (%s,'Stato',%s,%s,%s,%s)",
                (kind, m.group(4) if m else None, v["titolo"], sid, json.dumps({"perche": v["perche"]})))

# ------------------------------------------------------------------ pagine AIFA sul contesto
K = json.load(open(f"{C}/collegati/manifest_collegati.json", encoding="utf-8"))
for slug, pg in K["pages"].items():
    if not pg.get("file"):
        continue
    sid = source("aifa_context_page", "AIFA", pg["url"], pg["titolo"], "aifa_pagina")
    fp = f"{C}/collegati/{pg['file']}"
    imp, testo, _, _ = A.leggi_pagina(rawb(fp))
    version(sid, imp, os.path.getsize(fp), pg.get("scaricata_il", T0), text=testo, file_sha=pg["sha256"])
for url, d in K["docs"].items():
    data = url.lower().endswith((".csv", ".ods", ".xls", ".xlsx"))
    sid = source("dataset" if data else "aifa_document", "AIFA", url, d.get("etichetta"), "documento")
    if d.get("file"):
        tp = f"{C}/collegati/text/{os.path.basename(d['file'])}.txt"
        version(sid, d["sha256"], d["bytes"], d.get("scaricato_il", T0), text=read(tp) if os.path.exists(tp) else None,
                by_page=True, pages=d.get("pagine"), meta={"file": "collegati/" + d["file"]})
    else:
        cur.execute("UPDATE source SET meta = meta || %s WHERE id=%s", (json.dumps({"non_copiato": d.get("non_scaricato")}), sid))
    for slug in d["collegato_da"]:
        if slug in K["pages"] and K["pages"][slug]["url"] in SRC:
            cur.execute("INSERT INTO edge (from_source_id, to_source_id, relation, discovered_by) VALUES (%s,%s,'collega','crawl_collegati.py') "
                        "ON CONFLICT DO NOTHING", (SRC[K["pages"][slug]["url"]], sid))

# archivio annuale della Gazzetta: l'ingestion ci trova i numeri usciti dopo l'ultima lettura
sp = f"{C}/aggiornamenti/stato.json"
fino = json.load(open(sp, encoding="utf-8")).get("gazzetta_controllata_fino_al") if os.path.exists(sp) else None
anno = (fino or T0)[:4]
source("gazzetta_archive", "Gazzetta Ufficiale", f"{A.GU}/ricercaArchivioCompleto/serie_generale/{anno}",
       f"Gazzetta Ufficiale, serie generale, archivio {anno}", "gazzetta_archivio", meta={"anno": int(anno), "letta_fino_al": fino or T0[:10]},
       index=True)

# fonti che rifiutano lo scarico automatico: registrate, non sorvegliabili
for url, title, pub in [("https://medicinali.aifa.gov.it", "Banca dati dei farmaci (schede tecniche, confezioni)", "AIFA"),
                        ("https://eur-lex.europa.eu", "EUR-Lex (regolamenti europei)", "Unione europea")]:
    sid = source("dataset", pub, url, title, "manuale")
    cur.execute("UPDATE source SET state='blocked' WHERE id=%s", (sid,))

con.commit()
for t in ("source", "document_version", "document_chunk", "source_check", "note", "note_version", "note_source", "act", "edge",
          "active_ingredient", "interpretation", "change_event"):
    cur.execute(f"SELECT count(*) FROM {t}")
    print(f"{t:20} {cur.fetchone()[0]}")
print("rimandi a Gazzetta dal grafo:", edges)
