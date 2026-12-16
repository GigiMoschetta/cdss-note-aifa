# Tracciabilità e osservabilità

Richiesta dell'autore, 16 dicembre 2026: il sistema deve essere osservabile e tracciabile. Di ogni domanda e di ogni risposta si deve poter capire il perché, come chiede il settore.

Questo documento è la specifica. Nulla di ciò che descrive è ancora costruito, salvo dove è scritto «esiste».

## Il principio

Ogni risposta deve poter essere ricondotta, un passo alla volta, a tre cose: un testo ufficiale identificato, una regola firmata da una persona, i dati inseriti dal medico. E questo senza che il servizio veda mai i dati del paziente.

Le due esigenze sembrano in conflitto: tracciare tutto, non raccogliere nulla. Si conciliano così:

- **ciò che riguarda le fonti e le regole** è tracciato dal servizio, in modo pubblico e permanente;
- **ciò che riguarda il singolo caso** è tracciato sul dispositivo del medico, in un verbale che resta a lui e che chiunque può rieseguire.

Il servizio non conserva i verbali. Conserva per sempre tutto ciò che serve a rieseguirli.

## La catena del perché

Sette anelli. Ognuno ha un identificatore stabile e rimanda al precedente.

| # | Anello | Che cos'è | Dove vive | Chi ne risponde |
|---|---|---|---|---|
| 1 | **Documento** | Una versione di una fonte ufficiale, con impronta SHA-256, indirizzo, data di scarico | Database e archivio (esiste) | Ingestion |
| 2 | **Frase** | Una frase prescrittiva o una cella di tabella, numerata, con pagina e posizione nel documento | Database | Segmentazione, controllata da una persona |
| 3 | **Interpretazione** | La lettura scelta dove il testo è ambiguo, con la motivazione | Database e git | Revisore clinico, con firma |
| 4 | **Regola** | L'espressione formale, con le frasi e le interpretazioni su cui poggia e i suoi casi di prova | Git | Chi la scrive e chi la approva, con firma |
| 5 | **Pacchetto** | L'insieme delle regole pubblicate, con versione, impronta, date di validità, esito dei dieci controlli | Git, sito, database (registro esiste) | Chi pubblica, con firma |
| 6 | **Valutazione** | Dati in ingresso, valori derivati, regole valutate in ordine, esito, spiegazione | Solo nel browser del medico | Il medico per i dati; il motore per il calcolo |
| 7 | **Verbale** | La valutazione esportata, con la sua impronta | Presso il medico | Il medico |

Dal verbale si risale al pacchetto, dal pacchetto alla regola, dalla regola alla frase, dalla frase al punto esatto del documento ufficiale. Nell'interfaccia il percorso dall'esito al ritaglio del PDF deve stare in tre clic.

### Che cosa c'era nella tesi

La tesi aveva già gli anelli 4 e 6 in forma iniziale, ed è la parte che la rende adatta a questo lavoro. Letto nel codice:

- ogni regola ha un'ancora obbligatoria (file, pagina, sezione, estratto), e senza ancora il motore non parte;
- l'esito porta la traccia delle regole valutate, con valore di verità, fase, dati usati e campi mancanti;
- l'esito porta versione del motore, versione del catalogo e ora della valutazione;
- i dati del paziente sono distinti dalle dichiarazioni del medico, e quando una dichiarazione sovrascrive un dato la traccia lo annota;
- i passaggi recuperati hanno impronta e posizione nel testo, e ogni evidenza ha un identificatore stabile;
- una spiegazione che contraddice la decisione viene sostituita da un testo di sicurezza.

Che cosa mancava:

