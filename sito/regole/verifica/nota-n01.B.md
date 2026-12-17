# Nota N01 — seconda formalizzazione indipendente (B)

File: `sito/regole/verifica/nota-n01.B.json`. Stato: bozza.

Fonti lette, tutte in `corpus_ufficiale/`: testo della Nota `docs/3471001__nota-N01.pdf` (testo estratto, pagine 1-7; pagine 1, 2, 3, 5, 6, 7 rilette anche sull'immagine, perché a pagina 1 il testo estratto intreccia l'elenco dei farmaci con i paragrafi); domande e risposte `docs/3471001__Q_A_NOTA_N01.pdf` (giugno 2026, 22 domande); pagina web `text/page_nota-n01.txt`; atto `gu_atti/26A01195.txt`. Non ho letto la versione A, i profili, la documentazione delle note né altri pacchetti.

Dove un criterio poggia su due frasi non contigue ho messo la seconda in un campo in più, `altre_citazioni` (stessa forma di `citazione`); chi confronta legge solo `condizione`.

## 1. Criteri per indicazione

Farmaci: esomeprazolo, lansoprazolo, omeprazolo, pantoprazolo, rabeprazolo, tutti e cinque per ogni indicazione. Il riquadro li elenca per la Nota intera («Inibitori di Pompa Protonica inclusi nella Nota AIFA»), la tabella di approfondimento li ripete tutti a ogni riga, l'atto e la pagina web danno gli stessi cinque.

Regola seguita per le durate: è condizione la durata che il testo lega all'indicazione rimborsata come limite di un periodo («4-8 settimane di IPP», «10-14 giorni»); non sono condizioni le cadenze di rivalutazione («ogni 6-12 mesi») e le frasi su sospensione e dosaggio minimo, che sono adempimenti o raccomandazioni. Di ogni intervallo ho formalizzato solo l'estremo superiore (vedi 3.1).

**I1 — Reflusso, trattamento.** `malattia_reflusso` e `settimane_trattamento ≤ 8`.
Frase: «Durata del trattamento: 4-8 settimane di IPP, con rivalutazione clinica al termine del periodo» (p. 1). La durata è requisito perché il riquadro contrappone a questo periodo la terapia di mantenimento, che ha condizioni proprie: oltre le 8 settimane il rimborso passa da I2. Il chiarimento AIFA n. 2 parla di «durata massima […] estesa a 8 settimane».

**I2 — Reflusso, mantenimento.** `malattia_reflusso` e (`recidive_frequenti` o `sintomi_refrattari_sospensione` o `malattia_complicata`).
Frasi: «indicata per pazienti con recidive frequenti o sintomatologia refrattaria alla sospensione»; «È indicata, inoltre, in pazienti con malattia complicata (esofagite erosiva moderata-severa, stenosi esofagee)» (p. 1). Sono requisiti perché è il solo passo che ammette la terapia oltre il periodo di 4-8 settimane, e il riquadro dice che «la terapia cronica va evitata in assenza di indicazioni chiare». Nessuna durata: «rivalutata clinicamente ogni 6-12 mesi» è una cadenza di rivalutazione, non un limite.

**I3 — Profilassi primaria.** (`cirrosi_ipertensione_portale` o `insufficienza_renale_avanzata` o `comorbidita_gravi` o `eta ≥ 65`) e ((`fans_volte_settimana ≥ 3` e `fans_mesi ≥ 3`) o `terapia_anticoagulanti` o `doppia_antiaggregazione` o `corticosteroidi_sistemici`).
Frase: «è rimborsabile solo in pazienti ad alto rischio di sanguinamento e/o perforazione gastrointestinale […] e/o un'età ≥65 anni, nelle seguenti condizioni: A. […] FANS (almeno 3 volte/settimana per almeno tre mesi); B. […] Anticoagulanti; C. […] doppia antiaggregazione; D. […] corticosteroidi per via orale o parenterale» (pp. 1-2). È l'unico passo con le parole «rimborsabile solo». «e/o» fra rischio ed età: basta uno dei due (confermato dal chiarimento n. 11: 62 anni con corticosteroidi, rimborsato solo se ad alto rischio; ≥65 anni rimborsato). Soglia età con l'uguale (≥65). I «tre mesi» del FANS sono una condizione (definiscono «cronico»), non una durata dell'IPP. «La durata del trattamento con IPP va in accordo con la durata della terapia con i suddetti farmaci»: non è un criterio a parte, è già nel fatto che il paziente sia in terapia con quei farmaci.

