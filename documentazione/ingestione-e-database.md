# Ingestion automatica e database

Decisione dell'autore, 16 dicembre 2026: il controllo delle fonti non deve dipendere da compiti pianificati su un servizio esterno. Deve essere un'ingestion automatica che fa parte del sistema, con un database proprio. La proposta è PostgreSQL.

Questo documento dice che cosa è stato deciso, che cosa è stato scritto e provato, e che cosa manca. Il codice è in [`database/`](../database/README.md) e in [`ingestione/`](../ingestione/README.md).

## In breve

- **PostgreSQL è il registro del sistema.** Contiene le fonti, ogni loro versione, ogni controllo eseguito, i rimandi fra documenti, le Note con le loro versioni nel tempo, i cambiamenti rilevati, le interpretazioni firmate, i pacchetti di regole pubblicati e la coda dei lavori.
- **L'ingestion è un processo sempre acceso** che chiede al database che cosa va ricontrollato, lo scarica, ne calcola l'impronta e registra l'esito. Non c'è un orario fissato altrove: ogni fonte ha la sua frequenza e la sua prossima scadenza scritte nel database.
- **La regola «nel dubbio il sistema tace» è scritta nel database**, non nel codice che lo usa. Se una fonte da cui una Nota dipende cambia, scompare o non è verificata da troppo tempo, l'esito di quella Nota si sospende nella stessa transazione che registra il fatto.
- **Nel database non entra nessun dato di pazienti.** I dati del paziente restano nel browser del medico, come nel resto del piano.
- **Il sito pubblico non interroga il database.** Viene ricostruito dal database a ogni cambiamento e servito come pagine statiche. Il database non è esposto a internet.

## Perché PostgreSQL

| Esigenza | Che cosa offre |
|---|---|
| Dati legati fra loro: fonte, versioni, Note, atti, regole | Modello relazionale con vincoli di integrità |
| «Che cosa valeva il 3 marzo?» | Intervalli di date con un vincolo che vieta due versioni vigenti nello stesso giorno |
| Cercare nei testi ufficiali | Ricerca a testo intero in italiano, integrata; ricerca tollerante agli errori sui nomi dei farmaci |
| Lavori da eseguire dopo un cambiamento | Coda nello stesso database: più processi prendono lavori diversi senza pestarsi |
| Sospendere un esito nello stesso istante in cui si registra il cambiamento | Transazioni, funzioni e trigger |
| Nessun vincolo a un fornitore | Software libero, offerto come servizio gestito da molti fornitori con sede nell'Unione europea |

Tre cose restano fuori dal database, per scelta:

| Che cosa | Dove sta | Perché |
|---|---|---|
| File originali (PDF, pagine, tabelle) | Archivio a oggetti, indirizzati per impronta SHA-256 | Sono grandi e immutabili; nel database resta l'impronta e il testo estratto |
| Regole, codice, documentazione | Repository git | Le regole vanno riviste riga per riga e firmate: git è lo strumento giusto. Nel database c'è che cosa è stato pubblicato e quando |
| Dati di pazienti | Da nessuna parte sul server | Restano sul dispositivo del medico |

## Che cosa c'è nel database

Lo schema è in [`database/schema.sql`](../database/schema.sql): 19 tabelle, 3 viste, 6 funzioni.

| Tabella | Contenuto |
|---|---|
| `source` | Una riga per fonte sorvegliata: indirizzo, tipo, adattatore, frequenza, prossima scadenza, tentativi falliti, stato |
| `document_version` | Ogni versione di ogni fonte, con impronta e date in cui è stata vista. Non si cancella e non si riscrive |
| `document_chunk` | Il testo, per pagina o per blocco, con l'indice per la ricerca in italiano |
| `source_check` | Registro di ogni controllo: quando, esito, codice di risposta. Dimostra quando una fonte è stata verificata l'ultima volta. Non si modifica |
| `act` | Atti normativi: determine, leggi, decreti, con data di pubblicazione ed efficacia distinte |
| `edge` | Rimandi fra documenti, con chi li ha trovati e chi li ha confermati |
| `note`, `note_version` | Le Note e i loro testi con il periodo di validità, anche futuro |
| `note_source` | Chiusura delle fonti da cui ogni Nota dipende |
| `note_state` | Storia degli stati di ogni Nota: sola consultazione, esito automatico, sospesa, in revisione |
| `active_ingredient`, `note_active_ingredient`, `package` | Principi attivi, loro legame con le Note, confezioni |
| `change_event`, `change_event_note` | Ogni cambiamento rilevato, le Note che tocca, a che punto è la revisione |
| `interpretation` | Registro delle interpretazioni: il punto ambiguo e la lettura scelta e firmata |
| `rule_pack`, `rule_pack_note` | Pacchetti di regole pubblicati: commit, impronta, firma, esito dei dieci controlli per Nota |
| `job` | Coda dei lavori |

