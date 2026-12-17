# Nota 97 - relazione di formalizzazione (A)

Pacchetto: `sito/regole/nota-97.json`, stato `bozza`.

## 1. Fonti lette

| Fonte | File | Pagine |
|---|---|---|
| Testo vigente della Nota (in vigore dal 9 luglio 2026) | `corpus_ufficiale/text_riparato/1728116__nota-97.pdf.txt` | tutte e 16: Nota pp. 1-5, Allegato 1 pp. 6-13, Allegato 2 pp. 14-16 |
| Lo stesso documento in PDF, per controllare tabelle e impaginazione | `corpus_ufficiale/docs/1728116__nota-97.pdf` | pp. 1-5 e p. 11 |
| Determina Pres. n. 821/2026 del 17 giugno 2026 | `corpus_ufficiale/text/1728116__Determina_Pres_17-06-2026_nota97.pdf.txt` | 1-4 |
| La stessa determina in Gazzetta Ufficiale n. 144 del 24 giugno 2026 | `corpus_ufficiale/gu_atti/26A03203.txt` | intero |
| Pagina web AIFA della Nota | `corpus_ufficiale/text/page_nota-97.txt` | solo la parte sulla Nota |

Gli estremi della Gazzetta (n. 144 del 24 giugno 2026, codice 26A03203) vengono da `corpus_ufficiale/gu_atti/indice.json`. La decorrenza (quindicesimo giorno dalla pubblicazione, cioè 9 luglio 2026) coincide con l'etichetta della pagina web.

Non sono state usate la versione precedente della Nota, le determine del 2020, né conoscenze esterne.

## 2. Indicazioni e criteri

La Nota regola una sola situazione, quindi il pacchetto ha una sola indicazione.

**I1 - Fibrillazione atriale non valvolare (FANV) in pazienti adulti.** Farmaci: warfarin, acenocumarolo (AVK); dabigatran, apixaban, edoxaban, rivaroxaban (NAO/DOAC). Frase di partenza (p. 1): «La prescrizione della terapia anticoagulante orale è a carico del SSN limitatamente alla FANV e al rispetto del percorso decisionale illustrato ai punti A, B, C, D.»

| Criterio | Punto della Nota | Come nasce |
|---|---|---|
| I1.C1 diagnosi confermata da elettrocardiogramma | A, p. 1 | «deve essere sempre confermata da un elettrocardiogramma e dalla valutazione clinica»: la «e» dà due fatti, quindi due domande |
| I1.C2 diagnosi confermata dalla valutazione clinica | A, p. 1 | come sopra |
| I1.C3 paziente adulto | B, p. 1 | «pazienti adulti con FANV»; sì/no dichiarato dal medico, perché la Nota non scrive un'età |
| I1.C4 accurata valutazione del rischio trombo-embolico prima di iniziare | B, p. 1 | «deve avvenire dopo una accurata valutazione del rischio trombo-embolico e del rischio emorragico»: due fatti, due domande di giudizio |
| I1.C5 accurata valutazione del rischio emorragico prima di iniziare | B, p. 1 | come sopra |
| I1.C6 punteggio CHA2DS2-VASc ≥2 se maschio, ≥3 se femmina | C, p. 2 | il punteggio è chiesto già calcolato (0-9, interi), con il sesso |

La condizione di I1.C6 è scritta come «punteggio ≥3, oppure maschio e punteggio ≥2». Per un sesso noto equivale a «maschio e ≥2, oppure femmina e ≥3»; in più dà un esito anche senza il sesso quando il punteggio è almeno 3 (sufficiente per entrambi) o inferiore a 2 (insufficiente per entrambi). Il sesso viene chiesto solo quando serve, cioè con punteggio 2.

Il punto D (scelta fra AVK e NAO/DOAC) non ha prodotto criteri: vedi `int-5`.

**Adempimenti.** Prescrittore: il testo non indica limiti. Scheda: la Scheda di Prescrizione e Valutazione è abrogata (premesse della determina). Piano terapeutico: né la Nota né la determina lo prevedono. Altro: Regioni e aziende sanitarie verificano l'appropriatezza delle prescrizioni territoriali (art. 1 della determina). La Nota non indica durata, rivalutazione ai fini della rimborsabilità né regole per la ricetta.

**Fuori Nota.** Le altre indicazioni di AVK e NAO/DOAC («Il regime di fornitura delle altre indicazioni di AVK e NAO/NOAC rimane invariato»): il testo non le elenca, quindi il pacchetto non ne nomina nessuna (nemmeno il tromboembolismo venoso). La fibrillazione atriale valvolare, con la definizione che ne dà la Nota.

