# Documentazione del progetto «servizio Note AIFA»

Questa cartella raccoglie tutto ciò che serve per portare in linea il progetto di tesi ed estenderlo all'intero catalogo delle Note AIFA e al contesto normativo che le circonda. È studio, piano e materiale di partenza. Il codice nuovo scritto finora sta in [`../database/`](../database/README.md) e [`../ingestione/`](../ingestione/README.md). Il codice della tesi in `Note_AIFA/` non è stato modificato.

Stato al 17 dicembre 2026.

## Obiettivo

Diventare il sito di riferimento per i medici, soprattutto di medicina generale, che devono sapere se e a quali condizioni un medicinale è prescrivibile a carico del Servizio sanitario nazionale:

- consultazione di tutte le Note in vigore e dei documenti collegati, sempre aggiornata e con la fonte ufficiale accanto;
- le funzioni della tesi (decisione deterministica, spiegazione, tracciabilità) offerte in una forma che resta fuori dalla qualifica di dispositivo medico;
- nessun dato di pazienti che lascia il dispositivo del medico.

## Da dove cominciare

| Se vuoi sapere | Leggi |
|---|---|
| Il piano in una pagina | [piano/00-sintesi.md](piano/00-sintesi.md) |
| Che cosa il sito può fare senza diventare dispositivo medico | [perimetro-non-dispositivo-medico.md](perimetro-non-dispositivo-medico.md) |
| Tutto ciò che sta intorno alle Note e che cosa manca ancora | [mappa-del-contesto.md](mappa-del-contesto.md) |
| Che cosa dice ogni Nota e quanto lavoro richiede | [note/README.md](note/README.md) |
| Dove i testi ufficiali sono ambigui o si contraddicono | [registro-ambiguita.md](registro-ambiguita.md) |
| Che cosa non funziona oggi nel prototipo | [piano/03-difetti-della-base.md](piano/03-difetti-della-base.md) |
| In che ordine procedere | [piano/14-roadmap.md](piano/14-roadmap.md) |
| Come il sistema resta aggiornato quando le fonti cambiano | [aggiornamento-continuo.md](aggiornamento-continuo.md) |
| Come sono fatti il database e l'ingestion, e che cosa è stato provato | [ingestione-e-database.md](ingestione-e-database.md) |
| Come si ricostruisce il perché di ogni risposta | [tracciabilita-e-osservabilita.md](tracciabilita-e-osservabilita.md) |
| Dove far girare il servizio: VPS in Italia, server di casa come guardiano | [infrastruttura.md](infrastruttura.md) |
| Che cosa è successo costruendo la web app e verificando quattro Note | [analisi-approfondita.md](analisi-approfondita.md) |
| Come si prova la web app e come si rifanno i controlli | [`../sito/README.md`](../sito/README.md) |
| Dove le due letture delle Note divergevano e che cosa è stato deciso | [`../sito/regole/verifica/ARBITRATO.md`](../sito/regole/verifica/ARBITRATO.md) |
| Che cosa cambia rispetto alla tesi, e che cosa non è ancora verificato | [revisione-del-progetto.md](revisione-del-progetto.md) |
| Che cosa è stato fatto finora e che cosa viene dopo | [DIARIO.md](DIARIO.md) |

## Il piano, capitolo per capitolo

| Capitolo | Contenuto |
|---|---|
| [Sintesi](piano/00-sintesi.md) | I punti essenziali |
| [Fonti ufficiali](piano/01-fonti-ufficiali.md) | Le quattro Note del prototipo confrontate con i testi ufficiali di oggi |
| [Corpus completo](piano/02-corpus-completo.md) | Che cosa è stato scaricato e che cosa emerge leggendo tutte le Note |
| [Difetti della base](piano/03-difetti-della-base.md) | Errori verificati nel motore, nelle regole e nei casi di prova |
| [Base perfetta](piano/04-base-perfetta.md) | I dieci controlli misurabili |
| [Lavoro sulla base](piano/05-lavoro-sulla-base.md) | Che cosa rifare sulle quattro Note |
| [Funzioni della tesi](piano/06-funzioni-della-tesi.md) | Decisione, spiegazione, tracciabilità: come restano |
| [Catena dei documenti](piano/07-catena-dei-documenti.md) | Grafo dei documenti, agente con browser, sorveglianza |
| [Documenti del paziente](piano/08-documenti-del-paziente.md) | Lettura e oscuramento nel browser del medico |
| [Responsabilita](piano/09-responsabilita.md) | Che cosa copre un'avvertenza, forme di pubblicazione, come pubblicare |
| [Costi](piano/10-costi.md) | Costo per medico e costi fissi |
| [Architettura](piano/11-architettura.md) | Modelli alla costruzione, motore nel browser, pacchetti firmati |
| [Interfaccia](piano/12-interfaccia.md) | Dal dimostratore allo strumento da ambulatorio |
| [Tutte le note](piano/13-tutte-le-note.md) | Ordine di estensione, strati del contesto, che cosa si può garantire |
| [Roadmap](piano/14-roadmap.md) | Fasi, criteri di uscita, rischi |
| [Decisioni](piano/15-decisioni.md) | Decise e aperte |
| [Fonti](piano/16-fonti.md) | Fonti e ciò che non è stato verificato |
| [Tracciabilità](piano/17-tracciabilita.md) | Catena del perché, verbale di valutazione, tre piani di osservabilità |
| [Dove gira il servizio](piano/18-infrastruttura.md) | VPS in Italia, server di casa come guardiano, attestato di freschezza |
| [Web app e verifica](piano/19-web-app-e-verifica.md) | Che cosa esiste oggi, i sette strati di verifica, che cosa hanno trovato i controlli |

