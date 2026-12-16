# Revisione del progetto: dalla tesi al servizio

Richiesta dell'autore, 16 dicembre 2026: verificare a fondo l'impostazione del progetto rispetto alla tesi, che cosa si può migliorare e tutto ciò che gira intorno all'obiettivo, cioè verificare la rimborsabilità per un paziente e aiutare il medico in questo compito.

Per questa revisione ho riletto il codice della tesi (motore, modelli dei risultati, orchestratore, schemi), il piano scritto finora e la descrizione del server di casa. Non ho eseguito nulla. Dove un'affermazione non è verificata, è scritto.

Documenti collegati: [tracciabilita-e-osservabilita.md](tracciabilita-e-osservabilita.md), [infrastruttura.md](infrastruttura.md), [piano](piano/00-sintesi.md).

## L'obiettivo, detto per intero

«Posso prescriverlo a carico del Servizio sanitario?» è una domanda sola per il medico, ma sono cinque per il sistema.

| # | Domanda | Da dove viene la risposta | Tesi | Piano fino a ieri |
|---|---|---|---|---|
| 1 | Questa confezione è soggetta a una Nota? A quale? | Elenchi AIFA per confezione | No: il farmaco non è confrontato con la Nota | Previsto, ma la fonte è bloccata |
| 2 | Il paziente rientra in un'indicazione rimborsata? | Riquadro prescrittivo della Nota e atto | Sì, su quattro Note, con errori | Sì: è il centro del piano |
| 3 | Chi può prescrivere, e con quali adempimenti? | Nota, piano terapeutico, scheda, registro | No | Presente nelle schede delle Note, **non nell'esito** |
| 4 | Per quanto vale, e quando va rivalutato? | Nota, piano terapeutico, norme transitorie dell'atto | No | Durate sì; **norme transitorie no** |
| 5 | Vale ancora oggi? Che cosa è cambiato? | Sorveglianza delle fonti | No | Sì: ingestion e database |

Un esito che risponde solo alla domanda 2 è incompleto proprio dove il medico di base ha più dubbi: «posso proseguire io una terapia avviata dallo specialista?», «serve il piano terapeutico?», «il piano rilasciato l'anno scorso vale ancora dopo la modifica della Nota?».

## Che cosa la tesi ha impostato bene

Resta tutto. Sono le scelte che rendono possibile un servizio tracciabile.

| Scelta della tesi | Perché regge |
|---|---|
| Logica a tre valori: vero, falso, non noto | Un dato mancante non diventa mai un sì o un no. È la proprietà di prudenza |
| Regole dichiarative, lette da file, con un albero di condizioni tipizzato | Una regola si può leggere, confrontare con il testo, rivedere e firmare senza leggere codice |
| Ancora normativa obbligatoria su ogni regola | Nessuna regola senza fonte |
| Decisione separata dalla spiegazione; il modello non decide | La parte che risponde al medico è deterministica e ripetibile |
| Traccia delle regole valutate, con dati usati e campi mancanti | È il seme del verbale di valutazione |
| Dati del paziente distinti dalle dichiarazioni del medico | È il seme dell'origine dei dati |
| Campi mancanti separati fra quelli che decidono il rimborso e gli altri | Permette di chiedere solo ciò che serve |
| Spiegazione che contraddice la decisione sostituita da un testo sicuro | Il controllo dopo la generazione resta, spostato alla costruzione |
| Rinvio da una Nota a un'altra | Serve per i farmaci regolati altrove |
| Valutazione con più metriche sulla parte neurale | Gli stessi indicatori misurano la versione nuova |

## Dove l'impostazione della tesi non basta

| Aspetto | Nella tesi | Nel servizio |
|---|---|---|
| **Modello della Nota** | Un elenco di regole per Nota, in cinque fasi fisse | Indicazioni alternative, ciascuna con farmaci, criteri, durata, prescrittore |
| **Che cosa nega il rimborso** | Anche controindicazioni e avvertenze del testo di accompagnamento | Solo il riquadro prescrittivo e l'atto. Il resto è un altro canale |
| **Farmaco** | Nome ricondotto al principio attivo | Confezione, con via di somministrazione e classe |
| **Dati in ingresso** | Nessun controllo su tipo, unità, plausibilità | Schema con unità e intervalli; un ingresso non valido è un errore, mai un esito |
| **Esiti** | Rimborsabile, non rimborsabile, non determinabile | Tassonomia completa (sotto) |
| **Tempo** | Sempre «adesso»; nessuna versione delle Note | Ogni regola ha un periodo di validità; si può valutare a una data |
| **Ambiguità del testo** | Risolte nei commenti del codice | Registro delle interpretazioni, firmato |
| **Prove** | Casi scritti da chi ha scritto le regole | Casi scritti da clinici, seconda formalizzazione indipendente, prove generate |
| **Spiegazione** | Generata a ogni richiesta, in linea | Generata e verificata una volta per combinazione di esiti |
| **Dove gira** | Server con modello linguistico e scheda video | Browser del medico; nessun dato inviato |
| **Tracciabilità** | Traccia nella risposta, non conservata | Catena di sette anelli, verbale rieseguibile |
| **Aggiornamento** | PDF copiati a mano una volta | Ingestion continua, sospensione automatica |

