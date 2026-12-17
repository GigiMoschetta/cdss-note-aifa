# Documenti del paziente, letti e oscurati in locale

Per «OCR di Baidu» ho inteso PaddleOCR, il motore open source di Baidu, che ha una versione ufficiale per browser. Se pensavi a un altro prodotto dimmelo: l'impianto non cambia.

## La scelta che risolve il problema giuridico

Rendere davvero anonimo un documento clinico è difficile: tolti nome e codice fiscale, restano età, sesso, date, diagnosi rare e nomi di strutture, che insieme possono ricondurre a una persona. Chi promette «anonimizzato» e poi riceve quei dati si assume un rischio. La posizione solida è un'altra: **il servizio non riceve nulla**. Documento, lettura, oscuramento e calcolo restano nel browser del medico, che tratta i dati del proprio paziente come già fa con la cartella clinica. Chi gestisce il sito non tratta dati sanitari perché non gli arrivano.

L'oscuramento conserva comunque due funzioni: dà al medico una prova visibile di cosa il sistema ha riconosciuto come identificativo, e produce una copia pulita se vuole conservarla o allegarla a una segnalazione.

## Il percorso

| \#  | Passo                                   | Cosa succede sul dispositivo                                                                                                                                                                                                                                               |
|-----|-----------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1   | **Caricamento**                         | Il medico trascina PDF, foto o file strutturati. I file sono letti in memoria; nessuna richiesta di rete parte                                                                                                                                                             |
| 2   | **Dati strutturati per primi**          | Se il file contiene dati codificati (per esempio il profilo sanitario sintetico o un referto del Fascicolo Sanitario Elettronico con il documento strutturato incorporato), i valori si leggono dai codici, senza riconoscimento ottico. Da verificare sui documenti reali |
| 3   | **Testo**                               | PDF con testo: estrazione diretta. Scansioni e foto: PaddleOCR nel browser, con accelerazione grafica dove disponibile. I modelli si scaricano una volta e restano nella memoria del browser                                                                               |
| 4   | **Riconoscimento degli identificativi** | Codice fiscale (con controllo del carattere finale), tessera sanitaria, nomi, date di nascita, indirizzi, telefoni, email, numeri di cartella, codici a barre, intestazioni delle strutture, nomi dei medici                                                               |
| 5   | **Prima conferma**                      | Il medico vede il documento con gli identificativi evidenziati, aggiunge o toglie riquadri, conferma                                                                                                                                                                       |
| 6   | **Oscuramento vero**                    | Le pagine sono ridisegnate come immagini con i riquadri pieni; testo nascosto e metadati eliminati. Un rettangolo nero sopra un testo ancora presente non è un oscuramento                                                                                                 |
| 7   | **Seconda conferma**                    | Il medico vede il risultato affiancato all'originale e un riepilogo di cosa è stato tolto                                                                                                                                                                                  |
| 8   | **Estrazione dei valori clinici**       | Per ogni variabile che serve alla Nota scelta: valore, unità, data dell'esame e ritaglio dell'immagine da cui proviene                                                                                                                                                     |
| 9   | **Conferma dei valori**                 | Il medico conferma o corregge ogni valore decisivo. Solo i valori confermati entrano nel motore, come dichiarazione del medico                                                                                                                                             |
| 10  | **Chiusura**                            | Alla chiusura della scheda tutto viene cancellato. Nessun salvataggio se il medico non lo chiede                                                                                                                                                                           |

## Come il medico verifica che nulla esca

- **Blocco tecnico.** Dopo il caricamento della pagina, le regole di sicurezza del sito vietano al browser qualunque connessione in uscita dall'area documenti.
- **Prova a portata di mano.** La funzione lavora anche senza rete: il medico può attivare la modalità aereo e vedere che tutto funziona.
- **Indicatore.** Un contatore visibile delle richieste di rete partite durante la sessione: deve restare a zero.
- **Codice pubblico** della parte che gira nel browser, con verifica indipendente periodica.

## Punti da trattare da specialista

- **Un errore di lettura su un numero è un rischio clinico.** «1,5» letto «15» cambia una dose. Contromisure: ritaglio dell'immagine accanto a ogni valore, unità obbligatoria, intervalli plausibili, data dell'esame in evidenza, conferma manuale, e nessun valore letto in automatico che arrivi alla dose senza conferma.
- **Diagnosi e storia clinica sono testo libero.** Si propongono candidati da dizionari e codici, con il passaggio evidenziato; decide il medico. Un modello linguistico in locale per interpretare la prosa è una ricerca successiva: oggi nel browser sarebbe lento e poco affidabile.
- **Se un giorno qualcosa dovrà partire** (una segnalazione con il caso allegato), partono solo le variabili confermate, con età in fasce, senza testo libero, con consenso esplicito; e vanno comunque trattate come dati personali.
- **Sicurezza del dispositivo.** Il rischio residuo è il computer dello studio. Nulla viene scritto su disco per impostazione predefinita.
- **Effetto regolatorio.** Con le dosi fuori dal pubblico, la lettura dei documenti alimenta solo la verifica della rimborsabilità. Il riconoscimento ottico resta un modello appreso: se un giorno alimentasse una funzione clinica pubblica, il prodotto potrebbe rientrare nelle regole europee sui sistemi di intelligenza artificiale ad alto rischio. Oggi quel problema non si pone.
- **Valutazione d'impatto sulla protezione dei dati** da redigere comunque, per documentare che il servizio non riceve dati.
