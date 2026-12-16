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

## 16 dicembre 2026 · Tracciabilità, server di casa e revisione del progetto

**Richiesta dell'autore**: usare il server di casa, descritto nel suo repository privato; per ora solo lettura e progetto, senza eseguire nulla. Verificare a fondo l'impostazione rispetto alla tesi e all'obiettivo (verificare la rimborsabilità per un paziente e aiutare il medico). Rendere tutto osservabile e tracciabile: per ogni domanda e risposta si deve poter capire il perché.

**Fatto**

- Letta la descrizione del server di casa, in sola lettura. Nulla è stato eseguito o installato sul server; nel repository privato non è stato scritto nulla. I dettagli della rete di casa non sono riportati qui, perché questo repository è pubblico.
- Riletti motore, modelli dei risultati e orchestratore della tesi per ciò che riguarda traccia e spiegazione.
- Scritto [tracciabilita-e-osservabilita.md](tracciabilita-e-osservabilita.md): catena di sette anelli dalla fonte al verbale, identificatori, verbale di valutazione rieseguibile, registro delle chiamate ai modelli, due chiavi, sigillo giornaliero, errata, tre piani di osservabilità, prove di accettazione.
- Scritto [infrastruttura.md](infrastruttura.md): fabbrica in casa e vetrina fuori, attestato di freschezza, risorse, sicurezza, copie di sicurezza, undici passi ciascuno con la sua verifica.
- Scritto [revisione-del-progetto.md](revisione-del-progetto.md): le cinque domande del medico, che cosa resta della tesi, dove non basta, diciotto punti nuovi, assunzioni non verificate, indicatori, ordine di costruzione.
- Piano portato alla revisione 10, con due capitoli nuovi: [17-tracciabilita](piano/17-tracciabilita.md) e [18-infrastruttura](piano/18-infrastruttura.md).

**Emerso**