| Mancanza | Conseguenza |
|---|---|
| L'ancora indica un nome di file, non una versione con impronta e data | Non si può dire su quale testo poggiava la regola in un dato giorno |
| L'estratto dell'ancora può essere una parafrasi | Il rimando non è verificabile da un programma |
| La versione del catalogo è un'etichetta scritta a mano | Due cataloghi diversi possono avere la stessa versione |
| Le ambiguità sono risolte nei commenti del codice | Non c'è traccia di chi ha deciso e perché |
| L'origine dei dati ha due soli livelli: dato del paziente e dichiarazione del medico, con traccia di quando la seconda sovrascrive il primo | Non si distingue un valore scritto a mano da uno letto da un documento, né un dato assente da uno dichiarato non noto |
| I valori derivati non mostrano la derivazione | Un punteggio compare, ma non come è stato calcolato |
| La valutazione non ha un identificatore e non è conservata | Una risposta data ieri non si può ritrovare né rieseguire |
| La data di valutazione è sempre «adesso» | Non si può chiedere che cosa valeva in un giorno passato |
| La spiegazione è generata al momento, e il prompt non è registrato | La stessa domanda può avere due spiegazioni diverse, e non si sa perché |
| I dati del paziente arrivano al server | Tracciare le richieste vorrebbe dire conservare dati sanitari |

## Identificatori

Ogni anello ha un nome che non cambia e che dice la versione.

| Anello | Forma | Esempio |
|---|---|---|
| Documento | impronta del contenuto | `doc:sha256:795965b2…` |
| Frase | Nota, data di efficacia del testo, pagina, numero | `fr:N97@2026-07-09#p2.f14` |
| Interpretazione | codice del registro e revisione | `int:97-03@2` |
| Regola | Nota, indicazione, numero e revisione | `reg:N97.IND1.C2@3` |
| Definizione | nome e revisione (punteggi, formule) | `def:cha2ds2-vasc@1` |
| Pacchetto | anno, mese, progressivo, più l'impronta | `pac:2027.02.1` |
| Spiegazione | firma della traccia e revisione | `sp:4be1…@2` |
| Verbale | impronta del verbale stesso | `ver:sha256:…` |

Una regola corretta non si modifica: se ne pubblica una revisione. Le revisioni precedenti restano leggibili.

## Il verbale di valutazione

È il documento che risponde alla domanda «perché il sistema ha detto così?».

**Proprietà.**

- **Generato sul dispositivo.** Non viene inviato a nessuno.
- **Completo.** Contiene tutto ciò che serve a rifare il calcolo, senza interrogare il servizio.
- **Senza identità.** Non ha campi per nome, codice fiscale o data di nascita. Contiene valori clinici: collegato a un paziente dal medico, diventa un dato sanitario di cui il medico è responsabile, come il resto della cartella.
- **Rieseguibile.** Chiunque abbia il verbale e l'archivio pubblico dei pacchetti ottiene lo stesso esito. È questa la prova, non la parola del servizio.
- **Non è un certificato.** Documenta una verifica informativa fatta in una certa data con certi dati. Non attesta l'appropriatezza della prescrizione.

**Contenuto.**

| Parte | Che cosa registra |
|---|---|
| Intestazione | Data e ora della valutazione; data a cui si chiede l'esito, se diversa da oggi |
| Pacchetto e motore | Versione e impronta del pacchetto di regole, versione e impronta del motore |
| Freschezza | Quando le fonti sono state verificate l'ultima volta e fino a quando l'attestato vale |
| Nota e fonti | Nota, versione vigente, atto, impronta di ogni documento su cui poggiano le regole usate |
| Farmaco | Principio attivo e, quando disponibile, confezione |
| Domande | Le domande poste, in ordine, ciascuna con la regola che la richiedeva |
| Dati | Ogni valore con unità e origine: scritto dal medico, letto da un documento e confermato, dichiarato «non noto» |
| Valori derivati | Ogni punteggio o calcolo, con la definizione usata e i dati da cui viene |
| Regole | Ogni regola valutata, in ordine: esito a tre valori, dati usati, frasi e interpretazioni su cui poggia |
| Esito | Un valore per canale, l'indicazione soddisfatta, i criteri non soddisfatti, i dati mancanti che cambierebbero l'esito |
| Spiegazione | Identificatore del testo approvato mostrato, o indicazione che è stata composta dalle descrizioni delle regole |
| Impronta | SHA-256 di tutto ciò che precede |

Esempio ridotto. Valori clinici inventati, identificatori di fantasia; l'atto della Nota 97 è quello vero.

