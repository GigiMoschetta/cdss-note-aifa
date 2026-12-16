# Mappa del contesto: tutto ciò che sta intorno alle Note AIFA

Un medico di base che prescrive a carico del Servizio sanitario nazionale non incontra solo le Note. Questa mappa elenca tutti gli strumenti e le fonti che decidono se, come e da chi un medicinale può essere prescritto con rimborso, dice dove sta la fonte ufficiale, che cosa c'è già in `corpus_ufficiale/` e che cosa manca. È l'elenco di ciò che il sito deve coprire per essere il riferimento sul tema.

Le descrizioni degli strumenti sono un riassunto di orientamento, in parte scritto a memoria: la fonte che fa fede è sempre quella indicata nella colonna «Fonte ufficiale».

## Come leggere lo stato

- **nel corpus**: documenti scaricati, con impronta, in `corpus_ufficiale/`;
- **indicizzato**: indirizzo e impronta registrati, documento non copiato;
- **da acquisire**: fonte individuata, non ancora scaricata;
- **da individuare**: non è ancora chiaro quale sia la fonte ufficiale completa.

## 1. Il nucleo: le Note

| Strumento | Che cosa decide | Fonte ufficiale | Stato |
|---|---|---|---|
| **Note AIFA in vigore** (30) | Le condizioni cliniche in cui un medicinale di classe A è rimborsato | Pagina di ogni Nota su aifa.gov.it e determina in Gazzetta Ufficiale | nel corpus: `pages/`, `docs/`, `text/`; schede in `documentazione/note/` |
| **Note abolite** (11) | Nulla oggi; servono per lo storico e per chi cerca una Nota che non c'è più | Stesse pagine | nel corpus |
| **Atti che istituiscono o modificano le Note** | Testo che fa fede, data di efficacia | Gazzetta Ufficiale, serie generale | nel corpus: 133 documenti da AIFA; 75 testi integrali da Gazzetta in `gu_atti/`; indici dei numeri in `gu/` |
| **Chiarimenti ufficiali** (domande e risposte, comunicati) | Come AIFA legge la propria Nota | Pagina della Nota | nel corpus, con stato da assegnare (vigente o superato) |
| **Ex Note diventate piani terapeutici** (eritropoietine, fattori di crescita, interferoni, lamivudina) | Prescrizione su piano dello specialista | Pagina «Note AIFA» | nel corpus: `collegati/docs/` |

## 2. Classificazione e regime del medicinale

| Strumento | Che cosa decide | Fonte ufficiale | Stato |
|---|---|---|---|
| **Classe di rimborsabilità** (A, H, C) | Se il medicinale è a carico del SSN | Legge 537/1993, art. 8; determine di classificazione in Gazzetta | norma nel corpus: `norme/l-537-1993.txt`; determine per singolo farmaco: da acquisire |
| **Elenchi dei farmaci di classe A e H** | Quali confezioni sono rimborsate e a che prezzo | aifa.gov.it, «Elenchi farmaci di classe A e H» | nel corpus: `collegati/docs/` (10.767 confezioni in classe A). L'elenco non riporta la Nota |
| **Abbinamento confezione → Nota** | Quale Nota si applica a quale confezione | Banca dati dei farmaci di AIFA; determine di classificazione | **da individuare**: è il dato mancante più importante |
| **Regime di fornitura** (ricetta ripetibile, non ripetibile, limitativa, uso ospedaliero) | Chi può prescrivere e dove si dispensa | Decreto legislativo 219/2006, artt. 87–96; determina del singolo farmaco | norma nel corpus: `norme/dlgs-219-2006.txt`; dato per confezione: da acquisire |
| **Liste di trasparenza e prezzo di riferimento** | Quanto paga il cittadino se sceglie un medicinale più caro dell'equivalente | aifa.gov.it, «Liste di trasparenza»; decreto-legge 347/2001 | nel corpus: lista in CSV, criteri, comunicati; `norme/dl-347-2001.txt` |
| **Sostituibilità e prescrizione per principio attivo** | Cosa scrive il medico in ricetta | Decreto-legge 95/2012, art. 15, comma 11-bis; linea guida Tessera Sanitaria | nel corpus: `norme/dl-95-2012.txt`, linea guida in `collegati/docs/` |
| **Biosimilari** | Intercambiabilità secondo AIFA | aifa.gov.it, «Farmaci biosimilari» | nel corpus (documenti fino a 3 MB) |
| **Revisione annuale del Prontuario** | Uscita di medicinali dalla rimborsabilità, rinegoziazioni | Legge 199/2025 (bilancio 2026); delibere del CdA AIFA | nel corpus: `norme/l-199-2025.txt`, comunicato del 2.12.2026 |

