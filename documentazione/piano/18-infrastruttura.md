# Server di casa: fabbrica in casa, vetrina fuori

Hai chiesto di usare il tuo server di casa. Ne ho letto la descrizione senza eseguire nulla. Qui c'è il progetto; i passi, ciascuno con la sua verifica, sono in `documentazione/infrastruttura.md`. I dettagli della tua rete restano nel tuo repository privato e non compaiono in questo, che è pubblico.

| Caratteristica del server                               | Conseguenza per il progetto                                                      |
|---------------------------------------------------------|----------------------------------------------------------------------------------|
| Non è raggiungibile da internet e non ha porte aperte   | Non può ospitare il sito pubblico. Ospita ciò che non deve essere esposto        |
| È in casa: corrente e linea possono mancare             | Il sito pubblico non deve dipendere dal server per restare in linea              |
| Ospita già altri servizi, con memoria limitata          | Tetto di circa 3 GB per tutto il progetto; nessun modello linguistico sul server |
| Le schede video sono su altre macchine di casa          | Lettura ottica e modelli locali prelevano i lavori dalla coda quando sono accese |
| Le copie di sicurezza fuori casa non sono ancora attive | Vanno attivate prima di mettere in esercizio il database                         |

| Dove                                                     | Che cosa gira                                                                               | Esposto a internet             |
|----------------------------------------------------------|---------------------------------------------------------------------------------------------|--------------------------------|
| Server di casa                                           | PostgreSQL, ingestion, esecutori dei lavori, interfaccia di revisione, costruzione del sito | No. Solo connessioni in uscita |
| Altre macchine di casa                                   | Lettura ottica e modelli locali, a chiamata                                                 | No                             |
| Servizio esterno di pagine statiche, con dominio proprio | Sito di consultazione, pacchetti firmati, attestato di freschezza, pagina di stato          | Sì, ed è l'unica parte         |
| Browser del medico                                       | Motore, domande, verbale, lettura dei documenti del paziente                                | Non invia nulla                |

> **Attestato di freschezza.** A ogni passata riuscita il server firma e pubblica una dichiarazione breve: «fonti verificate fino a questo momento, pacchetto in vigore questo». Il browser la controlla prima di dare un esito sul caso. Se è più vecchia della durata stabilita (proposta: 72 ore) il sito mostra solo la consultazione e dice perché. Un guasto in casa non lascia in linea esiti non più verificati.

- **Il sito esce di casa con una spinta dal server** verso il servizio esterno, con una credenziale che può solo pubblicare lì. Nessun esecutore automatico di casa viene collegato a questo repository pubblico.
- **Quattro servizi**, ciascuno nel suo contenitore con versione fissata e limite di memoria: database, ingestion, lavori, revisione.
- **Limiti dichiarati**: una sola macchina; manutenzione ridotta al minimo; la rete privata gratuita che collega le macchine è per uso non commerciale. Quando il servizio avrà utenti paganti o un soggetto responsabile, la fabbrica si sposta su un server in affitto senza cambiare nulla del resto.
