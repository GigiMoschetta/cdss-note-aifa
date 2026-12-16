# Nota 66 — relazione di formalizzazione (A)

Pacchetto: `sito/regole/nota-66.json`, stato `bozza`.

**Punto da decidere prima della firma.** La pagina web della Nota e l'allegato pubblicato in Gazzetta nel 2018 non elencano gli stessi principi attivi: la pagina ne ha 26 nella prima tabella, l'atto del 2018 ne ha 21. Mancano nell'atto **acemetacina, acido mefenamico, fentiazac, furprofene, sulindac**. Il pacchetto segue la pagina web (testo vigente indicato come fonte) e li include; la lettura opposta li metterebbe fuori Nota. Vedi il punto 3, `int-1`.

## 1. Fonti lette

Tutte dentro `corpus_ufficiale/`.

| Fonte | Che cosa | Come |
|---|---|---|
| `pages/nota-66.html`, testo in `text/page_nota-66.txt` | Testo vigente della Nota (righe 196-352 del testo estratto; il resto è navigazione del sito) | testo estratto, e controllo della tabella sull'HTML (righe 4725-4815) |
| `docs/241076__determinazione_nota_66.pdf`, testo in `text/241076__determinazione_nota_66.pdf.txt` | Determinazione del 2012 (G.U. n. 197 del 24 agosto 2012), 8 pagine: premesse e articoli a pp. 1-3, riquadro a p. 4, testo di accompagnamento a pp. 5-8 | testo estratto, per intero |
| `docs/241076__Modifica_alla_Nota_66-G.U._n._246_del_22.10.2018.pdf` | Allegato 1 «Nota AIFA 66», pagine 21-28 della G.U. n. 246 del 22 ottobre 2018. Il file contiene solo l'allegato, non gli articoli della determina | **solo immagini**: letto a vista, tutte le 8 pagine; la pagina 1 (tabelle) riletta ingrandita |
| `manifest.json` | impronta e indirizzo della pagina (`notes` → `66`) | |

Non esiste una versione in `text_riparato/` per questi file. In `gu_atti/` non c'è il testo della determina del 2018 (codice 18A06808, letto in fondo all'allegato).

Nessuna citazione viene dal PDF del 2018, che non ha testo: 31 citazioni dalla pagina web, 3 dal PDF del 2012.

## 2. Indicazioni individuate

Il riquadro della pagina web ha due tabelle. La prima ha due righe: quattro condizioni con 26 principi attivi, e una riga a parte per nimesulide. La seconda riguarda ibuprofene/codeina.

| Id | Indicazione | Farmaci | Criteri |
|---|---|---|---|
| I1 | Artropatie su base connettivitica | i 26 della prima tabella | C1 artropatia su base connettivitica (sì/no, giudizio) |
| I2 | Osteoartrosi in fase algica o infiammatoria | i 26 | C1 osteoartrosi; C2 fase algica **o** fase infiammatoria (due sì/no, giudizio) |
| I3 | Dolore neoplastico | i 26 | C1 dolore neoplastico |
| I4 | Attacco acuto di gotta | i 26 | C1 attacco acuto di gotta |
| I5 | Nimesulide: trattamento di breve durata del dolore acuto nell'ambito delle patologie sopra descritte | nimesulide | C1 almeno una delle quattro patologie (artropatia; osteoartrosi con fase algica o infiammatoria; dolore neoplastico; gotta); C2 dolore acuto (giudizio); C3 breve durata (giudizio) |
| I6 | Ibuprofene/codeina: trattamento di breve durata del dolore acuto di entità moderata non adeguatamente controllato con altri antidolorifici assunti singolarmente | ibuprofene/codeina | C1 dolore acuto; C2 entità moderata; C3 non adeguatamente controllato con altri antidolorifici assunti singolarmente; C4 breve durata (tutti sì/no di giudizio) |

Dalla frase ai criteri:

- **I1-I4.** Ogni voce dell'elenco «Limitatamente alle seguenti indicazioni» è un'indicazione distinta con gli stessi 26 farmaci. Il criterio è la presenza della condizione, con le parole della Nota. Per l'osteoartrosi la diagnosi e la fase sono fatti distinti: tre variabili.
- **I5.** Nimesulide non è nell'elenco dei 26: per I1-I4 il motore risponde «non rimborsabile, farmaco non previsto per l'indicazione». La sua riga chiede tre cose: una delle patologie «sopra descritte», dolore acuto, breve durata. Le variabili delle patologie sono le stesse di I1-I4.
- **I6.** La frase della seconda tabella è divisa nei suoi quattro elementi. Nessun richiamo alle patologie della prima tabella.

