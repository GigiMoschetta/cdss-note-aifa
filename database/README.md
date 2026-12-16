# Database delle fonti

PostgreSQL è il registro del sistema: fonti ufficiali, loro versioni, controlli eseguiti, rimandi, Note e loro stato, cambiamenti, interpretazioni, pacchetti di regole pubblicati, coda dei lavori. Non contiene dati di pazienti.

Il progetto, le scelte e ciò che è stato provato sono in [documentazione/ingestione-e-database.md](../documentazione/ingestione-e-database.md).

| File | Che cosa fa |
|---|---|
| [`schema.sql`](schema.sql) | Crea tabelle, viste, funzioni e trigger. PostgreSQL 16 |
| [`importa_corpus.py`](importa_corpus.py) | Primo carico: porta nel database la copia che sta in `corpus_ufficiale/`. Va eseguito su un database vuoto |
| [`prova_regole.sql`](prova_regole.sql) | Quattordici prove delle regole scritte nel database. Gira in una transazione che alla fine viene annullata |

## Uso

Dalla radice del repository, con un database vuoto di nome `noteaifa`:

```bash
psql -v ON_ERROR_STOP=1 -d noteaifa -f database/schema.sql
```

```bash
python3 database/importa_corpus.py "dbname=noteaifa" corpus_ufficiale
```

```bash
psql -v ON_ERROR_STOP=1 -d noteaifa -f database/prova_regole.sql
```

Serve `pip install "psycopg[binary]"`. Il primo carico calcola le impronte con le stesse funzioni dell'ingestion ([`../ingestione/adattatori.py`](../ingestione/adattatori.py)): così il primo controllo dal vivo trova le fonti invariate.

## Tre domande che il database sa già rispondere

Che cosa va ricontrollato adesso:

```sql
SELECT url, next_check_at FROM source_due;
```

In che stato è ogni Nota e da quando:

```sql
SELECT code, legal_status, state, state_since, state_reason FROM note_current ORDER BY code;
```

Dove si parla di un argomento nei testi ufficiali:

```sql
SELECT s.url, c.page, ts_headline('italian', c.body, q)
FROM websearch_to_tsquery('italian', 'fibrillazione atriale non valvolare') q,
     document_chunk c
     JOIN document_version v ON v.id = c.version_id
     JOIN source s ON s.id = v.source_id
WHERE c.tsv @@ q
ORDER BY ts_rank(c.tsv, q) DESC
LIMIT 10;
```

## Convenzioni

- Nomi di tabelle e colonne in inglese, come nel codice; il significato è nei `COMMENT` dello schema.
- `document_version` e `source_check` sono a sola aggiunta: un trigger rifiuta cancellazioni e riscritture.
- Si scrive un controllo solo con la funzione `register_check`: è lei che crea versioni, apre cambiamenti e sospende gli esiti.
- Lo stato attuale di una Nota è l'ultima riga di `note_state`.
