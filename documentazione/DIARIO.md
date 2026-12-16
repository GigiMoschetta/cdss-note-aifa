# Diario di lavoro

Registro di ciò che è stato fatto, trovato e deciso, in ordine di tempo. Ogni voce rimanda ai file che ne sono il risultato. Si aggiorna a ogni sessione di lavoro, insieme ai commit: il repository è il posto dove si tiene traccia di tutto.

## Come si usa

- Una voce per giornata o per blocco di lavoro, la più recente in fondo.
- Ogni voce dice: che cosa è stato fatto, che cosa è emerso, che cosa è stato deciso, che cosa resta aperto.
- Le decisioni dell'autore sono riportate con le sue parole quando contano.
- «Prossimi passi» in fondo è sempre aggiornato all'ultima voce.

## 15 dicembre 2026 · Studio del prototipo e primo piano

**Fatto**

- Letto l'intero progetto di tesi: motore a regole, 44 regole su quattro Note, 1.025 test, 122 casi di prova, generazione delle spiegazioni, dimostratore.
- Eseguito il motore su 3.552 casi limite e confrontato ogni regola con il suo PDF.
- Confrontati i quattro PDF del progetto con quelli pubblicati quel giorno da AIFA.
- Scritto il piano, pubblicato come pagina e poi portato qui in [piano/](piano/00-sintesi.md).

**Emerso**

- Il motore dà esiti sbagliati in entrambe le direzioni su tutte e quattro le Note, e i casi di prova contengono gli stessi errori. Dettaglio in [piano/03-difetti-della-base.md](piano/03-difetti-della-base.md).
- La Nota 1 è abolita e sostituita dalla N01. La Nota 97 ha un nuovo testo dal 9 luglio 2026. La Nota 13 del progetto coincide con quella ufficiale.

**Deciso dall'autore**

- Tenere tutte le funzioni della tesi.
- Prima la base perfetta sulle quattro Note, poi tutte.
- Documenti del paziente letti e oscurati solo in locale.
- «Dosi fuori dal pubblico»: dosi e sicurezza calcolate sul paziente non vanno nella versione pubblica.

## 16 dicembre 2026, mattina · Corpus completo delle Note

**Fatto**

- Scaricate le 41 pagine delle Note e i 133 documenti collegati, con impronta di ogni file: [`corpus_ufficiale/`](../corpus_ufficiale/README.md).
- Costruiti manifesto, grafo dei rimandi e inventario.
- Compilata una scheda di lettura per ciascuna delle 30 Note in vigore: [note/](note/README.md).

**Emerso**

- 245 punti in cui i testi ufficiali sono ambigui o si contraddicono: [registro-ambiguita.md](registro-ambiguita.md).
- Nove Note esistono solo come pagina web. In dodici la risposta dipende dalla Regione. L'elenco di classe A non riporta la Nota.
- Dettaglio in [piano/02-corpus-completo.md](piano/02-corpus-completo.md).

**Deciso dall'autore**

- Il sito lo pubblica lui: «per essere utile dev'essere utilizzato ed online».
- Salvare schede, indici e programmi nel repository.

## 16 dicembre 2026, pomeriggio · Documentazione e contesto nel repository

**Richiesta dell'autore**: mettere nel repository tutta la documentazione di ciò che serve per coprire il tema e ciò che gli gira intorno; il sito non deve essere un dispositivo medico.

**Fatto**

- Copiati nel repository tutti i documenti ufficiali, con attribuzione: [`corpus_ufficiale/FONTI-E-LICENZE.md`](../corpus_ufficiale/FONTI-E-LICENZE.md).
- Esteso il corpus: 75 atti dalla Gazzetta Ufficiale, 21 norme da Normattiva, 22 pagine AIFA sul contesto con 121 documenti.
- Scritti [perimetro-non-dispositivo-medico.md](perimetro-non-dispositivo-medico.md) e [mappa-del-contesto.md](mappa-del-contesto.md).
- Portato il piano in capitoli e aggiunto il rimando dal README principale.

**Emerso**

- Un comunicato AIFA del 2 dicembre 2026 annuncia l'uscita dalla rimborsabilità degli omega-3 dal 1° gennaio: tocca la Nota 13.
- Nel sito pubblico non si può usare il nome «CDSS» né parlare di supporto alla decisione clinica.
- Il calcolo dei punteggi clinici a partire dai dati del paziente è un punto da far valutare a un consulente.

## 16 dicembre 2026, sera · Fonti aggiuntive e aggiornamento continuo

**Richieste dell'autore**

- Aggiungere la banca dati dei farmaci di AIFA ed EUR-Lex.
- «Il sistema dovrà contenere sempre tutte le fonti più aggiornate»: documenti e norme cambiano e il sistema deve seguirli.
- «Usa la repo github per tenere traccia di tutto il lavoro».

**Fatto**

