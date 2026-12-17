# Registro dell'arbitrato fra le due formalizzazioni

Ogni Nota è stata tradotta in regole due volte, da due lettori che non si sono visti.
Il primo (A) ha scritto il pacchetto `sito/regole/nota-XX.json`.
Il secondo (B) ha ricevuto solo lo «scheletro» (`nota-XX.scheletro.json`: nomi dei farmaci, delle indicazioni e delle variabili, senza le condizioni) e il testo ufficiale, e ha scritto `nota-XX.B.json`.
Le due versioni sono poi state fatte girare sugli stessi casi con `verifica.py confronta`.

Dove danno esiti diversi, si torna al testo ufficiale e si decide. Questo file è il registro di quelle decisioni.

**Chi ha deciso.** Le due formalizzazioni e l'arbitrato sono stati fatti con un assistente AI, non da un clinico. L'arbitrato decide quale lettura è più aderente al testo; non dice che la lettura è clinicamente giusta. Ogni punto qui sotto resta da confermare in revisione clinica, e tutti i pacchetti sono in stato di bozza.

## Come si legge il confronto

- **Differenza di sostanza**: sugli stessi dati completi, una versione dice «rimborsabile» e l'altra «non rimborsabile» (o un altro esito definitivo diverso). Va decisa sul testo.
- **Differenza di forma**: a dati incompleti, una versione risponde già e l'altra dice ancora «non determinabile». Non cambia l'esito a dati completi; dipende da come sono scritte le condizioni.
- I farmaci sospesi (nessun esito) sono esclusi dal confronto.

## Risultato in breve

| Nota | Casi confrontati | Sostanza, prima dell'arbitrato | Deciso a favore di | Sostanza, dopo |
|---|---|---|---|---|
| 97 | 91.854 (tutte le combinazioni) | 0 | — | 0 |
| 66 | 7.398 (tutte le combinazioni) | 0 | — | 0 |
| N01 | 404.290 (I3 a campione) | 25, tutte nell'indicazione I6 | A | 0 |
| 13 | 764.797 (I3 e I4 a campione) | in sette indicazioni su dodici | B su due punti, A su uno | 0 |

Per ripetere:

```bash
python3 sito/prove/verifica.py confronta sito/regole/nota-97.json  sito/regole/verifica/nota-97.B.json
python3 sito/prove/verifica.py confronta sito/regole/nota-66.json  sito/regole/verifica/nota-66.B.json
python3 sito/prove/verifica.py confronta sito/regole/nota-n01.json sito/regole/verifica/nota-n01.B.arbitrata.json
python3 sito/prove/verifica.py confronta sito/regole/nota-13.json  sito/regole/verifica/nota-13.B.arbitrata.json
```

Tutte e quattro devono finire con «le due formalizzazioni coincidono nella sostanza».

I file `nota-XX.B.json` sono la seconda lettura com'è stata consegnata e non vanno toccati.
I file `nota-XX.B.arbitrata.json` sono copie in cui è stato tolto solo ciò che l'arbitrato ha deciso a favore di A; il campo `arbitrato` dice che cosa.
Dove l'arbitrato ha deciso a favore di B, è stato cambiato il pacchetto A.

## Nota 97

Nessuna differenza di sostanza.
Restano 30 differenze di forma: con il sesso non indicato e un punteggio CHA₂DS₂-VASc di almeno 3, A risponde già (la soglia è superata in ogni caso), B aspetta il sesso.

Tre cose trovate dopo il confronto, non dal confronto:

1. **Protesi valvolare meccanica.** Né A né B avevano una condizione sui pazienti con protesi valvolare meccanica, per i quali la Nota esclude i nuovi anticoagulanti orali. È stata aggiunta in entrambe (criterio I1.C7, variabile `protesi_valvolare_meccanica`). In `nota-97.B.json` il criterio porta la dicitura «aggiunto in arbitrato»: è l'unica modifica fatta a un file B, e non viene dalla seconda lettura.
2. **Punto C, frase monca.** Il testo vigente dice «LA TERAPIA ANTICOAGULANTE DOVRÀ ESSERE:» senza il participio. Entrambi i lettori l'hanno notato. La versione precedente della Nota diceva «DOVRÀ ESSERE INIZIATA», con le stesse soglie (controllato sull'immagine della pagina). Lettura adottata da entrambi: la soglia è condizione di rimborsabilità. L'alternativa (obbligo di trattare sopra la soglia, senza escludere chi è sotto) è scritta in `int-1` e `int-12`. **Punto aperto, da decidere in revisione clinica.**
3. Questo mostra un limite del metodo: due lettori possono dimenticare la stessa cosa. Vedi «Limiti».

