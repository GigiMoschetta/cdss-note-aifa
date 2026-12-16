# Nota N01 — relazione di formalizzazione (A)

Pacchetto: `sito/regole/nota-n01.json`, stato `bozza`. Formalizzazione fatta da un modello (Claude), da rivedere da una persona prima della firma.

**Tre scelte da confermare per prime**, perché cambiano gli esiti o un dato mostrato al medico:

1. Il limite di **8 settimane** per reflusso e ulcera peptica è un criterio (non solo un adempimento): vedi int-15.
2. L'**alto rischio** della profilassi primaria è chiesto con tre domande (cirrosi con ipertensione portale; insufficienza renale cronica avanzata; comorbidità gravi), le ultime due di giudizio: vedi int-4.
3. La data `in_vigore_dal` **2026-03-22 è calcolata**, non scritta in alcuna fonte: vedi int-30 e int-31. Se si vuole solo una data scritta per esteso, va messa a `null`.

## 1. Fonti lette

| Fonte | File nel corpus | Pagine |
|---|---|---|
| Testo vigente della Nota | `docs/3471001__nota-N01.pdf` (testo in `text/…pdf.txt`) | 1-7, tutte; pp. 1-7 controllate anche sull'immagine del PDF |
| Atto istitutivo, versione in Gazzetta | `gu_atti/26A01195.txt` | articoli 1-3 e intestazione dell'allegato |
| Atto istitutivo, PDF AIFA | `docs/3471001__Determina-Pres_04-03-2026_notaN01_abrogazione_1-48.pdf` | 1-4, solo dal testo estratto, che ha lacune (righe mancanti): le citazioni dell'atto sono perciò prese dalla Gazzetta; il PDF non è stato riletto sull'immagine |
| Domande e risposte AIFA (giugno 2026) | `docs/3471001__Q_A_NOTA_N01.pdf` | 1-6, tutti i 22 quesiti |
| Pagina AIFA della Nota N01 | `pages/nota-n01.html` | parte di contenuto |
| Pagina AIFA della Nota 01 abolita | `pages/nota-01.html` | solo la frase con numero della determina e data di pubblicazione |

Il riquadro prescrittivo è alle pp. 1-3 del PDF (elenco dei farmaci, indicazioni 1-5, «Limitazioni alla Prescrizione Cronica degli IPP», frase sui medici specialisti); la bibliografia (pp. 3-4) sta nello stesso riquadro ma non contiene regole. La «Tabella di approfondimento di dosaggi e tipologia IPP» (pp. 5-7) è testo di accompagnamento.

## 2. Indicazioni e criteri

Farmaci: esomeprazolo, lansoprazolo, omeprazolo, pantoprazolo, rabeprazolo, tutti ammessi per tutte le indicazioni (la Nota non differenzia le condizioni per principio attivo).

| Id | Indicazione | Frase di partenza | Criteri |
|---|---|---|---|
| I1 | Reflusso: trattamento | «Durata del trattamento: 4-8 settimane di IPP» | C1 malattia da reflusso; C2 periodo di trattamento ≤ 8 settimane |
| I2 | Reflusso: mantenimento | «Terapia di mantenimento: indicata per pazienti con recidive frequenti o sintomatologia refrattaria alla sospensione […] È indicata, inoltre, in pazienti con malattia complicata» | C1 malattia da reflusso; C2 almeno una fra recidive frequenti, sintomatologia refrattaria alla sospensione, malattia complicata |
| I3 | Profilassi primaria | «è rimborsabile solo in pazienti ad alto rischio […] e/o un'età ≥65 anni, nelle seguenti condizioni: A… B… C… D…» | C1 età ≥ 65 oppure cirrosi con ipertensione portale oppure insufficienza renale cronica avanzata oppure comorbidità gravi; C2 almeno una fra FANS (≥ 3 volte/settimana e ≥ 3 mesi), anticoagulanti, doppia antiaggregazione, corticosteroidi orali o parenterali in trattamento cronico |
| I4 | Profilassi secondaria | «In pazienti con anamnesi di ulcera peptica o sanguinamento da ulcera, l'uso di IPP va mantenuto per tutta la durata della terapia con…» | C1 anamnesi di ulcera peptica o sanguinamento da ulcera; C2 terapia cronica con almeno uno fra FANS, anticoagulanti, ASA a basse dosi, doppia antiaggregazione, corticosteroidi orali o parenterali |
| I5 | Ulcera peptica | «4-8 settimane di IPP a dosaggio standard con rivalutazione clinica e/o strumentale» | C1 ulcera peptica da trattare; C2 periodo di trattamento ≤ 8 settimane |
| I6 | Eradicazione di H. pylori | «Gli IPP sono rimborsati in combinazione con gli antibiotici […] nei pazienti con infezione documentata» | C1 infezione documentata; C2 IPP in combinazione con gli antibiotici |
| I7 | Condizioni ipersecretorie | «Nei casi di patologie ipersecretorie come la sindrome di Zollinger-Ellison, il trattamento a lungo termine con IPP è giustificato» | C1 patologia ipersecretoria |

