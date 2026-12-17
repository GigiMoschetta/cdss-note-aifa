# Nota 66 — formalizzazione indipendente B

Pacchetto: `sito/regole/verifica/nota-66.B.json` (bozza). Fonte dichiarata, come nello scheletro: la pagina AIFA `pages/nota-66.html` (testo estratto `text/page_nota-66.txt`); le citazioni sono copiate da lì, per questo `pagina` è `null`.

Fonti lette per intero: la pagina AIFA (testo estratto e tabelle nell'HTML originale); l'atto 2018, G.U. n. 246 del 22-10-2018 (lettura ottica in `text_ocr/`, più le immagini delle pagine 1, 2 e 5 del PDF, cioè pagine 21, 22 e 25 della Gazzetta; il riquadro riletto a 300 dpi); la determinazione 2012 (`text/241076__determinazione_nota_66.pdf.txt`, 8 pagine, più l'immagine di pagina 4). Non ho letto la versione A, i profili, la documentazione sulle Note.

**Il punto più importante è nella parte 3, lettera a: cinque principi attivi stanno nella pagina web ma non nell'atto del 2018.**

## 1. Indicazioni e criteri

Ciò che rende requisiti di rimborsabilità le voci del riquadro è la frase che lo apre: «La prescrizione dei farmaci antinfiammatori non steroidei a carico del SSN è limitata alle seguenti condizioni patologiche», con le due colonne «Limitatamente alle seguenti indicazioni» e «Limitatamente ai seguenti principi attivi». La colonna dei principi attivi è resa con l'elenco `farmaci` di ogni indicazione, non con un criterio. Tutto il resto della pagina (Background, Evidenze, Particolari avvertenze) è testo di accompagnamento e non dà criteri (regola 2).

| Ind. | Farmaci | Criteri (tutti veri) |
|---|---|---|
| I1 | i 26 della prima riga | C1 `artropatia_connettivitica` = sì |
| I2 | gli stessi 26 | C1 `osteoartrosi` = sì; C2 `fase_algica` = sì **oppure** `fase_infiammatoria` = sì |
| I3 | gli stessi 26 | C1 `dolore_neoplastico` = sì |
| I4 | gli stessi 26 | C1 `attacco_acuto_gotta` = sì |
| I5 | nimesulide | C1 `trattamento_breve_durata` = sì; C2 `dolore_acuto` = sì; C3 almeno una delle patologie «sopra descritte»: `artropatia_connettivitica`, oppure (`osteoartrosi` e (`fase_algica` o `fase_infiammatoria`)), oppure `dolore_neoplastico`, oppure `attacco_acuto_gotta` |
| I6 | ibuprofene/codeina | C1 `trattamento_breve_durata` = sì; C2 `dolore_acuto` = sì; C3 `dolore_entita_moderata` = sì; C4 `dolore_non_controllato_altri_antidolorifici` = sì |

I 26 sono quelli della pagina web: aceclofenac, acemetacina, acido mefenamico, acido tiaprofenico, amtolmetina guacile, celecoxib, cinnoxicam, dexibuprofene, diclofenac, diclofenac + misoprostolo, etoricoxib, fentiazac, flurbiprofene, furprofene, ibuprofene, indometacina, ketoprofene, lornoxicam, meloxicam, nabumetone, naprossene, oxaprozina, piroxicam, proglumetacina, sulindac, tenoxicam. Nimesulide e ibuprofene/codeina non sono fra i farmaci di I1–I4: il riquadro li mette in righe proprie, ciascuna con la sua sola indicazione.

**I1–I4.** Le quattro voci dell'elenco sono alternative fra loro (un elenco puntato sotto «seguenti indicazioni»): una indicazione per voce, una condizione per voce. In I2 «in fase algica o infiammatoria» qualifica l'osteoartrosi: diagnosi **e** almeno una delle due fasi; l'«o» è inclusivo.

**I5, nimesulide.** La frase del riquadro è «- Trattamento di breve durata del dolore acuto nell'ambito delle patologie sopra descritte». Ne ricavo tre requisiti in congiunzione: breve durata, dolore acuto, e una delle quattro patologie dell'elenco che sta sopra. Per l'osteoartrosi tengo anche la fase, perché la patologia «descritta» sopra è «Osteoartrosi in fase algica o infiammatoria», non l'osteoartrosi da sola (vedi 3.c).
Non ho fatto criteri delle frasi su nimesulide che stanno in «Particolari avvertenze»: «In sintesi nimesulide va prescritta esclusivamente per il trattamento di seconda linea ed è indicata soltanto nel trattamento del dolore acuto» e il passo sul CHMP («purché l'uso sia circoscritto alle condizioni in acuto e che nimesulide per uso sistemico non sia più impiegato nel trattamento dell'osteoartrosi dolorosa»). Motivo: sono fuori dal riquadro, riferiscono il parere europeo e l'indicazione autorizzata, non pongono una condizione «a carico del SSN». «Soltanto dolore acuto» coincide con il riquadro (I5.C2). «Seconda linea» invece non è nel riquadro: resta un'avvertenza. È però una frase dal tono prescrittivo («va prescritta esclusivamente»): la lettura alternativa, che non ho scelto, è un quarto criterio «trattamento di seconda linea», per il quale lo scheletro non ha una variabile.

**I6, ibuprofene/codeina.** La frase del riquadro è «Trattamento di breve durata del dolore acuto di entità moderata nei soggetti in cui il sintomo non sia adeguatamente controllato con altri antidolorifici assunti singolarmente.» Quattro requisiti in congiunzione: breve durata, dolore acuto, entità moderata, mancato controllo con altri antidolorifici presi da soli. Che siano requisiti di rimborsabilità lo conferma il Background: «La combinazione a dose fissa a base di ibuprofene/codeina viene ammessa alla rimborsabilità limitatamente al trattamento di breve durata del dolore acuto di entità moderata nei soggetti in cui…», che ripete il riquadro senza aggiungere nulla. **Non** richiedo una delle quattro patologie di I1–I4: la seconda tabella ha una propria colonna di indicazioni e non rinvia alle «patologie sopra descritte», a differenza della riga di nimesulide.
Non ho fatto criteri della frase che segue nel Background: «è indicata nel trattamento sintomatico del dolore da lieve a moderato negli adulti se non adeguatamente alleviato dagli altri antidolorifici quali paracetamolo o ibuprofene», con il dosaggio. È l'indicazione autorizzata, non la condizione di rimborsabilità; le dosi non entrano nel pacchetto. Quindi niente criterio sull'età adulta e niente elenco di «altri antidolorifici».

## 2. Osservazioni sullo scheletro

- **Variabili: nessuna manca** per il riquadro così come sta sulla pagina web; le dieci variabili sono tutte usate. Mancherebbero solo con le letture alternative: (i) «seconda linea» per nimesulide; (ii) età adulta per ibuprofene/codeina; (iii) un fatto che leghi il dolore acuto alla patologia in I5: «nell'ambito delle patologie» dice che il dolore acuto appartiene a quella patologia, mentre con le variabili dello scheletro posso chiedere solo che dolore acuto e patologia siano entrambi presenti (un dolore acuto di altra origine in un paziente con artrosi in fase algica risulta rimborsabile).
- **Variabile in parte superflua: `osteoartrosi`.** Le domande delle fasi («L'osteoartrosi è in fase algica?») la presuppongono già. L'ho tenuta come criterio a sé; risposte incoerenti (osteoartrosi = no, fase = sì) danno «non rimborsabile».
- `dolore_acuto` e `trattamento_breve_durata` condivise fra I5 e I6: corretto, il testo usa le stesse parole.
- `dolore_entita_moderata`: l'aiuto è fedele al testo. Aggiungerei che il Background, per l'indicazione autorizzata, parla di dolore «da lieve a moderato», più largo del riquadro («di entità moderata»).
- **Indicazioni: sono sei e corrispondono al testo**; nessuna mancante o di troppo.
- **Farmaci: i 28 identificatori corrispondono al riquadro della pagina web** (26 + nimesulide + ibuprofene/codeina). Cinque di essi non sono nell'atto del 2018 (3.a). La riga «Farmaco in nota» in testa alla pagina usa nomi diversi dal riquadro: «Acetametacina» (riquadro: acemetacina), «Amtolmetina» (riquadro: amtolmetina guacile), «Codeina e ibuprofene» (riquadro: Ibuprofene/Codeina). Lo scheletro segue il riquadro: giusto.
- `fonte.atto`: i numeri di Gazzetta («n. 197 del 24 agosto 2012», «n. 246 del 22 ottobre 2018») vengono dalle etichette dei collegamenti della pagina. Il primo non si può controllare nel corpus (3.g). `in_vigore_dal: null` è corretto: nessuna delle fonti presenti dà una data di entrata in vigore.

## 3. Differenze tra le fonti e punti ambigui

**a. Elenco dei principi attivi in monoterapia: pagina web 26, atto 2018 21.** Nel riquadro dell'atto pubblicato in G.U. n. 246 del 22-10-2018 (verificato sull'immagine di pagina 21, non solo sulla lettura ottica) l'elenco è: aceclofenac, acido tiaprofenico, amtolmetina guacile, celecoxib, cinnoxicam, dexibuprofene, diclofenac, diclofenac + misoprostolo, etoricoxib, flurbiprofene, ibuprofene, indometacina, ketoprofene, lornoxicam, meloxicam, nabumetone, naprossene, oxaprozina, piroxicam, proglumetacina, tenoxicam. **Non ci sono acemetacina, acido mefenamico, fentiazac, furprofene, sulindac.** La pagina web e la determinazione 2012 li hanno tutti e cinque (elenco identico fra loro, 26 voci). La pagina web quindi ha la struttura e il testo del 2018 (tabella dell'associazione fissa, Background nuovo) ma l'elenco del 2012.
Lettura scelta: seguo la fonte dichiarata (pagina web), 26 farmaci in I1–I4. Alternativa: vale l'atto più recente, e i cinque non sono più farmaci della Nota (esito «fuori Nota» invece di un esito sui criteri). Non ho elementi nel corpus per decidere: **va deciso da una persona prima della firma**, perché tocca l'esito per cinque farmaci.

**b. Frase di apertura.** Pagina web e 2012: «…è limitata alle seguenti condizioni patologiche:». Atto 2018: «…è limitata alle seguenti condizioni» (senza «patologiche»). La versione 2018 è coerente con I6, che non è una patologia. Non cambia i criteri.

**c. I5, «patologie sopra descritte».** (i) Lettura scelta: le quattro voci come sono scritte, quindi osteoartrosi con fase algica o infiammatoria. Alternativa: le malattie senza qualificazioni, quindi basta `osteoartrosi` = sì. Le due letture divergono solo nel caso osteoartrosi = sì, entrambe le fasi = no, dolore acuto = sì (per me non rimborsabile). (ii) Tensione interna: le avvertenze riportano che nimesulide non va più impiegata «nel trattamento dell'osteoartrosi dolorosa», ma il riquadro la ammette «nell'ambito delle patologie sopra descritte», fra cui l'osteoartrosi in fase algica. Ho seguito il riquadro (breve durata e dolore acuto restano richiesti). Alternativa: togliere l'osteoartrosi da I5.C3. (iii) «Dolore neoplastico» e «attacco acuto di gotta» sono già dolori: «dolore acuto nell'ambito del dolore neoplastico» è una formula goffa, ma l'ho resa alla lettera (dolore acuto **e** patologia).

**d. I6 e le patologie.** Lettura scelta: nessuna patologia richiesta (parte 1). Alternativa: la frase di apertura della pagina web («condizioni patologiche») regge anche la seconda tabella; ma quella tabella non elenca patologie, quindi l'alternativa non avrebbe contenuto.

**e. Intestazioni.** L'atto 2018 intitola la prima tabella «FANS IN MONOTERAPIA»; la pagina web non ha quel titolo; la determinazione 2012 ha «Classe A:». Le leggo come titoli di categoria, non come condizioni (l'elenco «in monoterapia» contiene anche diclofenac + misoprostolo).