## Nota 66

Nessuna differenza, né di sostanza né di forma, sui farmaci confrontati.

Entrambi i lettori hanno visto, ciascuno per conto proprio, che le fonti non coincidono sull'elenco dei principi attivi: la pagina web di AIFA ne elenca 26, l'allegato pubblicato nella Gazzetta Ufficiale n. 246 del 22 ottobre 2018 ne elenca 21. Mancano acemetacina, acido mefenamico, fentiazac, furprofene e sulindac.
Controllato sull'immagine della pagina e con una lettura ottica dell'intero atto: i cinque nomi non compaiono mai.

**Decisione: nessuna delle due letture è applicata.** I cinque principi attivi sono segnati come sospesi: per essi il sistema non dà alcun esito e mostra il motivo con la citazione (`int-1`). Gli altri 21, la nimesulide e l'associazione ibuprofene/codeina coincidono in tutte le fonti. **Punto aperto, da decidere da una persona, se serve chiedendo ad AIFA.**

## Nota N01

Una sola differenza di sostanza: 25 casi, tutti nell'indicazione I6 (eradicazione dell'Helicobacter pylori).

| | A | B |
|---|---|---|
| Durata della terapia | adempimento mostrato al medico, non condizione | condizione: non più di 2 settimane (`I6.C3`) |

Il testo: «La durata della terapia è di 10-14 giorni, in base allo schema antibiotico utilizzato» (pagina 2).

**Decisione: A.** La frase descrive la durata dello schema, che dipende dagli antibiotici scelti. A differenza delle 8 settimane per reflusso e ulcera, nessun passo la chiama durata massima rimborsabile. La condizione «in combinazione con gli antibiotici» lega già l'inibitore di pompa alla terapia eradicante. La lettura di B è scritta come alternativa in `int-22`.

Contro B gioca anche un fatto pratico: la variabile disponibile è in settimane, e «2 settimane» non è «10-14 giorni».

Dopo la decisione: `nota-n01.json` e `nota-n01.B.arbitrata.json` coincidono nella sostanza, senza differenze di forma.

## Nota 13

È la Nota più lunga e quella su cui i due lettori si sono allontanati di più. Le differenze di sostanza toccavano sette indicazioni: I1 (225 casi), I2 (657), I3 (3.702 nel campione), I4 (4.939 nel campione), I5, I6 e I7 (3 ciascuna).
Si riducono a tre punti.

### Punto 1 · Il target del colesterolo LDL vale per tutte le categorie di rischio? — deciso per B

| | A (prima) | B |
|---|---|---|
| Confronto numerico con il target | solo nel rischio medio | in tutte le categorie: 130, 115, 100, 70 mg/dL |

Il testo: l'intestazione della tabella dice «Farmaci prescrivibili a carico del SSN in funzione del raggiungimento del target terapeutico» e vale per tutte le righe.

**Decisione: B.** Con la lettura di A un paziente a rischio alto con il colesterolo LDL già sotto il target sarebbe risultato rimborsabile sulla sola dichiarazione «ipercolesterolemia non corretta dalla dieta». Il pacchetto A è stato cambiato: nuovi criteri I1.C4, I2.C5, I3.C7; `int-3` e `int-8` riscritte.

Resta un punto aperto dentro questa decisione, il più pesante della Nota 13: per il rischio molto alto la tabella scrive «Colesterolo LDL <70 (riduzione di almeno il 50% del colesterolo LDL)». Il pacchetto legge il target come «<70» e non mette in conto la riduzione del 50%. L'alternativa è in `int-10`. **Da decidere in revisione clinica.**

### Punto 2 · I fibrati nel rischio basso — deciso per B

| | A (prima) | B |
|---|---|---|
| Categoria di rischio per i fibrati | non chiesta | non «basso» |

Il testo: la nota (*) della tabella dice che per il rischio basso è indicata solamente la modifica dello stile di vita.

**Decisione: B.** Aggiunto al pacchetto A il criterio I4.C4 (categoria di rischio fra medio, moderato, alto, molto alto); `int-15` riscritta. La lettura di A resta come alternativa.

### Punto 3 · Ezetimibe in associazione con le statine: una condizione o due — deciso per A

| | A | B |
|---|---|---|
| Condizioni per l'associazione | solo la frase di pagina 6 | la frase di pagina 6 e in più la regola generale dei farmaci di seconda scelta di pagina 5 |

