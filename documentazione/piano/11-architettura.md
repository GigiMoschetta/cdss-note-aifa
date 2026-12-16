# Architettura

![Gli LLM lavorano fuori linea per produrre pacchetti di regole approvati da un clinico. Nel browser del medico gira solo il motore deterministico e nessun dato del paziente viene inviato.](figure/architettura.png)

*L'unica cosa che attraversa il confine è il pacchetto firmato: regole, citazioni, spiegazioni verificate. Sopra la linea c'è tempo per controllare; sotto la linea c'è solo calcolo deterministico. I due riquadri in blu sono ciò che il prototipo ha già in forma embrionale.*

Rispetto al prototipo spariscono GPU, modello linguistico in linea, base vettoriale in linea, attese di decine di secondi, ripulitura con espressioni regolari e qualunque dato sanitario sul server. Il sito è in gran parte statico e funziona anche senza rete in ambulatorio.

- **Sopra la linea** si aggiungono, rispetto allo schema: il grafo dei documenti, la lettura di tabelle e immagini, la generazione e verifica delle spiegazioni per firma.
- **Sotto la linea** si aggiunge l'area documenti: lettura, oscuramento e conferma, tutta sul dispositivo.
- **Il motore viene riscritto in TypeScript** per girare nel browser. È piccolo, e i vettori di conformità ricavati dai test attuali garantiscono che si comporti come quello in Python.
- **I pacchetti di regole sono firmati**; la pagina mostra versione, impronta e data dell'ultima verifica con AIFA.
