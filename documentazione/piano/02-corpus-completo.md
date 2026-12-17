# Il corpus completo delle Note

Il 16 dicembre 2026 ho scaricato da aifa.gov.it l'elenco, la pagina di ogni Nota e ogni documento che quelle pagine collegano, con una pausa fra una richiesta e l'altra. Di ogni file ho calcolato l'impronta SHA-256, estratto il testo e contato le pagine prive di testo. Cinque lettori hanno poi letto per intero i documenti di ciascuna Nota in vigore, guardando l'immagine della pagina dove il testo mancava, e hanno compilato una scheda per Nota.

| Cosa                                 | Quanto                                                                                                                                                      |
|--------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Pagine delle Note                    | 41: 30 in vigore, 11 abolite                                                                                                                                |
| Documenti collegati, tutti scaricati | 133, per 1.065 pagine e 97 MB: 95 atti, 23 testi di Nota, 8 allegati, 5 chiarimenti o comunicati, 2 piani terapeutici                                       |
| Pagine senza testo estraibile        | 73, fra scansioni e tabelle inserite come immagine                                                                                                          |
| Note in vigore senza alcun documento | 9, pubblicate solo come pagina web: 15, 28, 42, 55, 56, 82, 88, 89, 91                                                                                      |
| Numeri di Gazzetta Ufficiale citati  | 86\. Gli indici sono stati scaricati tutti; in 57 il programma ha trovato da solo un atto sulle Note, gli altri 29 sono leggi generali o richiedono lettura |
| Contenuto delle 30 schede            | 200 farmaci, 115 indicazioni, circa 277 dati del paziente, 195 soglie numeriche, 245 ambiguità o incoerenze annotate                                        |
| Grafo dei documenti                  | 260 nodi e 605 archi fra pagine, documenti, Gazzette e Note                                                                                                 |

## Le 30 Note in vigore, una per riga

La complessità (S, M, L, XL) stima il lavoro di formalizzazione: numero di farmaci, indicazioni, dati del paziente, tabelle e incoerenze. «Uso in medicina generale» è il giudizio del lettore sul testo, da far correggere a un medico di base.

| Nota  | Area                                      | Complessità | Farmaci | Indicazioni | Dati paziente | Piano terap. | Uso in medicina generale |
|-------|-------------------------------------------|-------------|---------|-------------|---------------|--------------|--------------------------|
| `13`  | Ipolipemizzanti                           | **\[XL\]**  | 11      | 6           | 30            | no           | alta                     |
| `15`  | Albumina umana                            | **\[S\]**   | 1       | 2           | 8             | sì           | media-bassa              |
| `28`  | Megestrolo e medrossiprogesterone         | **\[S\]**   | 2       | 4           | 6             | no           | media                    |
| `31`  | Sedativi della tosse                      | **\[S\]**   | 2       | 2           | 3             | no           | alta                     |
| `36`  | Testosterone                              | **\[S\]**   | 1       | 1           | 5             | sì           | media                    |
| `39`  | Ormone della crescita                     | **\[XL\]**  | 2       | 15          | 35            | sì           | bassa                    |
| `42`  | Bifosfonati (Paget, lesioni osteolitiche) | **\[S\]**   | 2       | 3           | 2             | no           | alta                     |
| `51`  | Analoghi e antagonisti del GnRH           | **\[L\]**   | 7       | 7           | 12            | sì           | media                    |
| `55`  | Antibiotici iniettabili                   | **\[S\]**   | 10      | 2           | 5             | no           | alta                     |
| `56`  | Antibiotici di riserva                    | **\[S\]**   | 4       | 2           | 4             | no           | alta                     |
| `65`  | Sclerosi multipla                         | **\[M\]**   | 6       | 2           | 4             | no           | bassa                    |
| `66`  | FANS                                      | **\[M\]**   | 23      | 6           | 5             | no           | alta                     |
| `74`  | Gonadotropine, infertilità                | **\[M\]**   | 9       | 3           | 8             | sì           | bassa                    |
| `75`  | Disfunzione erettile neurogena            | **\[S\]**   | 5       | 3           | 6             | sì           | bassa                    |
| `79`  | Osteoporosi                               | **\[XL\]**  | 10      | 13          | 22            | sì           | alta                     |
| `82`  | Antileucotrienici, asma                   | **\[S\]**   | 2       | 2           | 5             | no           | alta                     |
| `83`  | Occhio secco nella sindrome di Sjögren    | **\[S\]**   | 2       | 2           | 5             | no           | alta                     |
| `85`  | Alzheimer                                 | **\[M\]**   | 5       | 4           | 7             | sì           | media                    |
| `87`  | Incontinenza urinaria neurologica         | **\[S\]**   | 4       | 1           | 2             | no           | alta                     |
| `88`  | Cortisonici topici                        | **\[S\]**   | 1       | 1           | 4             | no           | media                    |
| `89`  | Antistaminici                             | **\[S\]**   | 12      | 2           | 4             | no           | alta                     |
| `90`  | Stipsi da oppiacei                        | **\[M\]**   | 3       | 1           | 6             | no           | alta                     |
| `91`  | Febuxostat, gotta                         | **\[S\]**   | 1       | 1           | 5             | no           | alta                     |
| `95`  | Cheratosi attinica                        | **\[M\]**   | 5       | 6           | 7             | no           | media                    |
| `96`  | Vitamina D                                | **\[M\]**   | 3       | 10          | 12            | no           | alta                     |
| `97`  | Anticoagulanti orali nella FANV           | **\[L\]**   | 6       | 1           | 17            | no           | alta                     |
| `98`  | Anti-VEGF intravitreali                   | **\[M\]**   | 5       | 2           | 4             | no           | bassa                    |
| `99`  | BPCO                                      | **\[L\]**   | 20      | 1           | 10            | no           | alta                     |
| `100` | Diabete di tipo 2                         | **\[L\]**   | 31      | 3           | 18            | no           | alta                     |
| `N01` | Inibitori di pompa protonica              | **\[M\]**   | 5       | 7           | 16            | no           | alta                     |

