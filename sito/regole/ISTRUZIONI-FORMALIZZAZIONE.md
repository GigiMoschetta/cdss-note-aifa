# Istruzioni per formalizzare una Nota AIFA

Queste istruzioni valgono per chiunque traduca una Nota in un pacchetto di regole: una persona o un modello. Sono le stesse per tutti, e stanno nel repository perché ogni pacchetto si possa rifare da capo.

Il lavoro è per medici. Un errore qui diventa un'informazione sbagliata a un medico in visita. **Nel dubbio non si sceglie: si dichiara il dubbio.**

## Che cosa si produce

Un file `sito/regole/nota-<numero>.json` nel formato descritto in [`../motore/SPECIFICA.md`](../motore/SPECIFICA.md), con `"stato": "bozza"`, e una relazione `sito/regole/verifica/nota-<numero>.<lettera>.md`.

## Regole

1. **Solo il testo ufficiale vigente.** La fonte è il testo della Nota in vigore oggi e l'atto che lo ha introdotto, come stanno in `corpus_ufficiale/`. Niente conoscenze esterne, niente memoria, niente versioni precedenti, niente linee guida. Se il testo non dice una cosa, il pacchetto non la dice.

2. **Solo le condizioni di rimborsabilità.** Una Nota ha un riquadro prescrittivo, che fissa le condizioni a cui il farmaco è a carico del Servizio sanitario nazionale, e un testo di accompagnamento (background, evidenze, particolari avvertenze, bibliografia). Nei `criteri` entra solo ciò che il riquadro prescrittivo, o l'atto, pone come condizione. Controindicazioni, cautele, raccomandazioni cliniche e dosi **non** sono criteri: le avvertenze rilevanti vanno in `avvertenze` come testo; le dosi non entrano nel pacchetto.

3. **Ogni cosa ha la sua frase.** Ogni indicazione, ogni criterio, ogni variabile e ogni voce di `fuori_nota` e `avvertenze` porta una citazione: la frase copiata alla lettera dal testo estratto, con file e pagina. La citazione deve bastare a un medico per riconoscere nella Nota il motivo della domanda. Si copia dal file di testo, non si riscrive.

4. **Indicazioni alternative.** Ogni situazione che la Nota rimborsa è un'indicazione distinta, con i suoi farmaci e i suoi criteri. Se la stessa indicazione ha condizioni diverse per farmaci diversi, o si divide in più indicazioni o si usa `farmaco_in` dentro la condizione.

5. **Una variabile, un fatto.** Ogni variabile è un fatto che il medico conosce o può verificare, formulato come domanda chiusa, breve, senza gergo. Le soglie numeriche si chiedono come numero con la sua unità, mai come «sopra o sotto soglia»: il confronto lo fa il motore. Per ogni numero si dichiarano minimo e massimo plausibili e i decimali.

6. **I punteggi si chiedono, non si calcolano.** Se la Nota usa un punteggio o una carta del rischio, la variabile è il punteggio già calcolato dal medico. In `aiuto` si riporta dove la Nota lo definisce.

7. **I termini di giudizio restano del medico.** Dove la Nota usa un termine che non definisce («alto rischio», «intolleranza», «trattamento prolungato»), la variabile è un sì/no con `"giudizio": true`, la domanda riporta le parole della Nota, e in `interpretazioni` si scrive che il termine non è definito. Non si inventa una soglia.

8. **Le ambiguità si scrivono.** Ogni punto in cui il testo ammette più letture (un «e» che potrebbe essere «o», una soglia con o senza l'uguale, due passi che si contraddicono, pagina web diversa dall'atto) va in `interpretazioni` con la lettura scelta, l'alternativa e la citazione. La lettura scelta è la più aderente alla lettera del testo.

9. **Niente di nascosto.** Ogni frase del riquadro prescrittivo che non è diventata un criterio, un adempimento, un'avvertenza o una voce di `fuori_nota` va in `non_formalizzato`, con il motivo.

10. **Adempimenti.** Chi può prescrivere, piano terapeutico, scheda, durata, rivalutazione, indicazioni per la ricetta: si riportano come testo con citazione, per ogni indicazione. Se il testo non dice chi può prescrivere, lo si scrive («Il testo della Nota non indica limiti di prescrittore») senza citazione.

11. **Identificatori.** Variabili in minuscolo con trattini bassi, in italiano (`eta`, `colesterolo_ldl`, `intolleranza_statine`). Indicazioni `I1`, `I2`, …; criteri `I1.C1`, `I1.C2`, …; citazioni `c1`, `c2`, …; farmaci con il nome del principio attivo in minuscolo senza spazi.

12. **Il testo estratto può essere difettoso.** Tabelle con colonne intrecciate, pagine che sono solo immagine, caratteri sbagliati. Dove il testo estratto non basta per essere certi, non si formalizza: si mette in `non_formalizzato` con il motivo «testo non leggibile con certezza» e lo si segnala nella relazione. Se esiste una versione in `corpus_ufficiale/text_riparato/`, vale quella.

## Verifica obbligatoria

```bash
python3 sito/prove/verifica.py pacchetto sito/regole/nota-<numero>.json
```

Il pacchetto si consegna solo quando la verifica è superata senza errori. La verifica controlla struttura, citazioni alla lettera, raggiungibilità di ogni indicazione e di ogni criterio, monotonia, accordo fra i due motori. **Non controlla che la lettura della Nota sia giusta**: quello resta a chi formalizza e a chi rivede. Una citazione non trovata non si aggiusta parafrasando: si torna al testo e si copia la frase com'è.

## Relazione

Breve, in italiano, con queste parti:

1. Fonti lette (file e pagine).
2. Indicazioni individuate e, per ciascuna, come si è passati dalla frase ai criteri.
3. Scelte di lettura: ogni voce di `interpretazioni`, con il motivo.
4. Ciò che non è stato formalizzato e perché.
5. Dubbi rimasti e controlli che una persona dovrebbe fare sull'originale (per esempio tabelle lette da immagine).
6. Esito della verifica automatica, copiato.