**f. Tabella ibuprofene/codeina.** C'è nella pagina web e nell'atto 2018, con lo stesso testo; non c'è nella determinazione 2012. Riga di nimesulide: identica nelle tre fonti. Le quattro indicazioni I1–I4: identiche nelle tre fonti.

**g. Stato dei documenti.** Il PDF del 2012 è un testo senza numero, data e firma («N° /2012», «Roma,» in bianco): non è la copia della Gazzetta, e il corpus non contiene l'atto in `gu_atti/`. Il PDF del 2018 contiene solo l'Allegato 1 (pagine 21–28 della Gazzetta): mancano gli articoli della determina, quindi non si legge nel corpus se l'allegato sostituisce per intero il testo precedente né da quando vale. Questo pesa sul punto a.

**h. Testo di accompagnamento.** Pagina web e atto 2018 coincidono, salvo l'indirizzo per le segnalazioni di farmacovigilanza. Il 2012 ha un Background diverso e più breve. Una svista probabile, senza effetto sui criteri: web e 2018 dicono «Nel 2001 nimesulide è stata riesaminata dall'EMA», il 2012 diceva «recentemente» e il collegamento EMA in bibliografia porta la data 2011/06.

**i. Termini non definiti** (restano giudizio del medico, come nello scheletro): «breve durata» (nessun numero di giorni), «dolore acuto», «entità moderata», «adeguatamente controllato», «altri antidolorifici» (quali e per quanto tempo), «fase algica», «fase infiammatoria», «artropatie su base connettivitica».