L'impronta di una versione non è sempre quella del file. Per PDF e tabelle sì. Per una pagina web è calcolata sul contenuto vero della pagina e sui documenti che collega, senza le parti che il sito ripete ovunque e cambia ogni giorno. Il file originale resta comunque in archivio, sotto la sua impronta.

## Regole che il database fa rispettare da solo

Provate una per una con [`database/prova_regole.sql`](../database/prova_regole.sql), che gira in una transazione poi annullata.

1. L'esito automatico di una Nota non si accende senza un pacchetto pubblicato, firmato e con tutti i controlli verdi per la versione vigente.
2. Un pacchetto che contiene regole di dose o di sicurezza sul paziente non può essere segnato come pubblicato.
3. Con pacchetto, controlli e firma, l'esito si accende.
4. Un controllo con contenuto identico è registrato come invariato e non crea versioni.
5. Una fonte irraggiungibile non è un cambiamento: conta il tentativo fallito e la Nota resta com'è.
6. Se il testo di una Nota cambia: nuova versione, cambiamento aperto, esito sospeso, analisi in coda. Tutto in una transazione.
7. Finché quel cambiamento è aperto, l'esito non si può riaccendere.
8. Chiuso il cambiamento da una persona, l'esito può tornare.
9. Se cambia un documento condiviso, il cambiamento viene collegato a tutte le Note che ne dipendono. Provato con la determina del 4 gennaio 2007: sette Note (39, 51, 65, 79, 83, 85, 87).
10. Se una fonte non è verificata da più della sua frequenza più tre giorni, l'esito delle Note che ne dipendono si sospende.
11. Una fonte scomparsa viene segnata e sospende l'esito.
12. Versioni dei documenti e registro dei controlli non si cancellano né si modificano.
13. Due versioni della stessa Nota non possono valere nello stesso giorno.
14. Una versione con efficacia futura si può registrare accanto a quella vigente.

## Come lavora l'ingestion

Il processo è [`ingestione/ingestione.py`](../ingestione/ingestione.py). Resta in esecuzione e ripete questo ciclo:

1. chiede al database la prossima fonte in scadenza e la blocca, così due processi non prendono la stessa;
2. la scarica con l'adattatore del suo tipo, rispettando una pausa fra due richieste allo stesso sito;
3. conserva il file originale nell'archivio, sotto la sua impronta;
4. registra l'esito con la funzione `register_check` del database, che decide tutto il resto;
5. se la versione è nuova, salva il testo e mette in coda i lavori che ne seguono;
6. se la fonte è un indice, cerca fonti nuove e le aggiunge.

Gli adattatori sono in [`ingestione/adattatori.py`](../ingestione/adattatori.py):

| Adattatore | Fonte | Frequenza | Che cosa scopre |
|---|---|---|---|
| `aifa_elenco` | Elenco delle Note | ogni giorno | Note nuove, Note che cambiano stato |
| `aifa_pagina` | Pagine delle Note e pagine AIFA sul contesto | ogni giorno | Documenti collegati mai visti |
| `documento` | PDF e tabelle | ogni giorno | Pagine senza testo, da mandare alla lettura ottica |
| `gazzetta_archivio` | Archivio annuale della Gazzetta Ufficiale | ogni giorno | Numeri usciti dopo l'ultima lettura |
| `gazzetta_numero` | Sommario di un numero | alla scoperta, poi una volta l'anno | Atti sulle Note: diventano fonti e aprono un cambiamento sulle Note citate nel titolo |
| `gazzetta_atto` | Testo di un atto | ogni trenta giorni | |
| `normattiva` | Testo vigente di una norma | ogni settimana | |

Un errore di un adattatore vale come fonte non raggiunta: non ferma il processo e non apre cambiamenti. Aggiungere una fonte nuova vuol dire scrivere un adattatore e inserire righe in `source`.

## Che cosa è stato provato

Su PostgreSQL 16, il 16 dicembre 2026.

**Primo carico.** [`database/importa_corpus.py`](../database/importa_corpus.py) ha caricato la copia che sta in `corpus_ufficiale/`:

| | |
|---|---:|
| Fonti | 514 |
| Versioni di documenti | 493 |
| Blocchi di testo indicizzati | 2.221 |
| Note (30 in vigore, 11 abolite) | 41 |
| Legami Nota → fonte | 185 |
| Atti | 103 |
| Rimandi fra documenti | 766 |
| Principi attivi | 200 |
| Voci del registro delle interpretazioni | 245 |
| Dimensione del database | 32 MB |

**Regole.** Le quattordici prove elencate sopra passano tutte.

**Impronte.** Gli 82 atti della Gazzetta, ricomposti dalle parti con l'adattatore, danno la stessa impronta della copia: 82 su 82.

**Passate dal vivo sulle fonti reali.**

