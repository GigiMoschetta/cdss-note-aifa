#!/usr/bin/env python3
"""Prepara lo scheletro per la seconda formalizzazione indipendente di una Nota.

  python3 sito/prove/scheletro.py sito/regole/nota-97.json > sito/regole/verifica/nota-97.scheletro.json

Lo scheletro contiene solo il vocabolario comune: variabili (domande e tipi), identificatori
dei farmaci, identificatori e titoli delle indicazioni. Non contiene condizioni, criteri,
citazioni, interpretazioni: chi fa la seconda formalizzazione le ricava dal testo ufficiale
senza vedere la prima. Le due si confrontano poi con: verifica.py confronta A.json B.json
"""
import json, sys
p = json.load(open(sys.argv[1], encoding="utf-8"))
tieni = ("tipo", "etichetta", "domanda", "aiuto", "unita", "min", "max", "decimali", "valori", "giudizio")
print(json.dumps({
    "formato": p["formato"], "nota": p["nota"], "stato": "bozza", "fonte": p["fonte"],
    "variabili": {k: {x: v[x] for x in tieni if x in v} for k, v in p["variabili"].items()},
    "identificatori_farmaci": [{"id": f["id"], "nome": f["nome"]} for f in p["farmaci"]],
    "indicazioni": [{"id": i["id"], "titolo": i["titolo"]} for i in p["indicazioni"]],
}, ensure_ascii=False, indent=1))
