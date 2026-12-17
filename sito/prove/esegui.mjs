// Esegue il motore del browser su casi letti da standard input, uno per riga (JSON).
// Riga {"pacchetto": "<percorso>"} carica un pacchetto; riga {"caso":…, "opzioni":…} lo valuta;
// riga {"espr":…, "valori":…, "farmaco":…} valuta una sola espressione.
// Serve a sito/prove/verifica.py per il confronto con il motore di riferimento.
import { readFileSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { valuta, valutaEspressione, mancanti, canonico, impronta } from '../motore/motore.js';

let pacchetto = null;
const rl = createInterface({ input: process.stdin, crlfDelay: Infinity });
const fuori = [];
for await (const riga of rl) {
  if (!riga.trim()) continue;
  const r = JSON.parse(riga);
  if (r.pacchetto) { pacchetto = JSON.parse(readFileSync(r.pacchetto, 'utf8')); continue; }
  if (r.pacchetto_json) { pacchetto = r.pacchetto_json; continue; }
  if (r.espr) {
    fuori.push(JSON.stringify({ v: valutaEspressione(r.espr, r.valori, r.farmaco ?? null), m: mancanti(r.espr, r.valori, r.farmaco ?? null) }));
  } else if (r.canonico !== undefined) {
    fuori.push(JSON.stringify({ c: canonico(r.canonico), h: await impronta(r.canonico) }));
  } else {
    fuori.push(JSON.stringify(valuta(pacchetto, r.caso, r.opzioni || {})));
  }
  if (fuori.length >= 5000) { process.stdout.write(fuori.join('\n') + '\n'); fuori.length = 0; }
}
if (fuori.length) process.stdout.write(fuori.join('\n') + '\n');
