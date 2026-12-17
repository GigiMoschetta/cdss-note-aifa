# Specifica del pacchetto di regole e del motore

Formato `regole-nota/1`, motore `1.0.0`.

Questa è la definizione unica a cui si attengono le due scritture del motore: [`motore.js`](motore.js), che gira nel browser del medico, e [`riferimento.py`](riferimento.py), che gira in fabbrica. Dove il testo e il codice non coincidono è un errore del codice.

## Che cosa fa e che cosa non fa

Il motore risponde a una sola domanda: **per questo farmaco e per questa indicazione, le condizioni che la Nota pone per la rimborsabilità risultano soddisfatte dai dati inseriti?**

Non calcola punteggi clinici, non propone dosi, non valuta controindicazioni, non sceglie fra farmaci. Avvertenze e cautele della Nota sono testo, uguale per tutti.

## Logica a tre valori

Ogni condizione vale `vero`, `falso` o `non_noto`. Un dato non inserito non è mai trattato come un sì o come un no.

| Operatore | Regola (Kleene forte) |
|---|---|
| `e` | `falso` se un termine è falso; altrimenti `non_noto` se un termine è non noto; altrimenti `vero` |
| `o` | `vero` se un termine è vero; altrimenti `non_noto` se un termine è non noto; altrimenti `falso` |
| `non` | scambia vero e falso; `non_noto` resta `non_noto` |
| `almeno n di` | `vero` se i termini veri sono almeno n; `falso` se veri più non noti sono meno di n; altrimenti `non_noto` |

**Proprietà garantita (monotonia).** Se un valore è `vero` o `falso`, aggiungere altri dati non lo cambia. Quindi un esito determinato non dipende dai dati non ancora inseriti, e l'ordine di inserimento non conta.

## Espressioni

Un'espressione è un oggetto con una sola di queste chiavi.

| Forma | Significato | Tipo della variabile |
|---|---|---|
| `{"vero": "v"}` | la variabile è «sì» | booleano |
| `{"falso": "v"}` | la variabile è «no» | booleano |
| `{"cfr": "v", "op": ">=", "valore": 2}` | confronto; `op` fra `>=` `>` `<=` `<` `==` `!=` | numero |
| `{"tra": "v", "min": 65, "max": 74}` | intervallo, estremi compresi; `"min_escluso": true` o `"max_escluso": true` li esclude | numero |
| `{"in": "v", "valori": ["a", "b"]}` | la variabile vale uno dei valori | scelta |
| `{"farmaco_in": ["f1", "f2"]}` | il farmaco del caso è fra questi; sempre noto | — |
| `{"e": [ … ]}` `{"o": [ … ]}` | almeno due termini | — |
| `{"non": … }` | negazione | — |
| `{"almeno": 2, "di": [ … ]}` | almeno n termini veri | — |

Una foglia su una variabile non inserita vale `non_noto`.

## Numeri

- Ogni variabile numerica dichiara unità, minimo, massimo e numero di decimali (da 0 a 3).
- Un valore è accettato solo se sta nell'intervallo e coincide esattamente con la propria scrittura a quel numero di decimali. `0.1 + 0.2` non è `0.3` e viene respinto.
- I confronti avvengono sulla scrittura decimale, non in virgola mobile.

## Pacchetto

```json
{
  "formato": "regole-nota/1",
  "nota": "97",
  "titolo": "Anticoagulanti orali nella fibrillazione atriale non valvolare",
  "stato": "bozza",
  "fonte": { "file": "docs/….pdf", "sha256": "…", "url": "https://www.aifa.gov.it/…", "etichetta": "…", "in_vigore_dal": "2026-07-09", "atto": "…" },
  "citazioni": { "c1": { "file": "docs/….pdf", "pagina": 1, "testo": "frase copiata alla lettera" } },
  "variabili": {
    "diagnosi_confermata_ecg": { "tipo": "booleano", "etichetta": "…", "domanda": "…?", "citazione": "c2" },
    "punteggio": { "tipo": "numero", "etichetta": "…", "domanda": "…?", "unita": "punti", "min": 0, "max": 9, "decimali": 0, "aiuto": "…", "citazione": "c3" },
    "sesso": { "tipo": "scelta", "etichetta": "…", "domanda": "…?", "valori": [ { "id": "m", "etichetta": "Maschio" }, { "id": "f", "etichetta": "Femmina" } ], "citazione": "c3" }
  },
  "farmaci": [ { "id": "apixaban", "nome": "Apixaban", "gruppo": "NAO/DOAC" } ],
  "indicazioni": [
    {
      "id": "I1", "titolo": "…", "descrizione": "…", "farmaci": ["apixaban"], "citazione": "c1",
      "criteri": [ { "id": "I1.C1", "testo": "…", "condizione": { "vero": "diagnosi_confermata_ecg" }, "citazione": "c2" } ],
      "adempimenti": [ { "tipo": "prescrittore", "testo": "…", "citazione": "c5" } ]
    }
  ],
  "fuori_nota": [ { "testo": "…", "citazione": "c6" } ],
  "avvertenze": [ { "testo": "…", "citazione": "c7" } ],
  "interpretazioni": [ { "id": "int-1", "punto": "…", "lettura": "…", "alternativa": "…", "citazione": "c8" } ],
  "non_formalizzato": [ { "testo": "…", "motivo": "…", "citazione": "c9" } ]
}
```

