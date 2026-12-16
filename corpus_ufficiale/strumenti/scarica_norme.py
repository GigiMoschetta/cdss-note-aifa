#!/usr/bin/env python3
"""Scarica da Normattiva il testo vigente delle norme generali che reggono Note, rimborso, prescrizione,
responsabilita' e dati. Uso: scarica_norme.py <cartella_corpus>
Scrive norme/<sigla>.xml (Akoma Ntoso), norme/<sigla>.txt e norme/indice.json. Ripartibile."""
import sys, os, re, json, html, time, hashlib, subprocess, datetime

OUT = os.path.join(sys.argv[1], "norme")
NM = "https://www.normattiva.it"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
os.makedirs(OUT, exist_ok=True)
NORME = [
    ("l-537-1993", "stato:legge:1993-12-24;537", "Classi di rimborsabilita' dei medicinali (art. 8, commi 10 e seguenti)"),
    ("dl-323-1996", "stato:decreto.legge:1996-06-20;323", "Prescrizione a carico del SSN nel rispetto delle Note (art. 1, comma 4)"),
    ("dl-536-1996", "stato:decreto.legge:1996-10-21;536", "Elenco dei medicinali erogabili a carico del SSN per usi non autorizzati (convertito dalla L. 648/1996)"),
    ("l-648-1996", "stato:legge:1996-12-23;648", "Legge di conversione del DL 536/1996"),
    ("dl-23-1998", "stato:decreto.legge:1998-02-17;23", "Uso dei medicinali fuori indicazione (art. 3; convertito dalla L. 94/1998)"),
    ("dl-347-2001", "stato:decreto.legge:2001-09-18;347", "Rimborso al prezzo di riferimento, distribuzione diretta e per conto (convertito dalla L. 405/2001)"),
    ("dl-269-2003", "stato:decreto.legge:2003-09-30;269", "Istituzione dell'AIFA e competenze su prezzi, rimborso e Note (art. 48; convertito dalla L. 326/2003)"),
    ("dlgs-219-2006", "stato:decreto.legislativo:2006-04-24;219", "Codice dei medicinali: classificazione ai fini della fornitura, ricette, pubblicita'"),
    ("l-296-2006", "stato:legge:2006-12-27;296", "Limiti all'uso fuori indicazione a carico del SSN (art. 1, comma 796, lettera z)"),
    ("dl-95-2012", "stato:decreto.legge:2012-07-06;95", "Prescrizione per principio attivo (art. 15, comma 11-bis)"),
    ("dl-158-2012", "stato:decreto.legge:2012-09-13;158", "Decreto Balduzzi: revisione del prontuario e innovativita'"),
    ("dl-179-2012", "stato:decreto.legge:2012-10-18;179", "Fascicolo sanitario elettronico (art. 12) e prescrizione elettronica (art. 13)"),
    ("l-24-2017", "stato:legge:2017-03-08;24", "Responsabilita' professionale degli esercenti le professioni sanitarie"),
    ("dlgs-196-2003", "stato:decreto.legislativo:2003-06-30;196", "Codice in materia di protezione dei dati personali"),
    ("dlgs-206-2005", "stato:decreto.legislativo:2005-09-06;206", "Codice del consumo: responsabilita' per danno da prodotti difettosi (artt. 114-127)"),
    ("dlgs-70-2003", "stato:decreto.legislativo:2003-04-09;70", "Servizi della societa' dell'informazione: obblighi informativi di chi gestisce un sito"),
    ("dlgs-137-2022", "stato:decreto.legislativo:2022-08-05;137", "Adeguamento al regolamento (UE) 2017/745 sui dispositivi medici"),
    ("l-633-1941", "stato:legge:1941-04-22;633", "Diritto d'autore: gli atti ufficiali non sono protetti (art. 5)"),
    ("dlgs-36-2006", "stato:decreto.legislativo:2006-01-24;36", "Riutilizzo dei documenti del settore pubblico"),
    ("l-199-2025", "stato:legge:2025-12-30;199", "Legge di bilancio 2026: revisione annuale del Prontuario farmaceutico nazionale"),
    ("dm-245-2004", "ministero.salute:decreto:2004-09-20;245", "Regolamento di organizzazione e funzionamento dell'AIFA"),
]
OGGI = datetime.date.today().strftime("%Y%m%d")
JAR = os.path.join(OUT, ".cookie")  # Normattiva serve il testo solo nella sessione aperta dalla pagina dell'atto


