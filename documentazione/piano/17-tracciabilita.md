# Tracciabilità e osservabilità

Di ogni risposta si deve poter dire perché è stata data, mesi dopo, da parte di chi non l'ha prodotta. Il principio: **si traccia tutto ciò che il sistema sa e fa; di ciò che il medico inserisce non si traccia nulla, e la prova resta a lui**. La specifica completa è in `documentazione/tracciabilita-e-osservabilita.md`.

## La catena del perché

| Anello              | Che cosa fissa                                               | Dove vive                      | Nella tesi                             |
|---------------------|--------------------------------------------------------------|--------------------------------|----------------------------------------|
| 1\. Documento       | Il file ufficiale, con impronta, indirizzo e data di scarico | Database e archivio dei file   | Nome del PDF, senza impronta           |
| 2\. Frase           | La frase numerata dentro quella versione del documento       | Database                       | Pagina, sezione ed estratto            |
| 3\. Interpretazione | Come è stata letta una frase ambigua, da chi, quando         | Registro firmato               | Nei commenti del codice                |
| 4\. Regola          | La condizione eseguibile, con le frasi da cui deriva         | Git, con numero di versione    | Regola con ancora normativa            |
| 5\. Pacchetto       | L'insieme di regole pubblicato, immutabile e firmato         | Sito, indirizzato per impronta | Versione del catalogo                  |
| 6\. Valutazione     | Dati usati con la loro origine, regole scattate, esito       | Solo nel browser del medico    | Traccia nella risposta, non conservata |
| 7\. Verbale         | Tutto il precedente in un file che il medico conserva        | Presso il medico               | Assente                                |

## Il verbale di valutazione

- **Nasce nel browser** e non viene inviato. Il medico lo copia come testo per la cartella o lo salva come file.
- **Non contiene l'identità del paziente**: solo i valori usati, ciascuno con la sua origine (scritto dal medico, letto da un documento e confermato, dichiarato su un termine di giudizio, dichiarato non noto).
- **Basta a se stesso**: versione del pacchetto, regole con versione, frasi citate con l'impronta del documento, data della valutazione e data dell'ultima verifica delle fonti.
- **Si può rieseguire.** Una pagina «verifica un verbale» ricarica il pacchetto di allora, ripete il calcolo e dice se l'esito coincide e se nel frattempo una regola coinvolta è stata corretta.

## Ciò che si aggiunge intorno

- **Ogni domanda ha il suo perché**: accanto a ogni dato richiesto, la frase della Nota che lo rende necessario.
- **Ogni uso di un modello è registrato**: modello, versione, istruzioni, ingressi, uscita e chi ha accettato il risultato. Chi genera e chi giudica non sono mai lo stesso modello.
- **Due chiavi.** Quella che firma i pacchetti di regole sta presso una persona; quella sul server firma soltanto l'attestato di freschezza. Chi entrasse nel server non potrebbe pubblicare una regola.
- **Sigillo giornaliero** dei registri, pubblicato in git: un'alterazione successiva diventa evidente.
- **Errata e richiamo.** Una regola corretta dopo la pubblicazione resta in archivio, marcata; chi ha un verbale può verificare se era coinvolto.
- **La consultazione a domande libere parte come ricerca** nei testi ufficiali, deterministica, senza risposta generata.

## Tre piani di osservabilità

| Piano       | Che cosa si osserva                                                                                               | Che cosa non si osserva                                    |
|-------------|-------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------|
| Fabbrica    | Tutto: controlli delle fonti, cambiamenti, lavori in coda, chiamate ai modelli, revisioni, pubblicazioni, allarmi | Nulla di escluso: non contiene dati di pazienti            |
| Sito        | Conteggi aggregati delle pagine, errori del programma, versione del pacchetto servita                             | Indirizzi, identificatori, percorsi dei singoli visitatori |
| Valutazioni | Nulla, per scelta                                                                                                 | Farmaco cercato, risposte, esito: restano sul dispositivo  |

Una **pagina pubblica di stato** mostra quando ogni fonte è stata verificata l'ultima volta, quali Note sono in revisione e la validità dell'attestato di freschezza.
