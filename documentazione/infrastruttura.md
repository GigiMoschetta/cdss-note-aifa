# Infrastruttura: un VPS in Italia, con il server di casa come guardiano

**Deciso dall'autore il 17 dicembre 2026: la macchina di esercizio è un VPS in un centro dati italiano.** Il 16 dicembre aveva scelto il server di casa; il giorno dopo ha proposto un VPS su Aruba e ha confermato la raccomandazione di questo documento. Il server di casa prende un compito più adatto: guardiano esterno e seconda copia di sicurezza. È un piano: nulla è stato comprato, installato o eseguito.

La descrizione del server di casa sta in un repository privato dell'autore, letto in sola lettura. Qui non sono riportati nomi di macchine, indirizzi, chiavi o persone: questo repository è pubblico.

## La scelta in breve

| | Server di casa | VPS in un centro dati italiano |
|---|---|---|
| Raggiungibile da internet | No: serve un fornitore esterno per il sito | Sì: può servire anche il sito |
| Continuità | Una casa, una linea, una presa; la corrente è già mancata | Centro dati con alimentazione e rete ridondate; resta una macchina sola |
| Altri servizi e altri amministratori sulla stessa macchina | Sì | No: la macchina fa solo questo |
| Costo | Zero in più | Qualche euro al mese |
| Scheda video per modelli locali | Su altre macchine di casa | No |
| Superficie esposta | Nessuna | Porte 80 e 443 aperte: va protetta e sorvegliata |
| Registri di accesso al sito | Li tiene il fornitore delle pagine | Li teniamo noi, e possiamo non tenerli |

**Raccomandazione.** Il VPS per tutto l'esercizio: database, ingestion, costruzione e pubblicazione del sito. Il server di casa non ospita più il sistema: lo guarda da fuori, ne tiene una copia e, se serve, presta la scheda video. Sono i tre compiti in cui una seconda macchina indipendente vale di più.

Il motivo non è la potenza: il sistema è piccolo. È che un servizio per medici non dovrebbe dipendere dalla corrente di una casa, e che su una macchina dedicata nessun altro progetto e nessun altro amministratore può toccarlo.

## Che cosa comprare

| Voce | Scelta | Perché |
|---|---|---|
| Tipo di prodotto | VPS con accesso completo, non «hosting» condiviso | Servono PostgreSQL, un programma sempre attivo e lavori pianificati |
| Dimensione | 2 processori virtuali, 4 GB di memoria, 40 GB di disco o più | Database di decine di megabyte, poche centinaia di richieste al giorno verso le fonti, sito statico. Si può partire dal taglio inferiore e salire |
| Sede | Centro dati in Italia | Dati e registri restano in Italia; un solo fornitore con cui firmare l'accordo sul trattamento |
| Sistema | Debian stabile o Ubuntu LTS | Aggiornamenti di sicurezza automatici per anni |
| Opzioni | Istantanee o copie del fornitore, se a basso costo | Sono la prima copia; la seconda sta altrove |
| Dominio | Un nome proprio, registrato a parte | Permette di cambiare macchina o fornitore senza che i medici se ne accorgano |

Ordine di grandezza dei prezzi, da una ricerca del 17 dicembre 2026 su pagine pubbliche che non concordano fra loro: da circa 3 euro al mese per il taglio minimo a circa 6–12 euro al mese più IVA per 2 processori e 4 GB. Il dominio costa nell'ordine di 10–15 euro l'anno. **I prezzi vanno letti sul sito del fornitore al momento dell'acquisto.** Pagine consultate: [arubacloud.com/vps](https://www.arubacloud.com/vps/), [listino VPS](https://www.arubacloud.com/pricing/bare-metale-vps/vps-server-virtuali-privati), [listino cloud di aruba.it](https://www.aruba.it/en/cloud-price-list.aspx).

Aruba non è l'unica scelta possibile: qualunque VPS in un centro dati dell'Unione europea, con le stesse caratteristiche, va bene allo stesso modo. Nulla nel sistema dipende dal fornitore.

## Chi fa che cosa