Variabili: 10, tutte sì/no. Nessuna soglia numerica: il riquadro non ne contiene.

Adempimenti: il testo non parla di prescrittore, piano terapeutico, scheda o ricetta. Per ogni indicazione è scritto «Il testo della Nota non indica limiti di prescrittore» (senza citazione). Per I5 e I6 è aggiunto un adempimento di durata che ripete «breve durata» e dice che il testo non indica un numero di giorni.

Controindicazioni e cautele (anziani, allergie, gravidanza, insufficienza renale, scompenso cardiaco, cardiopatia ischemica, ulcera peptica, epatotossicità di nimesulide, ASA a basso dosaggio, codeina) **non** sono criteri: sono 17 voci di `avvertenze`, ciascuna con la sua frase. Le dosi (compresse, mg) non sono riportate.

`fuori_nota`: una voce, dalla frase d'apertura («limitata alle seguenti condizioni patologiche»).

## 3. Scelte di lettura

| Id | Punto | Lettura scelta | Motivo |
|---|---|---|---|
| int-1 | Pagina web: 26 principi attivi. Atto 2018 (letto a vista): 21; mancano acemetacina, acido mefenamico, fentiazac, furprofene, sulindac | Si segue la pagina web: tutti e 26 inclusi | La pagina è il testo vigente indicato come fonte, e la consegna chiede l'elenco secondo quel testo. La prima tabella della pagina coincide con quella del 2012; sembra non aggiornata all'elenco del 2018, ma non spetta a chi formalizza deciderlo. **Va deciso da una persona.** |
| int-2 | Pagina: «condizioni patologiche»; atto 2018: «condizioni», e intestazione «FANS IN MONOTERAPIA» sopra la prima tabella, assente nel riquadro della pagina | Nessun effetto sui criteri; «FANS in monoterapia» usato solo come nome del gruppo | Differenza di forma |
| int-3 | L'elenco «Farmaco in nota» in testa alla pagina scrive «Acetametacina», «Amtolmetina», «Codeina e ibuprofene» | Valgono i nomi della tabella | L'elenco di testa ha 28 voci come la tabella: stesse sostanze, grafie diverse |
| int-4 | Nimesulide «esclusivamente per il trattamento di seconda linea» | Avvertenza, non criterio | La frase sta nelle «Particolari avvertenze»; il riquadro non la contiene; il termine non è definito. La consegna citava la seconda linea come esempio di limitazione propria di un principio attivo: nel testo non è una condizione del riquadro, e la regola 2 chiede di non farne un criterio |
| int-5 | «nell'ambito delle patologie sopra descritte» | Le quattro voci come sono scritte, compresa la fase dell'osteoartrosi | Lettura più aderente alla lettera |
| int-6 | Il riquadro ammette nimesulide anche nell'osteoartrosi (dolore acuto, breve durata); le avvertenze dicono che non va più impiegata nell'osteoartrosi dolorosa | Vale il riquadro; la frase è fra le avvertenze | Solo il riquadro pone condizioni di rimborsabilità |
| int-7 | «Breve durata» non definita | Sì/no di giudizio | Nessun numero di giorni nel testo |
| int-8 | «Dolore acuto» non definito | Sì/no di giudizio | Nessuna definizione nel testo |
| int-9 | «Entità moderata»: il Background riporta la scala OMS con VAS (lieve 1-4, lieve-moderato 5-6, grave o da moderato a grave 7-10) | Sì/no di giudizio; la scala è nell'aiuto | Nessuna classe si chiama «moderata» e il riquadro non rinvia alla VAS: una soglia sarebbe inventata |
| int-10 | «Non adeguatamente controllato con altri antidolorifici assunti singolarmente» | Una sola domanda sì/no di giudizio | Il testo non dice quali, quanti, per quanto tempo |
| int-11 | Ibuprofene/codeina e le quattro patologie | Nessun limite alle quattro patologie | La seconda tabella ha la sua indicazione; il Background la ripete senza nominarle |
| int-12 | Ibuprofene/codeina «negli adulti» (Background) | Non è un criterio; è fra le avvertenze | Descrive l'indicazione autorizzata, non il riquadro |
| int-13 | «Artropatie su base connettivitica» non elencate | Sì/no di giudizio | Nessun elenco di diagnosi nel testo |
| int-14 | «Fase algica o infiammatoria» | «O» inclusivo; due domande di giudizio | I termini non sono definiti |
| int-15 | Data di entrata in vigore | `in_vigore_dal` vuoto | Non è scritta nella pagina; il PDF del 2018 non contiene gli articoli |