Il testo di pagina 6: «l'associazione tra ezetimibe e statine sia in forma precostituita che estemporanea è utile e rimborsata dal SSN solo nei pazienti nei quali le statine a dose considerata ottimale non consentono di raggiungere il target terapeutico.»

**Decisione: A.** La frase di pagina 6 è scritta apposta per l'ezetimibe e chiede in sostanza la stessa cosa della regola generale, con parole diverse. Porle entrambe obbligherebbe il medico a rispondere due volte alla stessa domanda, con il rischio di risposte incoerenti. La lettura di B è in `int-29`.
In `nota-13.B.arbitrata.json` sono stati tolti I3.C11 e I5.C4, e la parte sull'ezetimibe di I6.C2 e I7.C2.

### Dopo le decisioni

`nota-13.json` e `nota-13.B.arbitrata.json` coincidono nella sostanza in tutte e dodici le indicazioni.
Contro il file B originale restano, come atteso, solo le differenze del punto 3: 597 nel campione di I3 e 3 ciascuna in I5, I6 e I7.

### Osservazioni di B accolte senza cambiare gli esiti

B ha segnalato due passi che il pacchetto A non riportava. Sono stati aggiunti come avvertenze, con citazione controllata alla lettera:

- Insufficienza renale cronica in stadio 5 o dialisi: «le evidenze attuali […] non sono favorevoli al trattamento della dislipidemia» (pagina 10).
- Dislipidemie familiari: «È essenziale per la diagnosi di dislipidemia familiare escludere preliminarmente tutte le forme di iperlipidemia secondaria o da farmaci» (pagina 8).

Non sono condizioni del calcolo: la prima perché il testo dà un giudizio sulle evidenze e non un divieto di rimborso, la seconda perché la diagnosi è chiesta al medico.

### Osservazioni di B non accolte

Sono già coperte da un'interpretazione scritta nel pacchetto, oppure non cambiano l'esito: il limite degli 80 anni, la riduzione del 50% (vedi sopra), le resine, i rimandi alle schede tecniche, la ridondanza fra alcune variabili di giudizio. Il dettaglio è in `nota-13.B.md`.

### Che cosa manca per la Nota 13

- **Il rapporto del primo lettore non esiste.** Il lavoro è stato interrotto prima della consegna: c'è il pacchetto, che supera tutti i controlli, ma non c'è `nota-13.A.md`. Le scelte di lettura sono comunque scritte nelle interpretazioni del pacchetto.
- **Omega-3.** Non viene dal confronto ma da un comunicato AIFA: riclassificazione in fascia C con effetto dal 1° gennaio. Nel pacchetto i PUFA-N3 sono sospesi a partire dal 1° gennaio 2027 (`int-28`). Manca ancora l'atto in Gazzetta Ufficiale: quando esce va sostituito al comunicato come fonte.

## Limiti del metodo

1. **Stesso scheletro.** B riceve nomi di farmaci, indicazioni e variabili scelti da A. Se A non ha visto un'indicazione o una variabile, B difficilmente la aggiunge. È successo con la protesi valvolare della Nota 97.
2. **Stesso tipo di lettore.** I due lettori sono indipendenti fra loro ma dello stesso tipo: possono condividere lo stesso errore di lettura. Due letture uguali non sono una prova, sono l'assenza di un disaccordo.
3. **Campione.** Dove le combinazioni sono troppe (I3 della N01, I3 e I4 della 13) il confronto è su 400.000 casi estratti, non su tutti. I valori di soglia sono sempre nel campione.
4. **Chi arbitra.** L'arbitrato sceglie la lettura più aderente al testo. Dove il testo è ambiguo o incompleto, la scelta è scritta come interpretazione con la sua alternativa, e resta da decidere in revisione clinica.

Per questo il confronto non sostituisce la firma clinica: nessun pacchetto è pubblicato finché un clinico non lo ha firmato, e la firma è legata all'impronta del file.

## Punti che aspettano una persona

| Nota | Punto | Dove |
|---|---|---|
| 97 | Punto C: la soglia è condizione di rimborso o solo obbligo di trattare? | `int-1`, `int-12` |
| 66 | Cinque principi attivi presenti sulla pagina web e assenti dall'atto del 2018 | `int-1` |
| 13 | Rischio molto alto con colesterolo LDL sotto 70: conta la riduzione del 50%? | `int-10` |
| 13 | Omega-3: atto in Gazzetta Ufficiale della riclassificazione | `int-28` |
| N01 | Helicobacter pylori: che cosa è rimborsato se l'infezione persiste | `int-22` |