Variabili: 21, di cui 4 numeriche (età, settimane di trattamento, FANS volte/settimana, FANS mesi) e 11 di giudizio (`giudizio: true`), perché la Nota usa il termine senza definirlo.

Adempimenti, per ogni indicazione: prescrittore (nessun limite; la Nota dice solo che anche specialisti ambulatoriali e ospedalieri in dimissione devono attenersi); durate e rivalutazioni così come scritte nel riquadro. Nessun piano terapeutico e nessuna scheda sono previsti dal testo.

Avvertenze (3): terapia cronica da evitare senza indicazioni chiare; terapia a lungo termine solo se strettamente necessaria; effetti avversi dell'uso cronico.

Fuori Nota (5): famotidina e misoprostolo (dall'atto); sola ASA a basse dosi in profilassi primaria, trattamento prolungato dell'ulcera peptica, dispepsia H. pylori-negativa, esofagite eosinofila senza reflusso (**queste quattro vengono dal Q&A AIFA, non dal testo della Nota**: sono etichettate come chiarimento; chi rivede può spostarle se `fuori_nota` deve contenere solo ciò che dice la Nota).

Controllo sui casi pratici del Q&A: inseriti nel motore di riferimento, i casi dei quesiti 10, 11, 12, 18, 21 e 22 danno lo stesso esito indicato da AIFA (per i quesiti 12-14 l'esito dipende dalla risposta del medico alla domanda di giudizio sulle comorbidità gravi).

## 3. Scelte di lettura

Le 32 voci di `interpretazioni`, con il motivo in breve.

| Voce | Punto | Lettura scelta e motivo |
|---|---|---|
| int-1 | Riquadro e Tabella di approfondimento | Criteri solo dal riquadro; la Tabella è accompagnamento |
| int-2 | Età «≥65» (riquadro) o «>65» (Tabella) | ≥ 65: è il riquadro, e il Q&A scrive sempre ≥65 |
| int-3 | «e/o un'età ≥65 anni, nelle seguenti condizioni» | (alto rischio o età) e (una delle condizioni A-D); confermato dal Q&A 11 |
| int-4 | Contenuto di «alto rischio» | Tre domande dalla parentesi quadra; elenco delle comorbidità aperto («etc.»), quindi giudizio; Q&A 12-16 |
| int-5 | Soglie del solo Q&A (HbA1c, NYHA) | Non sono criteri: stanno nell'aiuto |
| int-6 | Alto rischio secondo la Tabella | Non usato: vale il riquadro |
| int-7 | FANS «per almeno tre mesi», «volte» | Due numeri; durata complessiva del trattamento, senza imporre che i mesi siano già trascorsi |
| int-8 | «Terapia cronica» per anticoagulanti, doppia antiaggregazione, corticosteroidi | Il titolo del paragrafo vale per tutte le voci; termine non definito, giudizio |
| int-9 | Quali anticoagulanti | Tutti, come la Nota; AVK e DOAC del Q&A 8 nell'aiuto |
| int-10 | «Doppia antiaggregazione», «ASA a basse dosi» | Dichiarati dal medico; definizione del Q&A 9 nell'aiuto |
| int-11 | Sola ASA a basse dosi | Non vale in profilassi primaria, vale in secondaria |
| int-12 | Corticosteroidi «ad alta intensità» (Q&A 18) | Non richiesto: la Nota non lo dice |
| int-13 | FANS in profilassi secondaria | Non si applicano le soglie 3 volte/3 mesi: domanda di giudizio |
| int-14 | «Si suggerisce la rivalutazione… ogni 6-12 mesi» | Adempimento della sola profilassi secondaria |
| int-15 | «4-8 settimane» criterio o adempimento | Criterio sul massimo di 8 settimane (Q&A 2: «durata massima», ulcera prolungata non rimborsata); il minimo di 4 non è criterio |
| int-16 | Come contare le settimane, «primo episodio» | Durata del periodo in corso; il riquadro non limita al primo episodio |
| int-17 | Regime on demand nei pazienti che rispondono | Non formalizzato come indicazione: il testo non dice se è a carico del SSN |
| int-18 | Mantenimento: «indicata per», tre situazioni | Condizione di rimborsabilità; tre alternative (Q&A 22) |
| int-19 | «Recidive frequenti», «refrattaria alla sospensione» | Giudizio; definizione del Q&A 6 nell'aiuto |
| int-20 | «Malattia complicata (…)» | Una domanda di giudizio; elenco non chiuso (Q&A 19, esofago di Barrett) |
| int-21 | H. pylori «in particolare se associata a» | Non restringe (Q&A 21) |
| int-22 | H. pylori 10-14 giorni; persistenza dell'infezione | Durata come adempimento; persistenza non formalizzata |
| int-23 | Condizioni ipersecretorie | Giudizio; Zollinger-Ellison è un esempio |
| int-24 | «Limitazioni alla Prescrizione Cronica» | Avvertenza, non criterio |
| int-25 | Dosaggi nell'elenco dei farmaci | Solo principi attivi, come l'art. 1 dell'atto |
| int-26 | Omeprazolo 40 mg, asterischi | Non deciso |
| int-27 | Via orale (Q&A 1) | Non distinta |
| int-28 | Rivalutazioni | Adempimenti; valutazione clinica non necessariamente specialistica (Q&A 7) |
| int-29 | Prescrittore | Nessun limite |
| int-30 | Data di effetto | 22 marzo 2026, calcolata |
| int-31 | Estremi di pubblicazione | Det. Pres. 238/2026, Gazzetta del 7 marzo 2026 (pagina AIFA della Nota 01); n. 55 dall'indice del corpus |
| int-32 | Allegato in Gazzetta «Nota AIFA 1 (NO1)», solo grafico | Si segue il PDF AIFA |

## 4. Non formalizzato

- **Dosaggi fra parentesi nell'elenco dei farmaci inclusi** (esomeprazolo 10/20/40 mg, lansoprazolo 15/30 mg, omeprazolo 10/20 mg, pantoprazolo 20/40 mg, rabeprazolo 10/20 mg): il formato distingue solo il principio attivo. Il pacchetto quindi non sa dire «questa confezione non è in Nota».
- **Dosi**: «dosaggio standard», «dosaggio minimo efficace (standard o on-demand)», «dosaggio più basso utile», «titolato al minimo efficace». Le dosi non entrano nel pacchetto.
- **H. pylori**: «in particolare se associata a…» (non è una condizione); «salvo l'eventuale persistenza dell'infezione» (il testo non dice che cosa è rimborsato).
- **Reflusso, regime on demand** dopo il periodo iniziale nei pazienti che rispondono.
- **Limite inferiore di 4 settimane.**
- **Tabella di approfondimento (pp. 5-7)**: dosi, colonne intrecciate nel testo estratto, asterischi senza legenda.
- Dal Q&A non è entrato nel pacchetto il quesito 17 (IPP continuativo e non on demand con FANS 3 giorni alla settimana): è una modalità di assunzione.

## 5. Dubbi rimasti e controlli da fare sull'originale

1. **Citazioni spezzate a p. 1.** Nel testo estratto la colonna sinistra (farmaci e dosaggi) è intrecciata riga per riga con il paragrafo 1 (reflusso). Per questo le citazioni c2-c11 sono frammenti di frase e non frasi intere (per esempio c2 «Trattamento della Malattia da Reflusso», senza «Gastroesofageo (GERD)»), e l'elenco dei farmaci con i dosaggi non è citabile alla lettera: è stato letto sull'immagine della pagina. Sarebbe utile una versione riparata della p. 1 in `corpus_ufficiale/text_riparato/`; dopo, le citazioni c2-c11 andrebbero sostituite con le frasi intere. I paragrafi 2-5 e le pp. 2-3 sono integri.
2. **Durata come criterio (int-15).** È la scelta con più effetto: con I1 e I5 il motore risponde «non rimborsabile» oltre le 8 settimane. Si regge sul Q&A 2, non su una frase del riquadro che dica «rimborsabile per». Resta scoperto il paziente con reflusso che risponde e prosegue on demand (int-17), e non è detto come contare periodi ripetuti (int-16).
3. **Alto rischio (int-4).** Controllare che le tre domande, e in particolare la formulazione di quella sulle comorbidità gravi, siano accettabili; l'alternativa è una sola domanda di giudizio.
4. **«Cronica» per anticoagulanti e doppia antiaggregazione (int-8)**: le voci B e C del riquadro non lo scrivono; viene dal titolo del paragrafo e dal Q&A 8.
5. **Dosaggi inclusi (int-25, int-26)**: omeprazolo 40 mg è assente dall'elenco di p. 1 e presente nella Tabella; il significato degli asterischi («10*», «20*») non è spiegato nel documento.
6. **Data e estremi dell'atto (int-30, int-31)**: verificare sulla Gazzetta numero (Serie generale n. 55), data di pubblicazione (7 marzo 2026) e quindi la data di effetto (22 marzo 2026).
7. **Allegato in Gazzetta (int-32)**: è solo immagine e non è stato confrontato con il PDF del sito AIFA; l'intestazione in Gazzetta riporta «Nota AIFA 1 (NO1)».
8. **Voci di `fuori_nota` tratte dal Q&A** (vedi sopra): decidere se tenerle lì.
9. La verifica automatica non controlla che la lettura della Nota sia giusta.

## 6. Esito della verifica automatica

Comando: `python3 sito/prove/verifica.py pacchetto sito/regole/nota-n01.json`

```
== sito/regole/nota-n01.json
   indicazione I1: 2 variabili, 18 casi (tutte le combinazioni) {'rimborsabile': 3, 'non_rimborsabile': 10, 'non_determinabile': 5}
   indicazione I2: 4 variabili, 81 casi (tutte le combinazioni) {'rimborsabile': 19, 'non_rimborsabile': 29, 'non_determinabile': 33}
   indicazione I3: 9 variabili, 157464 casi (tutte le combinazioni) {'rimborsabile': 104328, 'non_rimborsabile': 5144, 'non_determinabile': 47992}
   indicazione I4: 6 variabili, 729 casi (tutte le combinazioni) {'rimborsabile': 211, 'non_rimborsabile': 245, 'non_determinabile': 273}
   indicazione I5: 2 variabili, 18 casi (tutte le combinazioni) {'rimborsabile': 3, 'non_rimborsabile': 10, 'non_determinabile': 5}
   indicazione I6: 2 variabili, 9 casi (tutte le combinazioni) {'rimborsabile': 1, 'non_rimborsabile': 5, 'non_determinabile': 3}
   indicazione I7: 1 variabili, 3 casi (tutte le combinazioni) {'rimborsabile': 1, 'non_rimborsabile': 1, 'non_determinabile': 1}
   confronto fra i due motori: 158399 casi, 0 diversi
   citazioni: 64 verificate alla lettera
   ESITO: superato
```
