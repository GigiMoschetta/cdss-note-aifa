# Infrastruttura: il server di casa

Decisione dell'autore, 16 dicembre 2026: il sistema gira sul suo server di casa. Questo documento dice come, con quali limiti e in che ordine. È un piano: nulla è stato installato o eseguito sul server.

La descrizione del server sta in un repository privato dell'autore, letto in sola lettura. Qui non sono riportati nomi di macchine, indirizzi, chiavi o persone: questo repository è pubblico.

## Che cosa conta, del server

| Caratteristica | Conseguenza per il progetto |
|---|---|
| Raggiungibile solo attraverso una rete privata. Nessuna porta aperta verso internet, nessun dominio | Il sito pubblico non può stare lì. Il server può però collegarsi verso l'esterno |
| È una macchina sola, in casa. La corrente è già mancata; il server è ripartito da solo | Va previsto che resti spento per ore o giorni senza che il servizio dica cose non verificate |
| Ospita altri servizi e lavori automatici di altri progetti, con memoria limitata | Servono limiti di memoria e di processore per i nostri servizi |
| Ha più di un amministratore | Chi amministra il server non deve poter cambiare una regola pubblicata |
| Servizi in contenitori con versioni fissate, porte solo in locale, dati in una cartella dedicata, segreti in un gestore di password | Il progetto segue le stesse convenzioni, senza eccezioni |
| Monitoraggio, avvisi sul telefono e un segnale esterno che avvisa se il server tace: attivi | Si riusano per l'ingestion |
| Copia di sicurezza cifrata fuori casa: prevista, non ancora attiva | È un prerequisito prima di affidargli dati non ricostruibili |
| Aggiornamenti di sistema automatici, con riavvio notturno quando serve | L'ingestion deve ripartire da sola e riprendere da dove era |
| Le schede video stanno su altre macchine di casa, che prendono lavoro dal server | Lettura ottica e modelli locali seguono lo stesso schema |

## La fabbrica in casa, la vetrina fuori

Il server di casa non serve nessun medico. Costruisce il sito e lo spinge fuori.

| Parte | Dove gira | Esposta a internet | Dati |
|---|---|---|---|
| Database delle fonti | Server di casa | No | Fonti, versioni, controlli, Note, cambiamenti, firme |
| Ingestion | Server di casa | No; apre solo connessioni in uscita verso i siti ufficiali | — |
| Esecutori dei lavori: analisi, estrazione dei rimandi, costruzione del sito | Server di casa | No | — |
| Lettura ottica e modelli locali | Macchina con scheda video, che prende i lavori dalla coda | No | Solo documenti ufficiali |
| Interfaccia di revisione | Server di casa, visibile solo dalla rete privata | No | Cambiamenti, interpretazioni, approvazioni |
| Archivio dei file originali | Server di casa | No | PDF e pagine ufficiali |
| **Sito pubblico**: pagine, pacchetti di regole, motore, attestato di freschezza | Fornitore di pagine statiche, con dominio proprio | Sì | Solo contenuti pubblici |
| **Valutazione sul caso** | Browser del medico | — | Dati del paziente, che non escono |

Questo schema non chiede nulla che le regole del server vietino: nessuna porta aperta, nessun servizio raggiungibile da fuori. Il dominio serve al sito pubblico, non alla rete di casa.

### Come il sito esce di casa

1. Un cambiamento nel database mette in coda il lavoro «ricostruisci il sito».
2. L'esecutore genera le pagine, firma l'attestato di freschezza e pubblica con una connessione in uscita verso il fornitore.
3. La credenziale usata può scrivere solo lì, e nient'altro.

Il fornitore di pagine statiche è sostituibile: il sito è una cartella di file. La scelta resta aperta; il dominio proprio è ciò che permette di cambiare fornitore senza che i medici se ne accorgano.

**Da non fare:** collegare al repository pubblico un esecutore di lavori automatici che gira sul server di casa. Su un repository pubblico chiunque può proporre modifiche, e quel codice finirebbe eseguito in casa.

## Se il server di casa è spento

