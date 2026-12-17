# Web app e verifica: che cosa esiste oggi

Questa sezione non è progetto: descrive ciò che è stato costruito e provato. Sta nella cartella `sito/` del repository. Il resoconto completo è in `documentazione/analisi-approfondita.md`.

## Che cosa vede il medico

- **Una casella di ricerca**: nome del farmaco o numero di Nota. 205 principi attivi, 30 Note in vigore e 11 abolite.
- **Una pagina per Nota**: farmaci, condizioni, chi prescrive, documenti ufficiali con il collegamento alla fonte.
- **Verifica guidata** su quattro Note: farmaco, indicazione, poche domande con la risposta «non so» sempre disponibile. L'esito arriva appena i dati bastano, con ogni condizione accanto alla frase ufficiale che la fonda.
- **Verbale** da copiare in cartella: non contiene l'identità del paziente, porta l'impronta delle regole usate e chiunque può rieseguirlo.
- **Quando il sistema non sa, lo dice**: «non determinabile» con l'elenco dei dati mancanti, oppure «nessun esito» con il motivo quando le fonti non concordano.

## I sette strati di verifica

| Strato                                         | Che cosa garantisce                                                                                       | Stato                   |
|------------------------------------------------|-----------------------------------------------------------------------------------------------------------|-------------------------|
| 1 · Specifica scritta prima del codice         | Si sa che cosa il motore deve fare, compresa la precedenza fra tredici esiti                              | **\[fatto\]**           |
| 2 · Due motori indipendenti                    | Un errore di programmazione dovrebbe essere identico in due linguaggi per passare                         | **\[0 esiti diversi\]** |
| 3 · Griglia completa dei valori di confine     | Ogni soglia è provata un passo sotto, sopra e sul valore, con «non so» per ogni dato                      | **\[fatto\]**           |
| 4 · Citazioni alla lettera                     | Ogni frase citata esiste nel documento ufficiale, alla pagina indicata, e il documento è quello scaricato | **\[200 su 200\]**      |
| 5 · Doppia formalizzazione                     | Due lettori traducono la stessa Nota senza vedersi                                                        | **\[quattro Note\]**    |
| 6 · Arbitrato sul testo                        | Ogni differenza è decisa sulla frase ufficiale e messa a registro                                         | **\[fatto\]**           |
| 7 · Firma clinica legata all'impronta del file | Un clinico risponde della lettura                                                                         | **\[manca\]**           |

| Nota  | Casi provati sui due motori | Citazioni | Seconda lettura                                                |
|-------|-----------------------------|-----------|----------------------------------------------------------------|
| `97`  | 91.884                      | 35        | Nessuna differenza di sostanza                                 |
| `66`  | 6.854                       | 34        | Nessuna differenza                                             |
| `N01` | 158.399                     | 64        | Una differenza, decisa per la prima lettura                    |
| `13`  | 558.316                     | 67        | Tre punti: due decisi per la seconda lettura, uno per la prima |

## Che cosa hanno trovato i controlli

- `97` Nel testo vigente il punto C è una frase monca: «la terapia anticoagulante dovrà essere:» senza il verbo. La versione precedente diceva «iniziata». Il sistema applica la soglia e scrive l'alternativa accanto.
- `66` La pagina di AIFA elenca 26 principi attivi, l'atto in Gazzetta del 2018 ne elenca 21. Per i cinque contesi il sistema non dà alcun esito e mostra il perché.
- `13` Un comunicato AIFA annuncia l'uscita degli omega-3 dalla rimborsabilità dal 1° gennaio 2027. Il sistema dà l'esito fino al 31 dicembre con l'avviso, e dal 1° gennaio non lo dà più. Manca l'atto in Gazzetta.
- `13` La seconda lettura ha corretto la prima in due punti: il target del colesterolo LDL vale per tutte le categorie di rischio, e i fibrati non sono ammessi nel rischio basso.
- Un limite del metodo, visto sul campo: nessuno dei due lettori della Nota 97 aveva la condizione sulla protesi valvolare meccanica. Due letture uguali non sono una prova.

> **Che cosa vuol dire «corretto al 100%».** Un programma può garantire che il calcolo segua le regole e che le regole citino il testo: questo è verificato. Non può garantire che la lettura di una frase ambigua sia quella che AIFA intendeva. Lì il sistema non indovina: mostra il dubbio con la sua alternativa, oppure non dà esito. E nessuna regola va in linea senza la firma di un clinico: nella costruzione pubblica, oggi, la verifica guidata è spenta per tutte le Note.

## Che cosa non c'è ancora

- Firma clinica, parere legale, prova con medici veri.
- Le altre 26 Note in verifica guidata.
- Lettura e oscuramento dei documenti del paziente, spiegazioni generate, quale Nota riguarda una confezione.
- Attestato di freschezza firmato e guardiano.