| Campo | Regola |
|---|---|
| `stato` | `bozza`, `firmata` o `sospesa`. Una bozza non dà mai un esito, salvo permesso esplicito di chi chiama (anteprima). Un pacchetto `firmata` elenca le `firme` |
| `fonte` | il documento con il testo vigente; `sha256` e `url` devono coincidere con il manifesto del corpus |
| `citazioni` | `file` è un percorso dentro `corpus_ufficiale/`: `docs/….pdf` (con `pagina`), `pages/nota-XX.html` o `gu_atti/XXXXXXXX.txt`. `testo` deve trovarsi alla lettera nel testo estratto, a meno di spazi e ritorni a capo |
| `variabili` | ogni variabile ha `etichetta`, `domanda` e la `citazione` della frase che la rende necessaria. `giudizio: true` segnala un termine che la Nota non definisce e che il medico dichiara |
| `farmaci` | `id`, `nome`, facoltativo `gruppo`. Facoltativo `sospeso: {motivo, citazione}`: le fonti ufficiali non concordano sul fatto che il farmaco sia nella Nota, oppure un atto annunciato ne cambia il regime; per quel farmaco il motore non dà alcun esito finché una persona non decide. Con `dal` (data `AAAA-MM-GG`) la sospensione comincia quel giorno: le date si confrontano come testo con `opzioni.oggi`, la data del giorno dichiarata da chi chiama |
| `indicazioni` | alternative fra loro: il medico ne sceglie una. I `criteri` di un'indicazione devono essere tutti veri |
| `criteri` | ogni criterio ha il testo leggibile, la condizione e la citazione |
| `adempimenti` | `tipo` fra `prescrittore`, `piano_terapeutico`, `scheda`, `durata`, `rivalutazione`, `ricetta`, `altro`. Con `se` vale solo quando la condizione non è falsa |
| `fuori_nota` | usi che il testo dichiara fuori dalla Nota |
| `avvertenze` | testo della Nota mostrato a tutti: non entra nell'esito |
| `interpretazioni` | ogni punto in cui il testo ammette più letture: la lettura scelta e l'alternativa |
| `non_formalizzato` | parti del testo prescrittivo che il pacchetto non traduce in condizioni, con il motivo |

## Esiti

`valuta(pacchetto, caso, opzioni)` con `caso = { farmaco, indicazione, valori }` restituisce uno e un solo esito. I controlli avvengono in quest'ordine.

| # | Condizione | Esito | Motivo |
|---|---|---|---|
| 1 | formato sconosciuto | `non_coperto` | `formato_non_riconosciuto` |
| 2 | pacchetto `sospesa` | `nota_sospesa` | `nota_in_revisione` |
| 3 | `opzioni.fonti_verificate` è `false` | `nota_sospesa` | `fonti_non_verificate` |
| 4 | pacchetto non firmato, senza `opzioni.ammetti_bozza` | `non_coperto` | `regole_non_firmate` |
| 5 | un dato non rispetta tipo, intervallo o decimali | `ingresso_non_valido` | `dati_non_validi` |
| 6 | il farmaco non è fra quelli della Nota | `fuori_nota` | `farmaco_non_in_nota` |
| 7 | il farmaco è segnato `sospeso` nel pacchetto; se la sospensione ha `dal`, solo quando `opzioni.oggi` è quel giorno o un giorno successivo, oppure manca o è scritta male | `nota_sospesa` | `farmaco_sospeso` |
| 8 | indicazione `altro` | `fuori_nota` | `uso_non_regolato_dalla_nota` |
| 9 | indicazione inesistente | `ingresso_non_valido` | `indicazione_sconosciuta` |
| 10 | il farmaco non è previsto per l'indicazione | `non_rimborsabile` | `farmaco_non_previsto_per_indicazione` |
| 11 | un criterio è falso | `non_rimborsabile` | `criterio_non_soddisfatto` |
| 12 | nessun criterio falso, almeno uno non noto | `non_determinabile` | `dati_mancanti` |
| 13 | tutti i criteri veri | `rimborsabile` | `criteri_soddisfatti` |

Con l'esito 11 il campo `mancanti` elenca le variabili non inserite che possono ancora cambiare l'esito, e solo quelle. Con l'esito 12 il campo `adempimenti` elenca gli adempimenti che valgono per il caso.

## Verifiche

`python3 sito/prove/verifica.py motore` controlla tavole di verità, monotonia e coerenza dei dati mancanti su espressioni generate, e l'accordo fra le due scritture.

`python3 sito/prove/verifica.py pacchetto <file>` controlla, per un pacchetto:

1. la struttura e i riferimenti;
2. ogni citazione alla lettera sul testo ufficiale, alla pagina dichiarata;
3. l'impronta e l'indirizzo della fonte contro il manifesto del corpus;
4. per ogni indicazione, tutte le combinazioni dei valori di confine di ogni variabile (ogni soglia, un passo sotto e uno sopra, minimo, massimo, «non noto»): esiste un caso rimborsabile e uno non rimborsabile, ogni criterio può essere vero e falso, ogni variabile può cambiare l'esito, la monotonia vale;
5. che una bozza non dia esiti senza permesso e che ogni dato non valido sia respinto;
6. che le due scritture del motore diano lo stesso risultato su ogni caso.

`python3 sito/prove/verifica.py confronta A.json B.json` confronta due formalizzazioni indipendenti della stessa Nota su tutte le combinazioni e mostra i casi in cui divergono.