**Avvertenze** (testo, non entrano nell'esito): protesi valvolari meccaniche e fibrillazione valvolare; scelta finale e rischio emorragico; i due elenchi «generalmente preferibili»; personalizzazione; anziani; dall'Allegato 1 le condizioni che sconsigliano l'inizio o impongono attenzione e i controlli almeno semestrali della funzione renale con i NAO/DOAC. Nessuna dose.

## 3. Scelte di lettura

- **int-1 (la più importante).** Il punto C è incompleto: «LA TERAPIA ANTICOAGULANTE DOVRÀ ESSERE:» non ha il participio ed è seguito da un solo punto elenco. Il testo non dice in modo espresso che sotto la soglia la terapia non è rimborsata. Ho trattato la soglia come condizione, perché la rimborsabilità è legata al rispetto dei punti A-D e il punto C nomina solo i pazienti sopra la soglia. Lettura alternativa: C obbliga soltanto a trattare chi è sopra la soglia, e allora il punteggio non sarebbe un criterio.
- **int-2.** «≥2 (se maschi) e ≥3 (se femmine)»: la «e» distribuisce le soglie fra i sessi; soglia compresa.
- **int-3.** «Adulti»: condizione, come sì/no del medico; nessuna età inventata. Alternative: termine solo descrittivo, oppure 18 anni.
- **int-4.** «Accurata valutazione»: termine non definito, due domande di giudizio. Per il rischio emorragico la Nota non impone uno strumento.
- **int-5.** Punto D: guida alla scelta, non condizione. È la lettura coerente con la regola 2 delle istruzioni (controindicazioni e raccomandazioni non sono criteri), ma la frase generale richiama anche il punto D e la frase sulle protesi meccaniche è categorica: l'alternativa è un criterio in più per i soli NAO/DOAC (assenza di protesi valvolare meccanica).
- **int-6.** La definizione di fibrillazione atriale valvolare non è un elenco chiuso; se la fibrillazione è «non valvolare» lo stabilisce il medico scegliendo l'indicazione.
- **int-7.** La Nota non distingue inizio e prosecuzione: stessi criteri per ogni prescrizione, con le domande del punto B riferite alla decisione di iniziare.
- **int-8.** L'abrogazione della scheda è nelle premesse, non nel dispositivo, che sostituisce testo e allegati.
- **int-9.** Piano terapeutico non previsto dal testo vigente; la pagina web elenca ancora comunicazioni del 2020 e del 2022 su piani terapeutici e schede, non considerate.
- **int-10.** In Gazzetta la Nota è pubblicata come immagine: il testo viene solo dal PDF del sito AIFA.
- **int-11.** Sigle NAO/DOAC, NAO/NOAC, NAO, DOAC usate come sinonimi; «rivaroxoban» nella determina è un refuso.

## 4. Non formalizzato

- Paragrafo «Rischio tromboembolico», Tab. 1 e Tab. 2: spiegano il punteggio, che si chiede già calcolato.
- Classificazione ≤4 / >4 del rischio tromboembolico: nessun punto del percorso la usa.
- Paragrafo «Rischio emorragico» e Tab. 3: fattori da considerare, senza soglie; la tabella ha le colonne intrecciate nel testo estratto.
- Punto D: parte sulle evidenze, sovrapponibilità dei quattro DOAC, titolo dei «criteri generali» (gli elenchi sono in avvertenza), frase su insufficienza mitralica e valvulopatia aortica.
- Rinvii agli Allegati 1 e 2: guida clinica, dosi e gestione non entrano nel pacchetto.
- Determina: monitoraggio della spesa da parte dell'AIFA e decorrenza.

## 5. Dubbi rimasti e controlli per chi rivede

1. **Punto C sull'originale.** Verificare sul PDF, e se possibile sull'immagine pubblicata in Gazzetta, che il punto C sia davvero senza participio e con un solo punto elenco, e decidere fra le due letture di `int-1`. Da questa scelta dipende l'esito per i maschi con punteggio 0-1 e per le femmine con punteggio 0-2.
2. **Protesi valvolare meccanica e NAO/DOAC** (`int-5`). Con la lettura scelta, un NAO/DOAC in un paziente con FANV e protesi meccanica risulta rimborsabile se gli altri criteri sono veri, e la frase della Nota compare solo come avvertenza. Va deciso se farne un criterio.
3. **«Adulti»** (`int-3`): confermare che resti un sì/no e non una soglia di età.
4. **Domanda separata sul rischio trombo-embolico** (`int-4`): chi inserisce il punteggio ha di fatto valutato il rischio; la domanda è tenuta perché il testo chiede una «accurata valutazione» e non il solo punteggio.
5. **Combinazioni impossibili di sesso e punteggio.** Il pacchetto non controlla la coerenza fra sesso e punteggio (per la Tab. 1 una femmina ha almeno 1 punto e un maschio al massimo 8). Non cambia gli esiti: con questi valori la soglia è comunque rispettata o mancata.
6. **Tabelle.** Tab. 1 e Tab. 2 (p. 1) lette anche dal PDF: il testo estratto corrisponde. Nella Tab. 2 la riga del punteggio 5 ha un intervallo (14.35-16.24) che non contiene il valore 12.56, ed è così anche nel PDF. La Tab. 3 (p. 2) intitola «Parzialmente modificabili» la colonna che il paragrafo chiama «potenzialmente modificabili». Nessuna di queste tabelle entra nei criteri.
7. **Tabella 2 dell'Allegato 1 (p. 11, dosaggi dei NAO)** è un'immagine senza testo estratto. Contiene anche indicazioni come «Controindicato se VFG <30 ml/min» per dabigatran: non sono nel pacchetto, né come criteri né come avvertenze, perché non c'è testo da citare.
8. **Elenchi a p. 7.** Le avvertenze dell'Allegato 1 citano la sola frase introduttiva; le voci dell'elenco sono copiate nel testo dell'avvertenza ma non verificate dalla citazione, perché nel testo estratto sono separate da un carattere di elenco. Vanno rilette sull'originale.
9. **Piano terapeutico.** L'assenza è ricavata dal silenzio della Nota e della determina; non sono stati letti atti sui singoli medicinali.

## 6. Esito della verifica automatica

```
$ python3 sito/prove/verifica.py pacchetto sito/regole/nota-97.json
== sito/regole/nota-97.json
   indicazione I1: 7 variabili, 5103 casi (tutte le combinazioni) {'non_rimborsabile': 4655, 'rimborsabile': 10, 'non_determinabile': 438}
   confronto fra i due motori: 5130 casi, 0 diversi
   citazioni: 34 verificate alla lettera
   ESITO: superato
```