**I4 — Profilassi secondaria.** `anamnesi_ulcera` e (`terapia_cronica_fans` o `terapia_anticoagulanti` o `asa_basse_dosi` o `doppia_antiaggregazione` o `corticosteroidi_sistemici`).
Frase: «In pazienti con anamnesi di ulcera peptica o sanguinamento da ulcera, l'uso di IPP va mantenuto per tutta la durata della terapia con FANS, Anticoagulanti, ASA a basse dosi o doppia antiaggregazione, corticosteroidi per via orale o parenterale» (p. 2). Nessun requisito di età o di alto rischio (chiarimento n. 18: «indipendentemente dall'età»). Il «cronica» viene dal titolo del punto 2 («nei pazienti in terapia cronica con») e dal chiarimento n. 18 («solo nel caso di trattamento cronico»).

**I5 — Ulcera peptica.** `ulcera_peptica` e `settimane_trattamento ≤ 8`.
Frase: «4-8 settimane di IPP a dosaggio standard con rivalutazione clinica e/o strumentale al termine del periodo» (p. 2). La durata è requisito: è tutto ciò che il paragrafo dice, e il chiarimento n. 2 scrive «non è rimborsato il trattamento prolungato dell'ulcera peptica».

**I6 — Eradicazione di H. pylori.** `infezione_hp_documentata` e `ipp_con_antibiotici` e `settimane_trattamento ≤ 2`.
Frasi: «Gli IPP sono rimborsati in combinazione con gli antibiotici per l'eradicazione di Helicobacter pylori nei pazienti con infezione documentata»; «La durata della terapia è di 10-14 giorni, in base allo schema antibiotico utilizzato» (p. 2). «in particolare se associata a ulcera gastrica o duodenale, linfoma MALT o dispepsia resistente» non restringe («in particolare») e non è un criterio. **Il terzo criterio è il mio punto più debole**: lo metto per coerenza con I1 e I5 (stessa forma: una durata dichiarata per l'indicazione; il chiarimento n. 21 la ripete subito dopo «la rimborsabilità è prevista solo…»), ma lo scheletro non ha una variabile in giorni e 14 giorni diventano «2 settimane» (vedi 2.2 e 3.6).

**I7 — Condizioni ipersecretorie.** `patologia_ipersecretoria`.
Frase: «Nei casi di patologie ipersecretorie come la sindrome di Zollinger-Ellison, il trattamento a lungo termine con IPP è giustificato per il controllo della secrezione gastrica» (p. 2). Nessuna durata; «la necessità della terapia va valutata regolarmente» è rivalutazione.

## 2. Osservazioni sullo scheletro

1. **Manca «primo episodio»** per I1. La tabella (p. 5) dice «4-8 settimane: primo episodio di malattia da reflusso gastroesofageo»; il riquadro no. Se la tabella vale come condizione serve una variabile; io non l'ho applicata (vedi 3.2). Collegato: l'aiuto di `settimane_trattamento` dice già che la Nota non spiega come contare i periodi ripetuti.
2. **Manca una durata in giorni** per I6 (10-14 giorni). Con `settimane_trattamento` (intero, minimo 1) uno schema di 10 giorni non si può inserire esattamente. Inoltre domanda e aiuto della variabile parlano solo delle 4-8 settimane.
3. **Mancano dosaggio e via di somministrazione.** Il riquadro elenca i dosaggi inclusi (omeprazolo «10/20 mg») e per l'ulcera chiede il «dosaggio standard»; il chiarimento n. 1 parla di IPP «somministrati per via orale». Le istruzioni escludono le dosi dal pacchetto, ma qui i dosaggi stanno nell'elenco dei farmaci «inclusi nella Nota», non fra i consigli: una persona deve decidere se un dosaggio non elencato (es. omeprazolo 40 mg, che però la tabella usa) è fuori Nota.
4. **FANS con due definizioni.** I3 usa `fans_volte_settimana` e `fans_mesi`; I4 usa `terapia_cronica_fans` a giudizio. Lo stesso paziente può risultare «cronico» in un'indicazione e non nell'altra. È fedele al testo (la parentesi «almeno 3 volte/settimana per almeno tre mesi» sta solo al punto A della profilassi primaria), ma va dichiarato fra le interpretazioni.
5. **«Cronico» aggiunto nelle domande.** Il punto C del riquadro dice «in trattamento con doppia antiaggregazione» e il punto B «in terapia con Anticoagulanti», senza «cronico»; le domande di `doppia_antiaggregazione` e `terapia_anticoagulanti` lo aggiungono. È sostenibile (titolo del punto 2; chiarimento n. 8 per gli anticoagulanti), ma per la doppia antiaggregazione il chiarimento n. 9 non dice «cronico»: l'aggiunta va citata dal titolo.
6. `malattia_complicata`: l'elenco del riquadro è chiuso (non c'è «etc.»); l'esofago di Barrett entra solo per il chiarimento n. 19. Bene che stia nell'aiuto e non nella domanda.
7. `comorbidita_gravi`: l'aiuto riporta la soglia HbA1c >75 mmol/mol e la classe NYHA III-IV, che sono nel chiarimento AIFA e non nella Nota; giusto che restino aiuto e non soglia.
8. Nessuna variabile superflua: le uso tutte. Indicazioni: le sette dello scheletro corrispondono ai cinque punti del riquadro (1 e 2 divisi in due); non ne trovo di mancanti né di troppo. Farmaci: i cinque sono giusti; famotidina e misoprostolo sono fuori Nota e senza limitazioni (atto, art. 2; chiarimento n. 3).
9. Non c'è modo di esprimere il regime «on demand» (vedi 4).

