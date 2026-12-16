# Aggiornamento continuo delle fonti

Requisito dell'autore: il sistema deve contenere sempre le fonti più aggiornate. Note, determine, allegati, elenchi e norme cambiano, e il sistema deve accorgersene e adeguarsi da solo, senza che qualcuno si ricordi di controllare.

Questo documento dice come: che cosa si sorveglia, con quale segnale, ogni quanto, e che cosa succede quando una fonte cambia.

Chi lo fa è un'ingestion automatica con un database PostgreSQL proprio, descritta in [ingestione-e-database.md](ingestione-e-database.md). Non dipende da compiti pianificati su servizi esterni.

## Cinque regole

1. **Ogni fonte è un oggetto sorvegliato.** Ha un indirizzo, un'impronta, una data dell'ultimo controllo e uno stato. Non esistono documenti «messi lì una volta».
2. **Due velocità.** La consultazione si aggiorna da sola: quando AIFA pubblica un documento nuovo, il sito lo mostra il giorno stesso con un avviso. Gli esiti sul caso no: una regola cambia solo dopo che una persona ha rivisto e firmato.
3. **Nel dubbio il sistema tace.** Se una fonte da cui una Nota dipende è cambiata, l'esito di quella Nota si sospende finché non c'è una nuova firma. La consultazione resta disponibile.
4. **La storia non si sovrascrive.** Ogni versione di ogni documento resta, con le date in cui valeva. Si deve poter ricostruire che cosa il sito avrebbe detto in un giorno qualunque.
5. **Il futuro è già noto in parte.** Un atto in Gazzetta entra di solito in vigore qualche giorno dopo la pubblicazione. Il sistema tiene insieme la versione vigente e la prossima, e passa dall'una all'altra alla data giusta.

## Che cosa si sorveglia

| Fonte | Segnale di cambiamento | Frequenza | Oggi |
|---|---|---|---|
| Elenco delle Note | Nota nuova, abolita o scomparsa | ogni giorno | eseguibile |
| Pagina di ogni Nota | testo del corpo; insieme dei documenti collegati | ogni giorno | eseguibile |
| Documenti delle Note | impronta SHA-256 del file | ogni giorno | eseguibile |
| Gazzetta Ufficiale | numeri nuovi con atti sulle Note | ogni giorno di pubblicazione | eseguibile, con una regola sulle parole del titolo |
| Norme generali | testo vigente oggi diverso dalla copia | ogni settimana | eseguibile |
| Pagine AIFA sul contesto ed elenchi (classe A e H, liste di trasparenza, registri, legge 648/96) | testo della pagina; file con data nuova | ogni giorno | eseguibile |
| Comunicati e notizie AIFA | parole chiave: Nota, determina, rimborsabilità, Prontuario | ogni giorno | da costruire |
| Atti di classificazione dei singoli farmaci | determine AIFA in Gazzetta sui principi attivi delle Note | ogni giorno di pubblicazione | da costruire |
| Schede tecniche e dati per confezione | data di ultimo aggiornamento per medicinale | ogni settimana | bloccato: serve un canale ammesso da AIFA |
| Regolamenti europei | versione consolidata | ogni mese | bloccato: scarico a mano |
| Regole regionali | una fonte per Regione | da definire | da progettare |

«Eseguibile» vuol dire che il controllo esiste ed è stato eseguito sulle fonti vere: prima con il programma [`verifica_aggiornamenti.py`](../corpus_ufficiale/strumenti/verifica_aggiornamenti.py), ora con gli adattatori dell'[ingestion](../ingestione/README.md), che registrano l'esito nel database.

## Che cosa succede quando una fonte cambia

1. **Rilevato.** Il controllo registra che cosa è cambiato, dove e quando.
2. **Collegato.** Dal grafo dei documenti si ricava quali Note dipendono da quella fonte. Un atto condiviso (una determina del 2007 è collegata da sette Note) le tocca tutte.
3. **Mostrato.** La pagina di consultazione mostra subito il documento nuovo e un avviso con la data. Le Note toccate passano a «in revisione»: l'esito sul caso è sospeso.
4. **Analizzato.** Un modello confronta vecchio e nuovo testo e propone che cosa cambia in regole e interpretazioni. È una proposta, non una modifica.
5. **Rivisto e firmato.** Il revisore clinico approva o corregge. I dieci controlli vengono rieseguiti.
6. **Pubblicato.** Il nuovo pacchetto di regole esce con la sua data di validità. La versione precedente resta nello storico.

Obiettivi: rilevare entro un giorno; aggiornare la consultazione lo stesso giorno; riaccendere l'esito prima della data di efficacia dell'atto, quando la Gazzetta lascia il tempo per farlo.

## Dove vivono le versioni

Nel database. Ogni versione di ogni fonte è una riga che non si cancella e non si riscrive, con la sua impronta e le date in cui è stata vista; il file originale sta nell'archivio, sotto la stessa impronta. Ogni controllo eseguito lascia una riga nel registro. Le Note hanno versioni con un periodo di validità, anche futuro.

I pacchetti di regole restano nel repository git, dove ogni riga è rivista e firmata; il database registra che cosa è stato pubblicato e quando. La copia in `corpus_ufficiale/` è la fotografia di partenza, da cui il database è stato caricato la prima volta.