Quattordici Note sono brevi, nove medie, quattro lunghe e tre molto lunghe (13, 39, 79). Le quattro del prototipo non sono le più facili: la 13 è fra le tre più complesse dell'intero catalogo.

## Cosa emerge leggendo tutto

**I testi ufficiali si contraddicono al loro interno.** È il dato più importante. Alcuni esempi dalle schede; i primi tre sono stati verificati sull'immagine della pagina:

- `N01` scrive «età ≥65 anni» nel testo e «età \>65 anni» nella tabella dei dosaggi.
- `97` usa «≤4 / \>4» a pagina 1 e «\<4 / \>4» nell'Allegato 2; il tempo in intervallo terapeutico è «\<70%» in un punto e «\<60%» in una tabella. La frase chiave del punto C è priva di verbo.
- `96` scrive «\<12» e «\<20 ng/mL» nella Nota, «0-12» e «13-20» nell'allegato, che riporta anche la funzione renale con un'unità di misura sbagliata.
- `79` chiede per lo stesso farmaco «≥2» fratture in un punto e «\>2» in un altro, e rimanda a un «calcolatore validato» senza dire quale.
- `13` ha soglie di rischio che non combaciano fra testo e tabelle.
- `100` mette come ingresso «HbA1c superiore a 53 mmol/mol» ma poi parla di obiettivi individuali e ammette la sostituzione «anche con HbA1c a target».

Un sistema che dà esiti deve scegliere una lettura per ognuno di questi punti. La scelta spetta al revisore clinico, va scritta nel registro delle interpretazioni e mostrata al medico. Le 245 annotazioni delle schede sono la prima stesura di quel registro per l'intero catalogo.

**Gli operatori si perdono nell'estrazione del testo.** In almeno due atti (determina del 19.1.2023 della Nota 13, Nota 95) il segno «≥» è stampato come «\>» sottolineato, e il testo estratto restituisce «\>». Nella Nota 97 e nella 100 le tabelle delle dosi e dell'uso per funzione renale sono immagini; nella 100 l'informazione sta solo nel colore delle celle. Ogni soglia va quindi confermata sull'immagine della pagina, non sul testo estratto.

**Pagina web e atto non sempre coincidono.**

- `66`: l'allegato in Gazzetta del 2018 elenca 21 antinfiammatori in monoterapia, la pagina web 26.
- `99`: il PDF elenca cinque associazioni di due broncodilatatori, la pagina web quattro.
- `28`: la pagina web differisce dall'atto del 2007.
- `55`: la pagina annuncia sei gruppi e ne elenca cinque.

La regola del piano resta: fa fede l'atto in Gazzetta; la differenza con la pagina si segnala e si mostra.

**Sulle pagine restano documenti superati.** Le domande e risposte del 2022 sulla Nota 99 e il comunicato del 2020 sulla Nota 97 descrivono piani terapeutici e schede che le determine del 2026 hanno abrogato. Il foglio informativo allegato alla Nota 98 non cita un farmaco che la Nota include. Ogni documento del grafo deve quindi avere uno stato (vigente, superato, storico), e solo i vigenti possono sostenere una regola.

