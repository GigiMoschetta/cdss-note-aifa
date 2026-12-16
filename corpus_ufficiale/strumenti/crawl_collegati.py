#!/usr/bin/env python3
"""Scarica le pagine AIFA collegate al tema delle Note (registri, piani terapeutici, elenchi di classe A e H,
liste di trasparenza, L. 648/96, uso off-label, note legali) e i documenti che collegano.
Uso: crawl_collegati.py <cartella_corpus> [--solo-elenco]
Scrive in <cartella_corpus>/collegati/. Ripartibile. I documenti oltre MAX_MB o oltre MAX_DOC per pagina
vengono solo registrati nel manifesto, non scaricati."""
import sys, os, re, json, html, time, hashlib, subprocess, urllib.parse, datetime

OUT = os.path.join(sys.argv[1], "collegati")
DRY = "--solo-elenco" in sys.argv
BASE = "https://www.aifa.gov.it"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
PAUSE, MAX_MB, MAX_DOC = 1.2, 3, 40
SEEDS = [
    ("note-aifa", "Note AIFA: pagina introduttiva"),
    ("registri-farmaci-sottoposti-a-monitoraggio", "Registri di monitoraggio"),
    ("registri-e-piani-terapeutici1", "Elenco dei registri e dei piani terapeutici"),
    ("archivio-registri", "Archivio dei registri"),
    ("liste-farmaci-a-h", "Elenchi dei farmaci di classe A e H"),
    ("liste-di-trasparenza", "Liste di trasparenza"),
    ("farmaci-equivalenti1", "Farmaci equivalenti"),
    ("farmaci-biosimilari", "Farmaci biosimilari"),
    ("prezzi-e-rimborso", "Prezzi e rimborso"),
    ("negoziazione-e-rimborsabilità", "Negoziazione e rimborsabilità"),
    ("accesso-precoce-uso-off-label", "Accesso precoce e uso off-label"),
    ("legge-648-96", "Legge 648/96"),
    ("fondo-nazionale-aifa", "Fondo nazionale AIFA (5%)"),
    ("farmaci-innovativi", "Farmaci innovativi"),
    ("farmaci-carenti", "Farmaci carenti"),
    ("open-data", "Open data"),
    ("dati-aifa", "Dati AIFA"),
    ("trova-farmaco", "Trova farmaco"),
    ("copyright", "Note legali e condizioni di riuso"),
    ("privacy", "Privacy"),
    ("-/esiti-cda-30-novembre-2026", "Esiti CdA 30.11.2026: revisione del Prontuario"),
    ("-/aifa-convoca-tavolo-tecnico-revisione-note-pt", "Tavolo tecnico per la revisione di Note e piani terapeutici"),
]
EXT = (".pdf", ".csv", ".ods", ".xlsx", ".xls", ".zip", ".doc", ".docx", ".odt", ".json", ".xml")
for d in ("pages", "docs", "text"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def bad(path):
    try:
        head = open(path, "rb").read(600).lower()
    except OSError:
        return True
    return len(head) < 200 or b"502 bad gateway" in head or b"503 service" in head or b"504 gateway" in head


def fetch(url, dest, tries=4):
    if os.path.exists(dest) and not bad(dest):
        return "cached"
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "-m", "120", "-A", UA, "-o", dest, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        time.sleep(PAUSE)
        if r.stdout.strip() == "200" and not bad(dest):
            return "200"
        if r.stdout.strip() == "404":
            return None
        time.sleep(4 * (i + 1))
    return None


def size_of(url):
    r = subprocess.run(["curl", "-s", "-I", "-m", "40", "-A", UA, url], capture_output=True, text=True)
    time.sleep(0.6)
    m = re.search(r"(?im)^content-length:\s*(\d+)", r.stdout)
    return int(m.group(1)) if m else None


def absu(h):
    u = urllib.parse.urljoin(BASE + "/", html.unescape(h).strip())
    p = urllib.parse.urlsplit(u)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, urllib.parse.quote(urllib.parse.unquote(p.path), safe="/%"), "", ""))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def name_of(url):
    parts = [x for x in urllib.parse.unquote(urllib.parse.urlsplit(url).path).split("/") if x]
    folder = parts[2] if len(parts) >= 4 and parts[0] == "documents" else "x"
    return folder + "__" + re.sub(r"[^A-Za-z0-9._-]+", "_", parts[-1])[:120]


