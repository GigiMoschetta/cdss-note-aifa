#!/usr/bin/env python3
"""Ingestion: tiene il database allineato alle fonti ufficiali. E' un processo del sistema, non un compito
pianificato altrove: chiede al database quali fonti sono da ricontrollare (source.next_check_at), le scarica,
ne calcola l'impronta e registra l'esito con register_check. Tutto cio' che segue da un cambiamento
(versione nuova, cambiamento aperto, esiti sospesi, analisi in coda) lo decide il database.

Uso: ingestione.py "<stringa di connessione>" --archivio <cartella> [--una-passata] [--max N] [--attesa SECONDI]

  --archivio     dove finiscono i file originali, indirizzati per impronta (in produzione: archivio a oggetti)
  --una-passata  controlla le fonti in scadenza ed esce; senza, resta in esecuzione
  --max N        al massimo N fonti in questa esecuzione
  --attesa       secondi di attesa quando non c'e' nulla in scadenza (predefinito 300)

Piu' processi possono girare insieme: ogni fonte viene presa con FOR UPDATE SKIP LOCKED.
Richiede: pip install "psycopg[binary]", curl, pdftotext."""
import sys, os, json, time, datetime
import psycopg
from psycopg.rows import dict_row

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adattatori as A

DSN = sys.argv[1]
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
ARCHIVIO = arg("--archivio")
MAX = int(arg("--max", "0")) or None
ATTESA = int(arg("--attesa", "300"))
UNA = "--una-passata" in sys.argv
if not ARCHIVIO:
    sys.exit(__doc__)


def log(*a):
    print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), *a, flush=True)


def conserva(raw):
    """Scrive il file originale nell'archivio, una volta sola, sotto la sua impronta."""
    h = A.sha(raw)
    d = os.path.join(ARCHIVIO, "sha256", h[:2])
    p = os.path.join(d, h)
    if not os.path.exists(p):
        os.makedirs(d, exist_ok=True)
        with open(p + ".tmp", "wb") as f:
            f.write(raw)
        os.replace(p + ".tmp", p)
    return "sha256/" + h


def nuova_fonte(cur, kind, publisher, url, title, adapter, every="1 day", index=False, meta=None):
    """Aggiunge una fonte se non c'e' gia'. Ritorna (id, True se e' nuova)."""
    cur.execute("INSERT INTO source (kind, publisher, url, title, adapter, check_every, is_index, meta) "
                "VALUES (%s,%s,%s,%s,%s,%s::interval,%s,%s) ON CONFLICT (url) DO NOTHING RETURNING id",
                (kind, publisher, url, title, adapter, every, index, json.dumps(meta or {})))
    r = cur.fetchone()
    if r:
        return r["id"], True
    cur.execute("SELECT id FROM source WHERE url = %s", (url,))
    return cur.fetchone()["id"], False


def archivio_anno(cur):
    """L'archivio annuale della Gazzetta va sorvegliato per l'anno in corso: a gennaio se ne aggiunge uno."""
    anno = datetime.date.today().year
    nuova_fonte(cur, "gazzetta_archive", "Gazzetta Ufficiale", f"{A.GU}/ricercaArchivioCompleto/serie_generale/{anno}",
                f"Gazzetta Ufficiale, serie generale, archivio {anno}", "gazzetta_archivio", index=True,
                meta={"anno": anno, "letta_fino_al": f"{anno - 1}-12-31"})


# ------------------------------------------------------------------ che cosa si scopre leggendo una fonte
def dopo_pagina(cur, src, e):
    """Documenti collegati da una pagina AIFA: quelli mai visti diventano fonti, con il loro rimando."""
    cur.execute("SELECT id FROM note WHERE page_source_id = %s", (src["id"],))
    nota = cur.fetchone()
    for u in e.extra["collegati"]:
        sid, nuova = nuova_fonte(cur, "aifa_document", "AIFA", u, None, "documento")
        cur.execute("INSERT INTO edge (from_source_id, to_source_id, relation, binding, discovered_by) "
                    "VALUES (%s,%s,'collega',%s,'ingestione') ON CONFLICT DO NOTHING", (src["id"], sid, bool(nota)))
        if nota:
            cur.execute("INSERT INTO note_source VALUES (%s,%s,'collegato dalla pagina',true) ON CONFLICT DO NOTHING", (nota["id"], sid))
        if nuova:
            log("  documento nuovo:", u)


