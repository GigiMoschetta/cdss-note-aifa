# Dove gira il servizio: un VPS in Italia, il server di casa come guardiano

Hai detto che al posto del server di casa forse compreresti un VPS. È la scelta che raccomando. Qui c'è il progetto; i passi, ciascuno con la sua verifica, sono in `documentazione/infrastruttura.md`, che conserva anche la variante «tutto in casa». Non è stato eseguito nulla su nessun server.

| Domanda                                 | Server di casa                                   | VPS in un datacenter italiano                                        |
|-----------------------------------------|--------------------------------------------------|----------------------------------------------------------------------|
| Può servire il sito pubblico            | No: non è esposto a internet, e non deve esserlo | Sì, con indirizzo fisso e certificato                                |
| Continuità                              | Corrente e linea di casa                         | Alimentazione e rete del datacenter                                  |
| Intestazioni di sicurezza scelte da noi | Dipende dal servizio esterno di pagine statiche  | Sì: è la garanzia tecnica che i dati inseriti non lascino il browser |
| Contratto sul trattamento dei dati      | Con il servizio esterno                          | Con un solo fornitore, in Italia                                     |
| Costo                                   | Già pagato                                       | Pochi euro al mese; prezzi da verificare sul sito del fornitore      |
| Superficie d'attacco                    | Nessuna porta aperta                             | Una macchina esposta, da tenere aggiornata                           |

| Dove               | Che cosa fa                                                                                                                                                                 |
|--------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| VPS                | Serve il sito con le intestazioni di sicurezza; PostgreSQL e ingestion in ascolto solo all'interno; lettura ottica su processore                                            |
| Tuo computer       | Firma i pacchetti di regole e l'etichetta di rilascio. La chiave non sta mai sul VPS                                                                                        |
| Server di casa     | Guardiano: scarica il sito da fuori e confronta le impronte dei file con quelle pubblicate; controlla freschezza e certificato; tiene la seconda copia di sicurezza cifrata |
| Browser del medico | Motore, domande, verbale. Non invia nulla                                                                                                                                   |

> **Il rilascio è un prelievo, non una spinta.** Il VPS scarica dal repository l'etichetta firmata, ne controlla la firma e solo allora pubblica. Sul VPS non c'è nessuna credenziale che permetta di scrivere altrove, e nessuna macchina esterna ha una credenziale per scrivere sul VPS.

- **Dimensione**: 2 processori virtuali, 4 GB di memoria, 40 GB di disco bastano per sito, database e ingestion.
- **Riservatezza**: l'indirizzo IP nei registri di accesso è un dato personale. Non lo registriamo, oppure lo tronchiamo. Nessun cookie, nessuna statistica di terzi. Contratto di responsabile del trattamento con il fornitore.
- **Limite dichiarato**: chi prendesse il controllo del VPS potrebbe servire un programma modificato. Il guardiano se ne accorge e avvisa; non lo impedisce. È il motivo per cui il guardiano sta su un'altra macchina e in un'altra rete.
- **Attestato di freschezza**: resta. A ogni passata riuscita dell'ingestion si pubblica «fonti verificate fino a questo momento»; se è più vecchio della durata stabilita (proposta: 72 ore) il sito mostra solo la consultazione e dice perché. Non è ancora costruito.