```json
{
  "verbale": 1,
  "valutato_il": "2027-02-03T09:41:12+01:00",
  "pacchetto": { "versione": "2027.02.1", "sha256": "9c2f…" },
  "motore": { "versione": "1.0.0", "sha256": "51ab…" },
  "freschezza": { "verificato_il": "2027-02-03T05:10:00Z", "vale_fino_al": "2027-02-06T05:10:00Z" },
  "nota": {
    "codice": "97",
    "testo_in_vigore_dal": "2026-07-09",
    "atto": "determina AIFA n. 821/2026, G.U. n. 144 del 24.6.2026",
    "documenti": ["doc:sha256:7959…", "doc:sha256:a41c…"]
  },
  "farmaco": { "principio_attivo": "apixaban" },
  "domande": [
    { "variabile": "diagnosi_fanv", "chiesta_perche": "reg:N97.IND1.C1@2" }
  ],
  "dati": [
    { "variabile": "eta", "valore": 78, "unita": "anni", "origine": "scritto dal medico" },
    { "variabile": "creatinina", "valore": 1.3, "unita": "mg/dl",
      "origine": "letto da un documento e confermato dal medico" },
    { "variabile": "peso", "valore": null, "origine": "dichiarato non noto" }
  ],
  "derivati": [
    { "variabile": "cha2ds2_vasc", "valore": 4, "definizione": "def:cha2ds2-vasc@1",
      "da": ["eta", "sesso", "ipertensione_arteriosa", "diabete_mellito"] }
  ],
  "regole": [
    { "regola": "reg:N97.IND1.C2@3", "esito": "vero",
      "dati_usati": ["cha2ds2_vasc", "sesso"],
      "frasi": ["fr:N97@2026-07-09#p2.f14"],
      "interpretazioni": ["int:97-01@1"] }
  ],
  "esito": {
    "rimborsabilita": "rimborsabile",
    "indicazione": "N97.IND1",
    "criteri_non_soddisfatti": [],
    "dati_mancanti_decisivi": []
  },
  "spiegazione": { "testo": "sp:4be1…@2" },
  "impronta": "ver:sha256:…"
}
```

**Rieseguire un verbale.** Il sito ha una pagina «verifica un verbale». Il medico, o chi controlla, carica il file. La pagina scarica il pacchetto e il motore di quella versione dall'archivio, rifà il calcolo nel browser e dice se l'esito coincide. Anche qui nulla viene inviato.

## Le domande

Il medico deve capire anche perché una domanda gli viene posta.

- Ogni domanda mostra la regola che ne ha bisogno e la frase della Nota da cui viene.
- Una domanda che non può più cambiare l'esito non viene posta.
- Dove la Nota usa un termine di giudizio («età avanzata», «dieta seguita in modo corretto»), la domanda riporta il testo e registra la risposta come dichiarazione del medico.
- Le domande poste e l'ordine finiscono nel verbale.

## La spiegazione

Ogni testo di spiegazione mostrato al medico ha una storia registrata:

- la firma della traccia a cui risponde;
- il modello che l'ha scritta, con versione, e il prompt usato, con versione;
- i passaggi ufficiali che aveva davanti, con impronta;
- l'esito dei controlli automatici: numeri e nomi di farmaco uguali alla traccia, ogni frase sostenuta da una citazione secondo un secondo modello;
- chi l'ha letta e approvata, se rientra nel campione letto da un clinico.

Se per una firma non c'è un testo approvato, la spiegazione è composta dalle descrizioni delle regole e l'interfaccia lo dice.

## La parte neurale

I modelli lavorano solo alla costruzione, mai sui dati di un paziente. Ogni loro uso lascia una riga nel registro delle esecuzioni:

| Campo | Contenuto |
|---|---|
| Compito | Formalizzazione, lettura di una tabella, analisi di un cambiamento, spiegazione, giudizio |
| Modello | Nome, versione, e per i modelli locali l'impronta dei pesi |
| Prompt | Identificatore e revisione del modello di prompt |
| Ingressi | Impronte dei documenti e delle frasi fornite |
| Uscita | Il testo prodotto, conservato |
| Esito | Accettato, corretto, rifiutato; da quale controllo o da quale persona |
| Costo e durata | Per tenere il conto |

