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

## 16–17 dicembre 2026 · Web app, logica verificata in sette strati, VPS

**Richiesta.** Un'analisi più approfondita del progetto; migliorarlo; una web app semplice e intuitiva per i medici, basata sulla tesi ma su tutto l'argomento Note AIFA. «Piuttosto del mio server comprerei forse un VPS su Aruba.» Poi, a lavoro in corso: la logica deve essere verificata e corretta al 100%, perché il settore è medico e l'avvertenza non basta alla qualità del prodotto; per ogni aspetto pensare a che cosa farebbe il massimo esperto. Il lavoro è stato fermato una volta su richiesta dell'autore (salvataggio intermedio `3e69c9e`) e ripreso il giorno dopo.

**Costruito**

- `sito/motore/`: motore a tre valori in due scritture indipendenti (`motore.js` per il browser, `riferimento.py` di controllo) e `SPECIFICA.md`, scritta prima del codice. Tredici righe di precedenza fra gli esiti.
- `sito/prove/verifica.py`: tre comandi. `motore` prova i due motori uno contro l'altro. `pacchetto` controlla un pacchetto di regole: fonte (impronta sul manifesto e sul file), citazioni alla lettera, tutti i casi ai valori di confine, uguaglianza dei due motori. `confronta` mette a confronto due formalizzazioni e distingue differenze di sostanza e di forma.
- `sito/regole/`: pacchetti delle Note 97, 66, N01 e 13, tutti in stato di bozza. `sito/regole/verifica/`: per ogni Nota lo scheletro, la seconda formalizzazione, i rapporti dei lettori, e [`ARBITRATO.md`](../sito/regole/verifica/ARBITRATO.md).
- `sito/`: web app statica (`costruisci.py`, `sorgente/`, `servi.py`, `servizio/intestazioni.json`). Consultazione di 41 Note, ricerca su 205 principi attivi, verifica guidata su quattro Note, verbale rieseguibile, pagina di verifica del verbale.
- `corpus_ufficiale/strumenti/ripara_legature.py` e `lettura_ottica.py`, con i testi riparati e letti.
- Documenti: [`analisi-approfondita.md`](analisi-approfondita.md), [`infrastruttura.md`](infrastruttura.md) riscritto intorno al VPS, [`../sito/README.md`](../sito/README.md), piano alla revisione 11 con la nuova sezione «Web app e verifica».

**Tre meccanismi nati dai casi reali**

- **Farmaco sospeso.** Un pacchetto può dire, per un singolo farmaco, «nessun esito» con motivo e citazione, anche a partire da una data. Senza data d'oggi valida il farmaco è sospeso: si chiude, non si apre.
- **Cancello di pubblicazione.** Nel sito pubblico una regola compare solo se è firmata, se la firma in `sito/revisioni.json` corrisponde all'impronta del file e se `verifica.py pacchetto` passa al momento della costruzione.
- **Intestazioni di sicurezza.** La pagina non può contattare altri siti: è la garanzia tecnica che i dati inseriti non lascino il dispositivo.

**Controlli eseguiti il 17 dicembre, tutti da capo**

| Controllo | Risultato |
|---|---|
| `verifica.py motore` | superato |
| `verifica.py pacchetto`, Nota 97 | superato: 91.884 casi sui due motori, 0 diversi; 35 citazioni |
| Nota 66 | superato: 6.854 casi; 34 citazioni |
| Nota N01 | superato: 158.399 casi; 64 citazioni |
| Nota 13 | superato: 558.316 casi; 67 citazioni |
| `confronta`, Note 97 e 66 contro la seconda lettura | coincidono nella sostanza |
| `confronta`, Note N01 e 13 contro la seconda lettura arbitrata | coincidono nella sostanza |
| Costruzione pubblica | 30 Note in vigore, 11 abolite, 0 pacchetti di regole: la verifica guidata è spenta, come deve essere senza firme |
| Costruzione di anteprima | 4 pacchetti, 205 principi attivi, 200 voci delle schede ritrovate su 200 nel testo ufficiale |
| Browser, con le intestazioni di produzione | nessun errore; nessun sito contattato oltre al proprio; esiti corretti alle soglie; numero scritto male rifiutato; verbale rieseguito con lo stesso esito; verbale manomesso riconosciuto; nessuno sbordo a 390 punti di larghezza |
| Browser, cambio di data | PUFA-N3: rimborsabile con avviso alle 23:30 del 31 dicembre, nessun esito alle 00:30 del 1° gennaio, ora italiana |