- Aggiunti all'ambiente di lavoro i tre indirizzi richiesti. I due siti però rifiutano lo scarico automatico: la banca dati dei farmaci chiude la connessione, EUR-Lex chiede un controllo riservato ai browser. Non sono stati aggirati. Vie alternative in [mappa-del-contesto.md](mappa-del-contesto.md).
- Scritto ed eseguito il controllo delle fonti: [`corpus_ufficiale/strumenti/verifica_aggiornamenti.py`](../corpus_ufficiale/strumenti/verifica_aggiornamenti.py). Risultati in [`corpus_ufficiale/aggiornamenti/`](../corpus_ufficiale/aggiornamenti/).
- Scritto [aggiornamento-continuo.md](aggiornamento-continuo.md): che cosa si sorveglia, con quale segnale, e che cosa succede quando una fonte cambia.
- Aperto questo diario; messi nel repository la pagina sorgente del piano e il programma che ne rigenera i capitoli.

**Emerso**

- Primo controllo: 615 fonti verificate, nessun cambiamento su pagine, documenti e norme.
- Trovati in Gazzetta otto atti del 2026 sulle Note, fra cui quelli vigenti delle Note 39, 74, 97 e 99 e le abrogazioni delle Note 11 e 84. I testi sono ora in `corpus_ufficiale/gu_atti/` (82 atti in tutto).
- Non trovati con la regola sul titolo gli atti del 2026 delle Note 31, 51 e 85: da cercare a mano.
- Il riquadro delle notizie nelle pagine AIFA causava un falso allarme su ogni pagina: corretto.

## 16 dicembre 2026, notte · Ingestion automatica e database PostgreSQL

**Richiesta dell'autore**: «il controllo non deve essere attraverso delle routine pianificate qui su cloud, ma un'ingestion automatica, penso che dovremmo farci il nostro db, proporrei Postgres».

**Fatto**

- Scritto lo schema del database: [`database/schema.sql`](../database/schema.sql), 19 tabelle, 3 viste, 6 funzioni. Nessuna tabella per dati di pazienti.
- Scritto il primo carico: [`database/importa_corpus.py`](../database/importa_corpus.py) porta nel database la copia in `corpus_ufficiale/`.
- Scritta l'ingestion: [`ingestione/ingestione.py`](../ingestione/ingestione.py) e [`ingestione/adattatori.py`](../ingestione/adattatori.py), con sette adattatori (elenco e pagine AIFA, documenti, archivio, sommari e atti della Gazzetta, Normattiva).
- Scritte quattordici prove delle regole: [`database/prova_regole.sql`](../database/prova_regole.sql).
- Scritto [ingestione-e-database.md](ingestione-e-database.md); aggiornati [aggiornamento-continuo.md](aggiornamento-continuo.md) e il piano (revisione 9).

**Provato**, su un PostgreSQL 16 temporaneo:

- Corpus caricato: 514 fonti, 493 versioni, 2.221 blocchi di testo, 41 Note, 766 rimandi, 245 voci del registro. Database di 32 MB.
- Quattordici prove su quattordici superate.
- Due passate sulle fonti reali. Prima: 105 fonti, 85 invariate, 19 nuove, 1 falso cambiamento. Seconda, dopo la correzione: 64 pagine AIFA invariate su 64, e un atto della Gazzetta reso sconosciuto apposta ritrovato, collegato alla Nota 97 e scaricato con la stessa impronta della copia.

**Emerso**

- Altri due falsi allarmi nelle pagine AIFA: il riquadro con i post di Instagram e gli elenchi di notizie che il sito riordina a ogni richiesta. L'impronta di una pagina ora considera solo i suoi contenuti propri.
- La ricerca a testo intero trova poco nella Nota 97 perché parte del PDF è immagine: la lettura ottica è un lavoro in coda che nessuno esegue ancora.

**Deciso dall'autore**

- Niente compiti pianificati su servizi esterni: ingestion automatica con database PostgreSQL proprio.

**Non fatto**

- Database e ingestion non sono in esercizio: va deciso dove farli girare.
- Nessuno esegue ancora i lavori in coda (analisi dei cambiamenti, lettura ottica, estrazione dei rimandi, ricostruzione del sito). Manca l'interfaccia di revisione.

## Prossimi passi

1. Decidere dove far girare database e ingestion (un PostgreSQL, un processo sempre acceso, uno spazio per i file) e metterli in esercizio.
2. Scrivere gli esecutori dei lavori in coda, a partire dalla ricostruzione del sito di consultazione dal database e dalla lettura ottica.
3. Ottenere schede tecniche e dati per confezione da un canale ammesso da AIFA (dati aperti o richiesta diretta); scaricare a mano i quattro regolamenti europei.
4. Cercare in Gazzetta gli atti del 2026 delle Note 31, 51 e 85 e gli atti delle nove Note pubblicate solo come pagina web.
5. Riallineare la Nota 13 dopo l'uscita degli omega-3 dalla rimborsabilità dal 1° gennaio.
6. Individuare il revisore clinico e avviare la decisione delle 245 voci del registro delle ambiguità, a partire dalle quattro Note del prototipo.
7. Chiedere il parere scritto sulla qualifica dell'esito di rimborsabilità e sul calcolo dei punteggi clinici.
8. Scegliere nome e forma di pubblicazione del sito di consultazione.
