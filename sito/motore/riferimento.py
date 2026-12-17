"""Motore di riferimento delle Note AIFA: logica a tre valori (Kleene forte).

Seconda scrittura, indipendente da motore.js, della stessa specifica
(sito/motore/SPECIFICA.md). Si usa in fabbrica: analisi statica dei pacchetti,
generazione dei casi, confronto con il motore del browser.
Nessuna dipendenza oltre alla libreria standard.
"""
from __future__ import annotations
import hashlib, json, re
from decimal import Decimal

VERSIONE_MOTORE = "1.0.0"
FORMATO = "regole-nota/1"
VERO, FALSO, NON_NOTO = "vero", "falso", "non_noto"
INDICAZIONE_ALTRO = "altro"
FOGLIE = ("vero", "falso", "cfr", "tra", "in")
CHIAVI = FOGLIE + ("farmaco_in", "e", "o", "non", "almeno")


def k_non(a):
    return {VERO: FALSO, FALSO: VERO}.get(a, NON_NOTO)


def k_e(vs):
    vs = list(vs)
    if FALSO in vs:
        return FALSO
    return NON_NOTO if NON_NOTO in vs else VERO


def k_o(vs):
    vs = list(vs)
    if VERO in vs:
        return VERO
    return NON_NOTO if NON_NOTO in vs else FALSO


def k_almeno(n, vs):
    vs = list(vs)
    veri, ignoti = vs.count(VERO), vs.count(NON_NOTO)
    if veri >= n:
        return VERO
    if veri + ignoti < n:
        return FALSO
    return NON_NOTO


def _dec(x):
    # I numeri arrivano da JSON: si passa dalla loro scrittura decimale, non dal binario.
    return Decimal(repr(x)) if isinstance(x, float) else Decimal(x)


def _cfr(a, op, b):
    a, b = _dec(a), _dec(b)
    return {">=": a >= b, ">": a > b, "<=": a <= b, "<": a < b, "==": a == b, "!=": a != b}[op]


def _chiave(expr):
    ks = [k for k in CHIAVI if k in expr]
    if len(ks) != 1:
        raise ValueError(f"espressione non valida: {expr!r}")
    return ks[0]


def _noto(valori, v):
    return valori.get(v) is not None


def valuta_espressione(expr, valori, farmaco):
    k = _chiave(expr)
    if k == "vero":
        return NON_NOTO if not _noto(valori, expr[k]) else (VERO if valori[expr[k]] is True else FALSO)
    if k == "falso":
        return NON_NOTO if not _noto(valori, expr[k]) else (VERO if valori[expr[k]] is False else FALSO)
    if k == "cfr":
        return NON_NOTO if not _noto(valori, expr[k]) else (VERO if _cfr(valori[expr[k]], expr["op"], expr["valore"]) else FALSO)
    if k == "tra":
        if not _noto(valori, expr[k]):
            return NON_NOTO
        x = valori[expr[k]]
        sopra = _cfr(x, ">" if expr.get("min_escluso") else ">=", expr["min"])
        sotto = _cfr(x, "<" if expr.get("max_escluso") else "<=", expr["max"])
        return VERO if sopra and sotto else FALSO
    if k == "in":
        return NON_NOTO if not _noto(valori, expr[k]) else (VERO if valori[expr[k]] in expr["valori"] else FALSO)
    if k == "farmaco_in":
        return VERO if farmaco in expr[k] else FALSO
    if k == "e":
        return k_e(valuta_espressione(x, valori, farmaco) for x in expr[k])
    if k == "o":
        return k_o(valuta_espressione(x, valori, farmaco) for x in expr[k])
    if k == "non":
        return k_non(valuta_espressione(expr[k], valori, farmaco))
    return k_almeno(expr["almeno"], (valuta_espressione(x, valori, farmaco) for x in expr["di"]))


def _figli(expr):
    k = _chiave(expr)
    if k in ("e", "o"):
        return expr[k]
    if k == "non":
        return [expr[k]]
    if k == "almeno":
        return expr["di"]
    return []


def mancanti(expr, valori, farmaco):
    fuori = []

    def visita(x):
        if valuta_espressione(x, valori, farmaco) != NON_NOTO:
            return
        k = _chiave(x)
        if k in FOGLIE:
            if x[k] not in fuori:
                fuori.append(x[k])
        for f in _figli(x):
            visita(f)

    visita(expr)
    return fuori


def variabili_di(expr):
    fuori = []

    def visita(x):
        k = _chiave(x)
        if k in FOGLIE and x[k] not in fuori:
            fuori.append(x[k])
        for f in _figli(x):
            visita(f)

    visita(expr)
    return fuori