## 4. Frasi sulla rimborsabilità non formalizzate

- «In sintesi nimesulide va prescritta esclusivamente per il trattamento di seconda linea…»: fuori dal riquadro, nessuna variabile nello scheletro (parte 1).
- «…nimesulide per uso sistemico non sia più impiegato nel trattamento dell'osteoartrosi dolorosa…»: avvertenza, in tensione con il riquadro (3.c).
- «nell'ambito delle patologie sopra descritte»: formalizzata solo come presenza contemporanea di dolore acuto e patologia, non come appartenenza del dolore alla patologia (parte 2).
- «La combinazione ibuprofene/codeina è indicata … negli adulti … quali paracetamolo o ibuprofene»: indicazione autorizzata e dosi, non condizione di rimborsabilità.
- Via di somministrazione e formulazione: il riquadro elenca principi attivi senza distinguere; le avvertenze parlano di «formulazioni sistemiche di nimesulide». Non formalizzato: il riquadro non pone la condizione.
- Il testo non indica limiti di prescrittore, piano terapeutico o durata massima in giorni.

## Controlli eseguiti

JSON valido; `fonte` e `variabili` identici allo scheletro; 28 farmaci con gli identificatori dello scheletro; sei indicazioni con gli stessi id; le condizioni usano solo `vero`, `e`, `o` e variabili dello scheletro (tutte e dieci usate); le 12 citazioni si trovano alla lettera, una sola volta ciascuna, in `text/page_nota-66.txt` normalizzando solo gli spazi. Prova con il motore di riferimento: ogni indicazione ha casi rimborsabili, non rimborsabili e non determinabili. Non ho eseguito `verifica.py confronta` né `verifica.py pacchetto` (il file non ha la struttura completa di un pacchetto).

Da far controllare a una persona sull'originale: il punto 3.a (elenco dei principi attivi sulla Gazzetta del 22-10-2018 e articoli della determina), e la scelta su «seconda linea».