## Punti nuovi emersi in questa revisione

Non erano nel piano, o lo erano solo in parte. Ognuno è una proposta, da confermare.

### Sull'esito

**1. Un quarto canale: gli adempimenti.** Accanto a rimborsabilità, sicurezza e dose: chi può prescrivere, se serve un piano terapeutico o una scheda, per quanto vale, quando rivalutare, che cosa indicare sulla ricetta. È informazione procedurale, non clinica, e sta nel testo della Nota: si può dare nella versione pubblica. L'esito diventa «rimborsabile per l'indicazione X, **se** prescritto da Y con il piano Z, valido fino a…».

**2. Norme transitorie.** Gli atti che modificano una Nota dicono spesso che cosa succede ai trattamenti in corso e ai piani già rilasciati. Sono regole con una data di fine, e vanno formalizzate come le altre. Senza, il sistema darebbe un esito sbagliato proprio nei mesi dopo ogni modifica.

**3. Tassonomia degli esiti.** Sette esiti, non tre:

| Esito | Significato |
|---|---|
| Rimborsabile per l'indicazione X | Criteri soddisfatti; seguono gli adempimenti |
| Non rimborsabile secondo la Nota | Un criterio del riquadro non è soddisfatto; quale, con la citazione |
| Non determinabile | Manca un dato che può cambiare l'esito; quale |
| Fuori dalla Nota | L'uso richiesto non è regolato da questa Nota; dove guardare |
| Nota sospesa | Una fonte è cambiata o non è verificata: nessun esito, solo consultazione |
| Non coperto | Il sistema non ha regole firmate per questa Nota o questa indicazione |
| Ingresso non valido | Un dato è fuori dai valori ammessi: errore, non esito |

Confondere «fuori dalla Nota» o «non coperto» con «non rimborsabile» è un errore che oggi il prototipo fa.

### Sul motore e sulle regole

**4. Due motori che si controllano.** Il motore in Python della tesi diventa il motore di riferimento: gira in casa, alla costruzione, ed è quello con cui si eseguono le prove. Il motore nel browser è una seconda scrittura indipendente. Gli stessi casi passano per entrambi a ogni modifica; un disaccordo blocca la pubblicazione. Due scritture diverse che danno lo stesso risultato su migliaia di casi sono una prova più forte di una sola.

**5. Controllo statico delle regole.** Prima ancora dei casi di prova: per ogni indicazione, un programma elenca tutti i confini delle soglie e verifica che ogni combinazione abbia un esito e uno solo, che non esistano regole irraggiungibili, che due regole non si contraddicano. Avrebbe trovato da solo i buchi sui decimali.

**6. Monotonia come proprietà dimostrata.** Aggiungere un dato non può trasformare un sì in un no o viceversa senza passare da «non determinabile». Era la garanzia dichiarata dalla tesi e ha cinque violazioni: diventa un controllo che blocca la pubblicazione.

**7. Origine dei dati.** I due livelli della tesi diventano quattro: scritto dal medico, letto da un documento e confermato, dichiarato dal medico su un termine di giudizio, dichiarato non noto. L'origine entra nel verbale.

### Sulla tracciabilità

**8. Il verbale di valutazione**, generato nel browser, che il medico conserva e che chiunque può rieseguire. Specifica in [tracciabilita-e-osservabilita.md](tracciabilita-e-osservabilita.md).

**9. Ogni uso di un modello è registrato**: modello, versione, prompt, ingressi, uscita, chi ha accettato. Chi genera e chi giudica non sono mai lo stesso modello.

**10. Errata e richiamo.** Una regola pubblicata e poi corretta resta in archivio, marcata; chi ha un verbale può verificare se era coinvolto.

**11. Sigillo giornaliero dei registri**, pubblicato nel repository: rende evidente un'alterazione successiva.

### Sull'infrastruttura

**12. Attestato di freschezza con scadenza.** Conseguenza diretta del server di casa: se il server si ferma, dopo una durata prefissata il browser smette di dare esiti. Senza, un fermo di casa lascerebbe in linea esiti non più verificati.

**13. Due chiavi.** Una per i pacchetti di regole, presso una persona; una sul server, che può firmare solo la freschezza.

**14. Nessun esecutore automatico di casa collegato al repository pubblico.**

**15. Modelli locali per il lavoro di massa.** Le schede video di casa possono fare lettura ottica e prima scrematura a costo nullo. Formalizzazione e spiegazioni restano a un modello di frontiera, con un secondo modello diverso a giudicare. È una scelta di costo, non di qualità: ciò che decide resta controllato da un programma e firmato da una persona.

### Sul servizio