Il comunicato del 2 dicembre 2026 annuncia la riclassificazione in fascia C dei medicinali a base di omega-3 con effetto dal 1° gennaio, e rinegoziazioni legate alle revisioni delle Note N01, 99 e 82. Gli omega-3 compaiono nella Nota 13: è un cambiamento da seguire subito.

## 3. Strumenti che si aggiungono alla Nota

| Strumento | Che cosa decide | Fonte ufficiale | Stato |
|---|---|---|---|
| **Piani terapeutici** | Prescrizione avviata da uno specialista o da un centro, poi continuata dal medico di base | Determina del singolo farmaco; elenco AIFA dei registri e piani | parziale: elenco in CSV nel corpus (19 piani su piattaforma AIFA fra 399 voci attive). In un comunicato sul tavolo tecnico di revisione AIFA ne contava 144: i modelli cartacei stanno nelle singole determine, **da acquisire** |
| **Registri di monitoraggio** | Eleggibilità del paziente verificata su una scheda AIFA, compilata dal centro | aifa.gov.it, «Registri farmaci sottoposti a monitoraggio» | nel corpus: elenchi attivi e chiusi con indirizzo di ogni scheda. Le schede (archivi zip) sono indicizzate, non copiate |
| **Schede di prescrizione** legate a una Nota (per esempio Nota 100) | Durata e rinnovo della prescrizione | Allegati alla Nota; sistema Tessera Sanitaria | nel corpus per le Note che le allegano |
| **Distribuzione diretta e per conto** (prontuario della continuità ospedale-territorio) | Dove il paziente ritira il medicinale | Decreto-legge 347/2001, art. 8; determina AIFA del 2004 e aggiornamenti; accordi regionali | norma nel corpus; elenco aggiornato dei medicinali: **da individuare** |
| **Centri prescrittori** | Chi può redigere il piano | Delibere regionali | fuori dal corpus: vedi il punto 6 |

## 4. Prescrivere fuori dalle condizioni ordinarie

