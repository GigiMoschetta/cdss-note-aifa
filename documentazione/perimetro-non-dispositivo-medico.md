# Perimetro del sito pubblico: restare fuori dalla qualifica di dispositivo medico

Questo documento fissa che cosa il sito pubblico fa e che cosa non fa mai. Serve a tre cose: tenere il servizio fuori dal regolamento sui dispositivi medici, ridurre al minimo la responsabilità di chi lo pubblica, e dare a sviluppatori e revisori regole che si possono controllare in automatico.

> È un inquadramento tecnico, non un parere legale. I riferimenti normativi sono citati a memoria dove non è indicato un file del corpus, e vanno confermati per iscritto da un avvocato e da un consulente regolatorio prima di accendere l'esito sul caso.

## Il principio

Un software è un dispositivo medico quando chi lo produce lo destina a uno scopo medico su una persona: diagnosi, prevenzione, previsione, prognosi, trattamento (regolamento (UE) 2017/745, art. 2). Conta la **destinazione d'uso dichiarata**, che si ricava anche da nome, testi del sito e materiale promozionale. Un software che dà informazioni usate per decidere una terapia ricade nella regola 11 dell'allegato VIII, almeno in classe IIa. Consultazione, archiviazione, comunicazione e ricerca semplice di informazioni non sono dispositivo medico (linee guida MDCG 2019-11).

Il sito pubblico si colloca quindi così:

- **informazione normativa**, uguale per tutti: testi delle Note, documenti collegati, date, modifiche;
- **verifica amministrativa** delle condizioni di rimborso a carico del Servizio sanitario nazionale, sui dati che il medico inserisce.

Non entra mai nella scelta della terapia.

## Destinazione d'uso

Testo proposto, da usare identico nel sito, nelle condizioni d'uso e in ogni presentazione:

> Strumento di consultazione delle Note AIFA e dei documenti collegati, e di verifica delle condizioni amministrative di rimborsabilità a carico del SSN previste dalle Note. È rivolto a professionisti sanitari. Non fornisce indicazioni diagnostiche o terapeutiche, non calcola dosi, non valuta controindicazioni o interazioni e non sostituisce il giudizio clinico né la lettura dei testi ufficiali.

Conseguenze pratiche:

- nel sito pubblico non si usano le espressioni «supporto alla decisione clinica», «CDSS», «aiuta a scegliere la terapia», «appropriatezza della terapia». Il nome del repository e della tesi resta, ma il prodotto pubblico ha un altro nome;
- l'esito si chiama «rimborsabile a carico del SSN secondo la Nota», «non rimborsabile secondo la Nota», «dato mancante», «da valutare dal medico». Mai «indicato», «appropriato», «consigliato».

## Le funzioni della tesi, una per una

| Funzione della tesi | Nel sito pubblico | Dove resta la versione completa |
|---|---|---|
| Decisione deterministica con logica a tre valori | Sì, limitata alla rimborsabilità e solo per le Note con i dieci controlli verdi | — |
| Tracciabilità: regole scattate, citazione letterale, versione | Sì, per ogni esito | — |
| Dati mancanti e domande adattive | Sì | — |
| Spiegazione generata con recupero dei passaggi | Sì: generata e verificata prima della pubblicazione, una per combinazione di esiti, mai a partire da dati di un paziente | Generazione a ogni richiesta nell'ambiente di ricerca |
| Scenari «e se» | Sì, sulle condizioni di rimborso | — |
| Guida su dosi, preferenze fra farmaci, avvertenze e controindicazioni calcolate sul paziente | No. Il sito mostra il testo ufficiale della Nota su dosi e cautele, per intero e uguale per tutti | Tesi e studio universitario con medici arruolati |
| Lettura dei documenti del paziente (nuova) | Sì, solo nel browser del medico: trascrive i valori, il medico li conferma | — |

Nessuna funzione viene cancellata dal progetto. Cambia dove può essere accesa.

## Regole verificabili

Ogni regola ha un controllo automatico da eseguire a ogni rilascio.

| N. | Il sito pubblico non fa mai questo | Controllo |
|---|---|---|
| 1 | Calcolare o suggerire una dose, una frequenza o una durata per un paziente | Il pacchetto pubblico non contiene regole dei canali «dose» e «sicurezza»: escluse alla costruzione, non nascoste nell'interfaccia. Un test fallisce se ne trova una |
| 2 | Segnalare controindicazioni, interazioni o avvertenze in base ai dati inseriti | Stesso test. Dosi e cautele compaiono solo come testo ufficiale, identico per ogni utente |
| 3 | Scegliere, ordinare o confrontare farmaci per un paziente | Lo schema dell'esito non ha campi di preferenza o di graduatoria |
| 4 | Dire che una terapia è appropriata, indicata o consigliata | Elenco di parole vietate verificato su tutti i testi dell'interfaccia e su tutte le spiegazioni |
| 5 | Calcolare punteggi clinici o stime di rischio (CHA2DS2-VASc, rischio cardiovascolare, rischio di frattura, filtrato renale) | Variante prudente: il medico inserisce il valore già calcolato. Vedi il punto aperto 2 |
| 6 | Interpretare un referto o un esame | La lettura dei documenti trascrive valore, unità e data; non produce giudizi. Ogni valore richiede conferma |
| 7 | Ricevere, conservare o trasmettere dati di pazienti | Politica di sicurezza dei contenuti che blocca ogni invio dall'area di calcolo; prova di funzionamento senza rete; contatore delle richieste visibile |
| 8 | Rivolgersi ai pazienti | Dichiarazione di professionista sanitario all'ingresso dell'esito sul caso; nessun testo scritto per il pubblico generale sull'esito |
| 9 | Dare un esito su fonti non verificate | Sospensione automatica quando un documento della catena cambia o non è verificabile oltre la soglia |
| 10 | Presentarsi come servizio di AIFA o come fonte ufficiale | Nome e grafica propri; dichiarazione fissa in ogni pagina; collegamento visibile al documento originale |