## 4. Non formalizzato

- «Classe A:» nel riquadro del 2012: non è nella pagina vigente né nell'allegato del 2018; il pacchetto non verifica la classe della singola confezione.
- Intestazione «FANS IN ASSOCIAZIONE FISSA CON ALTRI ANALGESICI»: non pone condizioni.
- Elenco «Farmaco in nota» in testa alla pagina: non pone condizioni.
- Premessa dell'atto del 2012 sulla modifica delle indicazioni di nimesulide: non è una condizione.
- Entrata in vigore dell'atto del 2012: riguarda il testo poi modificato.

Background, evidenze e bibliografia non sono formalizzati, salvo le frasi riportate come avvertenze.

## 5. Dubbi rimasti e controlli da fare sull'originale

1. **Elenco dei principi attivi (int-1).** Controllare sulla Gazzetta n. 246 del 22 ottobre 2018 la tabella «FANS IN MONOTERAPIA» e decidere se acemetacina, acido mefenamico, fentiazac, furprofene e sulindac sono in Nota. Lettura a vista dell'atto del 2018, in ordine: aceclofenac; acido tiaprofenico; amtolmetina guacile; celecoxib; cinnoxicam; dexibuprofene; diclofenac; diclofenac + misoprostolo; etoricoxib; flurbiprofene; ibuprofene; indometacina; ketoprofene; lornoxicam; meloxicam; nabumetone; naprossene; oxaprozina; piroxicam; proglumetacina; tenoxicam (21). Poi «Nimesulide» e, nella seconda tabella, «Ibuprofene/Codeina». L'immagine è nitida, ma è una lettura a vista, non un testo estratto.
2. **Resto del confronto con l'atto del 2018.** Le righe delle indicazioni, la riga di nimesulide e la tabella di ibuprofene/codeina coincidono con la pagina web. Nel testo di accompagnamento non ho trovato differenze su farmaci o condizioni; l'unica differenza vista è l'indirizzo per le segnalazioni di farmacovigilanza. Il confronto del testo di accompagnamento è fatto a vista, non parola per parola.
3. **Seconda linea di nimesulide (int-4).** Se chi rivede ritiene che sia una condizione di rimborsabilità, va aggiunto un criterio di giudizio a I5.
4. **Nimesulide e osteoartrosi (int-6).** Riquadro e avvertenze tirano in direzioni diverse.
5. **Articoli della determina del 2018.** Non sono nel corpus: non ho potuto leggere che cosa dispongono (sostituzione del testo, entrata in vigore).
6. **Formulazioni.** Il riquadro elenca principi attivi senza distinguere vie di somministrazione o confezioni; il pacchetto non le distingue.
7. **Identificatori dei farmaci** con più parole: scritti senza spazi né segni (`acidomefenamico`, `amtolmetinaguacile`, `diclofenacmisoprostolo`, `ibuprofenecodeina`). In un confronto con un'altra formalizzazione possono risultare diversi solo per la grafia.
8. Il verificatore non controlla l'impronta di una fonte che è una pagina web (lo fa solo per i file in `docs/`): l'impronta nel pacchetto è copiata da `manifest.json` (`page_sha256`).

## 6. Esito della verifica automatica

```
$ python3 sito/prove/verifica.py pacchetto sito/regole/nota-66.json
== sito/regole/nota-66.json
   indicazione I1: 1 variabili, 3 casi (tutte le combinazioni) {'rimborsabile': 1, 'non_rimborsabile': 1, 'non_determinabile': 1}
   indicazione I2: 3 variabili, 27 casi (tutte le combinazioni) {'rimborsabile': 5, 'non_rimborsabile': 11, 'non_determinabile': 11}
   indicazione I3: 1 variabili, 3 casi (tutte le combinazioni) {'rimborsabile': 1, 'non_rimborsabile': 1, 'non_determinabile': 1}
   indicazione I4: 1 variabili, 3 casi (tutte le combinazioni) {'rimborsabile': 1, 'non_rimborsabile': 1, 'non_determinabile': 1}
   indicazione I5: 8 variabili, 6561 casi (tutte le combinazioni) {'rimborsabile': 553, 'non_rimborsabile': 3689, 'non_determinabile': 2319}
   indicazione I6: 4 variabili, 81 casi (tutte le combinazioni) {'rimborsabile': 1, 'non_rimborsabile': 65, 'non_determinabile': 15}
   confronto fra i due motori: 6714 casi, 0 diversi
   citazioni: 34 verificate alla lettera
   ESITO: superato
```