**Nove Note esistono solo come pagina web.** Per loro la pagina non riporta né l'atto né la data. Prima di formalizzarle va trovato l'atto in Gazzetta che le ha istituite o modificate per ultimo: è un compito per l'agente con browser, con conferma umana.

**In dodici Note la risposta dipende dalla Regione** (36, 39, 51, 65, 74, 85, 88, 97, 98, 99, 100, N01): centri autorizzati, modelli di piano terapeutico, registri, abilitazione dei prescrittori. Nella Nota 39 l'iscrizione al registro nazionale è una condizione del rimborso. Lo strato regionale non è quindi un'estensione lontana: va dichiarato nell'esito di queste dodici Note dal primo giorno.

**In tre Note conta la confezione, non il principio attivo** (83, 87, 88). L'elenco AIFA dei farmaci di classe A, nella versione del 31.7.2026 con 10.767 confezioni, non ha una colonna con la Nota. L'abbinamento fra confezione e Nota va costruito da altre fonti ufficiali, ancora da individuare e verificare.

**Diciannove Note rimandano alle schede tecniche** dei farmaci per dosi, limiti d'uso o controindicazioni. Sette Note (51, 66, 90, 96, 97, 100, N01) riportano dosi nel proprio testo: nella versione pubblica si mostrano come testo ufficiale, senza calcolo sul paziente.

**Le Note sono quasi indipendenti fra loro.** Gli unici rimandi da una Nota all'altra sono 96 → 79 e N01 → 1 e 48 abolite. Diversi atti sono però condivisi: una determina del 2007 è collegata da sette Note. Una modifica a un atto condiviso deve sospendere tutte le Note che ne dipendono.

**Il catalogo si muove.** Solo nel 2026 risultano modificate o sostituite le Note 1 e 48 (N01), 31, 39, 51, 74, 85, 97, 99. La sorveglianza quotidiana non è un accessorio.

## Cosa cambia nel piano

- **Il registro delle interpretazioni diventa il prodotto principale della revisione clinica**, più delle regole: 245 punti già individuati, da decidere e firmare.
- **Ogni soglia si conferma sull'immagine della pagina.** Il confronto solo testuale non basta.
- **Lo stato dei documenti (vigente, superato) entra nel grafo** come dato obbligatorio.
- **L'ordine di estensione si decide su complessità e uso**, non sul numero della Nota: è descritto in «Tutte le Note».
- **La consultazione può uscire subito**: il materiale per una pagina affidabile per ciascuna delle 30 Note è già raccolto e verificato per impronta.

## Oltre le Note: atti, norme, pagine collegate

Su tua richiesta il corpus è stato esteso a ciò che circonda le Note, sempre dalle fonti ufficiali.

| Cosa                                      | Fonte              | Quanto                                                                                                                                                                                                                      |
|-------------------------------------------|--------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Testo integrale degli atti sulle Note     | Gazzetta Ufficiale | 82 atti, 78 con testo estraibile; fra questi atti sulle Note 42 e 55, che sul sito AIFA esistono solo come pagina web                                                                                                       |
| Norme generali nel testo vigente          | Normattiva         | 21 norme: classi di rimborso, obbligo di rispettare le Note, legge 648/96, uso fuori indicazione, codice dei medicinali, responsabilità sanitaria, prodotti difettosi, dati personali, dispositivi medici, diritto d'autore |
| Pagine AIFA sul contesto e loro documenti | aifa.gov.it        | 22 pagine e 121 documenti, 107 copiati: registri e piani terapeutici, elenchi di classe A e H, liste di trasparenza, legge 648/96, fondo 5%, innovativi, carenti, biosimilari, note legali                                  |

Tre cose trovate in queste pagine contano per il piano:

- **Il Prontuario viene rivisto ogni anno.** Il comunicato AIFA del 2 dicembre 2026 annuncia, in base alla legge di bilancio 2026, l'uscita dalla rimborsabilità dei medicinali a base di omega-3 dal 1° gennaio. Gli omega-3 sono fra i farmaci della Nota 13: la base va riallineata subito.
- **I piani terapeutici sono molti più delle Note.** In un comunicato sul tavolo tecnico di revisione AIFA ne contava 144; Note e piani insieme riguardano circa 350 principi attivi. L'elenco AIFA scaricato ne riporta 19 gestiti sulla sua piattaforma, su 399 voci attive fra registri e piani; gli altri stanno nelle singole determine.
- **Gli atti più recenti non sono citati per numero di Gazzetta** in nessun documento delle pagine. Il controllo sulla Gazzetta del 2026 ha trovato quelli delle Note N01, 39, 74, 97 e 99; mancano ancora quelli delle Note 31, 51 e 85.

## Fonti sempre aggiornate

