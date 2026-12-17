#!/usr/bin/env python3
"""Costruisce il sito statico da corpus_ufficiale/ e dai pacchetti di regole.

  python3 sito/costruisci.py              sito pubblico: solo contenuti verificabili da programma o firmati
  python3 sito/costruisci.py --anteprima  aggiunge schede di lettura non riviste e regole in bozza, con avviso

Scrive in sito/dist/. Non usa la rete. Quando il database sarà in esercizio, questo
programma leggerà da lì; il formato dei file prodotti resta lo stesso.
"""
from __future__ import annotations
import datetime, hashlib, json, os, re, shutil, subprocess, sys, unicodedata

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
CORPUS = os.path.join(RADICE, "corpus_ufficiale")
DIST = os.path.join(QUI, "dist")
sys.path.insert(0, os.path.join(RADICE, "ingestione"))
import adattatori  # noqa: E402  (stessa lettura delle pagine usata dall'ingestion)

ANTEPRIMA = "--anteprima" in sys.argv


def leggi(p, **k):
    return json.load(open(os.path.join(CORPUS, p), encoding="utf-8"), **k)


def scrivi(p, x):
    p = os.path.join(DIST, p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s = json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    open(p, "w", encoding="utf-8").write(s)
    return len(s.encode())


def piega(s):
    """Minuscole senza accenti, per la ricerca."""
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"\s+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def testo_documento(file):
    base = os.path.basename(file) + ".txt"
    for d in ("text_riparato", "text"):
        p = os.path.join(CORPUS, d, base)
        if os.path.exists(p):
            t = unicodedata.normalize("NFKC", open(p, encoding="utf-8", errors="replace").read())
            return [re.sub(r"[ \t]+\n", "\n", x).strip("\n") for x in t.split("\f")], d == "text_riparato"
    return None, False


def codice(slug):
    return "N01" if slug == "n01" else slug


def ordine(slug):
    return (1, 0) if slug == "n01" else (0, int(slug))


def nome_farmaco(s):
    """Nome da mostrare e chiavi di ricerca di una voce dell'elenco farmaci di una scheda."""
    base = re.sub(r"\s*\([^)]*\)?|\s*\[[^\]]*\]", "", s).strip(" -–·;,")
    base = re.sub(r"\s+-\s+.*$", "", base)
    return base


def main():
    man = leggi("manifest.json")
    stato = leggi("aggiornamenti/stato.json")
    atti = leggi("gu_atti/indice.json")
    nuovi = leggi("aggiornamenti/gazzetta_nuovi_atti.json")
    aree = json.load(open(os.path.join(RADICE, "documentazione", "note", "aree.json"), encoding="utf-8"))
    revisioni = json.load(open(os.path.join(QUI, "revisioni.json"), encoding="utf-8"))

    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    for f in os.listdir(os.path.join(QUI, "sorgente")):
        shutil.copy(os.path.join(QUI, "sorgente", f), os.path.join(DIST, f))
    shutil.copy(os.path.join(QUI, "motore", "motore.js"), os.path.join(DIST, "motore.js"))

    # atti in Gazzetta per Nota, dal titolo
    atti_per_nota = {}
    for cod, a in atti.items():
        m = re.search(r"del (\d{4}-\d{2}-\d{2})", a["gazzetta"])
        for n in adattatori.note_nel_titolo(a["titolo"]):
            atti_per_nota.setdefault(n.lower().lstrip("0") or "0", []).append(
                {"codice": cod, "titolo": re.sub(r"\s*\(\w+\)\s*Pag\..*$", "", a["titolo"]), "gazzetta": a["gazzetta"], "data": m.group(1) if m else None, "url": a["url"]})

    # pacchetti di regole
    regole = {}
    for f in sorted(os.listdir(os.path.join(QUI, "regole"))):
        if not re.fullmatch(r"nota-\w+\.json", f):
            continue
        grezzo = open(os.path.join(QUI, "regole", f), "rb").read()
        pac = json.loads(grezzo)
        slug = f[5:-5]
        impronta = hashlib.sha256(grezzo).hexdigest()
        # Nel sito pubblico un pacchetto entra solo se è firmato E la firma riguarda proprio questi byte:
        # revisioni.json deve riportare la stessa impronta, il nome di chi ha rivisto e la data.
        firma = (revisioni.get("regole") or {}).get(slug) or {}
        firmato = pac["stato"] == "firmata" and firma.get("sha256") == impronta and bool(firma.get("da")) and bool(firma.get("il"))
        if pac["stato"] == "firmata" and not firmato:
            print(f"  ATTENZIONE {f}: stato «firmata» ma in revisioni.json manca una firma con questa impronta: escluso")
        if firmato or (ANTEPRIMA and pac["stato"] == "bozza"):
            # In ogni caso un pacchetto entra solo se supera la verifica (fonte, citazioni, griglia, due motori).
            v = subprocess.run([sys.executable, os.path.join(QUI, "prove", "verifica.py"), "pacchetto", os.path.join(QUI, "regole", f)], capture_output=True, text=True)
            if v.returncode != 0:
                print(f"  ATTENZIONE {f}: verifica NON superata, pacchetto escluso dal sito")
                print("   " + "\n   ".join(l for l in v.stdout.splitlines() if "ERRORE" in l))
                continue
            os.makedirs(os.path.join(DIST, "dati", "regole"), exist_ok=True)
            open(os.path.join(DIST, "dati", "regole", f), "wb").write(grezzo)
            regole[slug] = {"stato": pac["stato"], "sha256": impronta, "firmata_da": firma.get("da") if firmato else None, "firmata_il": firma.get("il") if firmato else None, "indicazioni": len(pac["indicazioni"]),
                            "farmaci": [x["nome"] for x in pac["farmaci"]]}

    indice_note, farmaci, ricerca, controlli = [], {}, [], []
    for slug in sorted(man["notes"], key=ordine):
        n = man["notes"][slug]
        cod = codice(slug)
        in_vigore = n["status"] == "in vigore"
        prof_p = os.path.join(CORPUS, "profili", f"nota-{slug}.json")
        prof = json.load(open(prof_p, encoding="utf-8")) if os.path.exists(prof_p) else None
        rev = (revisioni.get("schede") or {}).get(cod, {})
        _, testo_pagina, _, _ = adattatori.leggi_pagina(open(os.path.join(CORPUS, "pages", f"nota-{slug}.html"), "rb").read())
        testo_pagina = unicodedata.normalize("NFKC", testo_pagina)

        documenti, principale = [], None
        for d in n["documents"]:
            m = man["docs"].get(d["url"], {})
            pdf = m.get("pdf") or {}
            doc = {"etichetta": re.sub(r"\s*\[[^\]]*\]|\s*>\s*$", "", d["label"]).strip(), "url": d["url"], "tipo": m.get("tipo"),
                   "pagine": int(pdf["Pages"]) if pdf.get("Pages") else None, "sha256": m.get("sha256"), "scaricato_il": m.get("fetched_at"),
                   "solo_immagine": pdf.get("pages_without_text") or [], "file": m.get("file")}
            documenti.append(doc)
            if principale is None and m.get("tipo") == "testo della Nota" and in_vigore:
                principale = doc
        testo = None
        if principale:
            pagine, riparato = testo_documento(principale["file"])
            if pagine and sum(len(p) for p in pagine) > 500:
                testo = {"fonte": principale["etichetta"], "url": principale["url"], "sha256": principale["sha256"], "riparato": riparato, "pagine": pagine}
        tutto = piega(testo_pagina + " " + (" ".join(testo["pagine"]) if testo else ""))

        scheda = None
        if prof:
            # ogni farmaco della scheda deve comparire nel testo ufficiale della Nota: lo controlla il programma
            voci = []
            for f in prof["farmaci"]:
                nome = nome_farmaco(f)
                pezzi = [x for x in re.split(r"\s*(?:\+|/|,| e )\s*", piega(nome)) if len(x) > 3]
                trovato = bool(pezzi) and all(x in tutto or x.rstrip("aeio") in tutto for x in pezzi)
                voci.append({"nome": nome, "voce": f, "nel_testo": trovato})
                controlli.append((cod, nome, trovato))
                if trovato:
                    farmaci.setdefault(piega(nome), {"nome": nome[0].upper() + nome[1:], "note": []})["note"].append(cod)
            pt = prof.get("piano_terapeutico") or {}
            pr = prof.get("prescrittore") or {}
            scheda = {
                "rivista": rev.get("scheda") == "rivista", "rivista_da": rev.get("da"), "rivista_il": rev.get("il"),
                "area": prof["area_terapeutica"], "farmaci": voci, "indicazioni": prof["indicazioni"], "indicazioni_nota": prof.get("indicazioni_nota"),
                "prescrittore": pr.get("chi"), "prescrittore_frase": pr.get("frase_del_testo") or pr.get("frase") or pr.get("frase_da_atto"),
                "piano_terapeutico": pt.get("valore"), "piano_terapeutico_nota": pt.get("nota"), "scheda_o_registro": prof.get("scheda_o_registro"),
                "durata": prof.get("durata_nota"), "rimandi": prof.get("rimandi"), "termini_di_giudizio": prof.get("termini_di_giudizio"),
                "punteggi": prof.get("punteggi_o_carte"), "ambiguita": prof.get("incoerenze_o_ambiguita"), "non_verificato": prof.get("non_verificato"),
                "ultimo_atto": (prof.get("ultimo_atto") or {}).get("descrizione"), "in_vigore_dal": prof.get("in_vigore_dal"),
                "uso_medicina_generale": prof.get("adatta_a_mmg"),
            }
        mostra_scheda = scheda is not None and (scheda["rivista"] or ANTEPRIMA)
        a = aree.get(slug.lower(), {})
        voce = {"slug": slug, "codice": cod, "in_vigore": in_vigore, "area": a.get("area") or ("" if in_vigore else "Abolita"),
                "piano_terapeutico": a.get("piano_terapeutico") if mostra_scheda else None,
                "farmaci": sorted({v["nome"] for v in scheda["farmaci"] if v["nel_testo"]}, key=piega) if scheda else [],
                "regole": regole.get(slug, {}).get("stato"), "scheda": mostra_scheda,
                "ultimo_atto_data": max((x["data"] for x in atti_per_nota.get(slug.lstrip("0"), []) if x["data"]), default=None)}
        indice_note.append(voce)
        scrivi(f"dati/nota-{slug}.json", {
            "slug": slug, "codice": cod, "in_vigore": in_vigore, "etichetta": n["label"], "url": n["page_url"], "scaricata_il": n["fetched_at"],
            "impronta_pagina": n["page_sha256"], "area": voce["area"], "scheda": scheda if mostra_scheda else None,
            "documenti": documenti, "atti_gazzetta": sorted(atti_per_nota.get(slug.lstrip("0"), []), key=lambda x: x["data"] or "", reverse=True),
            "testo": testo, "testo_pagina": testo_pagina, "regole": regole.get(slug)})
        if in_vigore:
            for i, p in enumerate(testo["pagine"] if testo else []):
                if p.strip():
                    ricerca.append({"n": cod, "s": slug, "d": testo["fonte"], "p": i + 1, "t": re.sub(r"\s+", " ", p).strip()})
            ricerca.append({"n": cod, "s": slug, "d": "Pagina AIFA della Nota", "p": None, "t": re.sub(r"\s+", " ", testo_pagina).strip()})

    # farmaci dei pacchetti di regole (nomi già verificati dalle citazioni)
    for slug, r in regole.items():
        for nome in r["farmaci"]:
            v = farmaci.setdefault(piega(nome), {"nome": nome, "note": []})
            if codice(slug) not in v["note"]:
                v["note"].append(codice(slug))

    novita = sorted(({"codice": c, "titolo": re.sub(r"\s*\(\w+\)\s*Pag\..*$", "", a["titolo"]), "gazzetta": a["gazzetta"], "data": a["data"], "url": a["url"],
                      "note": [x.lstrip("0") if not x.startswith("N") else x for x in adattatori.note_nel_titolo(a["titolo"])]} for c, a in nuovi.items()),
                    key=lambda x: x["data"], reverse=True)
    indice = {
        "generato_il": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fonti_verificate_il": stato["controllato_il"], "fonti_controllate": stato["fonti_controllate"],
        "gazzetta_controllata_fino_al": stato["gazzetta_controllata_fino_al"], "validita_attestato_ore": 72,
        "anteprima": ANTEPRIMA, "note": indice_note,
        "farmaci": sorted(farmaci.values(), key=lambda x: piega(x["nome"])), "novita": novita,
        "conteggi": {"in_vigore": sum(1 for x in indice_note if x["in_vigore"]), "abolite": sum(1 for x in indice_note if not x["in_vigore"]),
                     "documenti": len(man["docs"]), "atti_gazzetta": len(atti)},
    }
    dim = {"indice.json": scrivi("dati/indice.json", indice), "ricerca.json": scrivi("dati/ricerca.json", ricerca)}
    non_trovati = [(c, f) for c, f, ok in controlli if not ok]
    print(f"sito {'di anteprima' if ANTEPRIMA else 'pubblico'} in {DIST}")
    print(f"  Note: {indice['conteggi']['in_vigore']} in vigore, {indice['conteggi']['abolite']} abolite; schede mostrate: {sum(1 for x in indice_note if x['scheda'])}; pacchetti di regole: {len(regole)}")
    print(f"  farmaci nell'indice: {len(farmaci)}; voci delle schede controllate sul testo ufficiale: {len(controlli)}, non trovate: {len(non_trovati)}")
    for c, f in non_trovati:
        print(f"    Nota {c}: «{f}» non compare nel testo ufficiale, escluso dall'indice")
    print(f"  ricerca: {len(ricerca)} blocchi di testo; dimensioni: {dim}")


if __name__ == "__main__":
    main()