| Passata | Fonti | Esito |
|---|---:|---|
| Prima | 105 | 85 invariate; 19 nuove (14 documenti grandi mai copiati, 4 sommari di Gazzetta, l'archivio 2026); 1 segnalata cambiata per errore |
| Seconda, dopo la correzione | 70 | 64 pagine AIFA invariate su 64; 6 nuove |

Nella seconda passata un atto è stato reso sconosciuto apposta (l'aggiornamento della Nota 97, Gazzetta n. 144 del 24 giugno 2026). L'ingestion lo ha ritrovato leggendo il sommario, lo ha registrato, ha aperto un cambiamento collegato alla Nota 97, ne ha scaricato il testo con la stessa impronta della copia e ha messo in coda l'analisi.

**Ricerca.** «Fibrillazione atriale non valvolare» trova la Nota 97 e i suoi atti; «apixban», scritto male, trova apixaban.

### Tre falsi allarmi trovati provando

Le pagine AIFA contengono parti che cambiano senza che cambi il contenuto. Sono emerse solo eseguendo il controllo sulle fonti vere:

1. il riquadro delle ultime notizie (già visto con il primo controllo);
2. il riquadro con gli ultimi post di Instagram, ripetuto su quasi tutte le pagine;
3. gli elenchi di notizie, dove il sito non tiene fermo l'ordine delle voci con la stessa data.

L'impronta ora considera solo i contenuti propri della pagina e, per gli elenchi, l'insieme delle voci e non il loro ordine. È probabile che ne emergano altri: una regola che protegge dal caso generale è nell'elenco di ciò che manca.

## Che cosa manca

- **Chi esegue i lavori in coda.** L'ingestion li accoda, ma nessuno li esegue ancora: analisi di un cambiamento (modello che propone, persona che decide), lettura ottica delle pagine senza testo, estrazione dei rimandi dai testi, ricostruzione del sito.
- **Interfaccia di revisione.** Oggi un cambiamento si chiude scrivendo nel database. Serve una pagina riservata per il revisore.
- **Allarme sui cambiamenti in massa.** Se in una passata risultano cambiate molte pagine dello stesso sito, è quasi certamente cambiato il sito e non i contenuti: va segnalato come tale.
- **Archivio a oggetti vero.** Nella prova è una cartella.
- **Richieste condizionali.** Oggi ogni documento viene riscaricato a ogni controllo. Chiedere al server solo ciò che dichiara cambiato riduce il traffico verso i siti ufficiali; il riscarico completo resterebbe settimanale.
- **Copie di sicurezza e sorveglianza del processo.** Un avviso se l'ingestion è ferma: basta guardare la data dell'ultimo controllo registrato.
- **Altri adattatori.** Comunicati AIFA, atti di classificazione dei singoli farmaci, dati aperti di AIFA, fonti regionali. Schede tecniche e dati per confezione restano bloccati finché non c'è un canale ammesso da AIFA.
- **Atti riconosciuti dal titolo.** Vale il limite già noto: un atto che cambia una Nota senza nominarla nel titolo sfugge.
- **Esportazione verso il repository.** La copia in `corpus_ufficiale/` è la fotografia di partenza. Da quando l'ingestion è attiva, la verità sulle fonti è nel database e nell'archivio. Va deciso se pubblicare periodicamente un'esportazione nel repository, per trasparenza.

## Dove farlo girare

Il 16 dicembre 2026 l'autore aveva scelto il suo server di casa. Il 17 dicembre ha detto che forse comprerà un VPS: non è ancora una decisione.

[infrastruttura.md](infrastruttura.md) descrive entrambe le strade e raccomanda il VPS in un datacenter italiano come macchina di produzione: database e ingestion lì, non esposti a internet, accanto al sito. Il server di casa resta utile come guardiano esterno e come seconda copia di sicurezza.

Il carico è minimo in entrambi i casi: poche centinaia di richieste al giorno verso l'esterno, un database di decine di megabyte, qualche centinaio di megabyte di file. Nessun dato personale è coinvolto.

Tre cose valgono qualunque sia la macchina:

- un **attestato di freschezza** con scadenza spegne gli esiti sul caso se l'ingestion resta ferma troppo a lungo;
- le copie di sicurezza fuori dalla macchina sono un prerequisito della messa in esercizio;
- lo schema va riprovato sulla versione di PostgreSQL installata, se diversa da quella usata per le prove.

Per ora è solo progetto: non è stato eseguito nulla su nessun server.

## Come si prova in locale

Serve PostgreSQL 16 con le estensioni `btree_gist`, `pg_trgm` e `unaccent` (nel pacchetto contrib), Python con `psycopg`, `curl` e `pdftotext`.

```bash
createdb noteaifa
```

```bash
psql -v ON_ERROR_STOP=1 -d noteaifa -f database/schema.sql
```

```bash
python3 database/importa_corpus.py "dbname=noteaifa" corpus_ufficiale
```

```bash
psql -v ON_ERROR_STOP=1 -d noteaifa -f database/prova_regole.sql
```

```bash
python3 ingestione/ingestione.py "dbname=noteaifa" --archivio /percorso/archivio --una-passata
```

Senza `--una-passata` il processo resta in esecuzione e controlla ogni fonte alla sua scadenza.