def get(url, dest, minsize=1500):
    if os.path.exists(dest) and os.path.getsize(dest) > minsize:
        return True
    for i in range(3):
        r = subprocess.run(["curl", "-s", "-L", "-m", "120", "-A", UA, "-c", JAR, "-b", JAR, "-o", dest, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        time.sleep(1.5)
        if r.stdout.strip() == "200" and os.path.getsize(dest) > minsize:
            return True
        time.sleep(3 * (i + 1))
    return False


def akn_text(x):
    x = re.sub(r"(?s)<meta>.*?</meta>", "", x)
    x = re.sub(r"</(p|heading|num|article|paragraph|content|chapter|title|section)>", "\n", x)
    t = html.unescape(re.sub(r"<[^>]+>", "", x))
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", t)).strip()


ipath = f"{OUT}/indice.json"
I = json.load(open(ipath, encoding="utf-8")) if os.path.exists(ipath) else {}
for sigla, urn, perche in NORME:
    url = f"{NM}/uri-res/N2Ls?urn:nir:{urn}"
    page = f"{OUT}/{sigla}.pagina.html"
    rec = {"urn": "urn:nir:" + urn, "url": url, "perche": perche}
    if not get(url, page):
        rec["errore"] = "pagina non scaricata"; I[sigla] = rec; print("ERRORE", sigla, flush=True); continue
    t = open(page, encoding="utf-8", errors="replace").read()
    m = re.search(r"caricaAKN\?dataGU=(\d{8})&(?:amp;)?codiceRedaz=([0-9A-Z]+)", t)
    tt = re.search(r"<title>(.*?)</title>", t, flags=re.S)
    rec["titolo"] = re.sub(r"\s+", " ", html.unescape(tt.group(1))).replace(" - Normattiva", "").strip() if tt else None
    os.remove(page)
    if not m:
        rec["errore"] = "atto non individuato"; I[sigla] = rec; print("ERRORE (atto)", sigla, flush=True); continue
    xmlp = f"{OUT}/{sigla}.xml"
    vig = I.get(sigla, {}).get("vigenza") or OGGI
    if not get(f"{NM}/do/atto/caricaAKN?dataGU={m.group(1)}&codiceRedaz={m.group(2)}&dataVigenza={vig}", xmlp, 4000):
        rec["errore"] = "testo non scaricato"; I[sigla] = rec; print("ERRORE (testo)", sigla, flush=True); continue
    x = open(xmlp, encoding="utf-8", errors="replace").read()
    if "<akomaNtoso" not in x[:600]:
        os.remove(xmlp); rec["errore"] = "risposta non valida"; I[sigla] = rec; print("ERRORE (formato)", sigla, flush=True); continue
    txt = akn_text(x)
    open(f"{OUT}/{sigla}.txt", "w", encoding="utf-8").write(txt)
    rec.update({"data_gazzetta": m.group(1), "codice_redazionale": m.group(2), "vigenza": vig,
                "file": f"norme/{sigla}.xml", "testo": f"norme/{sigla}.txt", "caratteri": len(txt),
                "articoli": len(re.findall(r"<article[\s>]", x)),
                "sha256": hashlib.sha256(open(xmlp, "rb").read()).hexdigest()})
    I[sigla] = rec
    print(sigla, rec["titolo"], "| articoli:", rec["articoli"], "caratteri:", len(txt), flush=True)
    json.dump(I, open(ipath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if os.path.exists(JAR):
    os.remove(JAR)
json.dump(I, open(ipath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("FINE norme:", len(I), "scaricate:", sum(1 for v in I.values() if "errore" not in v), flush=True)
