"""Adattatori dell'ingestion: per ogni tipo di fonte, come si scarica e come si calcola l'impronta del
contenuto. Le funzioni impronta_* lavorano sui byte e non toccano la rete: le usa anche il primo carico
(database/importa_corpus.py), cosi' copia locale e controllo dal vivo danno la stessa impronta."""
import os, re, html, time, hashlib, subprocess, tempfile, urllib.parse, datetime

AIFA, GU, NM = "https://www.aifa.gov.it", "https://www.gazzettaufficiale.it", "https://www.normattiva.it"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
PAUSA = 1.2            # secondi fra due richieste allo stesso sito
_ultima = {}
_TMP = tempfile.mkdtemp(prefix="ingestione_")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def _norm(t):
    return re.sub(r"\s+", " ", t).strip()


def _dec(b):
    return b.decode("utf-8", errors="replace").replace("\x00", "")


class Esito:
    """Risultato di un controllo. stato: ok, not_found, unreachable."""
    def __init__(self, stato, http=None, grezzo=None, impronta=None, pezzi=None, dettaglio=None, **extra):
        self.stato, self.http, self.grezzo, self.impronta = stato, http, grezzo, impronta
        self.pezzi, self.dettaglio, self.extra = pezzi or [], dettaglio, extra


def scarica(url, jar=None, tentativi=3):
    """GET con pausa per sito. Ritorna (codice, byte). codice None = sito non raggiungibile."""
    host = urllib.parse.urlsplit(url).netloc
    dest = os.path.join(_TMP, "f")
    for i in range(tentativi):
        attesa = PAUSA - (time.time() - _ultima.get(host, 0))
        if attesa > 0:
            time.sleep(attesa)
        cmd = ["curl", "-s", "-L", "-m", "90", "-A", UA, "-o", dest, "-w", "%{http_code}"]
        if jar:
            cmd += ["-c", jar, "-b", jar]
        r = subprocess.run(cmd + [url], capture_output=True, text=True)
        _ultima[host] = time.time()
        code = r.stdout.strip()
        if code == "200" and os.path.exists(dest):
            b = open(dest, "rb").read()
            if len(b) > 200 and b"502 Bad Gateway" not in b[:400]:
                return 200, b
        if code in ("404", "410"):
            return int(code), None
        time.sleep(3 * (i + 1))
    return None, None


def _pezzi(txt, size=20000):
    out, buf, n = [], [], 0
    for line in txt.split("\n"):
        buf.append(line); n += len(line) + 1
        if n > size:
            out.append((None, None, "\n".join(buf))); buf, n = [], 0
    if "".join(buf).strip():
        out.append((None, None, "\n".join(buf)))
    return out


# ------------------------------------------------------------------ pagine AIFA
def _abs(h):
    u = urllib.parse.urljoin(AIFA + "/", html.unescape(h).strip())
    p = urllib.parse.urlsplit(u)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, urllib.parse.quote(urllib.parse.unquote(p.path), safe="/%"), "", ""))


# Riquadri che il sito AIFA ripete su tutte le pagine (notizie, Instagram, avviso sui cookie, pie' di pagina):
# cambiano di continuo e non sono contenuto della pagina. Sono contenuti web con un identificativo stabile.
PARTI_COMUNI = {"1695269": "Descrizione cookieBar", "1631918": "Footer", "938268": "Ultimi Instagram",
                "236704": "Vai al profilo Instagram", "117925": "TUTTE LE NEWS - IN EVIDENZA",
                "50497": "TUTTE LE NEWS - NOTIZIE CITTADINO"}
_CONTENUTO = "com_liferay_journal_content_web_portlet_JournalContentPortlet"


def blocchi_pagina(raw):
    """Divide una pagina AIFA nei suoi riquadri: [(tipo, identificativo del contenuto, titolo, html)]."""
    t = _dec(raw)
    pos = [m.start() for m in re.finditer(r'<div class="portlet-boundary portlet-boundary_', t)]
    out = []
    for i, p in enumerate(pos):
        seg = t[p:pos[i + 1] if i + 1 < len(pos) else len(t)]
        tipo = re.match(r'<div class="portlet-boundary portlet-boundary_(\S+?)_\s', seg)
        m = re.search(r'data-analytics-asset-id="(\d+)" data-analytics-asset-title="([^"]*)"', seg)
        out.append((tipo.group(1) if tipo else "", m.group(1) if m else "", html.unescape(m.group(2)) if m else "", seg))
    return out


_ELENCO = "com_liferay_asset_publisher_web_portlet_AssetPublisherPortlet"
_CODA = ("com_liferay_nested_portlets_web_portlet_NestedPortletsPortlet", "it_gov_aifa_portlet_GestioneCookies")