def convalida(pacchetto, valori):
    errori = []
    for vid, x in valori.items():
        if x is None:
            continue
        d = pacchetto["variabili"].get(vid)
        if d is None:
            errori.append({"variabile": vid, "motivo": "variabile_sconosciuta"})
        elif d["tipo"] == "booleano":
            if x is not True and x is not False:
                errori.append({"variabile": vid, "motivo": "atteso_si_no"})
        elif d["tipo"] == "numero":
            if isinstance(x, bool) or not isinstance(x, (int, float)) or x != x or x in (float("inf"), float("-inf")):
                errori.append({"variabile": vid, "motivo": "atteso_numero"})
            elif _dec(x) < _dec(d["min"]) or _dec(x) > _dec(d["max"]):
                errori.append({"variabile": vid, "motivo": "fuori_intervallo"})
            elif float(format(x, ".%df" % d.get("decimali", 0))) != x:
                errori.append({"variabile": vid, "motivo": "troppi_decimali"})
        elif d["tipo"] == "scelta":
            if not any(v["id"] == x for v in d["valori"]):
                errori.append({"variabile": vid, "motivo": "valore_non_previsto"})
        else:
            errori.append({"variabile": vid, "motivo": "tipo_sconosciuto"})
    return errori


def farmaco_sospeso(voce, opzioni=None):
    s = (voce or {}).get("sospeso")
    if not s:
        return False
    if not s.get("dal"):
        return True
    oggi = (opzioni or {}).get("oggi")
    if not isinstance(oggi, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", oggi):
        return True
    return oggi >= s["dal"]


def valuta(pacchetto, caso, opzioni=None):
    opzioni = opzioni or {}
    base = {
        "formato": "esito/1", "motore": VERSIONE_MOTORE, "nota": pacchetto.get("nota"),
        "farmaco": caso.get("farmaco"), "indicazione": caso.get("indicazione"),
        "esito": None, "motivo": None, "criteri": [], "mancanti": [], "adempimenti": [], "errori": [],
    }

    def fine(esito, motivo, **extra):
        return {**base, "esito": esito, "motivo": motivo, **extra}

    if pacchetto.get("formato") != FORMATO:
        return fine("non_coperto", "formato_non_riconosciuto")
    if pacchetto.get("stato") == "sospesa":
        return fine("nota_sospesa", "nota_in_revisione")
    if opzioni.get("fonti_verificate") is False:
        return fine("nota_sospesa", "fonti_non_verificate")
    if pacchetto.get("stato") != "firmata" and not (pacchetto.get("stato") == "bozza" and opzioni.get("ammetti_bozza") is True):
        return fine("non_coperto", "regole_non_firmate")

    valori = caso.get("valori") or {}
    errori = convalida(pacchetto, valori)
    if errori:
        return fine("ingresso_non_valido", "dati_non_validi", errori=errori)

    farmaco = caso.get("farmaco")
    voce = next((f for f in pacchetto["farmaci"] if f["id"] == farmaco), None)
    if voce is None:
        return fine("fuori_nota", "farmaco_non_in_nota")
    if farmaco_sospeso(voce, opzioni):
        return fine("nota_sospesa", "farmaco_sospeso")
    if caso.get("indicazione") == INDICAZIONE_ALTRO:
        return fine("fuori_nota", "uso_non_regolato_dalla_nota")
    ind = next((i for i in pacchetto["indicazioni"] if i["id"] == caso.get("indicazione")), None)
    if ind is None:
        return fine("ingresso_non_valido", "indicazione_sconosciuta", errori=[{"variabile": None, "motivo": "indicazione_sconosciuta"}])
    if farmaco not in ind["farmaci"]:
        return fine("non_rimborsabile", "farmaco_non_previsto_per_indicazione")

    criteri = [{"id": c["id"], "valore": valuta_espressione(c["condizione"], valori, farmaco),
                "mancanti": mancanti(c["condizione"], valori, farmaco)} for c in ind["criteri"]]
    totale = k_e(c["valore"] for c in criteri)
    if totale == FALSO:
        return fine("non_rimborsabile", "criterio_non_soddisfatto", criteri=criteri)
    if totale == NON_NOTO:
        m = []
        for c in criteri:
            for v in c["mancanti"]:
                if v not in m:
                    m.append(v)
        return fine("non_determinabile", "dati_mancanti", criteri=criteri, mancanti=m)
    adempimenti = []
    for i, a in enumerate(ind.get("adempimenti") or []):
        v = valuta_espressione(a["se"], valori, farmaco) if a.get("se") else VERO
        if v == FALSO:
            continue
        adempimenti.append({"indice": i, "da_verificare": v == NON_NOTO,
                            "mancanti": mancanti(a["se"], valori, farmaco) if a.get("se") else []})
    return fine("rimborsabile", "criteri_soddisfatti", criteri=criteri, adempimenti=adempimenti)


def canonico(x) -> str:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def impronta(x) -> str:
    return hashlib.sha256((x if isinstance(x, str) else canonico(x)).encode("utf-8")).hexdigest()