Hai chiesto che il sistema segua da solo i cambiamenti di documenti e norme. Il corpus ha ora un controllo eseguibile, `verifica_aggiornamenti.py`, che confronta con la copia: l'elenco delle Note, il testo di ogni pagina e i documenti che collega, dimensione e data di ogni documento (o l'impronta, nel controllo completo), il testo vigente delle norme e i numeri nuovi della Gazzetta Ufficiale alla ricerca di atti sulle Note.

Primo controllo, eseguito oggi: 615 fonti verificate, nessun cambiamento su pagine, documenti e norme; letti i 291 numeri della Gazzetta del 2026 e trovati otto atti sulle Note, fra cui quelli vigenti delle Note 39, 74, 97 e 99 e le abrogazioni delle Note 11 e 84. Il primo tentativo aveva dato un falso allarme su ogni pagina, per il riquadro delle notizie che AIFA aggiorna ogni giorno: ora il confronto lo ignora. Restano da trovare a mano gli atti del 2026 delle Note 31, 51 e 85, che la regola sul titolo non ha visto.

**Ingestion e database.** Hai chiesto che il controllo non passi da compiti pianificati su un servizio esterno, ma da un'ingestion automatica con un database nostro, e hai proposto PostgreSQL. È la scelta giusta e l'ho messa in pratica. Il database tiene fonti, versioni, controlli, rimandi, Note con le loro versioni nel tempo, cambiamenti, interpretazioni e pacchetti pubblicati; non contiene dati di pazienti. Un processo sempre acceso chiede al database quali fonti sono in scadenza, le scarica e registra l'esito.

Che cosa ho provato su un PostgreSQL vero: caricato l'intero corpus (514 fonti, 493 versioni, 41 Note, 766 rimandi, 245 voci del registro); quattordici prove delle regole, tutte superate, fra cui la sospensione dell'esito quando cambia il testo di una Nota e il collegamento di sette Note quando cambia una determina condivisa; due passate sulle fonti reali, la seconda con 64 pagine AIFA invariate su 64 e un atto della Gazzetta, reso sconosciuto apposta, ritrovato e collegato alla Nota 97. Provando sono emersi altri due falsi allarmi, corretti: il riquadro di Instagram e gli elenchi di notizie che il sito riordina a ogni richiesta. Dettagli e ciò che manca in `documentazione/ingestione-e-database.md`.

La regola è a due velocità. La consultazione si aggiorna da sola, lo stesso giorno. Gli esiti sul caso si sospendono per le Note toccate e si riaccendono solo dopo revisione e firma. Il progetto completo, con ciò che resta da costruire, è nel documento `documentazione/aggiornamento-continuo.md`.

Due fonti non si lasciano scaricare da un programma: la banca dati dei farmaci di AIFA chiude la connessione ed EUR-Lex chiede un controllo riservato ai browser. Non le ho aggirate. Per schede tecniche e dati per confezione serve un canale che AIFA ammette: i dati aperti del suo catalogo o una richiesta diretta.

## Dove sta il corpus

Tutto è nel repository del progetto, ramo `claude/elegant-carson-ep7nz6`:

- `corpus_ufficiale/`: pagine e documenti delle Note, testo estratto, indici della Gazzetta e testi degli atti, norme, pagine collegate, con manifesti, impronte, grafo e i programmi che riscaricano tutto;
- `corpus_ufficiale/aggiornamenti/`: esito e registro dei controlli sulle fonti;
- `database/`: schema PostgreSQL, primo carico del corpus e prove delle regole;
- `ingestione/`: il processo che tiene il database allineato alle fonti, con un adattatore per tipo di fonte;
- `documentazione/DIARIO.md`: il diario di lavoro, aggiornato a ogni sessione insieme ai commit;
- `documentazione/`: questo piano in capitoli, una scheda per ciascuna delle 30 Note, il registro delle ambiguità, il perimetro che tiene il sito fuori dalla qualifica di dispositivo medico, la mappa del contesto normativo con ciò che manca.

I documenti sono copie senza modifiche, con la fonte citata, per studio e senza fini di lucro: è l'uso che le note legali di AIFA ammettono. Prima di qualunque ricavo va chiesto ad AIFA il permesso scritto. Il sito pubblico dovrà comunque collegare al documento originale.

> Limiti di questa lettura. Le schede sono una prima lettura fatta da modelli, non una revisione clinica: servono a misurare il lavoro e a preparare il registro, non a dare esiti. Gli atti in Gazzetta e le norme sono stati scaricati ma non riletti per intero. Schede tecniche dei medicinali, regole regionali, schede dei registri e regolamenti europei non sono nel corpus: le prime e gli ultimi stanno su siti che rifiutano lo scarico automatico.
