# Guida alle Note AIFA: la web app

Sito statico per i medici: consultazione di tutte le Note AIFA e, dove le regole esistono, verifica guidata della rimborsabilità di un caso. Tutto il calcolo avviene nel browser. Il sito non riceve e non conserva dati.

Stato: **anteprima di lavoro**. Le regole sono bozze non riviste da un clinico; il sito pubblico, oggi, non ne mostrerebbe nessuna.

## Provarlo

```bash
python3 sito/costruisci.py --anteprima
```

```bash
python3 sito/servi.py
```

Poi aprire `http://127.0.0.1:8765/`. `servi.py` usa le stesse intestazioni di sicurezza previste in produzione (`servizio/intestazioni.json`): la pagina può caricare e contattare solo se stessa.

Senza `--anteprima` si costruisce il sito pubblico: solo testi ufficiali, documenti, ricerca e ciò che una persona ha firmato.

## Che cosa c'è

| Cartella o file | Contenuto |
|---|---|
| `sorgente/` | Pagina, stile e programma dell'interfaccia. Nessuna libreria esterna, nessun carattere scaricato |
| `motore/motore.js` | Motore di valutazione usato dal browser |
| `motore/riferimento.py` | Lo stesso motore riscritto in Python, in modo indipendente: serve solo a controllare il primo |
| `motore/SPECIFICA.md` | Formato dei pacchetti di regole, logica a tre valori, ordine degli esiti |
| `regole/nota-XX.json` | Un pacchetto di regole per Nota. Oggi: 97, 66, N01, 13, tutti in bozza |
| `regole/ISTRUZIONI-FORMALIZZAZIONE.md` | Come si scrive un pacchetto a partire dal testo ufficiale |
| `regole/verifica/` | Seconda formalizzazione indipendente di ogni Nota, relazioni e arbitrato |
| `prove/verifica.py` | Tutti i controlli automatici |
| `costruisci.py` | Costruisce `dist/` dal corpus ufficiale e dai pacchetti |
| `revisioni.json` | Registro delle firme umane: senza una voce qui, nulla di interpretato entra nel sito pubblico |
| `servizio/intestazioni.json` | Intestazioni di sicurezza per il server web |

## Che cosa vede il medico

1. **Cerca** un farmaco, un numero di Nota o un'area; con Invio cerca nei testi ufficiali.
2. **Pagina della Nota**: in breve, controlla un caso, documenti, testo ufficiale, punti aperti.
3. **Controlla un caso**: sceglie il farmaco, l'uso, risponde a ciò che sa. Ogni domanda mostra la frase della Nota che la rende necessaria.
4. **Esito**: rimborsabile, non rimborsabile, non determinabile (con ciò che manca), fuori dalla Nota, nessun esito. Sempre con le condizioni una per una e la frase ufficiale.
5. **Verbale**: testo da copiare in cartella e verbale completo, senza dati identificativi. La pagina «Verifica un verbale» ripete il calcolo e segnala ogni modifica.

Il sito non calcola dosi e non valuta l'appropriatezza: decisione presa per restare fuori dalla definizione di dispositivo medico.

## Le garanzie, e come si controllano

| Garanzia | Controllo |
|---|---|
| Il motore calcola ciò che la specifica dice | `python3 sito/prove/verifica.py motore`: tabelle di verità, 18.000 casi generati confrontati fra i due motori, confini numerici, impronte |
| Ogni frase citata esiste nel testo ufficiale, alla pagina dichiarata | `verifica.py pacchetto`: confronto alla lettera con il testo del corpus |
| La fonte è quella scaricata | Impronta del file confrontata con il manifesto del corpus e con il file stesso |
| Nessun caso dà esiti diversi nei due motori | Tutte le combinazioni dei valori di confine di ogni indicazione, più «non so» |
| Un dato mancante non diventa mai un sì o un no | Proprietà controllata su ogni caso: aggiungere un dato non può ribaltare un esito già dato |
| La lettura del testo non dipende da un solo lettore | Due formalizzazioni indipendenti per Nota, confrontate con `verifica.py confronta`; le differenze sono decise sul testo e registrate in `regole/verifica/ARBITRATO.md` |
| Un pacchetto non verificato non arriva al sito | `costruisci.py` rilancia la verifica e scarta chi non passa |
| Nel sito pubblico solo regole firmate | La firma in `revisioni.json` vale per l'impronta esatta del file: una modifica dopo la firma la annulla |
| Fonti discordi o atti annunciati non producono esiti | Farmaco «sospeso», anche a partire da una data scritta nel pacchetto |
| I dati inseriti non lasciano il dispositivo | Intestazione `Content-Security-Policy` con `connect-src 'self'`; prova nel browser: nessun altro sito contattato |

Comandi:

```bash
python3 sito/prove/verifica.py motore
```

```bash
python3 sito/prove/verifica.py pacchetto sito/regole/nota-97.json sito/regole/nota-66.json sito/regole/nota-n01.json sito/regole/nota-13.json
```

```bash
python3 sito/prove/verifica.py confronta sito/regole/nota-97.json sito/regole/verifica/nota-97.B.json
```

Servono Python 3.10 o successivo e Node 20 o successivo. Nessun pacchetto da installare.

## Che cosa i controlli non dicono

- Che la lettura del testo sia quella giusta in senso clinico e regolatorio. Le due formalizzazioni partono dallo stesso vocabolario di domande e sono scritte da programmi: riducono gli errori di lettura, non sostituiscono il clinico.
- Che il testo ufficiale sia coerente. Dove non lo è, il pacchetto lo dichiara in `interpretazioni` e la pagina lo mostra in «Punti aperti».
- Che il sito sia stato provato con medici veri. Non lo è stato.

## Aggiungere una Nota

1. Scrivere il pacchetto seguendo `regole/ISTRUZIONI-FORMALIZZAZIONE.md`.
2. `verifica.py pacchetto` deve passare.
3. `python3 sito/prove/scheletro.py sito/regole/nota-XX.json` produce il vocabolario per il secondo lettore, che scrive la sua versione senza vedere la prima.
4. `verifica.py confronta`, poi arbitrato sul testo di ogni differenza di sostanza.
5. Revisione clinica; firma in `revisioni.json` con l'impronta del file.