**16. La consultazione a domande libere parte come ricerca**, non come risposta generata: deterministica, a costo nullo, senza nulla da sorvegliare. La risposta generata si aggiunge quando c'è chi ne risponde.

**17. Pagina pubblica di stato.** Chi usa il servizio vede quando ogni fonte è stata verificata e quali Note sono in revisione.

**18. Uso in visita.** Il medico ha pochi minuti. Tre conseguenze: si parte dal farmaco e non dalla Nota; il verbale si copia in un clic come testo, per incollarlo in cartella; il sito funziona senza rete dopo la prima visita. L'integrazione con i programmi di cartella clinica è fuori perimetro all'inizio.

## Che cosa non è verificato

Assunzioni su cui il piano poggia e che vanno provate prima di costruirci sopra.

| Assunzione | Come si verifica | Se è falsa |
|---|---|---|
| Lo schema funziona sulla versione di PostgreSQL del server | Rieseguire le quattordici prove su quella versione | Si adatta lo schema; rischio basso |
| Esiste una fonte ufficiale e scaricabile che lega confezione e Nota | Esaminare dati aperti AIFA e liste di trasparenza; altrimenti chiedere ad AIFA | La domanda 1 resta manuale: l'elenco per Nota viene dal testo della Nota, per principio attivo |
| La verifica delle firme funziona nei browser degli ambulatori | Prova sui browser più diffusi | Si usa una libreria verificata |
| La lettura ottica nel browser è abbastanza veloce su un computer da ambulatorio | Prova su una macchina modesta | La lettura dei documenti del paziente resta facoltativa, e l'inserimento a mano è la via principale |
| Un esito informativo sulla rimborsabilità, con adempimenti e verbale, resta fuori dalla qualifica di dispositivo medico | Parere scritto | Si ridisegna ciò che il sito mostra sul caso |
| Il calcolo dei punteggi clinici è ammesso nel sito pubblico | Parere scritto | Il medico inserisce il punteggio |
| Un revisore clinico è disponibile | Va trovato | Senza, nessun esito sul caso viene acceso: resta la consultazione |
| Le norme transitorie sono poche e leggibili | Lettura degli atti del 2026 già scaricati | Diventano una voce di lavoro per ogni modifica |

## Come si misura

Gli indicatori della tesi restano. Se ne aggiungono altri, uno per ogni cosa nuova che il sistema promette.

| Che cosa | Indicatore | Soglia proposta |
|---|---|---|
| Decisione | Accordo con i casi scritti da clinici | 100%; ogni disaccordo chiuso con una decisione scritta |
| Decisione | Accordo fra le due formalizzazioni su pazienti generati | 100% dopo la revisione dei disaccordi |
| Decisione | Accordo fra motore di riferimento e motore nel browser | 100% |
| Prudenza | Violazioni della monotonia | Zero |
| Copertura | Frasi prescrittive classificate | 100% |
| Citazioni | Estratti presenti alla lettera nel documento | 100% |
| Prove | Alterazioni di soglia rilevate dai test | Almeno 95% |
| Spiegazione | Numeri e farmaci uguali alla traccia | 100% |
| Spiegazione | Frasi sostenute da una citazione, secondo un secondo modello | Da fissare dopo la prima misura; la tesi misurava 8–30% |
| Tracciabilità | Verbali rieseguiti con lo stesso esito | 100% |
| Aggiornamento | Tempo fra pubblicazione di una fonte e rilevazione | Entro un giorno |
| Aggiornamento | Falsi cambiamenti sul totale | In calo; ognuno analizzato |
| Freschezza | Ore con attestato scaduto | Riportate nella pagina di stato |

## Ordine di costruzione

Aggiorna la [roadmap](piano/14-roadmap.md) senza cambiarne la logica: prima ciò che va in linea senza rischi, poi la base, poi l'estensione.

| Passo | Che cosa | Esce quando |
|---|---|---|
| A | Database e ingestion in esercizio sul server di casa, con copie di sicurezza e avvisi | Una settimana senza interventi e senza falsi allarmi |
| B | Sito di consultazione costruito dal database: tutte le Note, documenti, cambiamenti, ricerca, pagina di stato, attestato di freschezza | Un cambiamento simulato arriva in linea da solo; il fermo del server spegne ciò che deve |
| C | Catena del perché sulle quattro Note: frasi numerate, registro delle interpretazioni firmato, regole riscritte con il modello nuovo | Dieci controlli verdi |
| D | Motore di riferimento e motore nel browser, verbale, pagina di verifica | Accordo completo fra i due motori; verbali rieseguibili |
| E | Spiegazioni per firma, generate e verificate | Indicatori della tesi rimisurati |
| F | Prova chiusa con medici; parere legale; forma di pubblicazione | Esito sul caso acceso per le quattro Note |
| G | Estensione alle altre Note, in ordine di complessità | Una Nota alla volta, stessi dieci controlli |

I passi A e B non dipendono dal revisore clinico né dal parere legale: sono consultazione di documenti ufficiali. Tutto ciò che viene dopo dipende da entrambi.