mp = f"{OUT}/manifest_collegati.json"
M = {"pages": {}, "docs": {}}
if os.path.exists(mp):
    M = json.load(open(mp, encoding="utf-8"))
for slug, title in SEEDS:
    url = BASE + "/" + urllib.parse.quote(slug)
    dest = f"{OUT}/pages/" + re.sub(r"[^A-Za-z0-9._-]+", "_", slug.strip("-/")) + ".html"
    code = fetch(url, dest)
    if code is None:
        M["pages"][slug] = {"url": url, "titolo": title, "errore": "non scaricata"}
        print("ERRORE", slug, flush=True); continue
    t = open(dest, encoding="utf-8", errors="replace").read()
    m = re.search(r"<main.*?</main>", t, flags=re.S)
    b = re.sub(r"<script.*?</script>|<style.*?</style>", "", m.group(0) if m else t, flags=re.S)
    txt = re.sub(r"\n\s*\n+", "\n", html.unescape(re.sub(r"<[^>]+>", "\n", b)))
    open(f"{OUT}/text/page_" + os.path.basename(dest)[:-5] + ".txt", "w", encoding="utf-8").write(txt)
    rec = M["pages"].get(slug, {})
    rec.update({"url": url, "titolo": title, "file": "pages/" + os.path.basename(dest), "sha256": sha(dest)})
    if code == "200":
        rec["scaricata_il"] = now()
    found = []
    for h, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', b, flags=re.S):
        u = absu(h)
        if "aifa.gov.it/documents/" in u and u.lower().endswith(EXT) and u not in [f[0] for f in found]:
            found.append((u, re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()))
    rec["documenti"] = [u for u, _ in found]
    M["pages"][slug] = rec
    print(f"{slug}: documenti collegati {len(found)}", flush=True)
    for i, (u, lab) in enumerate(found):
        d = M["docs"].get(u, {"url": u, "etichetta": lab, "collegato_da": []})
        if slug not in d["collegato_da"]:
            d["collegato_da"].append(slug)
        M["docs"][u] = d
        if DRY or d.get("sha256"):
            continue
        if i >= MAX_DOC:
            d["non_scaricato"] = f"oltre {MAX_DOC} documenti nella pagina"; continue
        if "bytes_dichiarati" not in d:
            d["bytes_dichiarati"] = size_of(u)
        if d["bytes_dichiarati"] and d["bytes_dichiarati"] > MAX_MB * 1e6:
            d["non_scaricato"] = f"oltre {MAX_MB} MB"; continue
        nm = name_of(u); path = f"{OUT}/docs/{nm}"
        if fetch(u, path) is None:
            d["non_scaricato"] = "errore di scarico"; continue
        d.pop("non_scaricato", None)
        d.update({"file": "docs/" + nm, "bytes": os.path.getsize(path), "sha256": sha(path), "scaricato_il": now()})
        if open(path, "rb").read(5).startswith(b"%PDF"):
            subprocess.run(["pdftotext", "-layout", path, f"{OUT}/text/{nm}.txt"], capture_output=True)
            r = subprocess.run(["pdfinfo", path], capture_output=True, text=True, errors="replace")
            pm = re.search(r"(?m)^Pages:\s*(\d+)", r.stdout)
            d["pagine"] = int(pm.group(1)) if pm else None
    M["generato_il"] = now()
    json.dump(M, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ok = [d for d in M["docs"].values() if d.get("sha256")]
print("FINE pagine:", len(M["pages"]), "documenti:", len(M["docs"]), "scaricati:", len(ok),
      "MB:", round(sum(d["bytes"] for d in ok) / 1e6, 1), flush=True)