## 3. Differenze fra le fonti e punti ambigui

1. **«4-8 settimane»: limite solo superiore o intervallo?** Lettura scelta: solo `≤ 8` (il chiarimento n. 2 parla di «durata massima»; un minimo renderebbe non rimborsabili le prime prescrizioni). Alternativa letterale: `tra 4 e 8`. Vale per I1 e I5; lo stesso per i «10-14 giorni» di I6.
2. **Tabella contro riquadro, reflusso.** Tabella: «primo episodio» per il trattamento, e mantenimento «indicata solo per pazienti con recidive frequenti o sintomatologia refrattaria alla sospensione», senza la malattia complicata. Riquadro: nessun «primo episodio»; mantenimento anche per malattia complicata (confermato dal chiarimento n. 22). Ho seguito il riquadro. Alternativa: una recidiva non «frequente» dopo il primo episodio non sarebbe rimborsata né da I1 né da I2.
3. **Tabella contro riquadro, profilassi primaria (p. 6): contraddizione netta.** Tabella: «Raccomandata solo in pazienti ad alto rischio (età >65 anni, anamnesi positiva per ulcera o sanguinamento gastrointestinale, uso concomitante dei farmaci indicati)». Riquadro: «età ≥65 anni», elenco diverso (cirrosi, insufficienza renale, comorbidità gravi) e l'anamnesi di ulcera è la profilassi secondaria. Ho seguito il riquadro (≥65, confermato dai chiarimenti nn. 1, 8, 9, 11). Con la tabella un paziente di 65 anni esatti sarebbe escluso.
4. **ASA a basse dosi.** Il titolo del punto 2 nomina solo FANS, anticoagulanti, doppia antiaggregazione, corticosteroidi; la profilassi secondaria aggiunge «ASA a basse dosi». Lettura: ASA da sola vale solo in I4 (chiarimenti nn. 2, 10, 18).
5. **Corticosteroidi in profilassi secondaria.** Il chiarimento n. 18 scrive «corticosteroidi ad alta intensità di trattamento sistemico per via orale o parenterale»; la Nota non dice «ad alta intensità». Ho seguito la Nota; l'alternativa restringe I4.
6. **Durata dell'eradicazione.** «La durata della terapia è di 10-14 giorni, in base allo schema antibiotico utilizzato»: può essere un limite di rimborso (lettura scelta, `≤ 2` settimane) oppure solo la descrizione dello schema, essendo il vero vincolo «in combinazione con gli antibiotici» (alternativa: togliere I6.C3). Il seguito («sospensione degli IPP in pazienti senza ulcera attiva salvo l'eventuale persistenza dell'infezione») fa pensare che oltre quel periodo l'IPP continui solo sotto un'altra indicazione (ulcera, I5) o con un nuovo ciclo.
7. **«Per almeno tre mesi» (FANS).** Non è detto se i mesi devono essere già trascorsi o possono essere previsti; il chiarimento n. 17 non lo risolve. Ho solo posto `fans_mesi ≥ 3`, lasciando alla domanda il significato.
8. **FANS cronico in I4.** Lettura: giudizio del medico. Alternativa: stessa definizione numerica di I3.
9. **Alto rischio e comorbidità.** Il riquadro elenca «scompenso cardiaco, neoplasie, diabete non controllato, etc.»; i chiarimenti nn. 12-16 dicono che averle non basta e rimettono tutto alla «valutazione complessiva» e al «giudizio del medico». Resta un giudizio.
10. **Chiarimenti che allargano o precisano il testo**: anticoagulanti = AVK e DOAC in cronico (n. 8; le eparine non sono nominate); doppia antiaggregazione = ASA <300 mg/die più un altro antiaggregante (n. 9); esofago di Barrett rimborsato come complicanza del reflusso (n. 19); esofagite eosinofila solo se associata a reflusso (n. 20); dispepsia senza H. pylori non rimborsata (n. 21).
11. **Dosaggi.** Riquadro: omeprazolo «(10/20 mg)»; tabella: omeprazolo anche 40 mg. In tabella ci sono asterischi («10*/20 mg», «20*/40 mg») senza legenda, né nel testo né nell'immagine.
12. **Atto in Gazzetta.** L'allegato con il testo della Nota è «Parte di provvedimento in formato grafico»: nel file dell'atto il testo della Nota non c'è, quindi il PDF del sito AIFA non si può confrontare con l'allegato pubblicato. L'intestazione dell'allegato dice «Nota AIFA 1 (NO1)». Dal file non si leggono numero e data della Gazzetta: la data di efficacia dello scheletro non l'ho potuta ricontrollare. L'atto parla di prescrizione di medici di medicina generale e pediatri di libera scelta; la Nota aggiunge che specialisti e ospedalieri «si devono attenere» alle stesse indicazioni.
13. **Pagina web**: stessi cinque farmaci, nessuna condizione; rimanda a Nota, domande e risposte del 16/06/2026 e determina del 4/03/2026. Nessuna differenza.