## Che cosa resta a carico di chi pubblica

Stare fuori dalla qualifica di dispositivo medico evita marcatura CE, organismo notificato e sistema qualità certificato. **Non azzera la responsabilità.** Chi pubblica un'informazione sbagliata che causa un danno può risponderne secondo le regole generali della responsabilità civile, e un'avvertenza non copre dolo o colpa grave (codice civile, art. 1229). Quello che si può fare è ridurre la probabilità dell'errore e il suo peso:

- esito solo dove i dieci controlli sono verdi e un clinico ha firmato;
- ogni esito mostra accanto il testo ufficiale e la sua data, così il medico può verificare;
- sospensione automatica al cambio delle fonti;
- storico pubblico delle versioni e delle correzioni;
- sito intestato a una società, con assicurazione di responsabilità civile, prima di accendere l'esito sul caso;
- condizioni d'uso e avvertenze scritte da un avvocato.

## Punti aperti da far confermare per iscritto

1. **Qualifica dell'esito di rimborsabilità sul caso.** È la sola funzione pubblica che elabora dati di un singolo paziente. La tesi difendibile è che lo scopo sia amministrativo, non medico. Serve un parere scritto; se fosse negativo, in pubblico resta la consultazione e l'esito sul caso torna nell'ambiente di ricerca.
2. **Punteggi clinici.** Diverse Note legano il rimborso a un punteggio. Se il sito lo calcola dai dati del paziente, quella funzione somiglia a un calcolatore clinico, che le linee guida europee trattano spesso come dispositivo. La variante prudente (il medico inserisce il punteggio) è meno comoda ma più sicura. Da decidere con il consulente.
3. **Regolamento europeo sull'intelligenza artificiale** (regolamento (UE) 2024/1689). Due verifiche: se il motore a regole rientri nella definizione di sistema di IA, e se la verifica di un diritto a una prestazione sanitaria possa ricadere fra i sistemi ad alto rischio dell'allegato III quando è usata per conto di un'autorità pubblica. I modelli linguistici lavorano solo alla costruzione, su testi pubblici, con controllo umano prima della pubblicazione.
4. **Riuso dei contenuti AIFA.** Le note legali di AIFA ammettono copia e distribuzione con citazione della fonte e chiedono un permesso scritto per l'uso a fini di lucro. Gli atti ufficiali non sono coperti dal diritto d'autore (legge 633/1941, art. 5, in `corpus_ufficiale/norme/l-633-1941.txt`). Prima di qualunque ricavo va chiesto il permesso ad AIFA.
5. **Protezione dei dati.** Nessun dato di paziente raggiunge il server. Restano dati degli utenti (accessi, email per gli avvisi): informativa, base giuridica, registro dei trattamenti.
6. **Obblighi informativi del gestore di un sito** (decreto legislativo 70/2003, in `corpus_ufficiale/norme/dlgs-70-2003.txt`): identità, contatti, condizioni.

## Norme di riferimento nel corpus

| Tema | File |
|---|---|
| Dispositivi medici, adeguamento nazionale | `corpus_ufficiale/norme/dlgs-137-2022.txt` |
| Responsabilità per prodotti difettosi | `corpus_ufficiale/norme/dlgs-206-2005.txt` (artt. 114–127) |
| Responsabilità dei professionisti sanitari | `corpus_ufficiale/norme/l-24-2017.txt` |
| Protezione dei dati personali | `corpus_ufficiale/norme/dlgs-196-2003.txt` |
| Diritto d'autore e atti ufficiali | `corpus_ufficiale/norme/l-633-1941.txt` |
| Riuso dei documenti pubblici | `corpus_ufficiale/norme/dlgs-36-2006.txt` |
| Condizioni di riuso del sito AIFA | `corpus_ufficiale/collegati/pages/copyright.html` |

I regolamenti europei (2017/745 sui dispositivi medici, 2016/679 sui dati personali, 2024/1689 sull'intelligenza artificiale, direttiva 2024/2853 sui prodotti difettosi) non sono nel corpus: il sito EUR-Lex non era raggiungibile dall'ambiente di lavoro. Vanno letti alla fonte.
