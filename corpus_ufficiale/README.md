# Corpus ufficiale delle Note AIFA

Indice verificabile dei documenti ufficiali sulle Note AIFA, costruito il 16 dicembre 2026 a partire da `www.aifa.gov.it`: tutte le pagine delle Note (30 in vigore, 11 abolite) e i 133 documenti che quelle pagine collegano, per 1.065 pagine. Serve come base per formalizzare le Note e per sorvegliarne i cambiamenti.

Questa cartella contiene indici, schede di lettura e programmi. **Non contiene i documenti di AIFA**: pagine, PDF e testo estratto si riscaricano dalla fonte con i programmi qui sotto, che ne ricontrollano le impronte. I contenuti restano di AIFA e vanno usati alle condizioni indicate in <https://www.aifa.gov.it/copyright>.

## Contenuto

| Percorso | Cosa contiene |
|---|---|
| `manifest.json` | Per ogni Nota: stato, indirizzo della pagina, data di scarico, impronta della pagina, documenti collegati. Per ogni documento: indirizzo, dimensione, impronta SHA-256, tipo, metadati PDF, pagine senza testo estraibile, rimandi trovati nel testo |
| `grafo.json` | Nodi (pagine, documenti, numeri di Gazzetta Ufficiale) e archi (collega, cita Gazzetta, cita Nota). Per ogni numero di Gazzetta: indirizzo ELI e atti sulle Note trovati nell'indice |
| `INVENTARIO.md`, `inventario.json` | Una riga per Nota: documenti, pagine, atti, pagine solo immagine, rimandi |
| `profili/nota-<n>.json` | Scheda di lettura di ogni Nota in vigore: farmaci, indicazioni, soglie, prescrittore, rimandi, ambiguità, complessità stimata |
| `strumenti/` | `crawl.py` (scarico, ripartibile), `analyze.py` (rimandi, grafo, inventario), `resolve_gu.py` (Gazzetta Ufficiale), `profili_table.py` (tabella riassuntiva delle schede) |

## Come rigenerarlo

I programmi richiedono Python 3, `curl` e gli strumenti `pdfinfo` e `pdftotext` (pacchetto poppler). Scrivono nella cartella indicata le sottocartelle `pages/`, `docs/`, `text/` e `gu/`, che non vanno aggiunte al repository.

```bash
python3 strumenti/crawl.py <cartella>
```

```bash
python3 strumenti/analyze.py <cartella>
```

```bash
python3 strumenti/resolve_gu.py <cartella>
```

Lo scarico rispetta una pausa fra le richieste e salta ciò che è già presente. Confrontando le impronte di due esecuzioni si vede quali documenti sono cambiati.

## Limiti

- Le schede in `profili/` sono una prima lettura fatta da modelli linguistici, non una revisione clinica. Misurano il lavoro di formalizzazione e raccolgono i punti ambigui dei testi; non vanno usate per decidere una prescrizione.
- Sono indicizzati i documenti collegati dalle pagine delle Note. I documenti citati solo a parole dentro i testi (schede tecniche, linee guida, leggi) sono registrati come rimandi, non scaricati.
- Le pagine senza testo estraibile (Gazzette scansionate, tabelle inserite come immagine) richiedono una lettura ottica; l'elenco è nel manifesto.
- I tipi di documento sono assegnati da regole sulle etichette e vanno rivisti a mano.
- Per nove Note in vigore (15, 28, 42, 55, 56, 82, 88, 89, 91) il testo esiste solo nella pagina web, senza documento.
- Degli 86 numeri di Gazzetta Ufficiale citati, 57 sono stati ricondotti in automatico a un atto sulle Note; gli atti non sono stati riletti per intero.
