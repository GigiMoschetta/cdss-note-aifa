# Catena dei documenti e agente con browser

Hai ragione sul problema: una Nota non è un documento, è il nodo di una rete. La verifica di oggi lo mostra bene. Il PDF della Nota 97 non contiene la propria data; la data sta nella pagina web e nella determina; la determina sostituisce l'allegato di un'altra determina del 2020; le dosi rimandano alle schede tecniche dei singoli farmaci; e le domande e risposte ufficiali sulla N01 definiscono «terapia con anticoagulanti» citando proprio i farmaci della Nota 97.

![Rete dei documenti della Nota 97: la pagina AIFA collega il testo in vigore e la determina; il testo rimanda agli allegati, alle schede tecniche e a fonti scientifiche; le domande e risposte sulla Nota N01 rimandano ai farmaci della Nota 97.](figure/catena-nota-97.png)

*Rimandi osservati oggi sui documenti ufficiali. Linea continua: rimando che cambia ciò che il medico deve fare. Linea tratteggiata: evidenza scientifica. In blu il documento che il prototipo tratta come unica fonte. In basso, un rimando che arriva da un'altra Nota.*

## Il modello: un grafo di documenti

- **Nodo.** Ogni documento con indirizzo, data di scarico, impronta SHA-256, tipo (atto, testo consolidato, allegato, chiarimento ufficiale, scheda tecnica, elenco di farmaci, fonte scientifica), data di efficacia e stato (vigente, sostituito, abrogato).
- **Arco.** Ogni rimando con il passaggio esatto che lo contiene e il suo tipo: *è allegato di*, *sostituisce*, *abroga*, *rimanda per l'applicazione*, *definisce un termine*, *cita come evidenza*.
- **Chiusura normativa.** Si seguono fino in fondo tutti gli archi dei primi cinque tipi. Le citazioni scientifiche si registrano come riferimento e non si espandono: la bibliografia della Nota 13 ha 23 voci, e nessuna cambia ciò che il medico deve fare.
- **Provenienza a catena.** Ogni regola punta a un passaggio; se quel passaggio rimanda altrove, la regola porta anche il passaggio di destinazione. Il medico che apre una citazione vede il percorso: riquadro della Nota, allegato, scheda tecnica.

## Cosa fa l'agente e cosa non fa

| Passo            | Chi                                                            | Come                                                                                                                                                                                                                                                         |
|------------------|----------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Scoperta**     | Agente con browser                                             | Apre la pagina della Nota come una persona, supera avvisi e menu, raccoglie i collegamenti; legge ogni documento e ne estrae i rimandi, anche quelli scritti a parole («si veda l'Allegato 2», «determinazione n. 653/2020»)                                 |
| **Risoluzione**  | Agente con browser                                             | Cerca il documento citato su AIFA, Gazzetta Ufficiale, Normattiva, banca dati dei farmaci; usa i moduli di ricerca dove non c'è un collegamento diretto                                                                                                      |
| **Verifica**     | Programma, senza modello                                       | Il passaggio che cita deve esistere alla lettera nel documento di partenza. Il documento trovato deve contenere numero, data o titolo citati. Provenienza solo da domini ammessi. Se una verifica fallisce il rimando resta «non risolto» e va a una persona |
| **Lettura**      | Estrattore di testo, più lettura ottica per immagini e tabelle | Testo con pagina e posizione; per le tabelle due letture indipendenti e ritaglio dell'immagine conservato                                                                                                                                                    |
| **Sorveglianza** | Programma, ogni giorno                                         | Riscarica tutti i nodi della chiusura e confronta le impronte; controlla l'elenco delle Note e i provvedimenti del CdA come preavviso                                                                                                                        |
| **Seconda via**  | Agente con browser, ogni settimana e a ogni anomalia           | Rifà la scoperta da zero e confronta il grafo ottenuto con quello in uso: segnala nodi nuovi, spariti o cambiati                                                                                                                                             |
| **Impatto**      | Programma, poi modello                                         | Per ogni nodo cambiato elenca le regole le cui citazioni non coincidono più; il modello classifica il cambiamento e prepara la bozza                                                                                                                         |
| **Decisione**    | Revisore clinico                                               | Approva o respinge. Fino ad allora l'esito per quella Nota è sospeso e la pagina lo dice                                                                                                                                                                     |

**Perché questa divisione.** Un agente con browser è insostituibile per trovare e navigare, ma legge contenuti non fidati e può sbagliare o essere ingannato da ciò che legge. Per questo non ha alcun potere di scrittura: restituisce solo coppie «indirizzo e prova», ogni prova è ricontrollata da un programma, e nulla arriva al medico senza una firma. La sorveglianza quotidiana è un programma semplice, perché deve essere ripetibile e costare quasi nulla.

## Il caso che giustifica tutto: le soglie dell'apixaban

La tabella della Nota 97 scrive età \>80, peso \<60 kg, creatinina \>1,5. La scheda tecnica europea, per quanto ricordo e da rileggere alla fonte, scrive ≥80, ≤60, ≥1,5. Il prototipo ha scelto la seconda lettura annotandola come correzione della prima. Con la catena dei documenti le due fonti sono entrambe presenti, la differenza è visibile, un clinico decide quale si applica e a un paziente di 80 anni esatti il medico vede la decisione e il suo motivo.

## Confine

Seguire le schede tecniche allarga il perimetro: sono centinaia di documenti che cambiano spesso. Propongo di **sorvegliarle tutte ma formalizzarne solo i paragrafi a cui la Nota rimanda espressamente** (posologia e controindicazioni dei farmaci citati). Il resto è collegato e datato, non tradotto in regole.