def dopo_elenco(cur, src, e):
    """Elenco delle Note: Note nuove e Note che cambiano stato."""
    for slug, (label, stato) in A.leggi_elenco(e.extra["corpo"]).items():
        code = "N01" if slug == "n01" else slug.upper()
        cur.execute("SELECT id, legal_status FROM note WHERE meta ->> 'slug' = %s", (slug,))
        n = cur.fetchone()
        if n is None:
            sid, _ = nuova_fonte(cur, "aifa_note_page", "AIFA", f"{A.AIFA}/nota-{slug}", label, "aifa_pagina")
            cur.execute("INSERT INTO note (code, title, legal_status, page_source_id, meta) VALUES (%s,%s,%s,%s,%s) RETURNING id",
                        (code, label, stato, sid, json.dumps({"slug": slug})))
            nid = cur.fetchone()["id"]
            cur.execute("INSERT INTO note_source VALUES (%s,%s,'pagina',true)", (nid, sid))
            cur.execute("INSERT INTO note_state (note_id, state, reason) VALUES (%s,'sola_consultazione','Nota nuova nell''elenco AIFA')", (nid,))
            cur.execute("SELECT open_change(%s,'stato_nota_cambiato',%s,%s)", (src["id"], [nid], f"Nota nuova nell'elenco: {label}"))
            log("  Nota nuova:", label)
        elif n["legal_status"] != stato:
            cur.execute("UPDATE note SET legal_status = %s WHERE id = %s", (stato, n["id"]))
            cur.execute("SELECT open_change(%s,'stato_nota_cambiato',%s,%s)",
                        (src["id"], [n["id"]], f"{label}: {n['legal_status']} -> {stato}"))
            log("  stato cambiato:", label, stato)


def dopo_archivio(cur, src, e):
    """Numeri della Gazzetta usciti dopo l'ultima lettura: diventano fonti da leggere."""
    fino = src["meta"].get("letta_fino_al", "")
    ultimo = fino
    for d, n in e.extra["numeri"]:
        if d > fino:
            _, nuova = nuova_fonte(cur, "gazzetta_issue", "Gazzetta Ufficiale", f"{A.GU}/eli/gu/{d.replace('-', '/')}/{n}/sg/html",
                                   f"Gazzetta Ufficiale n. {n} del {d}", "gazzetta_numero", every="1 year", index=True,
                                   meta={"data": d, "numero": n})
            if nuova:
                log("  numero nuovo:", n, d)
            ultimo = max(ultimo, d)
    cur.execute("UPDATE source SET meta = meta || %s WHERE id = %s", (json.dumps({"letta_fino_al": ultimo}), src["id"]))


def dopo_numero(cur, src, e):
    """Sommario di un numero: ogni atto sulle Note mai visto diventa fonte e apre un cambiamento sulle Note che cita."""
    d = src["meta"].get("data") or "-".join(src["url"].split("/eli/gu/")[1].split("/")[:3])
    n = src["meta"].get("numero") or int(src["url"].split("/eli/gu/")[1].split("/")[3])
    for cod, titolo in e.extra["atti"]:
        sid, nuova = nuova_fonte(cur, "gazzetta_act", "Gazzetta Ufficiale", f"{A.GU}/eli/id/{d.replace('-', '/')}/{cod}/sg",
                                 titolo[:400], "gazzetta_atto", every="30 days")
        cur.execute("INSERT INTO edge (from_source_id, to_source_id, relation, discovered_by) VALUES (%s,%s,'collega','ingestione') "
                    "ON CONFLICT DO NOTHING", (src["id"], sid))
        if not nuova:
            continue
        cur.execute("INSERT INTO act (kind, issuer, title, gazzetta_number, gazzetta_date, gazzetta_code, source_id) "
                    "VALUES ('determina','AIFA',%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING", (titolo[:400], n, d, cod, sid))
        cur.execute("SELECT id FROM note WHERE code = ANY(%s)", (A.note_nel_titolo(titolo),))
        note = [r["id"] for r in cur.fetchall()]
        cur.execute("SELECT open_change(%s,'atto_in_gazzetta',%s,%s)", (sid, note, f"Gazzetta n. {n} del {d}: {titolo[:300]}"))
        log("  atto nuovo sulle Note:", cod, titolo[:90])


