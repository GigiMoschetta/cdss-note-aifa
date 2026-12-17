# Roadmap

Durate stimate per una persona che sviluppa a tempo quasi pieno con un revisore clinico qualche ora a settimana. Ogni fase ha un criterio di uscita: finché non è raggiunto non si passa oltre.

> **Ordine di costruzione, aggiornato il 17 dicembre.** Le fasi sotto restano; dentro di esse si procede così: (A) database e ingestion in esercizio sulla macchina scelta (VPS raccomandato), con copie di sicurezza e avvisi; (B) sito di consultazione costruito dal database, con pagina di stato e attestato di freschezza; (C) catena del perché sulle quattro Note, con regole riscritte e interpretazioni firmate; (D) i due motori, il verbale e la pagina di verifica, già costruiti e provati sulle quattro Note; (E) spiegazioni generate e verificate; (F) prova chiusa con medici, parere legale, forma di pubblicazione; (G) le altre Note, una alla volta. I passi A e B non dipendono né dal revisore clinico né dal parere legale. Il dettaglio è in `documentazione/revisione-del-progetto.md`.

## Fase 0 · Decisioni e fonti

*2–3 settimane*

- Avvocato e consulente regolatorio: configurazione del soggetto che pubblica, conferma scritta che la verifica della rimborsabilità sul caso non è un dispositivo medico, condizioni d'uso e avvertenze, valutazione d'impatto sui dati.
- Un medico o farmacista che accetta il ruolo di revisore clinico.
- Fonti delle quattro Note congelate dagli atti ufficiali, Gazzetta compresa.
- Specifica del nuovo modello delle regole, scritta provando a esprimere a mano N01, 13 e 97.

**Uscita:** configurazione di responsabilità scelta per iscritto; revisore individuato; modello capace di esprimere le tre Note senza eccezioni nel codice.

## Subito · Sito di consultazione in linea

*3–5 settimane, in parallelo alle fasi 0 e 1*

- Una pagina per ciascuna delle 30 Note, costruita dal corpus già scaricato: testo ufficiale collegato alla fonte, documenti con stato e impronta, data dell'ultima verifica. **\[costruito\]** Funziona in locale; non è in linea.
- Ricerca per farmaco e per Nota; storico delle modifiche; avvisi via email.
- Database e ingestion in esercizio: sorveglianza di pagine, documenti, Gazzetta e norme con il processo già scritto.
- Nome e grafica propri, condizioni d'uso, informativa sui dati, dichiarazione che non è un servizio di AIFA. Nessun esito sul caso.

**Uscita:** sito pubblico con tutte le Note in stato «solo consultazione»; una modifica reale di AIFA rilevata e pubblicata entro un giorno.

## Fase 1 · Base perfetta sulle quattro Note

*8–12 settimane*

- Motore v2: tre canali, indicazioni, validazione degli ingressi, intervalli senza buchi, proprietà di prudenza, vettori di conformità.
- Registro delle interpretazioni compilato e firmato.
- N01 nuova, 97 nuova, 13 completa, 66 corretta, con doppia formalizzazione. **\[fatto in bozza\]** Due motori, griglia dei confini, citazioni alla lettera e arbitrato sono superati; manca la firma clinica.
- Casi dei clinici, casi di confine generati, test di alterazione.
- Spiegazioni per firma generate e verificate.
- Pulizia del progetto e integrazione continua.

**Uscita:** i dieci controlli sono verdi e pubblicati in un rapporto per Nota.

## Fase 2 · Catena dei documenti

*4–6 settimane, in parte in parallelo alla fase 1*

- Grafo dei documenti per le quattro Note, costruito dall'agente e verificato dal programma.
- Sorveglianza quotidiana della chiusura; seconda via settimanale; rapporto d'impatto.
- Sospensione automatica dell'esito quando un nodo cambia.

**Uscita:** ogni rimando vincolante delle quattro Note è risolto o dichiarato non risolto; una modifica simulata di un documento a due passi dalla Nota viene rilevata e ricondotta alle regole toccate.

## Fase 3 · Interfaccia e documenti in locale

*6–8 settimane*

- Prototipo provato con medici, poi realizzazione: ricerca per farmaco, domande adattive, esito di rimborsabilità con il testo della Nota su dosi e avvertenze.
- Area documenti: lettura, oscuramento, conferma, con documenti sintetici e poi reali dentro lo studio universitario.
- Misura degli errori di lettura sui valori numerici prima di collegare l'area documenti all'esito.

**Uscita:** i medici della prova completano una verifica in meno di un minuto; zero richieste di rete dall'area documenti, verificato da terzi; tasso di errore sui valori letti misurato e accettato dal revisore.

## Fase 4 · Prova chiusa e prima pubblicazione

*4–6 settimane*

- Prova con 10–20 medici di base entro il progetto di ricerca.
- Accensione dell'esito di rimborsabilità sulle quattro Note nel sito già in linea, da parte della società costituita e assicurata.