- La tesi rispondeva a una sola delle cinque domande del medico (il paziente rientra in un'indicazione?). Mancavano la Nota per confezione, gli adempimenti, la durata con le norme transitorie, la validità a oggi.
- Tre esiti non bastano: «fuori dalla Nota», «non coperto» e «ingresso non valido» oggi finiscono in «non rimborsabile» o «non determinabile».
- La tesi aveva già i semi della tracciabilità (traccia delle regole, dati usati, ancora normativa, distinzione fra dati del paziente e dichiarazioni del medico). Mancavano identificatori stabili, versioni, conservazione e la possibilità di rieseguire.
- Il server di casa non è raggiungibile da internet: non può ospitare il sito, ed è un vantaggio per la sicurezza. Serve però una regola per quando si ferma: l'attestato di freschezza.
- Le copie di sicurezza fuori casa non sono ancora attive sul server: sono un prerequisito.
- Il server usa una versione di PostgreSQL più recente di quella su cui lo schema è stato provato.

**Deciso dall'autore**

- Database e ingestion girano sul server di casa.
- Tracciabilità e osservabilità sono un requisito del progetto.

**Non fatto**

- Nessuna installazione, nessuna prova sul server. Nessuna riga di codice nuovo: solo documenti di progetto.
- Le assunzioni elencate in [revisione-del-progetto.md](revisione-del-progetto.md) restano da verificare.

## 16 dicembre 2026 · Web app, motore verificato e doppia formalizzazione (lavoro interrotto, da riprendere)

**Richiesta.** Un'analisi più approfondita, una web app semplice per i medici su tutte le Note, logica verificata «al 100%», e la valutazione di un VPS Aruba al posto del server di casa. Il lavoro è stato fermato a metà su richiesta dell'autore: questo è lo stato esatto.

**Fatto e verificato**

- `sito/motore/`: motore di valutazione a tre valori in due scritture indipendenti (`motore.js` per il browser, `riferimento.py` di controllo) e `SPECIFICA.md`. `python3 sito/prove/verifica.py motore`: superato (tabelle di verità, 1.500 espressioni generate su 18.000 casi senza differenze fra i due motori, confini numerici, impronte uguali).
- `sito/prove/verifica.py`: per ogni pacchetto di regole controlla fonte (impronta sul manifesto e sul file), citazioni alla lettera, tutti i casi ai valori di confine, uguaglianza dei due motori. `confronta` mette a confronto due formalizzazioni indipendenti e distingue differenze di sostanza e di sola forma.
- `sito/regole/nota-97.json`: verifica superata (91.854 casi, 35 citazioni). Doppia formalizzazione: nessuna differenza di sostanza. Dall'arbitrato è nata una condizione in più: un NAO/DOAC a un paziente con protesi valvolare cardiaca meccanica dà «non rimborsabile» (punto D della Nota).
- `sito/regole/nota-66.json`: doppia formalizzazione senza differenze di sostanza.
- `sito/regole/nota-n01.json`: prima formalizzazione, verifica superata (158.399 casi, 64 citazioni). La seconda formalizzazione era in corso ed è stata fermata.
- `sito/`: web app statica (`costruisci.py`, `sorgente/`, `servi.py`). Provata nel browser con le intestazioni di sicurezza di produzione: nessun errore, nessun contatto con altri siti, esiti corretti alle soglie, verbale rieseguibile, manomissione del verbale rilevata. Nel sito pubblico entra solo ciò che è firmato per la sua impronta in `sito/revisioni.json`; le bozze si vedono solo con `--anteprima`.
- `corpus_ufficiale/strumenti/ripara_legature.py` e `text_riparato/`: il PDF della Nota 97 ha le legature tipografiche dichiarate male; il testo è stato riparato. `lettura_ottica.py` e `text_ocr/`: lettura ottica dell'atto del 2018 della Nota 66, che è di sole immagini.

**Scoperte sui testi ufficiali**

- Nota 97, punto C: la frase è monca anche nell'originale («dovrà essere:» senza participio). La versione precedente diceva «dovrà essere INIZIATA», con le stesse soglie. Resta da decidere se la soglia del punteggio è condizione di rimborsabilità o solo obbligo di trattare.
- Nota 66: la pagina AIFA elenca 26 principi attivi in monoterapia, l'atto in Gazzetta del 2018 ne elenca 21. Mancano acemetacina, acido mefenamico, fentiazac, furprofene, sulindac. Per questi cinque il motore non dà alcun esito («farmaco sospeso»), finché una persona non decide.

**Lasciato a metà: da sistemare alla ripresa**

1. `verifica.py pacchetto sito/regole/nota-66.json` **non passa** dopo l'ultima modifica (farmaci sospesi): il verificatore conta come errori i casi di prova dei farmaci sospesi. È un difetto del verificatore appena modificato, non ancora corretto.
2. `sito/regole/nota-13.json`: scritto da una formalizzazione interrotta. **Non verificato, da considerare incompleto.**
3. Seconda formalizzazione di N01 e di 13: da rifare.
4. `sito/sorgente/app.js` non mostra ancora il motivo quando un farmaco è sospeso.
5. Non scritti: `sito/README.md`, `documentazione/analisi-approfondita.md`, la variante VPS Aruba in `infrastruttura.md`, la revisione 11 del piano.
6. La web app non è stata pubblicata da nessuna parte.

**Non verificato.** Correttezza clinica: nessun clinico ha rivisto le regole, che restano bozze. Nulla è stato eseguito su alcun server.

## Prossimi passi

1. Decidere i cinque punti aperti di [infrastruttura.md](infrastruttura.md): durata dell'attestato di freschezza, servizio per le pagine statiche e dominio, custodia della chiave di pubblicazione, collegamento delle schede video alla coda, avviso a chi altro amministra il server.
2. Quando l'autore dà il via: eseguire gli undici passi di [infrastruttura.md](infrastruttura.md), a partire dalle copie di sicurezza e dalla prova dello schema sulla versione di PostgreSQL del server.
3. Estendere lo schema con le tabelle della catena del perché (frasi, regole, legami regola-frase, approvazioni, chiamate ai modelli, spiegazioni, sigilli, errata) e scriverne le prove.
4. Scrivere gli esecutori dei lavori in coda, a partire dalla ricostruzione del sito di consultazione dal database, dalla pagina di stato e dalla lettura ottica.
5. Scrivere la specifica del formato delle regole (indicazioni, adempimenti, norme transitorie, sette esiti) e i vettori di conformità per i due motori.
6. Ottenere schede tecniche e dati per confezione da un canale ammesso da AIFA (dati aperti o richiesta diretta); scaricare a mano i quattro regolamenti europei.
7. Cercare in Gazzetta gli atti del 2026 delle Note 31, 51 e 85 e gli atti delle nove Note pubblicate solo come pagina web.
8. Riallineare la Nota 13 dopo l'uscita degli omega-3 dalla rimborsabilità dal 1° gennaio.
9. Individuare il revisore clinico e avviare la decisione delle 245 voci del registro delle ambiguità, a partire dalle quattro Note del prototipo.
10. Chiedere il parere scritto sulla qualifica dell'esito di rimborsabilità, sugli adempimenti nell'esito e sul calcolo dei punteggi clinici.
11. Scegliere nome e forma di pubblicazione del sito di consultazione.