Il sito resta in linea, perché non sta lì. Ciò che si ferma è la verifica delle fonti. La regola «mai un esito su qualcosa di non verificato» deve reggere anche in questo caso, e deve reggere nel browser, dove il server non arriva.

**Attestato di freschezza.** A ogni passata riuscita il server pubblica un piccolo file firmato: per ogni Nota, quando le sue fonti sono state verificate l'ultima volta, e fino a quando l'attestato vale. Il browser lo legge prima di dare un esito.

| Situazione | Che cosa vede il medico |
|---|---|
| Attestato valido | Esito sul caso, con la data dell'ultima verifica |
| Attestato scaduto | Nessun esito sul caso. Consultazione disponibile, con l'avviso «fonti non verificate dal…» |
| Dispositivo senza rete | Esito con l'ultimo attestato scaricato, finché vale |
| Orologio del dispositivo incoerente con le date del pacchetto | Nessun esito, con la spiegazione |

Proposta: verifica ogni giorno, attestato valido 72 ore. Copre un fine settimana di fermo senza spegnere gli esiti, e non lascia passare una settimana senza controllo. La durata è una decisione tua.

Il segnale esterno già attivo sul server avvisa te quando il server tace. A questo si aggiunge un controllo fatto da fuori sull'età dell'attestato pubblicato: è il dato che conta davvero.

## Risorse

Stime, da misurare nella prima settimana con il monitoraggio già presente.

| Servizio | Memoria | Note |
|---|---|---|
| PostgreSQL | circa 0,5 GB | Database di decine di megabyte |
| Ingestion | circa 0,1 GB | Poche centinaia di richieste al giorno |
| Esecutori e costruzione del sito | fino a 1,5 GB, a tratti | Solo quando c'è un cambiamento |
| Interfaccia di revisione | circa 0,2 GB | |
| **Tetto proposto** | **3 GB** | Imposto ai contenitori, così un errore nostro non toglie memoria agli altri servizi |

Disco: qualche gigabyte per database e archivio, con crescita lenta. Lo spazio dati del server basta con largo margine.

Il secondo modulo di memoria, già in programma per il server, è consigliato prima di aggiungere altri servizi pesanti accanto a questi.

## Sicurezza

Che cosa può andare storto, e che cosa lo impedisce.

| Rischio | Misura |
|---|---|
| Qualcuno con accesso al server altera una regola | Le regole non sono firmate sul server: la chiave di pubblicazione sta presso una persona. Il browser rifiuta un pacchetto non firmato |
| Qualcuno altera i registri | Sigillo giornaliero pubblicato nel repository: una riga cambiata dopo non corrisponde più |
| Furto della chiave che sta sul server | Quella chiave firma solo l'attestato di freschezza. Si revoca pubblicando una nuova versione del sito con la chiave nuova |
| Furto della credenziale di pubblicazione del sito | Chi la ruba può sostituire le pagine, non firmare regole: il browser le rifiuta. Va comunque revocata subito |
| Un documento scaricato contiene codice ostile | I documenti sono dati: vengono letti da programmi che non li eseguono, in contenitori senza accesso al resto del server |
| Dati di pazienti sul server | Non ci arrivano mai: non esiste un punto del sistema che li riceva |
| Il database viene esposto per errore | Ascolta solo in locale; nessuna regola del server apre porte |

## Copie di sicurezza

Non tutto si può riscaricare. Le versioni vecchie dei documenti che AIFA ha sostituito, il registro dei controlli, le approvazioni: se si perdono, sono perse.

| Che cosa | Come | Ogni quanto |
|---|---|---|
| Database | Esportazione completa, poi copia cifrata fuori casa | Ogni notte |
| Archivio dei file originali | Copia cifrata fuori casa | Ogni notte, solo il nuovo |
| Interpretazioni, approvazioni, pacchetti | Anche come file nel repository git, con commit firmati | A ogni firma |
| Sigilli giornalieri | Nel repository git | Ogni giorno |

Obiettivi proposti: perdere al massimo un giorno di registri; tornare operativi entro un giorno su un'altra macchina. Il ripristino si prova una volta al mese: una copia mai ripristinata non è una copia.

