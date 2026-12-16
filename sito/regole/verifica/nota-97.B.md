# Nota 97 — relazione del secondo formalizzatore (B)

Lettura indipendente, fatta solo sul testo ufficiale. Non ho aperto `sito/regole/nota-97.json`, `nota-97.A.md`, `corpus_ufficiale/profili/`, `documentazione/note/`, né la versione precedente della Nota.

Fonti lette:

- `corpus_ufficiale/text_riparato/1728116__nota-97.pdf.txt`, tutte le 16 pagine (riquadro prescrittivo: pagine 1-4; bibliografia: 5; Allegato 1: 6-13; Allegato 2: 14-16).
- Pagine 1, 2, 3 e 11 del PDF `docs/1728116__nota-97.pdf` guardate come immagine, per controllare il punto C (pagina 2) e la Tabella 2 dei dosaggi (pagina 11, nel testo estratto c'è solo il titolo).
- `corpus_ufficiale/text/1728116__Determina_Pres_17-06-2026_nota97.pdf.txt` (4 pagine) e `gu_atti/26A03203.txt` (in Gazzetta la Nota è «Parte di provvedimento in formato grafico»: nessun testo in più).
- `text/page_nota-97.txt` (pagina del sito): elenca gli stessi sei farmaci e indica il PDF «in vigore dal 9 luglio 2026».

Prodotto: `nota-97.B.json`, una indicazione (I1), sei farmaci, sei criteri in congiunzione.

## 1. Criteri: perché sono requisiti di rimborsabilità

La frase che regge tutto è a pagina 1: «La prescrizione della terapia anticoagulante orale è a carico del SSN limitatamente alla FANV e al rispetto del percorso decisionale illustrato ai punti A, B, C, D.» Quindi è requisito ciò che i punti A, B, C, D pongono come obbligo («deve», «dovrà»). I criteri valgono allo stesso modo per tutti e sei i farmaci: il testo non pone condizioni diverse per AVK e NAO/DOAC (il punto D dà solo preferenze, vedi §4).

| Criterio | Condizione | Dove | Perché è un requisito |
|---|---|---|---|
| I1.C1 | `diagnosi_confermata_ecg` = sì | pag. 1, punto A | «deve essere sempre confermata da un elettrocardiogramma e dalla valutazione clinica»: obbligo del punto A; la «e» unisce due conferme, servono entrambe |
| I1.C2 | `diagnosi_confermata_valutazione_clinica` = sì | pag. 1, punto A | stessa frase, seconda metà |
| I1.C3 | `paziente_adulto` = sì | pag. 1, punto B | il punto B descrive il percorso solo per «pazienti adulti con FANV»; fuori da quella popolazione il percorso non è definito e non può essere «rispettato» (lettura dubbia, vedi §3.3) |
| I1.C4 | `valutazione_rischio_tromboembolico` = sì | pag. 1, punto B | la decisione di iniziare «deve avvenire dopo una accurata valutazione del rischio trombo-embolico e del rischio emorragico»: obbligo del punto B, la «e» chiede tutte e due le valutazioni |
| I1.C5 | `valutazione_rischio_emorragico` = sì | pag. 1, punto B | stessa frase, seconda metà |
| I1.C6 | (`sesso` = m e punteggio ≥ 2) oppure (`sesso` = f e punteggio ≥ 3) | pag. 2, punto C | unica soglia numerica del percorso; «≥» è scritto nel testo, quindi 2 (maschi) e 3 (femmine) sono compresi. È il criterio più incerto (vedi §3.1) |

Nota su I1.C6: ho scritto la forma letterale. Con sesso non inserito e punteggio ≥ 3 l'esito resta «non determinabile» anche se il criterio sarebbe vero per entrambi i sessi; con punteggio ≤ 1 è già «non rimborsabile» senza il sesso. Una forma equivalente sui dati completi, ma più informativa sui dati parziali, è `o[ punteggio ≥ 3, e[ sesso = m, punteggio ≥ 2 ] ]`. Se la versione A usa questa, il confronto divergerà solo sui casi con sesso mancante: non è una differenza di lettura.

## 2. Osservazioni sullo scheletro

**Indicazioni.** Una sola indicazione è giusta: il testo rimborsa «limitatamente alla FANV»; prevenzione primaria e secondaria hanno le stesse condizioni e non vanno divise.

**Farmaci.** I sei identificatori coincidono con il riquadro «Farmaci inclusi nella Nota AIFA» (pag. 1), con l'Allegato 1 (pag. 6) e con la premessa della determina. Nessuno in più, nessuno in meno.

**Variabili che secondo il testo mancano.**

1. *Protesi valvolare cardiaca meccanica* (e, legata, la fibrillazione atriale valvolare / stenosi mitralica moderata o grave). A pagina 3, dentro il punto D, che fa parte del percorso richiesto per la rimborsabilità: «Gli AVK sono l’unico trattamento anticoagulante indicato per i pazienti con protesi valvolari cardiache meccaniche e/o fibrillazione atriale valvolare. I NAO/NOAC non si sono dimostrati né efficaci né sicuri in tali pazienti.» La fibrillazione valvolare è fuori dalla Nota per definizione (non è FANV), ma la protesi meccanica è nominata a parte («e/o») e il testo non dice se un paziente con protesi meccanica e fibrillazione atriale sia o no «FANV». Con lo scheletro attuale un NAO/DOAC in un paziente con protesi meccanica può risultare «rimborsabile» senza che nessuna domanda lo intercetti. Servirebbe una variabile sì/no (per esempio `protesi_valvolare_meccanica`) con un criterio del tipo `non( e[ farmaco_in NAO/DOAC, vero protesi_valvolare_meccanica ] )`, oppure almeno una voce `fuori_nota`/`avvertenze`. È il punto che più mi preoccupa fra quelli che lo scheletro non permette di esprimere.
2. *«Non valvolare».* Nello scheletro il carattere non valvolare sta solo nel testo delle due domande sulla diagnosi e nel titolo dell'indicazione. È accettabile, ma la definizione che la Nota dà di «valvolare» (pag. 3: «portatori di valvulopatia su base reumatica, sostanzialmente la stenosi mitralica moderata o grave») andrebbe almeno nell'`aiuto` di quelle domande.
3. *Scopo del trattamento* («prevenzione primaria o secondaria di ictus ed embolia sistemica», pag. 1): nessuna variabile. Lo ritengo implicito nell'indicazione, non necessario.
4. *Inizio o prosecuzione.* Il punto B parla della «decisione di iniziare». Lo scheletro non distingue il paziente già in terapia da quello che inizia; le domande sulle valutazioni sono al passato («è avvenuta dopo»), il che copre entrambi i casi, ma non è detto a quale momento si riferisca il punteggio (vedi §3.6).

**Variabili superflue o discutibili.**

- `paziente_adulto`: è l'unica variabile la cui necessità dipende da una lettura (§3.3). Se si legge «adulti» come semplice descrizione, è superflua. Inoltre porta `giudizio: true`: «adulto» non è un termine di giudizio clinico ma un termine che la Nota non definisce (nessuna età nel testo); la marca va bene solo in questo secondo senso.
- `valutazione_rischio_tromboembolico`: resta necessaria (punto B), ma è in pratica implicata dall'aver inserito un punteggio CHA2DS2-VASc. Non è un errore: B chiede la valutazione, C chiede la soglia.

**Soglie e confronti.** Lo scheletro permette di esprimere tutto ciò che il testo chiede: soglia diversa per sesso con `in` su `sesso` e `cfr` sul punteggio. Intervallo 0-9 corretto (Tab. 2 va da 0 a 9; nella Tab. 1 le due voci di età si escludono). `sesso` ha due soli valori, come il testo («se maschi», «se femmine»). L'`aiuto` di `valutazione_rischio_tromboembolico` dice che la Nota «indica» il CHA2DS2-VASc: è esatto, il testo lo presenta come lo score «attualmente più utilizzato e raccomandato», non lo impone nel punto B (lo usa però nel punto C).

**Fonte.** Lo SHA-256 del PDF coincide con quello dello scheletro. Numero e data della Gazzetta (n. 144 del 24 giugno 2026) non compaiono nei due testi che ho letto (nella determina la data è solo nella firma, «Roma, lì» è in bianco): li ho copiati dallo scheletro senza poterli verificare; la decorrenza «9 luglio 2026» è coerente con la pagina del sito.

## 3. Punti ambigui, incompleti o contraddittori

**3.1 Il punto C è una frase incompleta (il dubbio principale).** Pagina 2: «LA TERAPIA ANTICOAGULANTE DOVRÀ ESSERE: • in tutti i pazienti con punteggio CHA2DS2-VASc: ≥2 (se maschi) e ≥3 (se femmine).» Manca il participio dopo «dovrà essere» e c'è un solo punto elenco. Ho controllato l'immagine della pagina del PDF: il testo ufficiale è proprio così, non è un difetto di estrazione.
- *Lettura scelta:* la soglia è un requisito. La rimborsabilità è limitata «al rispetto del percorso decisionale illustrato ai punti A, B, C, D» e il punto C prevede la terapia solo per questa popolazione; per chi sta sotto la soglia il testo vigente non prevede nulla.
- *Alternativa:* il punto C impone di trattare chi supera la soglia, ma non esclude gli altri; per maschi con punteggio 1 e femmine con punteggio 2 (e sotto) la Nota tace e la rimborsabilità non sarebbe decisa dal punteggio. In questa lettura I1.C6 non sarebbe un criterio e l'esito «non rimborsabile» sotto soglia sarebbe sbagliato.
- La scelta fra le due cambia l'esito per pazienti reali: va decisa da una persona, e la frase incompleta va dichiarata in `interpretazioni`. Non l'ho completata con parole che il testo non ha.

**3.2 «≥2 (se maschi) e ≥3 (se femmine)».** La «e» è distributiva (una soglia per ciascun sesso), non una congiunzione: l'ho resa con «oppure» fra i due rami. Il punteggio delle femmine comprende già il punto «Sesso Femminile +1» della Tab. 1: la variabile chiede il punteggio totale, quindi è coerente.

**3.3 «pazienti adulti».** Compare solo dentro il punto B, come descrizione di chi è oggetto della decisione, senza un'età. *Lettura scelta:* requisito (il percorso è definito solo per adulti). *Alternativa:* inciso descrittivo, non una condizione; in tal caso I1.C3 va tolto. La frase quadro limita la rimborsabilità «alla FANV», non «agli adulti».

**3.4 «accurata valutazione» (punto B).** Non definita. Per il rischio emorragico il testo dice che nessuno strumento «è considerato realmente predittivo» e non ne impone uno. Resta un sì/no dichiarato dal medico.

**3.5 «sempre confermata da un elettrocardiogramma e dalla valutazione clinica».** Letta come doppia conferma (entrambe). Non vedo un'alternativa ragionevole; il testo non dice che tipo di ECG né quando.

**3.6 Momento a cui si riferiscono soglia e valutazioni.** Il punto B riguarda la decisione di *iniziare*; il punto C non dice se il punteggio è quello all'inizio o quello attuale. Ho lasciato la variabile così com'è nello scheletro («punteggio totale del paziente»).

**3.7 Due scale di rischio diverse nello stesso riquadro.** Sotto la Tab. 2 (pag. 1): «≤4: basso/moderato rischio tromboembolico (TE) >4: alto rischio TE.» Il punto C usa invece 2 e 3. Non è una contraddizione formale (una descrive il rischio, l'altra la terapia), ma può confondere; non l'ho usata come criterio. L'Allegato 2 (pag. 15) usa a sua volta «orientativamente < 4» e «> 4» per il bridging, lasciando scoperto il valore 4: riguarda la gestione perioperatoria, non la rimborsabilità.

**3.8 Refusi del testo ufficiale, senza effetto sui criteri.** Tab. 2, punteggio 5: «12.56 (14.35-16.24)», stima fuori dal proprio intervallo. Tab. 3: colonna «Parzialmente modificabili», nel testo «potenzialmente modificabili». «NAO/NOAC» alternato a «NAO/DOAC» (pag. 1, 3, 11); «iniziare il NOA subito» (pag. 12); «rivaroxoban» nella determina. Pag. 16: per dabigatran «se VFG <80 ml/min almeno 36 h» e subito dopo «tra 50 e 30 ml/min almeno 48 h» (intervalli sovrapposti).

**3.9 Protesi valvolari meccaniche.** Vedi §2, variabile mancante n. 1: il testo non chiarisce se sia un'esclusione dalla Nota (non è FANV) o una condizione del punto D sul farmaco.

## 4. Frasi che parlano di rimborsabilità (o del percorso richiesto) e che non ho formalizzato

1. Pag. 1: «Il regime di fornitura delle altre indicazioni di AVK e NAO/NOAC rimane invariato.» Non è una condizione di I1: delimita ciò che è fuori dalla Nota (voce `fuori_nota`).
2. Pag. 1: «limitatamente alla FANV». Non c'è una variabile «il paziente ha una FANV»: è affidata alla scelta dell'indicazione e alle due domande sulla conferma della diagnosi.
3. Pag. 2, punto C: «La scelta terapeutica finale dipenderà comunque dalla valutazione clinica e dovrà considerare la presenza di fattori di rischio emorragico anche in rapporto alle loro caratteristiche.» È nel percorso (ed è sottolineata nel PDF), ma rimette la scelta al giudizio del medico: nessuna condizione verificabile e nessuna variabile nello scheletro. In parte coperta da `valutazione_rischio_emorragico`. Andrebbe in `avvertenze` o `non_formalizzato`.
4. Pag. 3, punto D: «I NAO/DOAC sono generalmente preferibili: …» e «Gli AVK sono generalmente preferibili: … (VFG <15 mL/min) … farmaci che potrebbero interferire con i NAO/DOAC». Il punto D è fra quelli da «rispettare», ma «generalmente preferibili» è una preferenza, non una condizione: non ne ho fatto criteri né differenze fra farmaci. *Alternativa:* leggere D come vincolo sul farmaco (per esempio NAO/DOAC non rimborsabile con VFG < 15); la lettera del testo («generalmente») non lo sostiene.
5. Pag. 3, punto D: «Gli AVK sono l’unico trattamento anticoagulante indicato per i pazienti con protesi valvolari cardiache meccaniche e/o fibrillazione atriale valvolare.» Non formalizzabile con le variabili dello scheletro (vedi §2 e §3.9). È la frase non formalizzata con più peso clinico.
6. Pag. 4, «IN SINTESI» (personalizzazione, anziani, monitoraggio): raccomandazioni, non condizioni.
7. Determina, art. 1: «Le Regioni e le aziende sanitarie sono comunque tenute a verificare l’appropriatezza delle prescrizioni in ambito territoriale dei farmaci oggetto del presente provvedimento.» Obbligo per Regioni e aziende, non condizione per il singolo caso. La determina abroga la «Scheda di Prescrizione e Valutazione»: nessun piano terapeutico né scheda nel testo vigente, e nessun limite di prescrittore (materia di adempimenti, che non dovevo scrivere).
8. Allegato 1, Tabella 2 (pag. 11): dosaggi, controindicazioni («Controindicato se: VFG*<30 ml/min» per dabigatran, ecc.). Sono dosi e avvertenze, non criteri; nel testo estratto la tabella manca (solo il titolo) e l'ho letta dall'immagine senza usarla.

## Controlli eseguiti

Script tenuti fuori dal repository (`/tmp/claude-0/s/027304101724/scratchpad/b97/`), lettura del corpus con `python3 -I`:

- JSON valido; `formato`, `nota`, `stato`, `fonte`, `variabili` identici allo scheletro; farmaci e indicazioni con gli id dello scheletro.
- Ogni `condizione` usa solo variabili dello scheletro, del tipo giusto, e operatori della specifica.
- Ogni citazione (6 criteri e la frase quadro dell'indicazione) trovata alla lettera, a meno degli spazi, nella pagina dichiarata del testo riparato.
- Prova con `sito/motore/riferimento.py` (anteprima bozza): maschio 1 → non rimborsabile, maschio 2 → rimborsabile, femmina 2 → non rimborsabile, femmina 3 → rimborsabile; ogni criterio sì/no posto a «no» → non rimborsabile, lasciato vuoto → non determinabile; senza permesso di bozza → non coperto.
- Non ho eseguito `verifica.py confronta` né `verifica.py pacchetto` (il file B non ha le parti del pacchetto completo che quest'ultimo richiede).
