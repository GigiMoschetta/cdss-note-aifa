#!/usr/bin/env python3
"""Controlla se le fonti del corpus sono cambiate rispetto all'ultima copia. Non modifica i documenti del corpus.

Uso: verifica_aggiornamenti.py <cartella_corpus> [--completo] [--gazzetta-dal AAAA-MM-GG]

Che cosa controlla:
  1. elenco delle Note: Note nuove, abolite, scomparse;
  2. pagine delle Note e pagine collegate: testo del corpo e insieme dei documenti collegati;
  3. documenti: dimensione e data di modifica dichiarate dal server (con --completo: riscarico e impronta SHA-256);
  4. norme: testo vigente oggi su Normattiva confrontato con quello in copia;
  5. Gazzetta Ufficiale: numeri usciti dopo l'ultimo controllo, alla ricerca di atti sulle Note.

Scrive aggiornamenti/stato.json (esito dell'ultimo controllo, fonte per fonte), aggiunge una riga a
aggiornamenti/REGISTRO.md e, se trova atti nuovi in Gazzetta, li aggiunge a aggiornamenti/gazzetta_nuovi_atti.json.
Esce con codice 1 se qualcosa e' cambiato, 0 se tutto e' invariato, 2 se una fonte non era raggiungibile.
Un sito irraggiungibile non e' un documento cambiato: viene segnalato a parte."""
import sys, os, re, json, html, time, hashlib, subprocess, urllib.parse, datetime, tempfile

OUT = sys.argv[1]
FULL = "--completo" in sys.argv
BASE, GU, NM = "https://www.aifa.gov.it", "https://www.gazzettaufficiale.it", "https://www.normattiva.it"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
PAUSE = 1.0
TMP = tempfile.mkdtemp(prefix="verifica_")
AGG = f"{OUT}/aggiornamenti"
os.makedirs(AGG, exist_ok=True)
OGGI = datetime.date.today()
changes, unreachable, checked = [], [], 0


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def curl(url, dest=None, head=False, jar=None, tries=3):
    for i in range(tries):
        cmd = ["curl", "-s", "-L", "-m", "90", "-A", UA]
        if jar:
            cmd += ["-c", jar, "-b", jar]
        cmd += ["-I"] if head else ["-o", dest, "-w", "%{http_code}"]
        r = subprocess.run(cmd + [url], capture_output=True, text=True, errors="replace")
        time.sleep(PAUSE)
        if head:
            codes = re.findall(r"(?m)^HTTP/\S+ (\d{3})", r.stdout)
            if codes and codes[-1] == "200":
                return r.stdout
            if codes and codes[-1] == "404":
                return "404"
        else:
            code = r.stdout.strip()
            if code == "200" and os.path.getsize(dest) > 200 and b"502 Bad Gateway" not in open(dest, "rb").read(400):
                return "200"
            if code == "404":
                return "404"
        time.sleep(3 * (i + 1))
    return None


def body_text(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r"<main.*?</main>", t, flags=re.S)
    b = re.sub(r"<script.*?</script>|<style.*?</style>", "", m.group(0) if m else t, flags=re.S)
    # il riquadro delle ultime notizie cambia ogni giorno e non fa parte del contenuto della pagina
    b = re.sub(r'(?s)<div class="news-list-box.*?</section>', "", b)
    return b, re.sub(r"\n\s*\n+", "\n", html.unescape(re.sub(r"<[^>]+>", "\n", b)))


def norm(t):
    return re.sub(r"\s+", " ", t).strip()


def absu(h):
    u = urllib.parse.urljoin(BASE + "/", html.unescape(h).strip())
    p = urllib.parse.urlsplit(u)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, urllib.parse.quote(urllib.parse.unquote(p.path), safe="/%"), "", ""))


def doc_links(b):
    return {absu(h) for h in re.findall(r'<a[^>]+href="([^"]+)"', b) if "/documents/" in absu(h) and "aifa.gov.it" in absu(h)}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def note(kind, src, what, **extra):
    changes.append(dict(tipo=kind, fonte=src, cosa=what, **extra))
    print("CAMBIATO", kind, src, "-", what, flush=True)


def check_page(url, stored_html_path, stored_docs, label):
    """Confronta testo del corpo e documenti collegati di una pagina con la copia."""
    global checked
    dest = f"{TMP}/p.html"
    r = curl(url, dest)
    checked += 1
    if r is None:
        unreachable.append(url); return
    if r == "404":
        note("pagina", url, "non esiste piu'", etichetta=label); return
    b, txt = body_text(dest)
    old = body_text(stored_html_path)[1] if os.path.exists(stored_html_path) else ""
    if norm(old) != norm(txt):
        note("pagina", url, "testo della pagina cambiato", etichetta=label)
    new, oldset = doc_links(b), set(stored_docs)
    for u in sorted(new - oldset):
        note("documento", u, "nuovo documento collegato", pagina=url)
    for u in sorted(oldset - new):
        note("documento", u, "documento non piu' collegato", pagina=url)


