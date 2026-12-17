#!/usr/bin/env python3
"""Scarica il corpus ufficiale delle Note AIFA: pagine, documenti collegati, impronte, testo.
Uso: crawl.py <cartella_corpus>.  Ripartibile: salta cio' che e' gia' stato scaricato."""
import sys, os, re, json, html, time, hashlib, subprocess, urllib.parse, datetime

OUT = sys.argv[1]
BASE = "https://www.aifa.gov.it"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
PAUSE = 1.2
os.makedirs(f"{OUT}/pages", exist_ok=True)
os.makedirs(f"{OUT}/docs", exist_ok=True)
os.makedirs(f"{OUT}/text", exist_ok=True)
LOG = open(f"{OUT}/crawl.log", "a", encoding="utf-8")


def log(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True)
    LOG.write(line + "\n"); LOG.flush()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def looks_error(path):
    try:
        with open(path, "rb") as f:
            head = f.read(600)
    except OSError:
        return True
    if len(head) < 200:
        return True
    low = head.lower()
    return (b"502 bad gateway" in low or b"503 service" in low or b"504 gateway" in low
            or b"<title>error" in low)


def fetch(url, dest, tries=5):
    """Scarica url in dest. Ritorna (http_code, fetched_at) o (None, None)."""
    if os.path.exists(dest) and not looks_error(dest):
        return "cached", None
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "-m", "90", "-A", UA, "-o", dest, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        time.sleep(PAUSE)
        if code == "200" and not looks_error(dest):
            return code, now()
        log("  retry", i + 1, code, url)
        time.sleep(4 * (i + 1))
    return None, None


def abs_url(h):
    h = html.unescape(h).strip()
    u = urllib.parse.urljoin(BASE + "/", h)
    p = urllib.parse.urlsplit(u)
    path = urllib.parse.quote(urllib.parse.unquote(p.path), safe="/%")
    return urllib.parse.urlunsplit((p.scheme, p.netloc, path, p.query, ""))


def main_html(t):
    m = re.search(r"<main.*?</main>", t, flags=re.S)
    b = m.group(0) if m else t
    return re.sub(r"<script.*?</script>|<style.*?</style>", "", b, flags=re.S)


def plain(b):
    t = html.unescape(re.sub(r"<[^>]+>", "\n", b))
    return re.sub(r"\n\s*\n+", "\n", t)


def links(b):
    out = []
    for h, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', b, flags=re.S):
        txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()
        out.append((h, txt))
    return out


SOCIAL = ("facebook.", "linkedin.", "bsky.", "x.com", "twitter.", "wa.me", "telegram.", "instagram.",
          "youtube.", "spotify.", "mailto:")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def doc_name(url):
    p = urllib.parse.urlsplit(url)
    parts = [x for x in urllib.parse.unquote(p.path).split("/") if x]
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", parts[-1])[:120]
    # /documents/20142/<folder>/<file>
    folder = parts[2] if len(parts) >= 4 and parts[0] == "documents" else "x"
    return f"{folder}__{base}"


def pdf_meta(path, textpath):
    meta = {}
    r = subprocess.run(["pdfinfo", path], capture_output=True, text=True, errors="replace")
    for line in r.stdout.splitlines():
        k, _, v = line.partition(":")
        if k in ("Pages", "CreationDate", "ModDate", "Producer", "Creator", "Title"):
            meta[k] = v.strip()
    subprocess.run(["pdftotext", "-layout", path, textpath], capture_output=True)
    try:
        txt = open(textpath, encoding="utf-8", errors="replace").read()
    except OSError:
        txt = ""
    pages = txt.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    meta["text_chars"] = len(txt)
    meta["pages_without_text"] = [i + 1 for i, p in enumerate(pages) if len(p.strip()) < 40]
    r = subprocess.run(["pdfimages", "-list", path], capture_output=True, text=True, errors="replace")
    big = set()
    for line in r.stdout.splitlines()[2:]:
        c = line.split()
        if len(c) > 4 and c[3].isdigit() and c[4].isdigit() and int(c[3]) * int(c[4]) > 250000:
            big.add(int(c[0]))
    meta["pages_with_large_images"] = sorted(big)
    return meta