Regola fissa: chi genera e chi giudica non sono mai lo stesso modello, e nessuna uscita di un modello diventa regola o testo pubblicato senza un controllo deterministico e una firma.

## Consultazione a domande libere

È l'unica funzione in cui un modello risponderebbe in linea. La proposta è di non partire da lì.

1. **All'inizio: ricerca nei testi ufficiali**, con un indice costruito insieme al sito e interrogato nel browser. Deterministica: la risposta è un elenco di passaggi con il collegamento al documento. Non c'è nulla da tracciare oltre all'indice, che ha la sua versione.
2. **Più avanti, se la vuoi: risposta generata.** Ogni scambio registra domanda, passaggi recuperati con impronta, modello, prompt, risposta ed esito del controllo sulle citazioni. Il campo rifiuta ciò che somiglia a dati di un paziente. I registri hanno una scadenza.

## Tracciabilità della fabbrica

Il lato delle fonti è già tracciato dal database: ogni fonte, ogni versione, ogni controllo, ogni cambiamento, lo stato di ogni Nota nel tempo ([ingestione-e-database.md](ingestione-e-database.md)). Per coprire gli anelli 2, 3 e 4 e la parte neurale servono queste aggiunte allo schema:

| Tabella prevista | Contenuto |
|---|---|
| `segment` | Frasi prescrittive e celle di tabella: versione del documento, pagina, posizione, testo, classificazione (regola, mostrata come testo, non prescrittiva) |
| `rule` | Regole e revisioni: identificatore, Nota, indicazione, canale, impronta del file in git |
| `rule_segment`, `rule_interpretation` | Su quali frasi e quali interpretazioni poggia ogni regola |
| `approval` | Chi ha approvato che cosa e quando: regola, interpretazione, spiegazione, pacchetto |
| `model_run` | Registro delle esecuzioni dei modelli |
| `explanation` | Testi di spiegazione per firma, con stato e controlli |
| `seal` | Sigillo giornaliero dei registri |
| `erratum` | Errori trovati dopo la pubblicazione |

Con `rule_segment` si risponde anche alla domanda inversa: data una frase del testo che è cambiata, quali regole tocca. Oggi la sospensione avviene per Nota; con questo legame può dire quali regole vanno riviste.

## Integrità

Tracciare non basta se i registri si possono alterare.

- **Pacchetti immutabili.** Ogni pacchetto e ogni versione del motore stanno a un indirizzo che contiene la loro impronta e non vengono mai sovrascritti. L'archivio storico resta in linea: un verbale si può rieseguire anche dopo anni.
- **Due chiavi, due poteri.**
  - La *chiave di pubblicazione* firma i pacchetti di regole. Sta presso una persona, non sul server.
  - La *chiave di freschezza* sta sul server e firma solo l'attestato che dice «le fonti sono state verificate oggi e non sono cambiate». Chi la rubasse potrebbe mentire sulla freschezza, non cambiare una regola.
  - Il browser conosce entrambe le chiavi pubbliche e rifiuta ciò che non è firmato.
- **Sigillo giornaliero.** Ogni giorno l'ingestion calcola l'impronta dei registri del giorno, concatenata a quella del giorno prima, e la pubblica nel repository. Una riga alterata in seguito non corrisponde più al sigillo pubblicato.
- **Firme anche in git.** Interpretazioni e approvazioni vengono scritte anche come file nel repository, con commit firmati. Se il database si perde, le firme non si perdono.

## Errata e richiamo

Una regola pubblicata può rivelarsi sbagliata. Va previsto prima.

1. L'errore viene registrato: regola, pacchetti coinvolti, periodo, quali combinazioni di dati davano un esito sbagliato.
2. Il pacchetto corretto viene pubblicato; quello sbagliato resta in archivio, marcato.
3. Una pagina pubblica elenca gli errata.
4. La pagina «verifica un verbale» avvisa se il verbale caricato è stato prodotto con una regola poi corretta, e mostra l'esito con la regola giusta.

Poiché il servizio non sa chi ha usato che cosa, non può avvisare i singoli medici: può solo rendere facile il controllo a chi ha conservato il verbale. È un limite che discende dalla scelta di non raccogliere dati, e va dichiarato.