DOPO = {"aifa_pagina": dopo_pagina, "aifa_elenco": lambda c, s, e: (dopo_pagina(c, s, e), dopo_elenco(c, s, e)),
        "gazzetta_archivio": dopo_archivio, "gazzetta_numero": dopo_numero}


# ------------------------------------------------------------------ un controllo
def controlla(cur, src):
    fn = A.ADATTATORI.get(src["adapter"])
    if fn is None:
        cur.execute("UPDATE source SET state = 'paused', meta = meta || %s WHERE id = %s",
                    (json.dumps({"pausa": "nessun adattatore con questo nome"}), src["id"]))
        return "senza adattatore"
    try:
        e = fn(src)
    except Exception as x:   # un errore di lettura vale come fonte non raggiunta: non deve fermare il processo ne' aprire cambiamenti
        e = A.Esito("unreachable", dettaglio=f"errore dell'adattatore: {x!r}"[:300])
    if e.stato != "ok":
        cur.execute("SELECT register_check(%s,%s,NULL,NULL,NULL,%s,%s)", (src["id"], e.stato, e.http, e.dettaglio))
        return e.stato
    chiave = conserva(e.grezzo)
    cur.execute("SELECT register_check(%s,'changed',%s,%s,%s,%s,NULL) AS c", (src["id"], e.impronta, len(e.grezzo), chiave, e.http))
    cambiamento = cur.fetchone()["c"]
    cur.execute("SELECT outcome, version_id FROM source_check WHERE source_id = %s ORDER BY id DESC LIMIT 1", (src["id"],))
    r = cur.fetchone()
    if r["outcome"] in ("new", "changed"):
        for i, (pg, lab, body) in enumerate(e.pezzi):
            cur.execute("INSERT INTO document_chunk (version_id, seq, page, label, body) VALUES (%s,%s,%s,%s,%s)",
                        (r["version_id"], i + 1, pg, lab, body.replace("\x00", "")))
        if e.extra.get("pagine") is not None:
            cur.execute("UPDATE document_version SET pages = %s, pages_without_text = %s WHERE id = %s",
                        (e.extra["pagine"], e.extra["senza_testo"], r["version_id"]))
            if e.extra["senza_testo"]:
                cur.execute("INSERT INTO job (kind, payload) VALUES ('lettura_ottica', %s)",
                            (json.dumps({"version_id": r["version_id"], "pagine": e.extra["senza_testo"]}),))
        if e.pezzi:
            cur.execute("INSERT INTO job (kind, payload) VALUES ('estrai_rimandi', %s)", (json.dumps({"version_id": r["version_id"]}),))
    if src["adapter"] in DOPO and (r["outcome"] in ("new", "changed") or src["adapter"] == "gazzetta_archivio"):
        DOPO[src["adapter"]](cur, src, e)
    return r["outcome"] + (f" (cambiamento {cambiamento})" if cambiamento else "")


def passata(con):
    fatti = {}
    while MAX is None or sum(fatti.values()) < MAX:
        with con.transaction():
            cur = con.cursor()
            cur.execute("SELECT id, kind, url, adapter, meta FROM source WHERE state = 'active' AND next_check_at <= now() "
                        "ORDER BY next_check_at, id LIMIT 1 FOR UPDATE SKIP LOCKED")
            src = cur.fetchone()
            if src is None:
                break
            esito = controlla(cur, src)
            fatti[esito.split(" ")[0]] = fatti.get(esito.split(" ")[0], 0) + 1
            if not esito.startswith("unchanged"):
                log(esito, src["url"])
    return fatti


con = psycopg.connect(DSN, row_factory=dict_row, autocommit=True)
while True:
    with con.transaction():
        archivio_anno(con.cursor())
    fatti = passata(con)
    sospese = con.execute("SELECT suspend_unverified() AS n").fetchone()["n"]
    if sospese:
        log("esiti sospesi per fonti non verificate da troppo tempo:", sospese)
    log("passata finita:", json.dumps(fatti, ensure_ascii=False) if fatti else "nessuna fonte in scadenza")
    if UNA or (MAX is not None and sum(fatti.values()) >= MAX):
        break
    if not fatti:
        time.sleep(ATTESA)