def leggi_pagina(raw):
    """Ritorna (impronta, testo, documenti collegati, html del contenuto). Il contenuto di una pagina AIFA sono
    i suoi contenuti web e gli elenchi della colonna principale (per esempio l'elenco delle Note). Menu, notizie,
    Instagram, cookie e pie' di pagina sono ripetuti su tutto il sito e non entrano nell'impronta: altrimenti
    ogni pagina risulterebbe cambiata ogni giorno."""
    parti, coda, firma = [], False, []
    for tipo, aid, _, seg in blocchi_pagina(raw):
        coda = coda or tipo in _CODA          # da qui in poi ci sono solo i riquadri comuni a tutto il sito
        if not ((tipo == _CONTENUTO and aid not in PARTI_COMUNI) or (tipo == _ELENCO and not coda)):
            continue
        parti.append(seg)
        t = html.unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"<script.*?</script>|<style.*?</style>", "", seg, flags=re.S)))
        righe = [_norm(x) for x in t.split("\n") if x.strip()]
        # negli elenchi il sito non tiene fermo l'ordine delle voci con la stessa data: conta l'insieme, non l'ordine
        firma.append("\n".join(sorted(righe) if tipo == _ELENCO else righe))
    b = re.sub(r"<script.*?</script>|<style.*?</style>", "", "\n".join(parti), flags=re.S)
    txt = re.sub(r"\n\s*\n+", "\n", html.unescape(re.sub(r"<[^>]+>", "\n", b))).strip()
    docs = sorted({_abs(h) for h in re.findall(r'<a[^>]+href="([^"]+)"', b)
                   if "/documents/" in _abs(h) and "aifa.gov.it" in _abs(h)})
    return sha(("\n\n".join(firma) + "\n" + "\n".join(docs)).encode()), txt, docs, b


def leggi_elenco(corpo):
    """Dal corpo della pagina con l'elenco: {slug: (etichetta, in_vigore|abolita)}."""
    out = {}
    for h, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', corpo, flags=re.S):
        m = re.fullmatch(r"/nota-([a-z0-9]+)", h.strip())
        x = _norm(html.unescape(re.sub(r"<[^>]+>", "", x)))
        if m and x.lower().startswith("nota"):
            out[m.group(1)] = (x, "abolita" if "abolit" in x.lower() else "in_vigore")
    return out


def pagina(src):
    code, raw = scarica(src["url"])
    if code is None:
        return Esito("unreachable")
    if code != 200:
        return Esito("not_found", code)
    imp, txt, docs, corpo = leggi_pagina(raw)
    return Esito("ok", 200, raw, imp, _pezzi(txt), collegati=docs, corpo=corpo)


# ------------------------------------------------------------------ documenti (PDF, tabelle)
def testo_pdf(raw):
    """Testo pagina per pagina con pdftotext. Ritorna (pezzi, numero di pagine, pagine senza testo)."""
    p = os.path.join(_TMP, "d.pdf")
    open(p, "wb").write(raw)
    r = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True)
    if r.returncode != 0:
        return [], None, []
    pagine = _dec(r.stdout).split("\f")
    if pagine and not pagine[-1].strip():
        pagine = pagine[:-1]
    pezzi = [(i + 1, None, t) for i, t in enumerate(pagine) if t.strip()]
    vuote = [i + 1 for i, t in enumerate(pagine) if len(t.strip()) < 20]
    return pezzi, len(pagine), vuote


def documento(src):
    code, raw = scarica(src["url"])
    if code is None:
        return Esito("unreachable")
    if code != 200:
        return Esito("not_found", code)
    pezzi, n, vuote = testo_pdf(raw) if raw[:5] == b"%PDF-" else ([], None, [])
    return Esito("ok", 200, raw, sha(raw), pezzi, pagine=n, senza_testo=vuote)


# ------------------------------------------------------------------ Normattiva
def impronta_norma(raw):
    """Impronta del testo vigente: i metadati dell'intestazione (che contengono la data di consultazione) non contano."""
    x = re.sub(r"(?s)<meta>.*?</meta>", "", _dec(raw))
    return sha(_norm(html.unescape(re.sub(r"<[^>]+>", " ", x))).encode())


def testo_norma(raw):
    x = re.sub(r"(?s)<meta>.*?</meta>", "", _dec(raw))
    x = re.sub(r"(?s)<article\b", "\n\n<article", x)
    return re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x)))


def normattiva(src):
    """Il testo vigente oggi in Akoma Ntoso. Serve prima la pagina dell'atto, che apre la sessione."""
    jar = os.path.join(_TMP, "jar")
    code, _ = scarica(src["url"], jar=jar)
    if code is None:
        return Esito("unreachable")
    if code != 200:
        return Esito("not_found", code)
    m = src["meta"]
    oggi = datetime.date.today().strftime("%Y%m%d")
    code, raw = scarica(f"{NM}/do/atto/caricaAKN?dataGU={m['data_gazzetta']}&codiceRedaz={m['codice_redazionale']}&dataVigenza={oggi}", jar=jar)
    if code != 200 or b"<akomaNtoso" not in raw[:600]:
        return Esito("unreachable", dettaglio="la risposta non e' un testo Akoma Ntoso")
    return Esito("ok", 200, raw, impronta_norma(raw), _pezzi(testo_norma(raw)))