## 4. Frasi sulla rimborsabilità non formalizzate

- «Nei pazienti che rispondono al trattamento, la terapia va sospesa o ridotta a un regime ondemand» (p. 1): non è chiaro se l'uso al bisogno dopo le 8 settimane, in chi non ha recidive frequenti, sia rimborsato né come contarne la durata. Nessuna variabile.
- «La terapia cronica va evitata in assenza di indicazioni chiare» (p. 1) e «La terapia a lungo termine con IPP dovrebbe essere prescritta solo quando strettamente necessaria» (p. 3): limiti generali senza criterio verificabile.
- «a dosaggio standard» (ulcera, p. 2) e i dosaggi fra parentesi nell'elenco dei farmaci (p. 1): dosi, escluse dalle istruzioni; vedi 2.3.
- «dopodiché è indicata la sospensione degli IPP, a meno che non vi siano indicazioni continuative» (p. 2): fine della profilassi primaria; implicita nel fatto che la terapia gastrolesiva sia in corso.
- «Al termine della terapia, è indicata la sospensione degli IPP in pazienti senza ulcera attiva salvo l'eventuale persistenza dell'infezione» (p. 2): mancano le variabili (ulcera attiva, persistenza dell'infezione); vedi 3.6.
- «I medici specialisti in ambito ambulatoriale o i medici ospedalieri in fase di dimissione dal ricovero si devono attenere alle presenti indicazioni ai fini della rimborsabilità» (p. 3): adempimento sul prescrittore, non un criterio.
- Tabella di approfondimento (pp. 5-7): «primo episodio», «età >65 anni», «anamnesi positiva per ulcera o sanguinamento gastrointestinale»: non formalizzate perché in contrasto con il riquadro (3.2, 3.3).

## Controlli fatti

JSON valido e riletto; `fonte` e `variabili` identiche allo scheletro; ogni condizione usa solo variabili dello scheletro e operatori della specifica, con il tipo giusto; tutte le 18 citazioni (comprese le `altre_citazioni`) si trovano alla lettera, a meno degli spazi, nella pagina dichiarata del testo estratto. Non ho eseguito `verifica.py confronta` né `verifica.py pacchetto` (il file non è un pacchetto completo).
