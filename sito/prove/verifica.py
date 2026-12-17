#!/usr/bin/env python3
"""Verifiche del motore e dei pacchetti di regole.

  python3 sito/prove/verifica.py motore
      tavole di verità, proprietà della logica a tre valori su espressioni generate,
      forma canonica e impronta: motore di riferimento e motore del browser a confronto.

  python3 sito/prove/verifica.py pacchetto sito/regole/nota-97.json [...]
      struttura, citazioni alla lettera sul testo ufficiale, analisi statica su tutte
      le combinazioni di soglia, confronto fra i due motori su ogni combinazione.

  python3 sito/prove/verifica.py confronta A.json B.json
      due formalizzazioni indipendenti della stessa Nota: dove danno esiti diversi.

Esce con codice 1 se una verifica fallisce. Richiede Node per il motore del browser.
"""
from __future__ import annotations
import hashlib, itertools, json, os, random, re, subprocess, sys, unicodedata
from decimal import Decimal

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.normpath(os.path.join(QUI, "..", ".."))
sys.path.insert(0, os.path.join(QUI, "..", "motore"))
import riferimento as R  # noqa: E402

CORPUS = os.path.join(RADICE, "corpus_ufficiale")
MAX_GRIGLIA = 400_000


# ---------------------------------------------------------------- motore del browser
def nodo(righe):
    p = subprocess.run(["node", os.path.join(QUI, "esegui.mjs")], input="\n".join(json.dumps(r, ensure_ascii=False) for r in righe) + "\n",
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit("il motore del browser si è fermato: " + p.stderr[-800:])
    return [json.loads(x) for x in p.stdout.splitlines() if x.strip()]


# ---------------------------------------------------------------- testo ufficiale
def normalizza(s):
    s = unicodedata.normalize("NFKC", s).replace("­", "")
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("«", '"'), ("»", '"'), ("–", "-"), ("—", "-"), ("‐", "-"), ("‑", "-")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def testo_fonte(file):
    """Restituisce le pagine (lista di stringhe) del testo estratto di un file del corpus."""
    base = os.path.basename(file)
    if file.startswith("docs/"):
        for d in ("text_riparato", "text"):
            p = os.path.join(CORPUS, d, base + ".txt")
            if os.path.exists(p):
                return open(p, encoding="utf-8").read().split("\f")
    elif file.startswith("pages/"):
        p = os.path.join(CORPUS, "text", "page_" + base.replace(".html", "") + ".txt")
        if os.path.exists(p):
            return [open(p, encoding="utf-8").read()]
    elif file.startswith("collegati/docs/"):
        p = os.path.join(CORPUS, "collegati", "text", base + ".txt")
        if os.path.exists(p):
            return open(p, encoding="utf-8").read().split("\f")
    elif file.startswith("collegati/pages/"):
        p = os.path.join(CORPUS, "collegati", "text", "page_" + base.replace(".html", "") + ".txt")
        if os.path.exists(p):
            return [open(p, encoding="utf-8").read()]
    elif file.startswith("gu_atti/"):
        p = os.path.join(CORPUS, file)
        if os.path.exists(p):
            return [open(p, encoding="utf-8").read()]
    return None


# ---------------------------------------------------------------- struttura
# I casi di prova si valutano con una data di oggi precedente a ogni sospensione datata,
# così le condizioni dei farmaci con sospensione futura vengono comunque provate tutte.
OPZ = {"ammetti_bozza": True, "oggi": "0001-01-01"}


def sospeso_sempre(f):
    return bool(f.get("sospeso")) and not f["sospeso"].get("dal")


TIPI_ADEMPIMENTO = {"prescrittore", "piano_terapeutico", "scheda", "durata", "rivalutazione", "ricetta", "altro"}
OPERATORI = {">=", ">", "<=", "<", "==", "!="}


def controlla_espressione(e, pac, dove, err):
    if not isinstance(e, dict):
        err.append(f"{dove}: espressione non è un oggetto"); return
    ks = [k for k in R.CHIAVI if k in e]
    if len(ks) != 1:
        err.append(f"{dove}: l'espressione deve avere una sola chiave fra {R.CHIAVI}: {e}"); return
    k = ks[0]
    ammesse = {"vero": {"vero"}, "falso": {"falso"}, "cfr": {"cfr", "op", "valore"}, "tra": {"tra", "min", "max", "min_escluso", "max_escluso"},
               "in": {"in", "valori"}, "farmaco_in": {"farmaco_in"}, "e": {"e"}, "o": {"o"}, "non": {"non"}, "almeno": {"almeno", "di"}}[k]
    if set(e) - ammesse:
        err.append(f"{dove}: chiavi non previste {sorted(set(e) - ammesse)}")
    var = pac["variabili"]
    if k in R.FOGLIE:
        d = var.get(e[k])
        if d is None:
            err.append(f"{dove}: variabile sconosciuta {e[k]!r}"); return
        atteso = {"vero": "booleano", "falso": "booleano", "cfr": "numero", "tra": "numero", "in": "scelta"}[k]
        if d["tipo"] != atteso:
            err.append(f"{dove}: {k} richiede una variabile di tipo {atteso}, {e[k]} è {d['tipo']}")
        if k == "cfr":
            if e.get("op") not in OPERATORI: err.append(f"{dove}: operatore non valido {e.get('op')!r}")
            if not num_ok(e.get("valore"), d): err.append(f"{dove}: soglia {e.get('valore')!r} non ammessa per {e[k]}")
        if k == "tra":
            if not (num_ok(e.get("min"), d) and num_ok(e.get("max"), d)) or Decimal(str(e["min"])) > Decimal(str(e["max"])):
                err.append(f"{dove}: intervallo non valido")
        if k == "in":
            ids = {v["id"] for v in d.get("valori", [])}
            if not e.get("valori") or set(e["valori"]) - ids: err.append(f"{dove}: valori non previsti per {e[k]}")
    elif k == "farmaco_in":
        ids = {f["id"] for f in pac["farmaci"]}
        if not e[k] or set(e[k]) - ids: err.append(f"{dove}: farmaci sconosciuti {sorted(set(e[k]) - ids)}")
    elif k in ("e", "o"):
        if not isinstance(e[k], list) or len(e[k]) < 2: err.append(f"{dove}: «{k}» richiede almeno due termini")
        else:
            for i, x in enumerate(e[k]): controlla_espressione(x, pac, f"{dove}.{k}[{i}]", err)
    elif k == "non":
        controlla_espressione(e[k], pac, dove + ".non", err)
    elif k == "almeno":
        if not isinstance(e.get("di"), list) or not isinstance(e[k], int) or not (1 <= e[k] <= len(e["di"])):
            err.append(f"{dove}: «almeno» richiede 1 <= n <= numero dei termini")
        else:
            for i, x in enumerate(e["di"]): controlla_espressione(x, pac, f"{dove}.di[{i}]", err)


def num_ok(x, d):
    if isinstance(x, bool) or not isinstance(x, (int, float)): return False
    q = Decimal(str(x))
    return Decimal(str(d["min"])) <= q <= Decimal(str(d["max"])) and -q.normalize().as_tuple().exponent <= d.get("decimali", 0)


def controlla_struttura(pac):
    err = []
    for k in ("formato", "nota", "titolo", "stato", "fonte", "citazioni", "variabili", "farmaci", "indicazioni"):
        if k not in pac: err.append(f"manca «{k}»")
    if err: return err
    if pac["formato"] != R.FORMATO: err.append("formato non riconosciuto")
    if pac["stato"] not in ("bozza", "firmata", "sospesa"): err.append("stato non valido")
    if pac["stato"] == "firmata" and not pac.get("firme"): err.append("un pacchetto firmato deve elencare le firme")
    for k in ("file", "sha256", "url"):
        if not pac["fonte"].get(k): err.append(f"fonte: manca «{k}»")
    cit = pac["citazioni"]
    for cid, c in cit.items():
        if not c.get("file") or not c.get("testo"): err.append(f"citazione {cid}: servono file e testo")
        elif len(normalizza(c["testo"])) < 20: err.append(f"citazione {cid}: testo troppo breve per essere verificabile")
    def cita(x, dove, obbligatoria=True):
        c = x.get("citazione")
        if c is None:
            if obbligatoria: err.append(f"{dove}: manca la citazione")
        elif c not in cit: err.append(f"{dove}: citazione sconosciuta {c!r}")
    ids = set()
    for vid, d in pac["variabili"].items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", vid): err.append(f"variabile {vid}: identificatore non valido")
        if d.get("tipo") not in ("booleano", "numero", "scelta"): err.append(f"variabile {vid}: tipo non valido"); continue
        for k in ("etichetta", "domanda"):
            if not d.get(k): err.append(f"variabile {vid}: manca «{k}»")
        if d["tipo"] == "numero":
            if not all(isinstance(d.get(k), (int, float)) and not isinstance(d.get(k), bool) for k in ("min", "max")) or d["min"] >= d["max"]:
                err.append(f"variabile {vid}: servono min < max")
            if d.get("decimali", 0) not in (0, 1, 2, 3): err.append(f"variabile {vid}: decimali fra 0 e 3")
            if not d.get("unita"): err.append(f"variabile {vid}: manca l'unità di misura")
        if d["tipo"] == "scelta":
            vs = d.get("valori") or []
            if len(vs) < 2 or len({v.get("id") for v in vs}) != len(vs) or not all(v.get("id") and v.get("etichetta") for v in vs):
                err.append(f"variabile {vid}: servono almeno due valori con id ed etichetta")
        cita(d, f"variabile {vid}")
    fid = [f.get("id") for f in pac["farmaci"]]
    if len(set(fid)) != len(fid) or not all(f.get("id") and f.get("nome") for f in pac["farmaci"]): err.append("farmaci: id e nome obbligatori e unici")
    for f in pac["farmaci"]:
        if set(f) - {"id", "nome", "gruppo", "sospeso"}: err.append(f"farmaco {f.get('id')}: campi non previsti {sorted(set(f) - {'id', 'nome', 'gruppo', 'sospeso'})}")
        if "sospeso" in f:
            s = f["sospeso"]
            if not isinstance(s, dict) or not s.get("motivo") or s.get("citazione") not in pac["citazioni"]: err.append(f"farmaco {f.get('id')}: «sospeso» richiede motivo e una citazione esistente")
            elif set(s) - {"motivo", "citazione", "dal"} or ("dal" in s and not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", str(s["dal"]))): err.append(f"farmaco {f.get('id')}: «sospeso» ammette solo motivo, citazione e dal (AAAA-MM-GG)")
    if not pac["indicazioni"]: err.append("nessuna indicazione")
    for ind in pac["indicazioni"]:
        iid = ind.get("id")
        if not iid or iid in ids or iid == R.INDICAZIONE_ALTRO: err.append(f"indicazione {iid!r}: identificatore mancante, ripetuto o riservato")
        ids.add(iid)
        if not ind.get("titolo"): err.append(f"indicazione {iid}: manca il titolo")
        cita(ind, f"indicazione {iid}")
        if not ind.get("farmaci") or set(ind["farmaci"]) - set(fid): err.append(f"indicazione {iid}: farmaci mancanti o sconosciuti")
        if not ind.get("criteri"): err.append(f"indicazione {iid}: nessun criterio")
        for c in ind.get("criteri", []):
            cid = c.get("id")
            if not cid or cid in ids: err.append(f"criterio {cid!r}: identificatore mancante o ripetuto")
            ids.add(cid)
            if not c.get("testo"): err.append(f"criterio {cid}: manca il testo")
            cita(c, f"criterio {cid}")
            controlla_espressione(c.get("condizione"), pac, f"criterio {cid}", err)
        for i, a in enumerate(ind.get("adempimenti", [])):
            if a.get("tipo") not in TIPI_ADEMPIMENTO or not a.get("testo"): err.append(f"indicazione {iid}, adempimento {i}: tipo o testo non validi")
            cita(a, f"indicazione {iid}, adempimento {i}", obbligatoria=False)
            if a.get("se") is not None: controlla_espressione(a["se"], pac, f"indicazione {iid}, adempimento {i}", err)
    for k in ("fuori_nota", "avvertenze", "non_formalizzato"):
        for i, x in enumerate(pac.get(k, [])):
            if not x.get("testo"): err.append(f"{k}[{i}]: manca il testo")
            cita(x, f"{k}[{i}]", obbligatoria=(k != "non_formalizzato"))
    for i, x in enumerate(pac.get("interpretazioni", [])):
        for k in ("id", "punto", "lettura"):
            if not x.get(k): err.append(f"interpretazioni[{i}]: manca «{k}»")
        cita(x, f"interpretazioni[{i}]", obbligatoria=False)
    usate = set()
    for ind in pac["indicazioni"]:
        for c in ind.get("criteri", []):
            try: usate.update(R.variabili_di(c["condizione"]))
            except Exception: pass
        for a in ind.get("adempimenti", []):
            if a.get("se"):
                try: usate.update(R.variabili_di(a["se"]))
                except Exception: pass
    for vid in pac["variabili"]:
        if vid not in usate: err.append(f"variabile {vid}: definita ma mai usata")
    return err


def controlla_citazioni(pac):
    err = []
    man = json.load(open(os.path.join(CORPUS, "manifest.json"), encoding="utf-8"))
    per_file = {d["file"]: d for d in man["docs"].values() if d.get("file")}
    f = pac["fonte"]
    if f["file"].startswith("docs/"):
        d = per_file.get(f["file"])
        if d is None: err.append(f"fonte: {f['file']} non è nel manifesto del corpus")
        elif d["sha256"] != f["sha256"]: err.append("fonte: l'impronta non coincide con quella del manifesto")
        elif d["url"] != f["url"]: err.append("fonte: l'indirizzo non coincide con quello del manifesto")
    elif re.fullmatch(r"pages/nota-[A-Za-z0-9]+\.html", f["file"]):
        d = man["notes"].get(f["file"][len("pages/nota-"):-len(".html")])
        if d is None: err.append(f"fonte: {f['file']} non è nel manifesto del corpus")
        elif d["page_sha256"] != f["sha256"]: err.append("fonte: l'impronta non coincide con quella del manifesto")
        elif d["page_url"] != f["url"]: err.append("fonte: l'indirizzo non coincide con quello del manifesto")
    else:
        err.append(f"fonte: {f['file']} non è né un documento né la pagina di una Nota")
    # il file che il corpus conserva deve essere proprio quello dichiarato
    percorso = os.path.join(CORPUS, f["file"])
    if not os.path.isfile(percorso): err.append(f"fonte: {f['file']} non è nel corpus")
    elif hashlib.sha256(open(percorso, "rb").read()).hexdigest() != f["sha256"]:
        err.append("fonte: il file nel corpus non ha l'impronta dichiarata")
    for cid, c in pac["citazioni"].items():
        pagine = testo_fonte(c["file"])
        if pagine is None:
            err.append(f"citazione {cid}: testo di {c['file']} non disponibile nel corpus"); continue
        cerca = normalizza(c["testo"])
        if c["file"].startswith(("docs/", "collegati/docs/")):
            p = c.get("pagina")
            if not isinstance(p, int) or not (1 <= p <= len(pagine)):
                err.append(f"citazione {cid}: pagina {p!r} non valida (il documento ha {len(pagine)} pagine)"); continue
            if cerca not in normalizza(pagine[p - 1]):
                altrove = [i + 1 for i, t in enumerate(pagine) if cerca in normalizza(t)]
                err.append(f"citazione {cid}: testo non trovato alla lettera a pagina {p}" + (f" (si trova a pagina {altrove})" if altrove else ""))
        elif cerca not in normalizza(pagine[0]):
            err.append(f"citazione {cid}: testo non trovato alla lettera in {c['file']}")
    return err


# ---------------------------------------------------------------- griglia dei casi
def soglie(pac):
    """Per ogni variabile numerica, le soglie con cui è confrontata in tutto il pacchetto."""
    s = {}
    def visita(e):
        k = R._chiave(e)
        if k == "cfr": s.setdefault(e[k], set()).add(Decimal(str(e["valore"])))
        if k == "tra":
            s.setdefault(e[k], set()).update((Decimal(str(e["min"])), Decimal(str(e["max"]))))
        for f in R._figli(e): visita(f)
    for ind in pac["indicazioni"]:
        for c in ind["criteri"]: visita(c["condizione"])
        for a in ind.get("adempimenti", []):
            if a.get("se"): visita(a["se"])
    return s


def dominio(pac, vid, sg):
    d = pac["variabili"][vid]
    if d["tipo"] == "booleano": return [True, False]
    if d["tipo"] == "scelta": return [v["id"] for v in d["valori"]]
    passo = Decimal(1).scaleb(-d.get("decimali", 0))
    lo, hi = Decimal(str(d["min"])), Decimal(str(d["max"]))
    pts = {lo, hi}
    for t in sg.get(vid, ()): pts.update((t - passo, t, t + passo))
    out = sorted(p for p in pts if lo <= p <= hi)
    return [int(p) if p == p.to_integral_value() else float(p) for p in out]


def usa_farmaco(ind):
    def visita(e):
        return R._chiave(e) == "farmaco_in" or any(visita(f) for f in R._figli(e))
    return any(visita(c["condizione"]) for c in ind["criteri"]) or any(a.get("se") and visita(a["se"]) for a in ind.get("adempimenti", []))


def griglia(pac, ind, variabili=None, seme=0):
    """Tutte le combinazioni dei valori di confine (più «non noto») delle variabili
    dell'indicazione. Se sono troppe, un campione casuale riproducibile.
    Restituisce (elenco di (farmaco, valori), completa?)."""
    sg = soglie(pac)
    if variabili is None:
        variabili = []
        for c in ind["criteri"]:
            for v in R.variabili_di(c["condizione"]):
                if v not in variabili: variabili.append(v)
        for a in ind.get("adempimenti", []):
            if a.get("se"):
                for v in R.variabili_di(a["se"]):
                    if v not in variabili: variabili.append(v)
    dom = [dominio(pac, v, sg) + [None] for v in variabili]
    sosp = {f["id"] for f in pac["farmaci"] if sospeso_sempre(f)}
    attivi = [f for f in ind["farmaci"] if f not in sosp] or ind["farmaci"]
    farmaci = attivi if usa_farmaco(ind) else attivi[:1]
    n = len(farmaci)
    for d in dom: n *= len(d)
    casi = []
    if n <= MAX_GRIGLIA:
        for f in farmaci:
            for combo in itertools.product(*dom):
                casi.append((f, {v: x for v, x in zip(variabili, combo) if x is not None}))
        return casi, True, variabili, dom
    rnd = random.Random(seme)
    for _ in range(MAX_GRIGLIA):
        casi.append((rnd.choice(farmaci), {v: x for v, d in zip(variabili, dom) for x in [rnd.choice(d)] if x is not None}))
    return casi, False, variabili, dom


def analisi_statica(pac, percorso):
    err, note = [], []
    righe = [{"pacchetto": os.path.abspath(percorso)}]
    attese = []
    opz = dict(OPZ)
    for ind in pac["indicazioni"]:
        casi, completa, variabili, dom = griglia(pac, ind)
        ris = {}
        for f, val in casi:
            r = R.valuta(pac, {"farmaco": f, "indicazione": ind["id"], "valori": val}, opz)
            ris[(f, R.canonico(val))] = r
            righe.append({"caso": {"farmaco": f, "indicazione": ind["id"], "valori": val}, "opzioni": opz}); attese.append(r)
        esiti = {}
        for r in ris.values(): esiti[r["esito"]] = esiti.get(r["esito"], 0) + 1
        note.append(f"indicazione {ind['id']}: {len(variabili)} variabili, {len(casi)} casi ({'tutte le combinazioni' if completa else 'campione'}) {esiti}")
        if "rimborsabile" not in esiti: err.append(f"indicazione {ind['id']}: nessuna combinazione la soddisfa (irraggiungibile)")
        if "non_rimborsabile" not in esiti: err.append(f"indicazione {ind['id']}: nessuna combinazione la nega (sempre vera)")
        # monotonia: togliere un dato non può cambiare un esito determinato in un altro esito determinato;
        # aggiungere un dato non può cambiare un esito già determinato.
        viol = 0
        for (f, _), r in ris.items():
            val = r_val = None
        for f, val in casi:
            r = ris[(f, R.canonico(val))]
            if r["esito"] == "non_determinabile": continue
            for v in list(val):
                meno = {k: x for k, x in val.items() if k != v}
                rm = ris.get((f, R.canonico(meno)))
                if rm is None: continue
                if rm["esito"] not in ("non_determinabile", r["esito"]):
                    viol += 1
                    if viol <= 3: err.append(f"indicazione {ind['id']}: monotonia violata togliendo {v} da {val}")
        # ogni dato chiesto come «mancante» deve poter cambiare davvero l'esito
        inutili = 0
        if completa:
            for f, val in casi:
                r = ris[(f, R.canonico(val))]
                if r["esito"] != "non_determinabile": continue
                for v in r["mancanti"]:
                    i = variabili.index(v)
                    if not any(ris[(f, R.canonico({**val, v: x}))]["esito"] != "non_determinabile" or
                               ris[(f, R.canonico({**val, v: x}))]["mancanti"] != r["mancanti"] for x in dom[i][:-1]):
                        inutili += 1
            if inutili: note.append(f"indicazione {ind['id']}: {inutili} richieste di dati che non cambiano nulla (da controllare)")
            # ogni criterio deve poter essere vero e falso; ogni variabile deve poter cambiare l'esito
            for c in ind["criteri"]:
                visti = {x["valore"] for r in ris.values() for x in r["criteri"] if x["id"] == c["id"]}
                if R.VERO not in visti: err.append(f"criterio {c['id']}: mai vero")
                if R.FALSO not in visti: err.append(f"criterio {c['id']}: mai falso")
            pieni = [(f, val) for f, val in casi if len(val) == len(variabili)]
            for i, v in enumerate(variabili):
                if not any(v in R.variabili_di(c["condizione"]) for c in ind["criteri"]): continue
                conta = False
                for f, val in pieni:
                    e0 = ris[(f, R.canonico(val))]["esito"]
                    if any(ris[(f, R.canonico({**val, v: x}))]["esito"] != e0 for x in dom[i][:-1]):
                        conta = True; break
                if not conta: err.append(f"indicazione {ind['id']}: la variabile {v} non cambia mai l'esito")
    # stati del pacchetto e ingressi non validi
    ind0 = pac["indicazioni"][0]; f0 = ind0["farmaci"][0]
    # un farmaco sospeso non deve mai ricevere un esito, in nessuna indicazione e con qualunque dato
    # Sospensione senza data: sempre. Con data: dal giorno indicato, e anche quando la data di oggi manca.
    sospesi = []
    for f in pac["farmaci"]:
        if not f.get("sospeso"): continue
        dal = f["sospeso"].get("dal")
        prove = [({"ammetti_bozza": True}, True), ({"ammetti_bozza": True, "oggi": "9999-12-31"}, True), ({"ammetti_bozza": True, "oggi": "non una data"}, True)]
        if dal:
            import datetime
            prima = (datetime.date.fromisoformat(dal) - datetime.timedelta(days=1)).isoformat()
            prove += [({"ammetti_bozza": True, "oggi": dal}, True), ({"ammetti_bozza": True, "oggi": prima}, False)]
        else:
            prove.append((opz, True))
        for ind in pac["indicazioni"] + [{"id": "altro"}]:
            for o, atteso in prove:
                caso = {"farmaco": f["id"], "indicazione": ind["id"], "valori": {}}
                r = R.valuta(pac, caso, o)
                if (r["esito"] == "nota_sospesa") != atteso: err.append(f"farmaco sospeso {f['id']}: esito {r['esito']} nell'indicazione {ind['id']} con opzioni {o}")
                sospesi.append((caso, o))
    extra = [({"farmaco": f0, "indicazione": ind0["id"], "valori": {}}, {}),
             ({"farmaco": f0, "indicazione": ind0["id"], "valori": {}}, {"ammetti_bozza": True, "fonti_verificate": False}),
             ({"farmaco": "farmaco_inesistente", "indicazione": ind0["id"], "valori": {}}, opz),
             ({"farmaco": f0, "indicazione": "altro", "valori": {}}, opz),
             ({"farmaco": f0, "indicazione": "inesistente", "valori": {}}, opz),
             ({"farmaco": f0, "indicazione": ind0["id"], "valori": {"variabile_inesistente": True}}, opz)]
    for vid, d in pac["variabili"].items():
        if d["tipo"] == "numero":
            passo = 10 ** -d.get("decimali", 0)
            for x in (d["min"] - passo, d["max"] + passo, d["min"] + passo / 10, "12", True):
                extra.append(({"farmaco": f0, "indicazione": ind0["id"], "valori": {vid: x}}, opz))
        elif d["tipo"] == "booleano":
            for x in ("si", 1, 0):
                extra.append(({"farmaco": f0, "indicazione": ind0["id"], "valori": {vid: x}}, opz))
        else:
            extra.append(({"farmaco": f0, "indicazione": ind0["id"], "valori": {vid: "valore_inesistente"}}, opz))
    for caso, o in extra + sospesi:
        righe.append({"caso": caso, "opzioni": o}); attese.append(R.valuta(pac, caso, o))
    for caso, o in extra[5:]:
        if R.valuta(pac, caso, o)["esito"] != "ingresso_non_valido": err.append(f"ingresso non valido accettato: {caso['valori']}")
    if pac["stato"] == "bozza" and R.valuta(pac, extra[0][0], {})["esito"] != "non_coperto": err.append("una bozza dà un esito senza permesso esplicito")
    ottenute = nodo(righe)
    if len(ottenute) != len(attese): err.append(f"il motore del browser ha risposto a {len(ottenute)} casi su {len(attese)}")
    diversi = sum(1 for a, b in zip(attese, ottenute) if R.canonico(a) != R.canonico(b))
    note.append(f"confronto fra i due motori: {len(attese)} casi, {diversi} diversi")
    if diversi:
        for a, b, r in zip(attese, ottenute, righe[1:]):
            if R.canonico(a) != R.canonico(b):
                err.append(f"i due motori divergono su {r['caso']}: riferimento {a['esito']}, browser {b['esito']}"); break
    return err, note


# ---------------------------------------------------------------- comandi
def cmd_pacchetto(percorsi):
    tutto_bene = True
    for p in percorsi:
        pac = json.load(open(p, encoding="utf-8"))
        print(f"== {p}")
        err = controlla_struttura(pac)
        if not err:
            err += controlla_citazioni(pac)
            e2, note = analisi_statica(pac, p)
            err += e2
            for n in note: print("   " + n)
            print(f"   citazioni: {len(pac['citazioni'])} verificate alla lettera" if not any('citazione' in x for x in err) else "   citazioni: ERRORI")
        for x in err: print("   ERRORE " + x)
        print("   ESITO: " + ("superato" if not err else f"{len(err)} errori"))
        tutto_bene &= not err
    return tutto_bene


def cmd_confronta(a, b):
    A = json.load(open(a, encoding="utf-8")); B = json.load(open(b, encoding="utf-8"))
    ok = True
    opz = dict(OPZ)
    if set(A["variabili"]) != set(B["variabili"]):
        print("   variabili solo in A:", sorted(set(A["variabili"]) - set(B["variabili"])), "| solo in B:", sorted(set(B["variabili"]) - set(A["variabili"])))
    idsA = [i["id"] for i in A["indicazioni"]]; idsB = [i["id"] for i in B["indicazioni"]]
    if idsA != idsB:
        print("   ERRORE indicazioni diverse:", idsA, idsB); ok = False
    for ia in A["indicazioni"]:
        ib = next((x for x in B["indicazioni"] if x["id"] == ia["id"]), None)
        if ib is None: continue
        if set(ia["farmaci"]) != set(ib["farmaci"]):
            print(f"   ERRORE indicazione {ia['id']}: farmaci diversi", sorted(set(ia["farmaci"]) ^ set(ib["farmaci"]))); ok = False
        sosp = {f["id"] for P in (A, B) for f in P["farmaci"] if sospeso_sempre(f)}
        comuni = [f for f in ia["farmaci"] if f in ib["farmaci"] and f not in sosp]
        if sosp & set(ia["farmaci"]): print(f"   indicazione {ia['id']}: farmaci sospesi, esclusi dal confronto: {sorted(sosp & set(ia['farmaci']))}")
        # griglia sull'unione delle variabili e delle soglie delle due formalizzazioni
        variabili = []
        for ind in (ia, ib):
            for c in ind["criteri"]:
                for v in R.variabili_di(c["condizione"]):
                    if v not in variabili: variabili.append(v)
        if any(v not in A["variabili"] or v not in B["variabili"] for v in variabili):
            print(f"   ERRORE indicazione {ia['id']}: variabili non comuni, confronto impossibile"); ok = False; continue
        sg = soglie(A)
        for k, v in soglie(B).items(): sg.setdefault(k, set()).update(v)
        dom = []
        for v in variabili:
            d = A["variabili"][v]
            if d["tipo"] == "numero":
                passo = Decimal(1).scaleb(-d.get("decimali", 0)); lo, hi = Decimal(str(d["min"])), Decimal(str(d["max"]))
                pts = {lo, hi}
                for t in sg.get(v, ()): pts.update((t - passo, t, t + passo))
                dom.append([int(p) if p == p.to_integral_value() else float(p) for p in sorted(p for p in pts if lo <= p <= hi)] + [None])
            else:
                dom.append(dominio(A, v, sg) + [None])
        n = len(comuni)
        for d in dom: n *= len(d)
        if n <= MAX_GRIGLIA:
            combos = ((f, c) for f in comuni for c in itertools.product(*dom)); modo = "tutte le combinazioni"
        else:
            rnd = random.Random(0)
            combos = ((rnd.choice(comuni), tuple(rnd.choice(d) for d in dom)) for _ in range(MAX_GRIGLIA)); modo = "campione"
        # Due tipi di differenza. Di SOSTANZA: le due letture danno esiti definiti diversi, oppure
        # differiscono su un caso con tutti i dati: è una lettura diversa del testo, va decisa.
        # Di FORMA: su un caso con dati mancanti una risponde e l'altra dice «non determinabile».
        # Se sui casi completi coincidono, la risposta anticipata è giusta per ogni completamento
        # (il motore è monotòno): è solo una scrittura che sa rispondere prima.
        tot = sost = forma = 0; esempi = []; esempi_f = []
        for f, c in combos:
            val = {v: x for v, x in zip(variabili, c) if x is not None}
            ra = R.valuta(A, {"farmaco": f, "indicazione": ia["id"], "valori": val}, opz)["esito"]
            rb = R.valuta(B, {"farmaco": f, "indicazione": ia["id"], "valori": val}, opz)["esito"]
            tot += 1
            if ra != rb:
                if len(val) < len(variabili) and "non_determinabile" in (ra, rb):
                    forma += 1
                    if len(esempi_f) < 400: esempi_f.append((len(val), f, val, ra, rb))
                else:
                    sost += 1
                    if len(esempi) < 400: esempi.append((len(val), f, val, ra, rb))
        print(f"   indicazione {ia['id']}: {tot} casi ({modo}); differenze di sostanza: {sost}; di sola forma (una risponde prima, a dati mancanti): {forma}")
        for _, f, val, ra, rb in sorted(esempi, key=lambda x: -x[0])[:6]:
            print(f"      SOSTANZA {f} {val}: A={ra} B={rb}")
        for _, f, val, ra, rb in sorted(esempi_f, key=lambda x: x[0])[:3]:
            print(f"      forma    {f} {val}: A={ra} B={rb}")
        ok &= sost == 0
    print("   ESITO: " + ("le due formalizzazioni coincidono nella sostanza" if ok else "le due formalizzazioni divergono nella sostanza"))
    return ok


def espr_casuale(rnd, prof=3):
    varb, varn, vars_ = ["b1", "b2", "b3"], ["n1", "n2"], ["s1"]
    if prof == 0 or rnd.random() < 0.3:
        t = rnd.choice(["vero", "falso", "cfr", "tra", "in", "farmaco_in"])
        if t in ("vero", "falso"): return {t: rnd.choice(varb)}
        if t == "cfr": return {"cfr": rnd.choice(varn), "op": rnd.choice(sorted(OPERATORI)), "valore": rnd.choice([0, 1, 2.5, 3])}
        if t == "tra":
            a, b = sorted(rnd.sample([0, 1, 2.5, 3, 4], 2))
            e = {"tra": rnd.choice(varn), "min": a, "max": b}
            if rnd.random() < .3: e["min_escluso"] = True
            if rnd.random() < .3: e["max_escluso"] = True
            return e
        if t == "in": return {"in": "s1", "valori": rnd.sample(["a", "b", "c"], rnd.choice([1, 2]))}
        return {"farmaco_in": rnd.sample(["f1", "f2"], 1)}
    t = rnd.choice(["e", "o", "non", "almeno"])
    if t == "non": return {"non": espr_casuale(rnd, prof - 1)}
    figli = [espr_casuale(rnd, prof - 1) for _ in range(rnd.choice([2, 3]))]
    if t == "almeno": return {"almeno": rnd.randint(1, len(figli)), "di": figli}
    return {t: figli}


def cmd_motore():
    err = []
    T, F, N = R.VERO, R.FALSO, R.NON_NOTO
    # 1. tavole di verità di Kleene, scritte a mano
    tav_e = {(T, T): T, (T, F): F, (T, N): N, (F, T): F, (F, F): F, (F, N): F, (N, T): N, (N, F): F, (N, N): N}
    tav_o = {(T, T): T, (T, F): T, (T, N): T, (F, T): T, (F, F): F, (F, N): N, (N, T): T, (N, F): N, (N, N): N}
    for (a, b), r in tav_e.items():
        if R.k_e([a, b]) != r: err.append(f"e({a},{b})")
    for (a, b), r in tav_o.items():
        if R.k_o([a, b]) != r: err.append(f"o({a},{b})")
    if [R.k_non(x) for x in (T, F, N)] != [F, T, N]: err.append("non")
    for a in (T, F, N):
        for b in (T, F, N):
            if R.k_non(R.k_e([a, b])) != R.k_o([R.k_non(a), R.k_non(b)]): err.append("De Morgan")
            for c in (T, F, N):
                if R.k_almeno(1, [a, b, c]) != R.k_o([a, b, c]): err.append("almeno 1 = o")
                if R.k_almeno(3, [a, b, c]) != R.k_e([a, b, c]): err.append("almeno n = e")
    print(f"   tavole di verità e leggi (De Morgan, almeno 1 = o, almeno n = e): {'superate' if not err else err}")
    # 2. proprietà su espressioni generate: monotonia, mancanti, accordo fra i motori
    rnd = random.Random(20261216)
    domv = {"b1": [True, False], "b2": [True, False], "b3": [True, False], "n1": [0, 1, 2.4, 2.5, 2.6, 3, 4], "n2": [0, 1, 2.5, 3], "s1": ["a", "b", "c"]}
    righe, attese = [], []
    n_espr, n_casi, viol_mono, viol_manc = 0, 0, 0, 0
    for _ in range(1500):
        e = espr_casuale(rnd); n_espr += 1
        vs = R.variabili_di(e)
        for _ in range(12):
            val = {v: rnd.choice(domv[v]) for v in vs if rnd.random() < 0.6}
            f = rnd.choice(["f1", "f2", "f3"])
            r = R.valuta_espressione(e, val, f); m = R.mancanti(e, val, f)
            righe.append({"espr": e, "valori": val, "farmaco": f}); attese.append({"v": r, "m": m}); n_casi += 1
            # monotonia: ogni completamento di un caso determinato dà lo stesso valore
            for _ in range(4):
                pieno = {**{v: rnd.choice(domv[v]) for v in vs}, **val}
                rp = R.valuta_espressione(e, pieno, f)
                if r != N and rp != r: viol_mono += 1
            # mancanti: vuoto se e solo se determinato; solo variabili non note; completandole tutte l'esito è determinato
            if (r == N) != bool(m) or any(v in val for v in m): viol_manc += 1
            if r == N:
                pieno = {**val, **{v: rnd.choice(domv[v]) for v in m}}
                if R.valuta_espressione(e, pieno, f) == N: viol_manc += 1
    ott = nodo(righe)
    div = sum(1 for a, b in zip(attese, ott) if a != b) + abs(len(attese) - len(ott))
    print(f"   {n_espr} espressioni generate, {n_casi} casi: violazioni di monotonia {viol_mono}, errori nei dati mancanti {viol_manc}, divergenze fra i due motori {div}")
    if viol_mono: err.append("monotonia")
    if viol_manc: err.append("mancanti")
    if div: err.append("divergenze fra i motori")
    # 3. confronti numerici ai confini, compresi i decimali
    casi = [(2.5, ">=", 2.5, T), (2.4, ">=", 2.5, F), (2.5, ">", 2.5, F), (69.9, "<", 70, T), (70, "<", 70, F), (70.0, "<=", 70, T), (1.005, ">", 1.004, T)]
    righe = [{"espr": {"cfr": "n1", "op": op, "valore": b}, "valori": {"n1": a}} for a, op, b, _ in casi]
    ott = nodo(righe)
    for (a, op, b, atteso), o_ in zip(casi, ott):
        rr = R.valuta_espressione({"cfr": "n1", "op": op, "valore": b}, {"n1": a}, None)
        if rr != atteso or o_["v"] != atteso: err.append(f"confronto {a} {op} {b}: riferimento {rr}, browser {o_['v']}, atteso {atteso}")
    print(f"   confronti numerici ai confini: {'superati' if not any('confronto' in x for x in err) else 'ERRORI'}")
    # 3b. convalida dei dati: stessi rifiuti nei due motori, anche sui numeri «quasi» ammessi
    giocattolo = {"formato": R.FORMATO, "nota": "prova", "titolo": "prova", "stato": "firmata", "firme": ["prova"],
                  "variabili": {"n": {"tipo": "numero", "min": 0, "max": 10, "decimali": 1}, "i": {"tipo": "numero", "min": 0, "max": 10},
                                "b": {"tipo": "booleano"}, "s": {"tipo": "scelta", "valori": [{"id": "a"}, {"id": "b"}]}},
                  "farmaci": [{"id": "f1", "nome": "F1"}],
                  "indicazioni": [{"id": "I1", "farmaci": ["f1"], "criteri": [{"id": "C1", "condizione": {"cfr": "n", "op": ">=", "valore": 0.3}}]}]}
    prove = [{"n": 0.3}, {"n": 0.1 + 0.2}, {"n": 0.30000000000000004}, {"n": 0.25}, {"n": 10}, {"n": 10.1}, {"n": -0.1}, {"n": 1e-9}, {"n": "1"}, {"n": True},
             {"i": 3}, {"i": 3.0}, {"i": 3.5}, {"i": 2.9999999999999996}, {"b": 1}, {"b": "vero"}, {"b": False}, {"s": "c"}, {"s": "a"}, {"x": 1}, {"n": None}, {}]
    righe = [{"pacchetto_json": giocattolo}] + [{"caso": {"farmaco": "f1", "indicazione": "I1", "valori": v}} for v in prove]
    ott = nodo(righe)
    dv = [v for v, o_ in zip(prove, ott) if R.canonico(R.valuta(giocattolo, {"farmaco": "f1", "indicazione": "I1", "valori": v})) != R.canonico(o_)]
    if dv: err.append(f"convalida diversa nei due motori: {dv}")
    if R.valuta(giocattolo, {"farmaco": "f1", "indicazione": "I1", "valori": {"n": 0.1 + 0.2}})["esito"] != "ingresso_non_valido": err.append("0.1+0.2 accettato")
    print(f"   convalida dei dati, {len(prove)} ingressi limite: {'stessi esiti nei due motori' if not dv else 'DIVERSI'}")
    # 4. forma canonica e impronta uguali nei due linguaggi
    campioni = [{"b": 1, "a": [True, None, "è «x»", 2.5], "z": {"k": "v", "a": 0}}, {"valori": {"eta": 76, "ldl": 131.5}, "nota": "13"}, "testo semplice àèìòù"]
    ott = nodo([{"canonico": c} for c in campioni])
    for c, o_ in zip(campioni, ott):
        if isinstance(c, str):
            if o_["h"] != R.impronta(c): err.append("impronta di una stringa")
        elif o_["c"] != R.canonico(c) or o_["h"] != R.impronta(c): err.append(f"forma canonica: {o_['c']} / {R.canonico(c)}")
    print(f"   forma canonica e impronta SHA-256 uguali nei due linguaggi: {'sì' if not any('canonic' in x or 'impronta' in x for x in err) else 'NO'}")
    for x in err: print("   ERRORE " + x)
    print("   ESITO: " + ("superato" if not err else f"{len(err)} errori"))
    return not err


if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    c = sys.argv[1]
    if c == "motore": ok = cmd_motore()
    elif c == "pacchetto": ok = cmd_pacchetto(sys.argv[2:])
    elif c == "confronta": ok = cmd_confronta(sys.argv[2], sys.argv[3])
    else: raise SystemExit(__doc__)
    sys.exit(0 if ok else 1)
