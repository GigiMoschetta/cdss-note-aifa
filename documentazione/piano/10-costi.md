# Costo per utente

La qualità si paga una volta, alla costruzione; l'uso non costa quasi nulla. È una conseguenza diretta dell'architettura, non un risparmio fatto togliendo qualcosa.

| Voce                                                      | Dove gira                                                             | Costo per ogni medico in più                                                                        | Costo fisso                                                      |
|-----------------------------------------------------------|-----------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------|
| Decisione, sicurezza, dose                                | Browser del medico                                                    | Zero                                                                                                | Nessuno                                                          |
| Spiegazione                                               | Generata e verificata alla costruzione, letta dal browser             | Zero                                                                                                | Pochi euro a ogni nuova versione di una Nota                     |
| Lettura e oscuramento dei documenti                       | Browser del medico                                                    | Zero. Uno scarico di modelli di qualche decina di megabyte, una volta, solo per chi usa la funzione | Nessuno                                                          |
| Pagine del sito e pacchetti di regole                     | Rete di distribuzione di contenuti statici                            | Trascurabile: pochi megabyte, poi copia locale                                                      | Da zero a poche decine di euro al mese                           |
| Ingestion e database delle fonti                          | Server di casa, già acceso per altri progetti; non esposto a internet | Zero                                                                                                | Nessun canone. Copie di sicurezza fuori casa: pochi euro al mese |
| Lettura ottica e prima scrematura dei documenti ufficiali | Schede video di casa, a chiamata                                      | Zero                                                                                                | Corrente                                                         |
| Agente con browser e analisi delle modifiche              | Modello via API, settimanale e a ogni cambiamento                     | Zero                                                                                                | Alcune decine di euro al mese                                    |
| Consultazione a domande libere                            | Unico servizio con costo per uso                                      | Frazioni di centesimo, ridotte conservando le risposte frequenti; limite per utente                 | Variabile; può restare spenta senza toccare il resto             |
| Avvisi via email e segnalazioni                           | Piccolo servizio                                                      | Trascurabile                                                                                        | Poche decine di euro al mese                                     |

I medici di medicina generale in Italia sono qualche decina di migliaia: anche se lo usassero tutti ogni giorno, il traffico resterebbe modesto per un sito statico. **Con la fabbrica sul server di casa l'infrastruttura scende a poche decine di euro al mese**, quasi tutte per i modelli di frontiera usati alla costruzione, e non dipende dal numero di utenti. È una stima da confermare con i listini. Il prezzo del risparmio è la dipendenza da una sola macchina in casa: la regola che lo rende accettabile è nella sezione [Server di casa](18-infrastruttura.md).

I costi che contano sono altri, e sono fissi:

- **Revisione clinica**: ore di medico o farmacista per ogni Nota e per ogni modifica. È la voce che determina la qualità e non va compressa. La doppia formalizzazione automatica serve proprio a portare al clinico solo i punti di disaccordo.
- **Soggetto responsabile**: assicurazione, consulenza legale e regolatoria.
- **Certificazione**: non più necessaria per la versione pubblica, dopo la tua decisione sulle dosi. Era la voce più pesante, indicativamente da alcune decine a oltre centomila euro e uno o due anni.

Per questo il costo per utente scende soprattutto in due modi: crescendo di utenti e appoggiandosi a un soggetto che ha già struttura e assicurazione (configurazione A).
