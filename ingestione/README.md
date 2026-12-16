# Ingestion

Il processo che tiene il database allineato alle fonti ufficiali. Non è un compito pianificato su un servizio esterno: resta in esecuzione e chiede al database che cosa va ricontrollato.

Il progetto, le scelte e ciò che è stato provato sono in [documentazione/ingestione-e-database.md](../documentazione/ingestione-e-database.md).

| File | Che cosa fa |
|---|---|
| [`ingestione.py`](ingestione.py) | Il ciclo: prende la prossima fonte in scadenza, la scarica, registra l'esito, cerca fonti nuove |
| [`adattatori.py`](adattatori.py) | Per ogni tipo di fonte: come si scarica e come si calcola l'impronta del contenuto |

## Uso

Una passata sulle fonti in scadenza:

```bash
python3 ingestione/ingestione.py "dbname=noteaifa" --archivio /percorso/archivio --una-passata
```

In esecuzione continua:

```bash
python3 ingestione/ingestione.py "dbname=noteaifa" --archivio /percorso/archivio
```

`--max N` limita il numero di fonti; `--attesa SECONDI` è la pausa quando non c'è nulla in scadenza. Servono `psycopg`, `curl` e `pdftotext`.

## Regole

- Fra due richieste allo stesso sito passa almeno un secondo.
- Un sito che non risponde non è un documento cambiato: si registra il tentativo fallito e si riprova.
- Un errore nella lettura di una fonte non ferma il processo e non apre cambiamenti.
- I siti che rifiutano l'accesso automatico non vengono aggirati: la fonte resta segnata come bloccata.
- Il processo non decide nulla sugli esiti: registra i fatti, e il database applica le sue regole.

## Aggiungere una fonte

1. Scrivere in `adattatori.py` una funzione che, data la riga di `source`, ritorna un `Esito` con file originale, impronta e testo.
2. Aggiungerla al dizionario `ADATTATORI`.
3. Inserire le righe in `source` con quel nome di adattatore e la frequenza voluta.