| Parte | Dove | Esposta a internet |
|---|---|---|
| Sito: pagine, pacchetti di regole, motore | VPS, server web con HTTPS automatico | Sì, sola lettura |
| Database delle fonti (PostgreSQL 16) | VPS | No: ascolta solo sulla macchina |
| Ingestion e costruzione del sito | VPS | No: apre solo connessioni in uscita verso i siti ufficiali |
| Lettura ottica dei documenti di sole immagini | VPS, su processore | No |
| Interfaccia di revisione | VPS, raggiungibile solo con tunnel cifrato o rete privata | No |
| **Valutazione sul caso** | Browser del medico | I dati del paziente non escono |
| **Firma delle regole** | Computer o chiave fisica dell'autore | Mai sul VPS |
| Guardiano: controllo del sito da fuori | Server di casa | No |
| Seconda copia di sicurezza, cifrata | Server di casa o spazio di archiviazione separato | No |
| Modelli locali pesanti, se serviranno | Macchina di casa con scheda video, che prende i lavori dalla coda | No |

La lettura ottica non richiede la scheda video: in prova, le otto pagine dell'atto del 2018 della Nota 66 sono state lette su processore in meno di un minuto.

## Come esce una versione del sito

Nessuna credenziale di pubblicazione da custodire: il VPS non riceve file, li va a prendere.

1. L'autore firma con la sua chiave un'etichetta di versione nel repository. La chiave non è sul VPS.
2. Il VPS vede la nuova etichetta, controlla la firma con la chiave pubblica dell'autore e, se è valida, costruisce il sito da quel commit.
3. La costruzione rilancia la verifica di ogni pacchetto di regole e scarta ciò che non passa (lo fa già `sito/costruisci.py`).
4. Il sito costruito sostituisce il precedente in un solo passaggio; il precedente resta per tornare indietro.
5. L'elenco dei file con le loro impronte viene pubblicato nel repository: è ciò con cui il guardiano confronta il sito in linea.

L'ingestion aggiorna da sola ciò che è meccanico: elenco dei documenti, date, avvisi di cambiamento, attestato di freschezza. Non cambia mai una regola.

## Sicurezza del VPS

Una macchina in internet viene sondata in continuazione. Le misure, in ordine di importanza:

| Misura | Scopo |
|---|---|
| Accesso amministrativo solo con chiave, mai con parola d'ordine; utente amministratore diretto disattivato | Togliere di mezzo il tentativo più comune |
| Barriera di rete del fornitore e della macchina: aperte solo 80 e 443; l'accesso amministrativo ristretto a rete privata o a indirizzi noti | Ridurre ciò che è raggiungibile |
| Aggiornamenti di sicurezza automatici, con riavvio notturno | Non dipendere dalla memoria di una persona |
| Database e servizi in ascolto solo sulla macchina; contenitori con versioni fissate e utente senza privilegi | Un difetto in un servizio non apre gli altri |
| Il server web serve una cartella in sola lettura, con le intestazioni di `sito/servizio/intestazioni.json` | La pagina non può contattare altri siti: i dati inseriti non possono uscire |
| Nessuna chiave di firma delle regole sulla macchina | Chi entra non può pubblicare una regola valida |
| Nessun dato di pazienti sulla macchina | Non esiste un punto del sistema che li riceva |

**Il limite da dichiarare.** Chi prendesse il controllo del VPS potrebbe servire ai medici un programma modificato: la firma delle regole non protegge da questo, perché a controllarla è il programma stesso. Nessuna misura sul VPS lo impedisce del tutto. Per questo esiste il guardiano.

### Il guardiano

Una seconda macchina, indipendente dalla prima, che ogni pochi minuti scarica il sito come farebbe un medico e controlla:

- che ogni file abbia l'impronta pubblicata nel repository per la versione in corso;
- che l'attestato di freschezza non sia scaduto;
- che il certificato HTTPS non stia per scadere.

Se qualcosa non torna, avvisa l'autore sul telefono. È il compito adatto al server di casa: ha già monitoraggio e avvisi attivi, non deve essere raggiungibile da fuori, e se resta spento per un giorno il sito continua a funzionare. Il guardiano scopre una manomissione in pochi minuti; non la impedisce.

## Riservatezza

| Punto | Che cosa comporta |
|---|---|
| I dati del paziente restano nel browser | Sul VPS non c'è trattamento di dati sanitari |
| Ogni richiesta porta con sé l'indirizzo di rete di chi consulta | È un dato personale. Il server web si configura per non registrarlo, o per troncarlo e cancellare i registri dopo pochi giorni |
| Il fornitore del VPS tratta quei dati per conto del titolare del sito | Va accettato il suo accordo sul trattamento dei dati (articolo 28 del Regolamento generale sulla protezione dei dati) |
| Nessun marcatore di navigazione, nessuna statistica di terzi | Non serve alcun banner di consenso |
| Informativa | Breve e vera: chi è il titolare, quali dati tecnici passano, per quanto restano |