## Le altre parti

| Percorso | Contenuto |
|---|---|
| [note/](note/README.md) | Una scheda di lettura per ciascuna delle 30 Note in vigore: farmaci, indicazioni, soglie, chi prescrive, rimandi, punti ambigui |
| [registro-ambiguita.md](registro-ambiguita.md) | Le 245 annotazioni di ambiguità, pronte per essere decise e firmate da un revisore clinico |
| [perimetro-non-dispositivo-medico.md](perimetro-non-dispositivo-medico.md) | Destinazione d'uso, dieci regole verificabili, funzioni della tesi una per una, punti da far confermare a un avvocato |
| [mappa-del-contesto.md](mappa-del-contesto.md) | Classi, regime di fornitura, piani terapeutici, registri, legge 648/96, liste di trasparenza, regole regionali, norme: fonte e stato di ciascuno |
| [aggiornamento-continuo.md](aggiornamento-continuo.md) | Fonti sorvegliate, segnali di cambiamento, che cosa succede quando una fonte cambia, primo controllo eseguito |
| [ingestione-e-database.md](ingestione-e-database.md) | Perché PostgreSQL, che cosa contiene, regole che fa rispettare, come lavora l'ingestion, prove eseguite, ciò che manca |
| [tracciabilita-e-osservabilita.md](tracciabilita-e-osservabilita.md) | I sette anelli dalla fonte al verbale, identificatori, verbale rieseguibile, registro dei modelli, due chiavi, sigillo giornaliero, errata, indicatori e allarmi, prove di accettazione |
| [infrastruttura.md](infrastruttura.md) | VPS in Italia come produzione, rilascio con etichetta firmata, server di casa come guardiano, riservatezza, copie, undici passi; in coda la variante «tutto in casa» |
| [analisi-approfondita.md](analisi-approfondita.md) | Che cosa è stato costruito, i sette strati di verifica, i risultati, gli errori trovati nei testi ufficiali e nel nostro lavoro, che cosa non è verificato |
| [`../sito/`](../sito/README.md) | La web app: consultazione di tutte le Note, verifica guidata su quattro, due motori, regole, controlli, registro dell'arbitrato |
| [revisione-del-progetto.md](revisione-del-progetto.md) | Le cinque domande del medico, che cosa la tesi ha impostato bene, dove non basta, diciotto punti nuovi, assunzioni da verificare, indicatori, ordine di costruzione |
| [`../database/`](../database/README.md) | Schema PostgreSQL, primo carico del corpus, prove delle regole |
| [`../ingestione/`](../ingestione/README.md) | Il processo di ingestion e gli adattatori per tipo di fonte |
| [DIARIO.md](DIARIO.md) | Diario di lavoro: fatto, emerso, deciso, prossimi passi |
| [strumenti/](strumenti/genera_documentazione.py) | Programma che rigenera capitoli, schede e registro da `piano/piano.html` e dalle schede strutturate |
| [`../corpus_ufficiale/`](../corpus_ufficiale/README.md) | I documenti ufficiali: pagine e documenti delle Note, atti in Gazzetta, norme, pagine AIFA collegate, con indici, impronte e programmi di scarico |

## Decisioni già prese

- Restano tutte le funzioni della tesi.
- Prima la base perfetta sulle quattro Note, poi tutte le altre.
- Documenti del paziente letti e oscurati solo in locale.
- Dosi e sicurezza calcolate sul paziente fuori dalla versione pubblica: il sito non deve essere un dispositivo medico.
- Il sito lo pubblica l'autore; la consultazione può uscire per prima.
- Le fonti devono essere sempre le più aggiornate, con controllo automatico dei cambiamenti.
- Il repository tiene traccia di tutto il lavoro.
- L'aggiornamento è un'ingestion automatica con un database PostgreSQL proprio, senza compiti pianificati su servizi esterni.
- Sito, database e ingestion girano su un VPS in un centro dati italiano; il server di casa fa da guardiano esterno e tiene la seconda copia di sicurezza (deciso il 17 dicembre 2026; il 16 dicembre la scelta era il server di casa).
- La logica deve essere verificata e corretta: nessuna regola va in linea senza i controlli automatici superati e senza la firma di un clinico.
- Ogni risposta deve essere tracciabile fino alla fonte e il sistema osservabile.

## Avvertenze

- Le schede delle Note e il registro delle ambiguità sono una prima lettura fatta da modelli linguistici, non una revisione clinica. Non vanno usati per decidere una prescrizione.
- Le parti di diritto sono un inquadramento, non un parere legale.
- Il piano è scritto rivolgendosi all'autore della tesi, in seconda persona.