# ---------------------------------------------------------------- 1. elenco
manifest_path = f"{OUT}/manifest.json"
elenco = f"{OUT}/pages/elenco-note-aifa.html"
code, ts = fetch(BASE + "/elenco-note-aifa", elenco)
if code is None:
    log("ELENCO NON RAGGIUNGIBILE"); sys.exit(2)
t = open(elenco, encoding="utf-8", errors="replace").read()
notes = {}
for h, x in links(main_html(t)):
    m = re.fullmatch(r"/nota-([a-z0-9]+)", h.strip())
    if m and x.lower().startswith("nota"):
        slug = m.group(1)
        notes[slug] = {"slug": slug, "label": x, "status": "abolita" if "abolit" in x.lower() else "in vigore",
                       "page_url": BASE + h.strip()}
log("note in elenco:", len(notes), "in vigore:", sum(1 for n in notes.values() if n["status"] == "in vigore"))

# ---------------------------------------------------------------- 2. pagine e 3. documenti
docs = {}
if os.path.exists(manifest_path):
    try:
        old = json.load(open(manifest_path, encoding="utf-8"))
        docs = old.get("docs", {})
        for s, n in old.get("notes", {}).items():
            if s in notes and n.get("fetched_at"):
                notes[s]["fetched_at"] = n["fetched_at"]
    except Exception:
        pass

for slug, n in sorted(notes.items(), key=lambda kv: (len(kv[0]), kv[0])):
    dest = f"{OUT}/pages/nota-{slug}.html"
    code, ts = fetch(n["page_url"], dest)
    if code is None:
        n["error"] = "pagina non scaricata"; log("ERRORE pagina", slug); continue
    if ts:
        n["fetched_at"] = ts
    n["page_sha256"] = sha256(dest)
    b = main_html(open(dest, encoding="utf-8", errors="replace").read())
    txt = plain(b)
    open(f"{OUT}/text/page_nota-{slug}.txt", "w", encoding="utf-8").write(txt)
    n["page_text_chars"] = len(txt)
    n["documents"], n["external_links"], n["internal_links"] = [], [], []
    seen = set()
    for h, x in links(b):
        hu = html.unescape(h).strip()
        if hu.startswith("#") or hu.startswith("javascript") or any(s in hu for s in SOCIAL):
            continue
        u = abs_url(hu)
        if "/documents/" in u and "aifa.gov.it" in u:
            ent = next((d for d in n["documents"] if d["url"] == u), None)
            if ent is None:
                n["documents"].append({"url": u, "label": x})
            elif x and not ent["label"]:
                ent["label"] = x
        elif "aifa.gov.it" not in u:
            if u not in seen:
                seen.add(u); n["external_links"].append({"url": u, "label": x})
        elif re.search(r"/nota-[a-z0-9]+$", u) and u != n["page_url"]:
            if u not in seen:
                seen.add(u); n["internal_links"].append({"url": u, "label": x})
    log(f"nota {slug:>4} [{n['status']}] documenti:{len(n['documents'])} esterni:{len(n['external_links'])}")
    for d in n["documents"]:
        u = d["url"]
        name = doc_name(u)
        path = f"{OUT}/docs/{name}"
        rec = docs.get(u, {"url": u, "file": f"docs/{name}", "linked_from": [], "labels": []})
        if slug not in rec["linked_from"]:
            rec["linked_from"].append(slug)
        if d["label"] and d["label"] not in rec["labels"]:
            rec["labels"].append(d["label"])
        code, ts = fetch(u, path)
        if code is None:
            rec["error"] = "non scaricato"; log("  ERRORE doc", u)
        else:
            rec.pop("error", None)
            if ts:
                rec["fetched_at"] = ts
            rec["bytes"] = os.path.getsize(path)
            rec["sha256"] = sha256(path)
            with open(path, "rb") as f:
                magic = f.read(5)
            rec["kind"] = "pdf" if magic.startswith(b"%PDF") else "altro"
            if rec["kind"] == "pdf" and "pdf" not in rec:
                rec["pdf"] = pdf_meta(path, f"{OUT}/text/{name}.txt")
        docs[u] = rec
    json.dump({"generated_at": now(), "source": BASE + "/elenco-note-aifa", "notes": notes, "docs": docs},
              open(manifest_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ok = sum(1 for d in docs.values() if "error" not in d)
log("FINE. note:", len(notes), "documenti:", len(docs), "scaricati:", ok,
    "MB:", round(sum(d.get("bytes", 0) for d in docs.values()) / 1e6, 1))