**Prerequisito.** La copia fuori casa del server non è ancora attiva. Finché non lo è, il database può contenere solo ciò che si ricostruisce dal repository e dalle fonti: va bene per le prove, non per l'esercizio.

## Che cosa si installa

Un solo gruppo di servizi, nella forma che il server usa già:

| Servizio | Immagine | Porta |
|---|---|---|
| `db` | PostgreSQL, versione fissata | Solo in locale |
| `ingestione` | Costruita da questo repository, a un commit preciso | Nessuna |
| `lavori` | Idem | Nessuna |
| `revisione` | Idem; in un secondo momento | Solo in locale, pubblicata sulla rete privata |

Lo schema è stato provato su PostgreSQL 16. Il server usa per gli altri servizi la serie 18: va riprovato lì prima di installare.

## Passi

In ordine. Ogni passo ha una verifica; non si passa al successivo se fallisce. Nessuno è stato eseguito.

| # | Passo | Verifica |
|---|---|---|
| 1 | Riprovare schema, primo carico e prove delle regole sulla versione di PostgreSQL del server, su una macchina di prova | Quattordici prove superate |
| 2 | Scrivere i file dei servizi secondo le convenzioni del server, con i limiti di risorse | Revisione tua, e dell'altro amministratore |
| 3 | Attivare la copia di sicurezza fuori casa del server | Un ripristino di prova riuscito |
| 4 | Installare `db` e `ingestione`; primo carico | Una passata completa con zero falsi cambiamenti |
| 5 | Collegare gli avvisi e il segnale esterno all'ingestion | Un guasto finto produce l'avviso |
| 6 | Scegliere fornitore di pagine e dominio; credenziale di sola pubblicazione | Una pagina di prova pubblicata da casa |
| 7 | Costruzione del sito di consultazione dal database, con pagina di stato | Un cambiamento simulato arriva in linea da solo |
| 8 | Attestato di freschezza e sua verifica nel browser | Con il server fermo oltre la durata, l'esito si spegne |
| 9 | Sigillo giornaliero nel repository | Una riga alterata viene scoperta |
| 10 | Lettura ottica sulla macchina con scheda video, dalla coda | Le pagine senza testo della Nota 97 diventano cercabili |
| 11 | Interfaccia di revisione sulla rete privata | Un cambiamento si chiude senza scrivere nel database a mano |

I passi 1–5 mettono in esercizio ciò che è già scritto. I passi 6–8 portano in linea il sito di consultazione. Gli altri seguono.

## Limiti e condizioni

- **Una macchina sola, una linea sola, una casa.** Per un sito di consultazione con l'attestato di freschezza è accettabile: nel caso peggiore il servizio tace sugli esiti. Non lo sarebbe per un servizio che deve rispondere sempre.
- **Uso non commerciale della rete privata.** Il piano gratuito della rete privata in uso è per uso non commerciale. Se il sito porta ricavi, va cambiato piano. Vale lo stesso per il permesso scritto di AIFA sul riuso dei documenti.
- **Manutenzione.** Il server ha un obiettivo di manutenzione minima. I nostri servizi devono rispettarlo: ripartenza automatica, nessun intervento manuale in esercizio normale, avvisi solo quando serve una persona.
- **Quando spostarsi.** Tre segnali: nasce un soggetto responsabile del sito; gli esiti sul caso sono accesi e i medici vi fanno affidamento ogni giorno; i fermi di casa superano la durata dell'attestato più di una volta al trimestre. Lo spostamento è semplice per costruzione: un database, un archivio di file, tre contenitori.

## Decisioni aperte

1. **Durata dell'attestato di freschezza.** Proposta: 72 ore.
2. **Fornitore di pagine statiche e nome del dominio.**
3. **Dove sta la chiave di pubblicazione**: su una chiave fisica o su un computer personale non collegato al server.
4. **Come la macchina con scheda video raggiunge la coda**: serve aprire una porta in più nella rete privata o passare per il collegamento già ammesso.
5. **Informare l'altro amministratore** e annotare la scelta nel registro del server.
