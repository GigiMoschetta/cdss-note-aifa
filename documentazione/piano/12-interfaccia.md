# Interfaccia: dal dimostratore allo strumento da ambulatorio

La demo mostra a una commissione di laurea come ragiona il sistema: pazienti precaricati, identificativi di regola, fasi, valori di verità. Un medico in visita ha un paziente davanti, due minuti e spesso un altro programma aperto. Non esiste oggi un modo per inserire un caso vero, dosi e avvertenze non compaiono mai a schermo e su telefono l'intestazione si rompe. Il progetto riparte da quattro gesti.

## 1 · «Posso prescriverlo?»

- Una sola casella: nome commerciale, principio attivo o numero di Nota, tollerante agli errori di battitura. Il sistema ricava la confezione e le Note che la riguardano.
- Una domanda alla volta, partendo da quella che più sposta l'esito. Appena il motore può decidere, si ferma. È l'elenco dei dati mancanti decisivi, che il motore già calcola, usato per guidare il colloquio.
- «Non so» è sempre una risposta valida.
- Esito in una schermata: rimborsabilità con l'indicazione soddisfatta, gli obblighi, il motivo in una frase e la citazione letterale, che si apre sulla pagina del documento ufficiale e sulla catena dei rimandi.
- Sotto, separato e intitolato «Cosa dice la Nota su dosi e avvertenze»: il testo e le tabelle ufficiali, uguali per ogni paziente, con rimando alla scheda tecnica. Nell'ambiente di ricerca lo stesso spazio ospita i riquadri di sicurezza e dose calcolati sul caso.
- Copia la motivazione per la cartella; cambia una risposta e l'esito si aggiorna; apri il ragionamento completo.

## 2 · «Ho già i documenti»

- Area di caricamento con il percorso descritto sopra: identificativi evidenziati, anteprima oscurata, valori proposti con il ritaglio accanto, conferma.
- I valori confermati compilano le domande; il medico vede quali risposte vengono da un documento e quali ha dato lui.

## 3 · «Cosa dice la Nota?»

- Una pagina per Nota, più leggibile del PDF: indicazioni, farmaci, obblighi, cosa è cambiato e quando, documenti ufficiali collegati.
- Una pagina per farmaco. Sono le pagine che un medico trova da un motore di ricerca: la crescita passa da qui.

## 4 · «Cosa è cambiato?»

- Storico pubblico delle modifiche e avviso via email per le Note seguite. È il motivo per tornare.

## Regole di progetto

- Nessun accesso per l'uso principale. Un profilo serve solo per avvisi e preferiti.
- Prima il telefono; utilizzabile da tastiera; installabile; funzionante senza rete.
- Linguaggio del medico. Identificativi e valori di verità stanno nel dettaglio.
- «Segnala un errore» su ogni regola e ogni esito.
- Sempre visibili: versione della norma, data dell'ultima verifica, natura di supporto dello strumento.
- Prototipo provato con cinque–otto medici di base prima di scrivere il codice; prove d'uso registrate, che servono anche al fascicolo tecnico.