Sono indicazioni di progetto, non un parere legale: il parere scritto già previsto nei prossimi passi copre anche questo punto.

## Copie di sicurezza

Tre copie, su due luoghi, di cui una fuori dal fornitore.

| Che cosa | Dove | Ogni quanto |
|---|---|---|
| Database, esportazione completa cifrata | Sul VPS e, cifrata, sulla seconda sede | Ogni notte |
| Archivio dei file originali | Idem, solo il nuovo | Ogni notte |
| Regole, interpretazioni, firme, registro delle revisioni | Nel repository | A ogni modifica |
| Istantanea della macchina | Dal fornitore | Ogni settimana, se l'opzione costa poco |

Obiettivi: perdere al massimo un giorno di registri; tornare in linea entro un giorno su un'altra macchina. Il ripristino si prova una volta al mese su una macchina vuota.

## Se il VPS è fermo

Il sito non risponde. Non c'è il rischio di esiti sbagliati: c'è il rischio di nessun servizio. Poiché il sito è una cartella di file, una copia di riserva su un secondo fornitore di pagine statiche si può accendere cambiando l'indirizzo del dominio. Si prepara quando gli esiti sul caso saranno accesi; prima non serve.

Se si ferma solo l'ingestion, il sito resta in linea ma l'attestato di freschezza scade e gli esiti sul caso si sospendono da soli: è il comportamento descritto più sotto, e vale identico sul VPS.

## Passi con il VPS

In ordine. Ogni passo ha una verifica. Nessuno è stato eseguito.

| # | Passo | Verifica |
|---|---|---|
| 1 | Comprare VPS e dominio; accettare l'accordo sul trattamento dei dati | Accesso con chiave riuscito; accesso con parola d'ordine rifiutato |
| 2 | Chiusura della macchina: barriera di rete, aggiornamenti automatici, utente senza privilegi | Da fuori rispondono solo le porte 80 e 443 |
| 3 | PostgreSQL 16, schema, primo carico dal repository | Le prove dello schema passano; una passata di ingestion con zero falsi cambiamenti |
| 4 | Ingestion pianificata, con avviso se fallisce | Un guasto finto produce l'avviso |
| 5 | Server web con HTTPS e intestazioni di sicurezza; sito di sola consultazione | La prova nel browser non vede errori né contatti con altri siti |
| 6 | Pubblicazione da etichetta firmata | Un'etichetta non firmata viene ignorata |
| 7 | Copie di sicurezza cifrate sulla seconda sede | Un ripristino riuscito su macchina vuota |
| 8 | Guardiano sul server di casa | Un file alterato a mano sul VPS produce l'avviso |
| 9 | Attestato di freschezza firmato e controllato dal browser | Con l'ingestion ferma oltre la durata, l'esito si spegne |
| 10 | Interfaccia di revisione dietro tunnel cifrato | Non è raggiungibile da internet |
| 11 | Accensione degli esiti, Nota per Nota, dopo la firma clinica | Solo le Note firmate danno esiti |

I passi 1–5 bastano per mettere in linea la consultazione di tutte le Note, che non ha bisogno di firme cliniche.

---

# Variante: tutto sul server di casa

Quanto segue è il piano del 16 dicembre, valido se non si compra il VPS. Le parti su attestato di freschezza, sicurezza delle firme e copie valgono in entrambi i casi.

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

0. ~~VPS o server di casa.~~ **Deciso il 17 dicembre 2026: VPS**, con il server di casa come guardiano. Restano da scegliere il piano del fornitore e il sistema operativo.
1. **Durata dell'attestato di freschezza.** Proposta: 72 ore.
2. **Nome del dominio** (e, solo nella variante di casa, fornitore di pagine statiche).
3. **Dove sta la chiave di pubblicazione**: su una chiave fisica o su un computer personale non collegato al server.
4. **Come la macchina con scheda video raggiunge la coda**: serve aprire una porta in più nella rete privata o passare per il collegamento già ammesso.
5. **Informare l'altro amministratore** e annotare la scelta nel registro del server.