| Strumento | Che cosa decide | Fonte ufficiale | Stato |
|---|---|---|---|
| **Elenco della legge 648/96** | Medicinali rimborsati per usi non autorizzati | aifa.gov.it, «Legge 648/96»; decreto-legge 536/1996 | nel corpus: elenchi per area, in CSV e PDF; `norme/dl-536-1996.txt`, `norme/l-648-1996.txt` |
| **Uso fuori indicazione sul singolo paziente** | Condizioni e responsabilità del medico; di regola non a carico del SSN | Decreto-legge 23/1998, art. 3; legge 296/2006, art. 1, comma 796 | nel corpus: `norme/dl-23-1998.txt`, `norme/l-296-2006.txt` |
| **Fondo AIFA del 5%** | Accesso a medicinali per malattie rare o gravi | Decreto-legge 269/2003, art. 48; aifa.gov.it | nel corpus (documenti fino a 3 MB) |
| **Uso compassionevole e accesso precoce** | Accesso prima dell'autorizzazione | aifa.gov.it, «Accesso precoce e uso off-label»; decreto ministeriale 7.9.2017 | pagina nel corpus; decreto: da acquisire |
| **Farmaci innovativi** | Accesso immediato nei prontuari regionali | aifa.gov.it, «Farmaci innovativi» | nel corpus |
| **Carenze** | Indisponibilità e alternative | aifa.gov.it, «Farmaci carenti» | nel corpus (elenco corrente; l'archivio storico è indicizzato) |

## 5. Il singolo medicinale

| Strumento | Che cosa decide | Fonte ufficiale | Stato |
|---|---|---|---|
| **Riassunto delle caratteristiche del prodotto** | Indicazioni autorizzate, dosi, controindicazioni. Diciannove Note vi rimandano | Banca dati dei farmaci di AIFA; per i medicinali centralizzati, Agenzia europea | **da acquisire**: la banca dati dei farmaci di AIFA non accetta lo scarico automatico (vedi in fondo). Circa 200 principi attivi coinvolti dalle Note |
| **Foglio illustrativo** | Informazione al paziente | Stessa banca dati | fuori perimetro |
| **Note informative importanti e comunicazioni di sicurezza** | Nuove avvertenze | aifa.gov.it | da acquisire per i principi attivi delle Note; nel sito pubblico solo come collegamento |

## 6. Regole regionali

In dodici Note la risposta dipende dalla Regione: 36, 39, 51, 65, 74, 85, 88, 97, 98, 99, 100, N01. Le Regioni decidono centri prescrittori, modelli di piano terapeutico, prontuari regionali, modalità di distribuzione, compartecipazione ed esenzioni.

Stato: **fuori dal corpus**. Sono 21 fonti diverse fra Regioni e Province autonome, senza un formato comune. Il piano le tratta così: dichiarate a schermo in ogni esito delle dodici Note, poi acquisite una Regione alla volta a partire da quella dello studio universitario.

## 7. Ricetta e sistemi informativi

| Strumento | Che cosa decide | Fonte ufficiale | Stato |
|---|---|---|---|
| **Ricetta dematerializzata e sistema Tessera Sanitaria** | Come si indica la Nota in ricetta, chi è abilitato a prescrivere | Decreto-legge 179/2012, art. 13; decreti ministeriali e specifiche tecniche | norma nel corpus: `norme/dl-179-2012.txt`; specifiche tecniche: da acquisire |
| **Fascicolo sanitario elettronico** | Formato dei documenti clinici che il medico può caricare in locale | Decreto-legge 179/2012, art. 12; specifiche nazionali | norma nel corpus; specifiche dei formati: **da acquisire**, servono per l'area documenti |

## 8. Norme che reggono il sistema e il sito

| Tema | Norma | File |
|---|---|---|
| Obbligo di rispettare le Note nella prescrizione a carico del SSN | Decreto-legge 323/1996, art. 1, comma 4 | `norme/dl-323-1996.txt` |
| Istituzione e compiti di AIFA | Decreto-legge 269/2003, art. 48; decreto 245/2004 | `norme/dl-269-2003.txt`, `norme/dm-245-2004.txt` |
| Revisione del prontuario | Decreto-legge 158/2012; legge 199/2025 | `norme/dl-158-2012.txt`, `norme/l-199-2025.txt` |
| Responsabilità dei professionisti sanitari | Legge 24/2017 | `norme/l-24-2017.txt` |
| Responsabilità per prodotti difettosi | Decreto legislativo 206/2005 | `norme/dlgs-206-2005.txt` |
| Dispositivi medici | Decreto legislativo 137/2022; regolamento (UE) 2017/745 | `norme/dlgs-137-2022.txt`; regolamento: da leggere alla fonte |
| Dati personali | Decreto legislativo 196/2003; regolamento (UE) 2016/679 | `norme/dlgs-196-2003.txt`; regolamento: da leggere alla fonte |
| Servizi in rete | Decreto legislativo 70/2003 | `norme/dlgs-70-2003.txt` |
| Diritto d'autore e riuso dei documenti pubblici | Legge 633/1941, art. 5; decreto legislativo 36/2006 | `norme/l-633-1941.txt`, `norme/dlgs-36-2006.txt` |

Le norme sono nel testo vigente alla data di scarico, come pubblicato da Normattiva.

## Che cosa manca, in ordine di importanza

1. **Abbinamento fra confezione e Nota.** Senza, il sito non può partire dal nome commerciale che il medico ha in mente. Va individuata la fonte ufficiale (banca dati dei farmaci di AIFA) e verificata la licenza di riuso.
2. **Atti delle nove Note pubblicate solo come pagina web** (15, 28, 42, 55, 56, 82, 88, 89, 91). Vanno trovati in Gazzetta.
3. **Riassunti delle caratteristiche del prodotto** per i circa 200 principi attivi delle Note.
4. **Modelli dei piani terapeutici** non gestiti sulla piattaforma AIFA.
5. **Regole regionali**, a partire da una Regione.
6. **Elenco dei medicinali in distribuzione diretta e per conto.**
7. **Specifiche dei documenti del Fascicolo sanitario elettronico e della ricetta dematerializzata.**
8. **Regolamenti europei** su dispositivi medici, dati, intelligenza artificiale, prodotti difettosi.
9. **Estremi di Gazzetta delle versioni vigenti.** Gli atti più recenti (Note modificate nel 2026) non sono citati per numero di Gazzetta in nessun documento delle pagine: vanno cercati uno per uno. Per la N01 è già stato fatto.
10. **Atti in Gazzetta non ricondotti in automatico**: 29 numeri su 86 citati.

## Fonti che non si lasciano scaricare da un programma

Il 16 dicembre 2026 ho provato ad acquisire i punti 1, 3 e 8. La rete lo consentiva, ma i due siti no:

- **Banca dati dei farmaci di AIFA** (`medicinali.aifa.gov.it`): chiude la connessione ai programmi.
- **EUR-Lex**: risponde con un controllo riservato ai browser.

Non li ho aggirati: sono protezioni volute dai gestori. Le vie corrette sono tre, da scegliere:

1. i **dati aperti di AIFA**, in licenza CC BY 4.0, dal catalogo sul sito: vanno individuati gli insiemi con confezioni e Note e scaricati da lì;
2. lo **scarico a mano** dal tuo computer dei pochi documenti che servono (i quattro regolamenti europei sono quattro file);
3. una **richiesta ad AIFA** di accesso ai dati per un servizio rivolto ai medici, che serve comunque per il permesso d'uso.

Per il sito in esercizio questo conta: schede tecniche e dati per confezione devono arrivare da un canale che AIFA ammette, altrimenti l'aggiornamento automatico di quello strato non è affidabile.