def check_doc(url, rec, base):
    """Confronta un documento con la copia: dimensione e data dal server, o impronta con --completo."""
    global checked
    checked += 1
    path = os.path.join(base, rec.get("file", "")) if rec.get("file") else None
    if FULL and path:
        dest = f"{TMP}/d.bin"
        r = curl(url, dest)
        if r is None:
            unreachable.append(url)
        elif r == "404":
            note("documento", url, "non esiste piu'")
        elif sha(dest) != rec.get("sha256"):
            note("documento", url, "contenuto cambiato (impronta diversa)", impronta_nuova=sha(dest))
        return
    h = curl(url, head=True)
    if h is None:
        unreachable.append(url); return
    if h == "404":
        note("documento", url, "non esiste piu'"); return
    m = re.findall(r"(?im)^content-length:\s*(\d+)", h)
    lm = re.findall(r"(?im)^last-modified:\s*(.+)$", h)
    size = int(m[-1]) if m else None
    known = rec.get("bytes") or rec.get("bytes_dichiarati")
    if size and known and size != known:
        note("documento", url, f"dimensione cambiata: {known} -> {size}", modificato_il=lm[-1].strip() if lm else None)
    elif lm and rec.get("fetched_at", rec.get("scaricato_il")):
        try:
            t = datetime.datetime.strptime(lm[-1].strip(), "%a, %d %b %Y %H:%M:%S %Z").replace(tzinfo=datetime.timezone.utc)
            f = datetime.datetime.strptime(rec.get("fetched_at", rec.get("scaricato_il")), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
            if t > f:
                note("documento", url, "modificato sul server dopo la copia", modificato_il=lm[-1].strip())
        except ValueError:
            pass


# ------------------------------------------------------------------ 1-3. Note
M = json.load(open(f"{OUT}/manifest.json", encoding="utf-8"))
dest = f"{TMP}/elenco.html"
r = curl(BASE + "/elenco-note-aifa", dest)
if r != "200":
    unreachable.append(BASE + "/elenco-note-aifa")
else:
    b, _ = body_text(dest)
    cur = {}
    for h, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', b, flags=re.S):
        m = re.fullmatch(r"/nota-([a-z0-9]+)", h.strip())
        x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()
        if m and x.lower().startswith("nota"):
            cur[m.group(1)] = "abolita" if "abolit" in x.lower() else "in vigore"
    for s in sorted(set(cur) - set(M["notes"])):
        note("nota", BASE + "/nota-" + s, f"Nota nuova nell'elenco ({cur[s]})")
    for s in sorted(set(M["notes"]) - set(cur)):
        note("nota", BASE + "/nota-" + s, "Nota scomparsa dall'elenco")
    for s in sorted(set(cur) & set(M["notes"])):
        if cur[s] != M["notes"][s]["status"]:
            note("nota", BASE + "/nota-" + s, f"stato cambiato: {M['notes'][s]['status']} -> {cur[s]}")
print("elenco controllato", flush=True)
for s, n in sorted(M["notes"].items()):
    check_page(n["page_url"], f"{OUT}/pages/nota-{s}.html", [d["url"] for d in n.get("documents", [])], n["label"])
print("pagine delle Note controllate", flush=True)
for u, d in M["docs"].items():
    check_doc(u, d, OUT)
print("documenti delle Note controllati", flush=True)

# ------------------------------------------------------------------ 2-3. pagine collegate
cp = f"{OUT}/collegati/manifest_collegati.json"
if os.path.exists(cp):
    C = json.load(open(cp, encoding="utf-8"))
    for slug, p in C["pages"].items():
        if p.get("file"):
            check_page(p["url"], f"{OUT}/collegati/" + p["file"], p.get("documenti", []), p.get("titolo"))
    for u, d in C["docs"].items():
        if d.get("file"):
            check_doc(u, d, f"{OUT}/collegati")
    print("pagine collegate controllate", flush=True)

# ------------------------------------------------------------------ 4. norme
ip = f"{OUT}/norme/indice.json"
if os.path.exists(ip):
    I = json.load(open(ip, encoding="utf-8"))
    jar = f"{TMP}/jar"
    for sigla, v in I.items():
        if "errore" in v:
            continue
        checked += 1
        if curl(v["url"], f"{TMP}/n.html", jar=jar) != "200":
            unreachable.append(v["url"]); continue
        dest = f"{TMP}/n.xml"
        u = f"{NM}/do/atto/caricaAKN?dataGU={v['data_gazzetta']}&codiceRedaz={v['codice_redazionale']}&dataVigenza={OGGI.strftime('%Y%m%d')}"
        if curl(u, dest, jar=jar) != "200" or "<akomaNtoso" not in open(dest, encoding="utf-8", errors="replace").read(600):
            unreachable.append(u); continue

        def body(p):
            x = open(p, encoding="utf-8", errors="replace").read()
            return norm(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<meta>.*?</meta>", "", x))))
        if body(dest) != body(f"{OUT}/norme/{sigla}.xml"):
            note("norma", v["url"], f"testo vigente cambiato rispetto alla copia del {v['vigenza']}", sigla=sigla)
    print("norme controllate", flush=True)

# ------------------------------------------------------------------ 5. Gazzetta: numeri nuovi
sp = f"{AGG}/stato.json"
prev = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
dal = None
if "--gazzetta-dal" in sys.argv:
    dal = sys.argv[sys.argv.index("--gazzetta-dal") + 1]
dal = dal or prev.get("gazzetta_controllata_fino_al") or (OGGI - datetime.timedelta(days=20)).isoformat()
gp = f"{AGG}/gazzetta_nuovi_atti.json"
NEW = json.load(open(gp, encoding="utf-8")) if os.path.exists(gp) else {}
last = dal
issues = []
for year in sorted({int(dal[:4]), OGGI.year}):
    dest = f"{TMP}/arch.html"
    if curl(f"{GU}/ricercaArchivioCompleto/serie_generale/{year}", dest) != "200":
        unreachable.append(f"{GU}/ricercaArchivioCompleto/serie_generale/{year}"); continue
    for d, n in re.findall(r"caricaDettaglio\?dataPubblicazioneGazzetta=(\d{4}-\d{2}-\d{2})&(?:amp;)?numeroGazzetta=(\d+)", open(dest, encoding="utf-8", errors="replace").read()):
        if d > dal and (d, int(n)) not in issues:
            issues.append((d, int(n)))
for d, n in sorted(issues):
    checked += 1
    dest = f"{TMP}/gu.html"
    url = f"{GU}/eli/gu/{d.replace('-', '/')}/{n}/sg/html"
    if curl(url, dest) != "200":
        unreachable.append(url); continue
    t = open(dest, encoding="utf-8", errors="replace").read()
    for h, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, flags=re.S):
        x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()
        m = re.search(r"codiceRedazionale=([0-9A-Z]+)", h)
        if m and "caricaDettaglioAtto" in h and re.search(r"\bnot[ae]\b", x, re.I) and re.search(r"AIFA|farmac", x, re.I):
            cod = m.group(1)
            if cod not in NEW:
                NEW[cod] = {"gazzetta": f"n. {n} del {d}", "data": d, "numero": n, "titolo": x[:400],
                            "url": f"{GU}/eli/id/{d.replace('-', '/')}/{cod}/sg", "trovato_il": now()}
                note("gazzetta", NEW[cod]["url"], "atto sulle Note pubblicato in Gazzetta: " + x[:160], gazzetta=NEW[cod]["gazzetta"])
    last = max(last, d)
json.dump(NEW, open(gp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"Gazzetta: {len(issues)} numeri controllati dal {dal}", flush=True)

# ------------------------------------------------------------------ esito
stato = {"controllato_il": now(), "modo": "completo" if FULL else "rapido", "fonti_controllate": checked,
         "cambiamenti": changes, "non_raggiungibili": sorted(set(unreachable)),
         "gazzetta_controllata_fino_al": last if not any("gazzettaufficiale" in u for u in unreachable) else dal}
json.dump(stato, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
reg = f"{AGG}/REGISTRO.md"
if not os.path.exists(reg):
    open(reg, "w", encoding="utf-8").write("# Registro dei controlli sulle fonti\n\nUna riga per controllo. Il dettaglio dell'ultimo e' in `stato.json`.\n\n"
                                           "| Data (UTC) | Modo | Fonti controllate | Cambiamenti | Non raggiungibili |\n|---|---|---:|---:|---:|\n")
open(reg, "a", encoding="utf-8").write(f"| {stato['controllato_il']} | {stato['modo']} | {checked} | {len(changes)} | {len(stato['non_raggiungibili'])} |\n")
print(f"FINE fonti controllate: {checked} cambiamenti: {len(changes)} non raggiungibili: {len(stato['non_raggiungibili'])}", flush=True)
sys.exit(1 if changes else (2 if unreachable else 0))
