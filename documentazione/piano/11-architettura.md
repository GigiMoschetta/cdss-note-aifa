# Architettura

![Gli LLM lavorano fuori linea per produrre pacchetti di regole approvati da un clinico. Nel browser del medico gira solo il motore deterministico e nessun dato del paziente viene inviato.](figure/architettura.png)

*L'unica cosa che attraversa il confine è il pacchetto firmato: regole, citazioni, spiegazioni verificate. Sopra la linea c'è tempo per controllare; sotto la linea c'è solo calcolo deterministico. I due riquadri in blu sono ciò che il prototipo ha già in forma embrionale.*

Rispetto al prototipo spariscono GPU, modello linguistico in linea, base vettoriale in linea, attese di decine di secondi, ripulitura con espressioni regolari e qualunque dato sanitario sul server. Il sito è in gran parte statico e funziona anche senza rete in ambulatorio.

- **Il database delle fonti è PostgreSQL** ed è il registro di tutto ciò che sta sopra la linea: fonti, versioni, controlli, rimandi, stato di ogni Nota, cambiamenti, interpretazioni, pacchetti pubblicati. I file originali stanno in un archivio a oggetti, indirizzati per impronta; le regole restano in git, dove si rivedono e si firmano. Nessun dato di pazienti entra nel database.
- **Il sito non interroga il database.** Le pagine di consultazione vengono ricostruite dal database a ogni cambiamento e servite come pagine statiche: il costo per utente resta vicino a zero e il database non è esposto.
- **Sopra la linea** si aggiungono, rispetto allo schema: il grafo dei documenti, la lettura di tabelle e immagini, la generazione e verifica delle spiegazioni per firma.
- **Sotto la linea** si aggiunge l'area documenti: lettura, oscuramento e conferma, tutta sul dispositivo.
- **I motori sono due e si controllano a vicenda.** Quello in Python della tesi diventa il motore di riferimento e gira in casa, alla costruzione; quello nel browser è una seconda scrittura in TypeScript. Gli stessi casi passano per entrambi a ogni modifica e un disaccordo blocca la pubblicazione.
- **Le regole si controllano anche senza casi di prova.** Un programma elenca i confini di tutte le soglie di un'indicazione e verifica che ogni combinazione abbia un esito e uno solo, e che aggiungere un dato non trasformi mai un sì in un no senza passare da «non determinabile».
- **I pacchetti di regole sono firmati**; la pagina mostra versione, impronta e data dell'ultima verifica con AIFA.
