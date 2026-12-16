# Le funzioni della tesi restano tutte

Hai confermato che vuoi mantenere tutto ciò che la tesi aveva impostato: decisione simbolica, spiegazione neurale con recupero dei passaggi, guida clinica su dosi, preferenze e avvertenze, tracciabilità di ogni regola, scenari «e se». Nessuna viene tolta. Cambia dove e quando ciascuna lavora, e in quale contesto può essere accesa per il pubblico.

## Decisione

Resta deterministica, ripetibile e citata. È la parte che regge a una contestazione, perché ogni esito si può ricostruire passo per passo.

## Spiegazione generata, ma una volta sola

Nel prototipo un modello da 8 miliardi di parametri scrive la spiegazione a ogni richiesta, in 14 secondi, con errori che vengono poi ripuliti. Il dato utile della tesi è che un quarto delle spiegazioni è identico: la spiegazione dipende da *quali regole sono scattate e con quale esito*, non dal paziente. Questo si può sfruttare fino in fondo.

- **Firma della traccia.** Per ogni versione di Nota, farmaco e combinazione di esiti delle regole c'è una firma. Le combinazioni raggiungibili sono finite e si possono elencare in automatico: per quattro Note, alcune centinaia o poche migliaia.
- **Generazione alla costruzione.** Per ogni firma un modello di frontiera scrive la spiegazione avendo davanti regole, citazioni letterali e testo della Nota. Si può usare il recupero semantico della tesi per portare nel contesto i passaggi di supporto.
- **Verifica prima della pubblicazione.** I numeri e i nomi di farmaco della spiegazione devono coincidere con quelli della traccia (controllo esatto). Ogni frase deve essere sostenuta da una citazione, giudicata da un secondo modello diverso. Un campione è letto da un clinico. Ciò che non passa non si pubblica.
- **A ogni uso.** Il browser cerca la firma e mostra il testo approvato, inserendo i valori del paziente in punti prefissati. Nessuna attesa, nessun costo, nessun dato inviato.
- **Riserva.** Se una firma non ha un testo approvato, il sistema compone la spiegazione dalle descrizioni delle regole e lo dichiara.

Così la parte neurale resta, misurabile con gli stessi indicatori della tesi, e il suo punto debole (fedeltà non garantita al momento della risposta) viene spostato dove c'è tempo per controllare.

## Altri lavori per i modelli

| Lavoro                                                                      | Quando                               | Controllo                                                                                 |
|-----------------------------------------------------------------------------|--------------------------------------|-------------------------------------------------------------------------------------------|
| **Formalizzatore**: propone regole, variabili e casi dal documento          | Alla costruzione                     | Citazioni verificate dal programma, seconda formalizzazione, firma clinica                |
| **Lettore di tabelle e immagini**: trascrive tabelle come quella delle dosi | Alla costruzione                     | Due letture con strumenti diversi, confronto, ritaglio dell'immagine allegato alla regola |
| **Agente dei documenti**: trova e segue i rimandi                           | Periodico                            | Ogni rimando verificato in modo deterministico (sezione successiva)                       |
| **Analista delle modifiche**: distingue un refuso da un cambio di criterio  | A ogni cambiamento                   | Non pubblica: apre una richiesta di revisione                                             |
| **Consultazione**: risponde a domande sul testo delle Note                  | A richiesta, senza dati del paziente | Solo citazioni con collegamento; risposte frequenti conservate                            |