# ------------------------------------------------------------------ Gazzetta Ufficiale
def leggi_archivio(raw):
    """Numeri della serie generale elencati nell'archivio di un anno: [(data, numero)]."""
    out = []
    for d, n in re.findall(r"caricaDettaglio\?dataPubblicazioneGazzetta=(\d{4}-\d{2}-\d{2})&(?:amp;)?numeroGazzetta=(\d+)", _dec(raw)):
        if (d, int(n)) not in out:
            out.append((d, int(n)))
    return sorted(out)


def gazzetta_archivio(src):
    code, raw = scarica(src["url"])
    if code is None:
        return Esito("unreachable")
    if code != 200:
        return Esito("not_found", code)
    numeri = leggi_archivio(raw)
    return Esito("ok", 200, raw, sha(repr(numeri).encode()), numeri=numeri)


def leggi_sommario(raw):
    """Atti elencati nel sommario di un numero: [(codice redazionale, titolo)] e quelli che riguardano le Note."""
    atti = []
    for h, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', _dec(raw), flags=re.S):
        m = re.search(r"codiceRedazionale=([0-9A-Z]+)", h)
        x = _norm(html.unescape(re.sub(r"<[^>]+>", "", x)))
        if m and "caricaDettaglioAtto" in h and x and (m.group(1), x) not in atti:
            atti.append((m.group(1), x))
    sulle_note = [(c, x) for c, x in atti if re.search(r"\bnot[ae]\b", x, re.I) and re.search(r"AIFA|farmac", x, re.I)]
    return atti, sulle_note


def note_nel_titolo(titolo):
    """Numeri di Nota citati nel titolo di un atto ('Nota AIFA 97', 'Note AIFA n. 1 e 48', 'Nota N01')."""
    out = []
    for m in re.finditer(r"(?i)\bnot[ae]\s+(?:AIFA\s+)?(?:n\.\s*)?((?:N?\d{1,3})(?:\s*(?:,|e)\s*(?:n\.\s*)?N?\d{1,3})*)", titolo):
        for x in re.findall(r"(?i)N?\d{1,3}", m.group(1)):
            x = x.upper()
            x = x if x.startswith("N") else x.zfill(2)
            if x not in out:
                out.append(x)
    return out


def gazzetta_numero(src):
    code, raw = scarica(src["url"])
    if code is None:
        return Esito("unreachable")
    if code != 200:
        return Esito("not_found", code)
    atti, sulle_note = leggi_sommario(raw)
    return Esito("ok", 200, raw, sha(repr(sorted(atti)).encode()), atti=sulle_note)


def _testo_parte(raw):
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", raw.decode("utf-8", errors="replace"))
    pre = re.findall(r"(?s)<pre.*?</pre>", t)
    body = re.sub(r"<br\s*/?>", "\n", "\n".join(pre) if pre else t)
    return html.unescape(re.sub(r"<[^>]+>", "", body)).strip()


def componi_atto(albero, parti):
    """Testo dell'atto dalle sue parti. parti: [(collegamento, byte)] nell'ordine dell'albero; con albero senza
    articoli, una sola parte. E' la stessa composizione usata per la copia in corpus_ufficiale/gu_atti."""
    if not collegamenti_atto(albero):
        return _testo_parte(parti[0][1]) if parti else ""
    out = []
    for i, (h, raw) in enumerate(parti):
        tipo = "allegato" if "flagTipoArticolo=1" in h else ("articolo" if "flagTipoArticolo=0" in h else "parte")
        out.append(f"===== {tipo} {i + 1} =====\n" + _testo_parte(raw))
    return "\n\n".join(out)


def collegamenti_atto(albero):
    out = []
    for h in re.findall(r'href="(/atto/serie_generale/caricaArticolo\?[^"]+)"', albero.decode("utf-8", errors="replace")):
        h = html.unescape(h).split("#")[0]
        if h not in out:
            out.append(h)
    return out


def gazzetta_atto(src):
    """Albero degli articoli, poi ogni articolo e allegato. L'indirizzo ELI dell'atto contiene data e codice."""
    m = re.search(r"/eli/id/(\d{4})/(\d{2})/(\d{2})/([0-9A-Z]+)/", src["url"])
    q = f"atto.dataPubblicazioneGazzetta={m.group(1)}-{m.group(2)}-{m.group(3)}&atto.codiceRedazionale={m.group(4)}"
    code, albero = scarica(f"{GU}/atto/serie_generale/caricaAlberoArticoli/originario?{q}")
    if code is None:
        return Esito("unreachable")
    if code != 200:
        return Esito("not_found", code)
    hrefs = collegamenti_atto(albero)
    parti = []
    for h in hrefs or [f"/atto/serie_generale/caricaArticoloDefault/originario?{q}"]:
        code, raw = scarica(GU + h)
        if code != 200:
            return Esito("unreachable", dettaglio="una parte dell'atto non e' arrivata")
        parti.append((h, raw))
    txt = componi_atto(albero, parti)
    return Esito("ok", 200, txt.encode(), sha(txt.encode()), _pezzi(txt.replace("\x00", "")))


ADATTATORI = {"aifa_elenco": pagina, "aifa_pagina": pagina, "documento": documento, "normattiva": normattiva,
              "gazzetta_archivio": gazzetta_archivio, "gazzetta_numero": gazzetta_numero, "gazzetta_atto": gazzetta_atto}