**Uscita:** nessun esito contestato senza che la segnalazione sia chiusa; parere scritto sulla qualifica del modulo pubblicato.

## Fase 5 · Tutte le Note

*9–12 mesi, una Nota alla volta*

- Le altre 26 Note con lo stesso metodo, nei quattro gruppi descritti in «Tutte le Note». Ogni Nota si accende quando i suoi dieci controlli sono verdi.
- Registro delle interpretazioni per l'intero catalogo, a partire dalle 245 annotazioni delle schede.

**Uscita:** ogni Nota in vigore ha esito automatico e rapporto dei dieci controlli; un aggiornamento reale di AIFA è stato gestito dall'avviso alla pubblicazione entro i quindici giorni fra Gazzetta ed efficacia.

## Fase 6 · Tutto ciò che è collegato

*continua, dopo la fase 5*

- Elenchi dei farmaci per confezione e piani terapeutici (strati 3 e 4).
- Schede tecniche e norme generali sorvegliate; formalizzati i paragrafi richiamati (strati 5 e 6).
- Regole regionali, una regione alla volta, a partire da quella dello studio universitario.

**Uscita:** per ogni strato, elenco pubblico di cosa è coperto, cosa è solo collegato e cosa è fuori.

## In parallelo · Ambiente di ricerca per dosi e sicurezza

*dalla fase 1, senza scadenza*

- Dosi e sicurezza calcolate sul paziente, con i quattro stati espliciti, attive solo nella tesi e nello studio universitario con medici arruolati.
- Pacchetto pubblico costruito senza queste regole, con un controllo automatico che lo verifica a ogni rilascio.
- Valutazione con clinici indipendenti: serve alla ricerca e resta pronta se un giorno qualcuno vorrà certificare.

**Uscita:** risultati pubblicabili sulla fedeltà alla Nota; nessuna regola di dose o sicurezza nel pacchetto pubblico.

## Rischi principali

| Rischio                                                                                 | Contromisura                                                                                                                                                                                                 |
|-----------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Una regola sbagliata arriva a un medico                                                 | Dieci controlli, doppia formalizzazione, firma clinica, segnalazione in un clic                                                                                                                              |
| Un cambiamento sfugge, anche in un documento collegato                                  | Sorveglianza dell'intera chiusura, due vie indipendenti, sospensione al primo segnale                                                                                                                        |
| Una dose mancante viene letta come dose piena                                           | Quattro stati espliciti, mai il silenzio; regole scadute non danno dosi                                                                                                                                      |
| Un valore letto male da un documento cambia l'esito                                     | Ritaglio accanto al valore, unità, intervalli, conferma obbligatoria                                                                                                                                         |
| Il VPS si ferma                                                                         | Il sito non risponde: nessun esito sbagliato, solo servizio assente. Il guardiano avvisa; ripristino da copia su un'altra macchina, provato prima di andare in linea                                         |
| L'ingestion si ferma e il sito resta in linea                                           | Attestato di freschezza con scadenza: oltre la durata stabilita il sito mostra solo la consultazione                                                                                                         |
| Qualcuno entra nel VPS                                                                  | La chiave che firma le regole non è sul VPS; il guardiano confronta da fuori i file serviti con quelli pubblicati e avvisa; nessun dato di pazienti da sottrarre. Limite: il guardiano rileva, non impedisce |
| Si perde il database                                                                    | Copie di sicurezza fuori casa, con prova di ripristino, prima della messa in esercizio; regole e documentazione sono comunque in git                                                                         |
| «Fuori dalla Nota» o «non coperto» vengono letti come «non rimborsabile»                | Sette esiti distinti, ciascuno con la sua dicitura                                                                                                                                                           |
| Nessun revisore clinico stabile                                                         | Prerequisito della fase 0                                                                                                                                                                                    |
| Pubblicazione a tuo nome senza società né assicurazione                                 | In linea solo la consultazione finché non ci sono; l'esito sul caso aspetta                                                                                                                                  |
| I testi ufficiali sono ambigui o si contraddicono                                       | Registro delle interpretazioni firmato e mostrato; dove la lettura resta incerta l'esito è «da valutare», non una scelta nascosta                                                                            |
| La verifica della rimborsabilità sul caso viene comunque considerata dispositivo medico | Parere scritto in fase 0; in caso negativo in pubblico resta la consultazione                                                                                                                                |
| «Rimborsabile» viene letto come «appropriato»                                           | Dicitura esplicita sull'esito e testo della Nota su dosi e cautele sempre accanto                                                                                                                            |
| AIFA abroga altre Note o pubblica un proprio strumento                                  | Prodotto costruito sulla prescrivibilità, con le Note come primo strato                                                                                                                                      |
| Il sito AIFA cambia struttura o blocca gli accessi automatici                           | Agente con browser come seconda via, Gazzetta come fonte alternativa, frequenza rispettosa                                                                                                                   |