**Scoperte sui testi ufficiali**

- Nota 97, punto C: frase monca nell'originale («dovrà essere:» senza participio). La versione precedente diceva «iniziata», con le stesse soglie.
- Nota 97: il PDF ha le legature tipografiche dichiarate male; il testo estratto va riparato.
- Nota 66: la pagina AIFA elenca 26 principi attivi, l'atto in Gazzetta del 2018 ne elenca 21. Per i cinque contesi nessun esito.
- Nota 13: comunicato AIFA sugli omega-3 fuori dalla rimborsabilità dal 1° gennaio 2027; manca l'atto in Gazzetta.

**Decisioni dell'arbitrato** (dettaglio e frasi ufficiali in `ARBITRATO.md`)

- N01, eradicazione di Helicobacter pylori: la durata di 10-14 giorni è un adempimento, non una condizione. Tenuta la prima lettura.
- Nota 13: il target del colesterolo LDL vale per tutte le categorie di rischio; i fibrati non sono ammessi nel rischio basso. Adottata la seconda lettura, pacchetto corretto.
- Nota 13: per l'ezetimibe in associazione vale la sola frase di pagina 6. Tenuta la prima lettura.
- Nota 97: condizione sulla protesi valvolare meccanica aggiunta dopo il confronto. Nessuno dei due lettori l'aveva.

**Errori nostri fermati dai controlli.** Sette: sono elencati in `analisi-approfondita.md`. Uno era nel verificatore stesso.

**Infrastruttura.** Raccomandato un VPS in un datacenter italiano come macchina di produzione, con rilascio per prelievo di un'etichetta firmata e il server di casa come guardiano esterno. **L'autore ha confermato il VPS il 17 dicembre.** I prezzi non sono stati verificati sul listino; nulla è stato comprato.

**Non verificato, non fatto**

- Correttezza clinica: nessun clinico ha rivisto nulla. Tutte le regole sono bozze. Le due letture e l'arbitrato sono stati fatti con un assistente AI.
- Parere legale. Prova con medici.
- La configurazione del server web di produzione non è stata provata: le intestazioni sono state provate con `sito/servi.py`.
- Attestato di freschezza firmato e guardiano: progettati, non costruiti.
- Lettura e oscuramento dei documenti del paziente, spiegazioni generate, legame confezione-Nota: non sono nella web app.
- Il rapporto del primo lettore della Nota 13 non esiste (lavoro interrotto prima della consegna).
- Nulla è in linea. Nulla è stato eseguito su alcun server.

## Prossimi passi

1. **Trovare il revisore clinico.** È il passo che sblocca tutto: senza firma nessun esito va in linea. Cominciare dai cinque punti della tabella in fondo ad `ARBITRATO.md`.
2. **Omega-3, Nota 13**: leggere l'atto in Gazzetta appena esce e sostituirlo al comunicato come fonte, prima del 1° gennaio 2027.
3. **Nota 66**: procurarsi l'atto del 2018 completo di articoli, o chiedere ad AIFA quale elenco vale.
4. Decidere: il dominio; durata dell'attestato di freschezza (proposta: 72 ore); dove sta la chiave di firma.
5. Comprare il VPS (2 processori virtuali, 4 GB di memoria, 40 GB di disco, datacenter in Italia) e firmare con il fornitore il contratto di responsabile del trattamento. Poi eseguire gli undici passi di [infrastruttura.md](infrastruttura.md), a partire dalle copie di sicurezza.
6. Pubblicare la sola consultazione (nessun esito sul caso), con nome proprio e la dichiarazione che il sito è indipendente da AIFA.
7. Prova con cinque–otto medici di base sulla web app di anteprima.
8. Estendere la verifica guidata alle altre 26 Note, una alla volta, con lo stesso metodo: scheletro, due letture, confronto, arbitrato, firma.
9. Costruire attestato di freschezza e guardiano.
10. Estendere lo schema del database con le tabelle della catena del perché e scrivere gli esecutori dei lavori in coda.
11. Ottenere schede tecniche e dati per confezione da un canale ammesso da AIFA; scaricare a mano i quattro regolamenti europei.
12. Cercare in Gazzetta gli atti del 2026 delle Note 31, 51 e 85 e gli atti delle nove Note pubblicate solo come pagina web.
13. Chiedere il parere scritto sulla qualifica dell'esito di rimborsabilità, sugli adempimenti nell'esito e sul calcolo dei punteggi clinici.
