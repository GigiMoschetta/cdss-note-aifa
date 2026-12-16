#!/usr/bin/env python3
"""Costruisce la tabella HTML dei profili delle Note e un riepilogo. Uso: profili_table.py <corpus> <out.html>"""
import sys, json, os, html, re, collections

C, OUTF = sys.argv[1], sys.argv[2]
M = json.load(open(f"{C}/manifest.json", encoding="utf-8"))
inv = {r["nota"]: r for r in json.load(open(f"{C}/inventario.json", encoding="utf-8"))}
order = sorted((s for s, n in M["notes"].items() if n["status"] == "in vigore"), key=lambda s: (s == "n01", len(s), s))
rows, miss, comp = [], [], collections.Counter()
tot_f = tot_i = tot_v = 0


AREA = {"13": "Ipolipemizzanti", "15": "Albumina umana", "28": "Megestrolo e medrossiprogesterone", "31": "Sedativi della tosse",
        "36": "Testosterone", "39": "Ormone della crescita", "42": "Bifosfonati (Paget, lesioni osteolitiche)",
        "51": "Analoghi e antagonisti del GnRH", "55": "Antibiotici iniettabili", "56": "Antibiotici di riserva",
        "65": "Sclerosi multipla", "66": "FANS", "74": "Gonadotropine, infertilità", "75": "Disfunzione erettile neurogena",
        "79": "Osteoporosi", "82": "Antileucotrienici, asma", "83": "Occhio secco nella sindrome di Sjögren",
        "85": "Alzheimer", "87": "Incontinenza urinaria neurologica", "88": "Cortisonici topici", "89": "Antistaminici",
        "90": "Stipsi da oppiacei", "91": "Febuxostat, gotta", "95": "Cheratosi attinica", "96": "Vitamina D",
        "97": "Anticoagulanti orali nella FANV", "98": "Anti-VEGF intravitreali", "99": "BPCO", "100": "Diabete di tipo 2",
        "n01": "Inibitori di pompa protonica"}


def short(x, n=70):
    if x is None:
        return "non indicato"
    if isinstance(x, dict):
        x = x.get("chi") or x.get("descrizione") or x.get("sintesi") or x.get("tipo") or json.dumps(x, ensure_ascii=False)
    if isinstance(x, list):
        x = "; ".join(str(i) for i in x)
    x = re.sub(r"\s+", " ", str(x)).strip()
    return x if len(x) <= n else x[: n - 1].rstrip() + "…"


def num(x):
    if isinstance(x, (int, float)):
        return int(x)
    m = re.search(r"\d+", str(x or ""))
    return int(m.group(0)) if m else None


for s in order:
    p = f"{C}/profili/nota-{s}.json"
    if not os.path.exists(p):
        miss.append(s); continue
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        miss.append(s + " (json non valido)"); continue
    cx = str(d.get("complessita", "?")).strip().upper()[:2].strip()
    comp[cx] += 1
    fn = num(d.get("farmaci_n")) if d.get("farmaci_n") is not None else (len(d.get("farmaci") or []) or None)
    inn = num(d.get("indicazioni_n")) if d.get("indicazioni_n") is not None else (len(d.get("indicazioni") or []) or None)
    vn = num(d.get("variabili_paziente_stimate"))
    tot_f += fn or 0; tot_i += inn or 0; tot_v += vn or 0
    pt = d.get("piano_terapeutico")
    if isinstance(pt, dict):
        pt = pt.get("valore", pt.get("presente", pt.get("richiesto")))
    if isinstance(pt, str):
        pt = pt.strip().lower().startswith(("true", "sì", "si"))
    mmg = short(d.get("adatta_a_mmg"), 200).split()[0].strip(":,;.").lower() if d.get("adatta_a_mmg") else "?"
    if isinstance(d.get("adatta_a_mmg"), dict):
        mmg = str(d["adatta_a_mmg"].get("livello", d["adatta_a_mmg"].get("valore", "?"))).lower()
    pill = {"S": "ok", "M": "info", "L": "warn", "XL": "crit"}.get(cx, "info")
    label = "N01" if s == "n01" else s
    i = inv.get(s, {})
    fonte = "pagina web" if not i.get("documenti") else f"{i.get('documenti')} doc., {i.get('pagine')} p."
    rows.append(f"<tr><td><span class=\"nota\">{label}</span></td><td>{html.escape(AREA.get(s, short(d.get('area_terapeutica'), 46)))}</td>"
                f"<td><span class=\"pill {pill}\">{html.escape(cx)}</span></td><td class=\"num\">{fn if fn is not None else '–'}</td>"
                f"<td class=\"num\">{inn if inn is not None else '–'}</td><td class=\"num\">{vn if vn is not None else '–'}</td>"
                f"<td>{'sì' if pt else 'no'}</td><td>{html.escape(mmg)}</td><td>{html.escape(fonte)}</td></tr>")
t = ("<div class=\"table-wrap\">\n<table>\n<thead><tr><th>Nota</th><th>Area</th><th>Complessità</th><th>Farmaci</th>"
     "<th>Indicazioni</th><th>Dati paziente</th><th>Piano terap.</th><th>Rilevanza per il MMG</th><th>Fonte</th></tr></thead>\n<tbody>\n"
     + "\n".join(rows) + "\n</tbody>\n</table>\n</div>\n")
open(OUTF, "w", encoding="utf-8").write(t)
print("profili:", len(rows), "mancanti:", miss, "complessita:", dict(comp), "farmaci:", tot_f, "indicazioni:", tot_i, "variabili:", tot_v)
