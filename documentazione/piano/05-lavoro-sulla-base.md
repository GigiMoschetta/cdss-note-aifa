# Lavoro sulla base

## 1 · Separare tre risposte che oggi sono mescolate

È la correzione concettuale più importante emersa dalla verifica. Una Nota contiene un riquadro che fissa le condizioni di rimborso e un testo di accompagnamento con controindicazioni, avvertenze e dosi. Oggi il motore usa le controindicazioni per negare il rimborso. Il nuovo esito ha tre canali indipendenti, ciascuno con le proprie citazioni:

| Canale             | Domanda                                                          | Da dove viene                                                    | Valori                                                                                     |
|--------------------|------------------------------------------------------------------|------------------------------------------------------------------|--------------------------------------------------------------------------------------------|
| **Rimborsabilità** | Il SSN paga questo farmaco per questo paziente?                  | Solo riquadro prescrittivo e atto                                | Rimborsabile per l'indicazione X · non rimborsabile · non determinabile · fuori dalla Nota |
| **Sicurezza**      | La Nota segnala controindicazioni o cautele per questo paziente? | Testo di accompagnamento e, dove la Nota rimanda, scheda tecnica | Controindicato secondo la Nota · cautela · nulla da segnalare · non valutabile             |
| **Dose**           | Quale dose indica la Nota?                                       | Tabelle e allegati                                               | Standard · ridotta · non raccomandato · non valutabile per dato mancante                   |

Nella versione pubblica si calcola sul paziente solo il primo canale. Sicurezza e dose compaiono come testo della Nota, non applicato ai dati inseriti; il loro calcolo resta nell'ambiente di ricerca.

«Fuori dalla Nota» è un quarto esito necessario: un anticoagulante per una trombosi venosa non è «non rimborsabile», è regolato altrove. Oggi il motore lo nega.

## 2 · Un modello delle regole all'altezza del testo

- **Indicazioni alternative.** La N01 ne ha cinque, la 13 quattro, la 66 due tabelle distinte. Ogni indicazione ha i propri farmaci, criteri, durata e rivalutazioni; l'esito dice quale è soddisfatta.
- **Farmaco legato alla Nota per confezione.** Si parte dalle liste AIFA dei farmaci di classe A con codice AIC, via di somministrazione e Nota associata. Spariscono l'elenco scritto a mano e gli errori sui nomi commerciali.
- **Durate, tempi e rivalutazioni.** «4–8 settimane», «almeno tre mesi di dieta», «rivalutare ogni 6–12 mesi» sono condizioni di prima classe.
- **Intervalli senza buchi.** Fasce definite come semiaperte sui numeri reali, con un controllo che verifica che ogni valore possibile cada in una fascia sola.
- **Punteggi dichiarati.** CHA₂DS₂-VASc, categoria di rischio cardiovascolare e clearance di Cockcroft-Gault diventano definizioni nel pacchetto di regole, con unità e intervalli.
- **Un solo significato per «non so».** Dato assente e dato dichiarato ignoto valgono entrambi ignoto. Falso si ottiene solo con una risposta.
- **Dichiarazioni del medico.** I termini di giudizio diventano domande esplicite con il testo della Nota accanto, registrate come dichiarazione di chi prescrive.
- **Tempo.** Ogni pacchetto ha «valido dal» e «valido fino al»; si può valutare a una data passata.

## 3 · Riscrivere le quattro Note con il metodo nuovo

1.  **Congelare le fonti**: atti vigenti e documenti collegati, con impronta e data (controllo 1).
2.  **Segmentare** ogni documento in frasi prescrittive numerate, tabelle comprese (controllo 2).
3.  **Compilare il registro delle interpretazioni** con il revisore clinico prima di scrivere regole. Le prime voci sono già note: soglie dell'apixaban, punteggio 5%, lettura della casella del dabigatran fra 75 e 80 anni, VFG sotto 15 con inibitori del fattore Xa, «età avanzata», nimesulide in seconda linea.
4.  **Prima formalizzazione**, poi **seconda formalizzazione indipendente** fatta da un'altra persona o da un modello diverso che non vede la prima.
5.  **Confronto automatico** su pazienti generati, compresi quelli costruiti sul confine di ogni soglia. Ogni disaccordo va al clinico.
6.  **Casi attesi scritti da clinici**, almeno due per Nota, a partire da situazioni reali di ambulatorio.
7.  **Firma** regola per regola, con PDF a sinistra e regola in italiano a destra.

## 4 · Motore

- Correzione della sospensione: un'eccezione ignota rende ignota anche l'inclusione che dipende da essa.
- Validazione degli ingressi con errori espliciti (controllo 7).
- Proprietà di prudenza verificata a ogni modifica con prove generate (controllo 6).
- Test di alterazione sulle regole (controllo 9).
- I test attuali diventano vettori di conformità in JSON, indipendenti dal linguaggio, pronti per la versione che gira nel browser.

## 5 · Pulizia del progetto

- Un solo elenco delle Note, letto dai pacchetti; oggi è ripetuto in una trentina di file.
- File mancanti ripristinati o riferimenti rimossi; percorso Docker coerente; integrazione continua che esegue tutti i controlli a ogni modifica.
- Tesi e documentazione allineate ai numeri reali.