## Chi lo esegue

L'ingestion: un processo del sistema, sempre acceso. Non c'è un orario fissato altrove. Ogni fonte ha nel database la sua frequenza e la sua prossima scadenza; il processo chiede al database che cosa è in scadenza, lo scarica, ne calcola l'impronta e registra l'esito.

Ciò che segue da un cambiamento lo decide il database, nella stessa transazione: nuova versione, cambiamento aperto, Note collegate, esito sospeso, analisi in coda. Lo stesso vale per una fonte non verificata da troppo tempo. Dettagli, prove eseguite e ciò che manca in [ingestione-e-database.md](ingestione-e-database.md).

L'agente con browser entra come seconda via: quando una pagina cambia struttura, quando un rimando non si risolve, per cercare gli atti che nessuna pagina collega.

Resta da decidere dove far girare database e ingestion.

## Il controllo senza database

Il primo controllo è stato fatto con un programma che lavora sulla sola copia in `corpus_ufficiale/`. Resta utile per una verifica veloce senza database. Controllo rapido, da dentro `corpus_ufficiale/`:

```bash
python3 strumenti/verifica_aggiornamenti.py .
```

Controllo completo, con riscarico e confronto delle impronte:

```bash
python3 strumenti/verifica_aggiornamenti.py . --completo
```

Il programma non modifica i documenti del corpus. Scrive in `corpus_ufficiale/aggiornamenti/`:

- `stato.json`: esito dell'ultimo controllo, fonte per fonte;
- `REGISTRO.md`: una riga per ogni controllo;
- `gazzetta_nuovi_atti.json`: atti sulle Note trovati nei numeri nuovi della Gazzetta.

Esce con codice 0 se nulla è cambiato, 1 se qualcosa è cambiato, 2 se una fonte non era raggiungibile.

## Primo controllo

Eseguito il 16 dicembre 2026, poche ore dopo lo scarico, includendo tutti i numeri della Gazzetta del 2026.

| Che cosa | Esito |
|---|---|
| Fonti controllate | 615 |
| Elenco, pagine e documenti delle Note | nessun cambiamento |
| Pagine AIFA sul contesto e loro documenti | nessun cambiamento |
| Norme | nessun cambiamento |
| Gazzetta Ufficiale 2026 | 291 numeri letti, 8 atti sulle Note trovati |
| Fonti non raggiungibili | nessuna |

Gli otto atti trovati in Gazzetta, ora con testo integrale in `corpus_ufficiale/gu_atti/`:

| Gazzetta | Atto |
|---|---|
| n. 55 del 7.3.2026 | Istituzione della Nota N01 e abrogazione delle Note 1 e 48 (determina 238/2026) |
| n. 84 dell'11.4.2026 | Abrogazione della Nota 11 (determina 421/2026) |
| n. 84 dell'11.4.2026 | Abrogazione della Nota 84 (determina 422/2026) |
| n. 144 del 24.6.2026 | Aggiornamento della Nota 39 (determina 819/2026) |
| n. 144 del 24.6.2026 | Aggiornamento della Nota 74 (determina 820/2026) |
| n. 144 del 24.6.2026 | Aggiornamento della Nota 97 (determina 821/2026) |
| n. 144 del 24.6.2026 | Aggiornamento della Nota 99 (determina 822/2026) |
| Gazzetta del 9.7.2026 | Sostituzione dell'allegato della determina 819/2026 sulla Nota 39 (determina 914/2026) |

Due cose da notare:

- **Il primo tentativo ha dato 41 falsi allarmi.** Ogni pagina AIFA contiene un riquadro con le ultime notizie, che cambia ogni giorno. Il confronto ora lo ignora. È il genere di problema che un controllo automatico incontra e che va provato sul campo. Provando l'ingestion ne sono emersi altri due: il riquadro con i post di Instagram e gli elenchi di notizie che il sito riordina a ogni richiesta. L'impronta di una pagina ora considera solo i suoi contenuti propri.
- **Tre atti del 2026 non sono stati trovati in Gazzetta**: quelli che le pagine AIFA indicano per le Note 31, 51 e 85. O il titolo non nomina la Nota, o non sono usciti in Gazzetta nel 2026 con quella forma. Va verificato a mano: è la prova che la regola sul titolo non basta.

## Limiti

- **Un sito irraggiungibile non è un documento cambiato.** Sono tenuti separati. Oltre la frequenza prevista più tre giorni senza una verifica riuscita, l'esito si sospende comunque: la regola è nel database.
- **Il controllo rapido può non vedere una sostituzione** con un file della stessa dimensione e data non aggiornata. Per questo esiste quello completo.
- **Gli atti in Gazzetta sono riconosciuti dal titolo.** Un atto che cambia una Nota senza nominarla nel titolo sfugge. Va aggiunta la ricerca per ente e per principio attivo.
- **Rilevare non è capire.** Il programma dice che una fonte è cambiata, non che cosa cambia per il medico. Quel passo richiede lettura e firma.
- **Due fonti rifiutano i programmi.** Schede tecniche e dati per confezione non possono essere sorvegliati finché non c'è un canale ammesso da AIFA.