## Osservabilità

Tre piani, con regole diverse.

### 1. La fabbrica: tutto osservabile

| Che cosa si guarda | Indicatore | Allarme |
|---|---|---|
| L'ingestion è viva | Tempo dall'ultimo controllo registrato | Nessun controllo da più di due ore |
| Le fonti rispondono | Fonti con tentativi falliti consecutivi | Una fonte vincolante non raggiunta da un giorno |
| Le fonti sono verificate | Fonti oltre la scadenza | Una qualunque |
| Cambiamenti | Cambiamenti aperti, per età | Uno aperto da più di tre giorni |
| Falsi allarmi | Cambiamenti chiusi come «senza effetto» sul totale | Molte pagine cambiate nella stessa passata |
| Coda dei lavori | Lavori in attesa e falliti | Un lavoro fallito tre volte |
| Note | Quante in esito automatico, sospese, in revisione | Una Nota sospesa da più di sette giorni |
| Pubblicazione | Tempo fra un cambiamento rilevato e il sito aggiornato | Oltre un giorno |
| Copie di sicurezza | Età dell'ultima copia riuscita e dell'ultimo ripristino di prova | Oltre un giorno; oltre un mese |

Gli indicatori si leggono dal database con poche interrogazioni. Gli avvisi usano ciò che il server di casa ha già: monitoraggio, messaggi e un segnale esterno che avvisa se il server tace ([infrastruttura.md](infrastruttura.md)).

**Pagina pubblica di stato.** Il sito mostra a tutti: quando ogni fonte è stata verificata l'ultima volta, in che stato è ogni Nota, quali cambiamenti sono in revisione, gli errata. Chi usa il servizio vede da sé quanto è aggiornato.

### 2. Il sito: osservato senza seguire le persone

- Conteggi di pagine viste, senza cookie e senza profili.
- Errori del programma nel browser, inviati solo se il medico lo consente e senza i valori inseriti.
- Nessun identificatore di utente, salvo per chi sceglie di registrarsi per gli avvisi.

### 3. Le valutazioni: non osservate, per scelta

Il servizio non sa quante valutazioni vengono fatte, su quali Note, con quali esiti. È il prezzo della garanzia che nessun dato lascia il dispositivo, e va detto con chiarezza.

Ne segue che gli errori sul caso si scoprono solo se qualcuno li segnala. Per questo:

- ogni esito ha un pulsante «segnala un problema», che invia la versione del pacchetto, le regole coinvolte e il testo scritto dal medico, **non** i valori;
- il medico può scegliere di allegare il verbale. In quel caso riceviamo dati clinici senza identità: come trattarli va chiesto al consulente legale prima di offrire la funzione.

## Come si prova che funziona

| Prova | Criterio |
|---|---|
| Riesecuzione | 100% dei verbali di un insieme di prova danno lo stesso esito, anche con pacchetti vecchi |
| Risalita | Da ogni esito si arriva al ritaglio del documento ufficiale in tre clic, per ogni regola |
| Copertura della catena | Nessuna regola pubblicata senza frase, nessuna frase prescrittiva senza classificazione, nessuna interpretazione senza firma |
| Manomissione | Un pacchetto alterato di un byte viene rifiutato dal browser; una riga del registro alterata non corrisponde al sigillo |
| Scadenza | Con l'attestato di freschezza scaduto il browser non dà esiti sul caso e lo dice |
| Isolamento | Durante una valutazione il browser non apre connessioni: verificato con le regole di sicurezza della pagina e con un test automatico |
| Errata | Un verbale prodotto con una regola poi corretta viene riconosciuto dalla pagina di verifica |
| Allarmi | Ogni allarme della tabella viene provocato apposta almeno una volta |

## Da far confermare

- **Al consulente legale**: se offrire un verbale esportabile cambia qualcosa nella qualifica del sito; come trattare un verbale allegato a una segnalazione; che cosa dire nell'informativa sui conteggi di pagine.
- **Sul piano tecnico**: che la verifica delle firme nel browser sia disponibile sui browser in uso negli ambulatori, altrimenti serve una libreria verificata.
