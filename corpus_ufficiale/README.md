# Corpus ufficiale delle Note AIFA

Copia di lavoro dei documenti ufficiali sulle Note AIFA e sul contesto normativo che le circonda, scaricata il 16 dicembre 2026 dalle fonti ufficiali, con indici, impronte SHA-256 e grafo dei rimandi. Serve come base verificabile per formalizzare le Note, per costruire il sito di consultazione e per sorvegliare i cambiamenti: confrontando le impronte di due scarichi si vede che cosa è cambiato.

I documenti restano dei rispettivi enti. Condizioni di riuso e attribuzione sono in [FONTI-E-LICENZE.md](FONTI-E-LICENZE.md).

## Contenuto

| Percorso | Cosa contiene | Quanto |
|---|---|---|
| `pages/` | Pagine ufficiali delle Note su aifa.gov.it (elenco e una pagina per Nota) | 42 pagine |
| `docs/` | Documenti collegati dalle pagine delle Note: testi, determine, allegati, chiarimenti | 133 documenti, 1.065 pagine, 97 MB |
| `text/` | Testo estratto da ogni documento e pagina delle Note | 174 file |
| `manifest.json` | Per ogni Nota e documento: indirizzo, data di scarico, impronta, tipo, pagine senza testo, rimandi | |
| `grafo.json` | Nodi (pagine, documenti, numeri di Gazzetta) e archi (collega, cita Gazzetta, cita Nota) | 260 nodi, 605 archi |
| `INVENTARIO.md`, `inventario.json` | Una riga per Nota: documenti, pagine, atti, pagine solo immagine, rimandi | |
| `profili/` | Scheda di lettura strutturata di ogni Nota in vigore. La versione leggibile è in `../documentazione/note/` | 30 schede |
| `gu/` | Indici dei numeri di Gazzetta Ufficiale citati nei documenti | 86 numeri |
| `gu_atti/` | Testo integrale degli atti sulle Note individuati in Gazzetta: articoli e allegati in HTML, testo riunito, `indice.json` | 82 atti, 78 con testo |
| `norme/` | Norme generali nel testo vigente da Normattiva, in formato Akoma Ntoso e testo semplice, con `indice.json` che dice perché ciascuna conta | 21 norme |
| `collegati/` | Pagine AIFA sul contesto (registri e piani terapeutici, elenchi di classe A e H, liste di trasparenza, legge 648/96, fondo 5%, innovativi, carenti, biosimilari, note legali) e loro documenti, con `manifest_collegati.json` | 22 pagine, 121 documenti indicizzati, 107 copiati (50 MB) |
| `aggiornamenti/` | Esito dell'ultimo controllo sulle fonti (`stato.json`), registro dei controlli, atti nuovi trovati in Gazzetta | 1 controllo |
| `strumenti/` | Programmi di scarico e analisi | 8 programmi |

## Come rigenerarlo

Servono Python 3, `curl`, `pdfinfo` e `pdftotext` (pacchetto poppler). Tutti i programmi prendono come argomento questa cartella, rispettano una pausa fra le richieste e saltano ciò che è già presente.

```bash
python3 strumenti/crawl.py .
```

```bash
python3 strumenti/analyze.py .
```

```bash
python3 strumenti/resolve_gu.py .
```

```bash
python3 strumenti/scarica_atti_gu.py .
```

```bash
python3 strumenti/scarica_norme.py .
```

```bash
python3 strumenti/crawl_collegati.py .
```

Per sapere se le fonti sono cambiate rispetto a questa copia, senza modificarla:

```bash
python3 strumenti/verifica_aggiornamenti.py .
```

Il progetto dell'aggiornamento continuo è in `../documentazione/aggiornamento-continuo.md`.

`analyze.py` ricostruisce `grafo.json`: dopo averlo eseguito vanno rieseguiti `resolve_gu.py` e `scarica_atti_gu.py`, che vi aggiungono gli atti in Gazzetta. `profili_table.py` produce la tabella riassuntiva delle schede.

## Limiti

- Le schede in `profili/` sono una prima lettura fatta da modelli linguistici, non una revisione clinica.
- Sono inclusi i documenti collegati dalle pagine. Quelli citati solo a parole dentro i testi (schede tecniche, linee guida) sono registrati come rimandi, non scaricati.
- Nelle pagine collegate sono copiati i documenti fino a 3 MB; per gli altri il manifesto conserva indirizzo e dimensione.
- Le pagine senza testo estraibile (Gazzette scansionate, tabelle inserite come immagine) richiedono una lettura ottica; l'elenco è nel manifesto.
- Per nove Note in vigore (15, 28, 42, 55, 56, 82, 88, 89, 91) il testo esiste solo nella pagina web, senza documento.
- Degli 86 numeri di Gazzetta citati, 57 sono stati ricondotti in automatico ad atti sulle Note; altri otto atti del 2026 vengono dal controllo dei numeri nuovi. I titoli sono stati scelti con una regola sulle parole e vanno rivisti: qualche atto può non riguardare una Nota vigente.
- Mancano ancora: abbinamento fra confezione e Nota, schede tecniche dei medicinali, regole regionali, modelli dei piani terapeutici, regolamenti europei. L'elenco completo è in `../documentazione/mappa-del-contesto.md`.
