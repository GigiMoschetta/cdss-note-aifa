# Analisi approfondita: che cosa ha rivelato costruire

17 dicembre 2026. La [revisione del progetto](revisione-del-progetto.md) ragionava sul disegno. Questo documento parte da ciò che è successo quando il disegno è stato costruito e messo alla prova su quattro Note: che cosa regge, che cosa si è rotto, che cosa non si può garantire con un programma.

## In breve

1. **Esiste una web app che funziona**, per tutte le 41 Note in consultazione e per quattro in verifica guidata (97, 66, N01, 13). Sta in [`../sito/`](../sito/README.md). Non è in linea: si prova in locale.
2. **Il calcolo è verificato in modo meccanico.** Due motori scritti in modo indipendente danno lo stesso esito su ogni caso provato, e ogni frase citata è stata ritrovata alla lettera nel testo ufficiale.
3. **La lettura del testo è verificata da due lettori indipendenti.** Sulle Note 97 e 66 nessuna differenza di sostanza. Sulla N01 una, sulla 13 tre punti: decisi sul testo ufficiale e scritti nel [registro dell'arbitrato](../sito/regole/verifica/ARBITRATO.md). Sulla Nota 13 il secondo lettore aveva ragione in due punti su tre, e il pacchetto è stato corretto.
4. **I testi ufficiali contengono errori veri**, e i controlli li hanno trovati: una frase monca nella Nota 97, due elenchi di farmaci diversi per la Nota 66, un PDF con i caratteri dichiarati male.
5. **«Corretto al 100%» ha un confine preciso.** Un programma può garantire che il calcolo segua le regole e che le regole citino il testo. Non può garantire che la lettura di una frase ambigua sia quella che AIFA intendeva. Lì il sistema non indovina: mostra il dubbio, oppure tace.
6. **Nessun clinico ha ancora rivisto nulla.** Le regole sono bozze. Nel sito pubblico, oggi, la verifica guidata resterebbe spenta per tutte le Note.

## Che cosa è stato costruito

| Parte | Dove | Stato |
|---|---|---|
| Motore di valutazione per il browser | `sito/motore/motore.js` | Verificato contro il motore di riferimento |
| Motore di riferimento, scritto a parte in Python | `sito/motore/riferimento.py` | Serve solo al controllo |
| Specifica del formato e della logica | `sito/motore/SPECIFICA.md` | Scritta prima dei motori |
| Verificatore | `sito/prove/verifica.py` | Tre comandi: `motore`, `pacchetto`, `confronta` |
| Regole di quattro Note | `sito/regole/` | Bozze, verifica superata |
| Seconda lettura indipendente e arbitrato | `sito/regole/verifica/` | Quattro Note |
| Web app | `sito/sorgente/`, `sito/costruisci.py` | Provata nel browser |
| Riparazione del testo della Nota 97 | `corpus_ufficiale/strumenti/ripara_legature.py` | 16 pagine riparate |
| Lettura ottica dei documenti di sole immagini | `corpus_ufficiale/strumenti/lettura_ottica.py` | Provata su un atto |

Il codice della tesi in `Note_AIFA/` non è stato toccato.

## Come si arriva a un esito di cui fidarsi

Sette strati. Ognuno copre un tipo di errore che gli altri non vedono.

| # | Strato | Errore che ferma | Chi lo esegue |
|---|---|---|---|
| 1 | Specifica scritta prima del codice | Il motore fa qualcosa che nessuno ha deciso | Persona |
| 2 | Due motori indipendenti, confrontati su ogni caso | Errore di programmazione in uno dei due | Programma |
| 3 | Tutte le combinazioni dei valori di confine di ogni indicazione, più «non so» | Soglia sbagliata di un'unità; «≥» scambiato con «>»; dato mancante contato come sì o come no | Programma |
| 4 | Ogni citazione ritrovata alla lettera nel testo ufficiale, alla pagina dichiarata; impronta del file | Regola senza base nel testo; fonte sbagliata o cambiata | Programma |
| 5 | Seconda formalizzazione indipendente, confrontata caso per caso | Lettura sbagliata del testo da parte del primo lettore | Due lettori, poi programma |
| 6 | Arbitrato di ogni differenza sul testo, registrato | Differenza lasciata irrisolta o risolta a caso | Persona |
| 7 | Revisione clinica e firma legata all'impronta del file | Lettura plausibile ma sbagliata in senso clinico o regolatorio | Clinico |

Gli strati 1–6 sono stati eseguiti. Lo strato 7 no.

Due regole chiudono il percorso. La costruzione del sito rilancia gli strati 2–4 e scarta il pacchetto che non passa. Nel sito pubblico entra solo un pacchetto la cui firma riporta la stessa impronta del file: una modifica dopo la firma la annulla.

## Risultati

### Motore

| Controllo | Risultato |
|---|---|
| Tabelle di verità e leggi logiche della logica a tre valori | Superate |
| 1.500 espressioni generate a caso, 18.000 casi | 0 differenze fra i due motori |
| Aggiungere un dato non ribalta mai un esito già dato | 0 violazioni |
| Confronti numerici ai confini, con decimali | Superati |
| 22 ingressi al limite (numeri scritti male, fuori intervallo, tipi sbagliati) | Stesso trattamento nei due motori |
| Forma canonica e impronta | Identiche in JavaScript e Python |

### Regole, Nota per Nota

| Nota | Indicazioni | Domande | Casi provati | Citazioni | Seconda lettura |
|---|---|---|---|---|---|
| 97, anticoagulanti nella fibrillazione atriale | 1 | 8 | 91.884 | 35 | Nessuna differenza di sostanza |
| 66, antinfiammatori | 6 | 10 | 6.854 | 34 | Nessuna differenza |
| N01, inibitori di pompa | 7 | 21 | 158.399 | 64 | Una differenza, decisa sul testo |
| 13, ipolipemizzanti | 12 | 33 | 558.316 | 67 | Tre punti: due decisi per il secondo lettore, uno per il primo |

«Casi provati» sono i casi valutati da entrambi i motori (combinazioni dei valori di confine, più i casi al limite), con zero esiti diversi. Il dettaglio di ogni confronto e di ogni decisione è in [`sito/regole/verifica/ARBITRATO.md`](../sito/regole/verifica/ARBITRATO.md).

### Web app nel browser

| Prova | Risultato |
|---|---|
| Errori in pagina | Nessuno |
| Siti contattati oltre al proprio | Nessuno, anche con la regola che lo vieta attiva |
| Esiti alle soglie (punteggio 2 e 3, maschio e femmina) | Corretti |
| Numero scritto male o fuori intervallo | Nessun esito, messaggio accanto al campo |
| Verbale ricopiato nella pagina di verifica | Stesso esito |
| Verbale modificato a mano | Manomissione segnalata, esito diverso segnalato |
| Schermo da telefono | Nessuno scorrimento orizzontale |
| Farmaco con sospensione dal 1° gennaio, orologio alle 23:30 del 31 dicembre e alle 00:30 del 1° gennaio, browser impostato su un altro fuso | Esito prima di mezzanotte italiana, nessun esito dopo |

## Che cosa hanno trovato i controlli

### Nei testi ufficiali

| Dove | Che cosa | Come è trattato |
|---|---|---|
| Nota 97, PDF vigente | I caratteri «ti», «tt», «tti», «ft» sono dichiarati male nel file: il testo estratto conteneva 356 caratteri illeggibili | Testo riparato leggendo la forma dei caratteri; l'originale resta intatto. È l'unico documento del corpus con questo difetto, su 174 |
| Nota 97, punto C | «La terapia anticoagulante dovrà essere:» senza il participio. La versione precedente diceva «dovrà essere INIZIATA», con le stesse soglie | La soglia del punteggio è trattata come condizione; la lettura alternativa (solo obbligo di trattare chi è sopra soglia) è dichiarata. Da decidere in revisione clinica |
| Nota 97, punto D | Gli antagonisti della vitamina K sono «l'unico trattamento anticoagulante indicato» con protesi valvolari meccaniche | Diventata condizione per i soli anticoagulanti diretti, dopo che entrambi i lettori l'hanno segnalata |
| Nota 66 | La pagina AIFA elenca 26 principi attivi in monoterapia; l'atto in Gazzetta del 2018 ne elenca 21 | Per i cinque contesi (acemetacina, acido mefenamico, fentiazac, furprofene, sulindac) nessun esito |
| Nota 66 | Nimesulide: le avvertenze dicono di non usarla nell'osteoartrosi dolorosa, il riquadro la ammette nell'osteoartrosi in fase algica | Segue il riquadro; contraddizione dichiarata |
| Nota N01 | La tabella di approfondimento dice «età >65», il riquadro «≥65»; elenchi diversi dei pazienti ad alto rischio | Segue il riquadro, confermato dalle domande e risposte AIFA |
| Nota N01 | L'elenco dei farmaci riporta dosaggi con asterischi senza legenda | Dosaggi fuori dalle regole; dichiarato |
| Nota 13 | Un comunicato AIFA del 2 dicembre 2026 annuncia l'uscita degli omega-3 dalla rimborsabilità dal 1° gennaio 2027; il testo della Nota non è cambiato | Esito fino al 31 dicembre; dal 1° gennaio nessun esito per gli omega-3, in automatico |
| Atti in Gazzetta delle Note 97 e N01 | Il testo della Nota è pubblicato come immagine | Fa fede il PDF sul sito AIFA; non confrontabile con l'atto |

Nessuna di queste cose si vede leggendo una Nota alla volta con attenzione normale. Tre sono emerse solo dal confronto fra fonti diverse, una solo dalla lettura ottica di un atto fatto di immagini.

### Nel nostro stesso lavoro

I controlli hanno fermato sette errori nostri prima che arrivassero a un esito. Sono la prova che i controlli lavorano.

| Errore | Chi lo ha trovato |
|---|---|
| Nella riparazione del testo, un carattere letto come «ti» invece di «ft» («otialmico») | Controllo delle parole sul vocabolario del corpus |
| Il numero 0,1 + 0,2 accettato da un motore e rifiutato dall'altro | Confronto fra i due motori |
| Una citazione scritta da me con due parole in più rispetto al testo | Verifica delle citazioni alla lettera |
| Un errore nel verificatore stesso, dopo una modifica: casi di prova contati nel posto sbagliato | Il pacchetto della Nota 66, che prima passava, ha smesso di passare |
| Durata dell'eradicazione di Helicobacter pylori: condizione per un lettore, adempimento per l'altro | Confronto fra le due formalizzazioni |
| Nota 13: il confronto con il target del colesterolo LDL applicato solo al rischio medio. Un paziente a rischio alto con il colesterolo già sotto il target sarebbe risultato rimborsabile | Confronto fra le due formalizzazioni: il secondo lettore lo applicava a tutte le categorie, come dice l'intestazione della tabella |
| Nota 13: fibrati ammessi anche nel rischio basso, dove la Nota indica solo la modifica dello stile di vita | Confronto fra le due formalizzazioni |
| Nota 97: nessuno dei due lettori aveva la condizione sulla protesi valvolare meccanica | Rilettura del testo dopo il confronto. **Il confronto non l'ha trovato**: due lettori possono dimenticare la stessa cosa |

## Tre meccanismi nati dai casi reali

Non erano nel piano. Sono serviti appena si è lavorato su testi veri.

**Farmaco sospeso.** Quando le fonti ufficiali non concordano su un farmaco, né «rimborsabile» né «non rimborsabile» sono risposte oneste. Il pacchetto segna il farmaco come sospeso, con il motivo e la frase ufficiale; il motore non dà esito per quel farmaco e lo dà per tutti gli altri.

**Sospensione con data.** Un cambiamento annunciato ma non ancora in vigore ha una data. Il pacchetto la porta scritta e il passaggio avviene da solo a mezzanotte, ora italiana, senza che nessuno debba ricordarsi di pubblicare qualcosa il 1° gennaio.

**Firma legata all'impronta.** Una firma che dice solo «rivisto» non dice che cosa è stato rivisto. La firma riporta l'impronta del file: se il file cambia di un carattere, la firma non vale più e il pacchetto esce dal sito pubblico.

## Rispetto alla tesi

| Aspetto | Tesi | Ora |
|---|---|---|
| Dove gira il calcolo | Su un server, con un modello linguistico in linea | Nel browser del medico; nessun modello in linea |
| Chi garantisce che il motore sia giusto | Casi di prova scritti dalla stessa mano delle regole | Un secondo motore indipendente e tutte le combinazioni ai confini |
| Legame fra regola e testo | Riferimento alla sezione | Frase ufficiale alla lettera, ritrovata dal programma a ogni costruzione |
| Dato mancante | Tre valori, ma con valori predefiniti in alcune regole | Tre valori senza eccezioni; proprietà controllata su ogni caso |
| Testo ambiguo | Una lettura scelta nel codice | Lettura scelta, alternativa e motivo, visibili al medico |
| Fonti che cambiano | Documenti copiati una volta | Impronta della fonte nel pacchetto; se la fonte cambia il pacchetto non passa |
| Esito | Sì, no, indeterminato | Sette esiti, fra cui «fuori dalla Nota» e «nessun esito» |
| Traccia | Registro sul server | Verbale che il medico tiene e che chiunque può rieseguire |
| Dosi | Presenti | Fuori, per restare fuori dalla definizione di dispositivo medico |
| Documenti del paziente | Caricati e letti dal sistema | Non ancora presenti nella web app; previsti solo in locale |

Dalla tesi restano l'idea centrale e le tre scelte che la reggono: regole dichiarative, logica a tre valori, citazione della fonte. Tutto il resto è stato rifatto.

## La web app, vista da un medico

Tre decisioni di progetto, e perché.

1. **Si parte dal farmaco.** Il medico ha in mente una prescrizione, non un numero di Nota. La ricerca trova il farmaco e porta alla Nota giusta.
2. **Si risponde a ciò che si sa.** Ogni domanda ha «Non so». L'esito arriva appena i dati bastano; le domande che non servono più si attenuano. Se i dati non bastano, l'esito dice quali mancano.
3. **Il perché è a un tocco.** Ogni domanda e ogni condizione dell'esito mostrano la frase della Nota da cui vengono. Il testo ufficiale intero è nella stessa pagina.

Non provato: nessun medico ha usato la web app. Tempi, parole e ordine delle domande sono ipotesi. La prima prova utile è con cinque medici di medicina generale, su casi loro, misurando il tempo fino all'esito e i punti in cui si fermano.

## Che cosa non è verificato

Detto senza attenuazioni, perché è ciò che decide se il sito può essere acceso.

| Punto | Perché conta | Che cosa serve |
|---|---|---|
| Nessuna revisione clinica | Le letture scelte nei punti ambigui possono essere sbagliate | Un clinico, Nota per Nota, con il registro dei punti aperti davanti |
| I due lettori sono programmi dello stesso tipo e partono dallo stesso elenco di domande | Possono sbagliare allo stesso modo; il secondo può non vedere una condizione che manca nell'elenco | Il clinico come terzo lettore; per le Note più usate, una lettura fatta senza elenco |
| Le letture alternative dei punti ambigui | Cambiano l'esito per pazienti reali (Nota 97: maschio con punteggio 1, femmina con 2) | Decisione di una persona; dove serve, quesito ad AIFA |
| Parere legale sulla qualifica dell'esito | Decide se il sito resta fuori dalla definizione di dispositivo medico | Parere scritto, già previsto |
| Atti delle Note pubblicate solo come pagina web | Senza l'atto non si può confrontare la pagina con la norma | Ricerca in Gazzetta, già prevista |
| Prova con medici | L'utilità non è dimostrata | Prova d'uso |
| Sito in linea, attestato di freschezza firmato, guardiano | Descritti, non costruiti | I passi in [infrastruttura.md](infrastruttura.md) |
| Lettura e anonimizzazione dei documenti del paziente | Funzione della tesi non ancora portata | Progetto a parte, solo in locale |

## Estendere alle altre Note

Il metodo è ripetibile e il suo costo ora si conosce.

| Voce | Misura sulle quattro Note |
|---|---|
| Prima formalizzazione | Da 15 a 40 minuti di lavoro automatico per Nota, secondo la complessità |
| Seconda formalizzazione | Da 5 a 15 minuti |
| Verifica | Meno di un minuto per pacchetto |
| Arbitrato | Da zero a tre punti per Nota |
| Revisione clinica | Non misurata: è il vero collo di bottiglia |

Ordine consigliato per le 26 Note in vigore che restano: prima quelle più usate in medicina generale e con testo breve, poi quelle con piano terapeutico specialistico, per ultime quelle con punteggi clinici complessi. L'elenco per complessità è in [note/README.md](note/README.md).

La consultazione, invece, copre già tutte le Note e non aspetta nessuna firma: testo ufficiale, documenti, atti in Gazzetta, ricerca. È ciò che si può mettere in linea per primo.

## Rischi

| Rischio | Segnale | Risposta |
|---|---|---|
| Una lettura sbagliata arriva a un medico | Segnalazione; quesito ad AIFA con risposta diversa | Pacchetto sospeso lo stesso giorno; nota di correzione pubblica; i verbali emessi restano rieseguibili |
| Una fonte cambia e non ce ne accorgiamo | Attestato di freschezza che scade; impronta diversa | Esiti sospesi da soli |
| AIFA pubblica un atto che contraddice la pagina web | Confronto fra pagina e atto a ogni nuova Gazzetta | Farmaco o Nota sospesi |
| Il sito viene usato come se desse indicazioni cliniche | Domande su dosi e appropriatezza | Il perimetro resta scritto in ogni esito e in ogni verbale |
| Dipendenza da una persona sola | Revisioni ferme | Registro pubblico di ciò che è firmato e di ciò che non lo è |

## Prossimi passi

1. Trovare il revisore clinico e cominciare dalla Nota 97, con i dodici punti aperti già scritti.
2. Mettere in linea la sola consultazione, sul VPS, seguendo i primi cinque passi di [infrastruttura.md](infrastruttura.md).
3. Provare la web app con cinque medici di medicina generale.
4. Cercare in Gazzetta l'atto completo del 2018 della Nota 66 e chiarire l'elenco dei farmaci; se non basta, quesito ad AIFA.
5. Leggere l'atto sugli omega-3 appena pubblicato e aggiornare la Nota 13 prima del 1° gennaio.
6. Estendere le regole alle Note successive, con lo stesso metodo.
7. Attestato di freschezza firmato e guardiano.
