// Motore di valutazione delle Note AIFA: logica a tre valori (Kleene forte).
// Gira nel browser e in Node. Non ha dipendenze, non legge la rete, non conserva nulla.
// Specifica: sito/motore/SPECIFICA.md. Implementazione di riferimento: riferimento.py.
// Le due implementazioni devono dare lo stesso risultato su ogni caso: lo verifica
// sito/prove/verifica.py.

export const VERSIONE_MOTORE = '1.0.0';
export const FORMATO = 'regole-nota/1';

export const VERO = 'vero';
export const FALSO = 'falso';
export const NON_NOTO = 'non_noto';

export const ESITI = Object.freeze({
  RIMBORSABILE: 'rimborsabile',
  NON_RIMBORSABILE: 'non_rimborsabile',
  NON_DETERMINABILE: 'non_determinabile',
  FUORI_NOTA: 'fuori_nota',
  NOTA_SOSPESA: 'nota_sospesa',
  NON_COPERTO: 'non_coperto',
  INGRESSO_NON_VALIDO: 'ingresso_non_valido',
});

export const INDICAZIONE_ALTRO = 'altro';

// ---- logica a tre valori -------------------------------------------------

export function non(a) {
  return a === VERO ? FALSO : a === FALSO ? VERO : NON_NOTO;
}

export function e(valori) {
  let ignoto = false;
  for (const v of valori) {
    if (v === FALSO) return FALSO;
    if (v === NON_NOTO) ignoto = true;
  }
  return ignoto ? NON_NOTO : VERO;
}

export function o(valori) {
  let ignoto = false;
  for (const v of valori) {
    if (v === VERO) return VERO;
    if (v === NON_NOTO) ignoto = true;
  }
  return ignoto ? NON_NOTO : FALSO;
}

export function almeno(n, valori) {
  let veri = 0, ignoti = 0;
  for (const v of valori) {
    if (v === VERO) veri++;
    else if (v === NON_NOTO) ignoti++;
  }
  if (veri >= n) return VERO;
  if (veri + ignoti < n) return FALSO;
  return NON_NOTO;
}

// ---- numeri ---------------------------------------------------------------
// I numeri hanno al più tre decimali. Il confronto avviene su interi (millesimi)
// per non dipendere dall'aritmetica in virgola mobile.

const SCALA = 1000;
const millesimi = (x) => Math.round(x * SCALA);

// Un numero è ammesso con d decimali se coincide esattamente con la propria scrittura
// a d decimali. 0.1 + 0.2 non è 0.3 e viene respinto: chi chiama deve passare il numero
// letto dalla scrittura decimale, non il risultato di un calcolo.
function decimaliAmmessi(x, d) {
  return Number(x.toFixed(d)) === x;
}

function noto(valori, id) {
  return Object.prototype.hasOwnProperty.call(valori, id) && valori[id] !== null && valori[id] !== undefined;
}

// ---- espressioni ----------------------------------------------------------

function chiave(expr) {
  const chiavi = ['vero', 'falso', 'cfr', 'tra', 'in', 'farmaco_in', 'e', 'o', 'non', 'almeno'];
  const presenti = chiavi.filter((k) => Object.prototype.hasOwnProperty.call(expr, k));
  if (presenti.length !== 1) throw new Error('espressione non valida: ' + JSON.stringify(expr));
  return presenti[0];
}

function confronta(a, op, b) {
  const x = millesimi(a), y = millesimi(b);
  switch (op) {
    case '>=': return x >= y;
    case '>': return x > y;
    case '<=': return x <= y;
    case '<': return x < y;
    case '==': return x === y;
    case '!=': return x !== y;
    default: throw new Error('operatore non valido: ' + op);
  }
}

export function valutaEspressione(expr, valori, farmaco) {
  const k = chiave(expr);
  switch (k) {
    case 'vero':
      return noto(valori, expr.vero) ? (valori[expr.vero] === true ? VERO : FALSO) : NON_NOTO;
    case 'falso':
      return noto(valori, expr.falso) ? (valori[expr.falso] === false ? VERO : FALSO) : NON_NOTO;
    case 'cfr':
      return noto(valori, expr.cfr) ? (confronta(valori[expr.cfr], expr.op, expr.valore) ? VERO : FALSO) : NON_NOTO;
    case 'tra': {
      if (!noto(valori, expr.tra)) return NON_NOTO;
      const x = valori[expr.tra];
      const sopra = expr.min_escluso ? confronta(x, '>', expr.min) : confronta(x, '>=', expr.min);
      const sotto = expr.max_escluso ? confronta(x, '<', expr.max) : confronta(x, '<=', expr.max);
      return sopra && sotto ? VERO : FALSO;
    }
    case 'in':
      return noto(valori, expr.in) ? (expr.valori.includes(valori[expr.in]) ? VERO : FALSO) : NON_NOTO;
    case 'farmaco_in':
      return expr.farmaco_in.includes(farmaco) ? VERO : FALSO;
    case 'e':
      return e(expr.e.map((x) => valutaEspressione(x, valori, farmaco)));
    case 'o':
      return o(expr.o.map((x) => valutaEspressione(x, valori, farmaco)));
    case 'non':
      return non(valutaEspressione(expr.non, valori, farmaco));
    case 'almeno':
      return almeno(expr.almeno, expr.di.map((x) => valutaEspressione(x, valori, farmaco)));
  }
}

// Variabili non note che possono ancora cambiare il valore dell'espressione,
// nell'ordine in cui compaiono. Vuoto se il valore è già determinato.
export function mancanti(expr, valori, farmaco) {
  const fuori = [];
  const visita = (x) => {
    if (valutaEspressione(x, valori, farmaco) !== NON_NOTO) return;
    const k = chiave(x);
    if (k === 'vero' || k === 'falso' || k === 'cfr' || k === 'tra' || k === 'in') {
      if (!fuori.includes(x[k])) fuori.push(x[k]);
    } else if (k === 'non') visita(x.non);
    else if (k === 'e' || k === 'o') x[k].forEach(visita);
    else if (k === 'almeno') x.di.forEach(visita);
  };
  visita(expr);
  return fuori;
}

export function variabiliDi(expr) {
  const fuori = [];
  const visita = (x) => {
    const k = chiave(x);
    if (k === 'vero' || k === 'falso' || k === 'cfr' || k === 'tra' || k === 'in') {
      if (!fuori.includes(x[k])) fuori.push(x[k]);
    } else if (k === 'non') visita(x.non);
    else if (k === 'e' || k === 'o') x[k].forEach(visita);
    else if (k === 'almeno') x.di.forEach(visita);
  };
  visita(expr);
  return fuori;
}

// ---- convalida dei dati inseriti -------------------------------------------

export function convalida(pacchetto, valori) {
  const errori = [];
  for (const id of Object.keys(valori)) {
    const x = valori[id];
    if (x === null || x === undefined) continue;
    const def = pacchetto.variabili[id];
    if (!def) { errori.push({ variabile: id, motivo: 'variabile_sconosciuta' }); continue; }
    if (def.tipo === 'booleano') {
      if (x !== true && x !== false) errori.push({ variabile: id, motivo: 'atteso_si_no' });
    } else if (def.tipo === 'numero') {
      if (typeof x !== 'number' || !Number.isFinite(x)) errori.push({ variabile: id, motivo: 'atteso_numero' });
      else if (x < def.min || x > def.max) errori.push({ variabile: id, motivo: 'fuori_intervallo' });
      else if (!decimaliAmmessi(x, def.decimali || 0)) errori.push({ variabile: id, motivo: 'troppi_decimali' });
    } else if (def.tipo === 'scelta') {
      if (!def.valori.some((v) => v.id === x)) errori.push({ variabile: id, motivo: 'valore_non_previsto' });
    } else {
      errori.push({ variabile: id, motivo: 'tipo_sconosciuto' });
    }
  }
  return errori;
}

// ---- valutazione di un caso -------------------------------------------------
// caso = { farmaco, indicazione, valori }
// opzioni = { ammetti_bozza: boolean, fonti_verificate: boolean }

// Un farmaco è sospeso se il pacchetto lo segna «sospeso». Se la sospensione ha una data
// di inizio («dal», AAAA-MM-GG), vale da quel giorno: chi chiama dichiara la data di oggi
// in opzioni.oggi. Senza una data di oggi ben scritta la sospensione vale comunque.
export function farmacoSospeso(farmaco, opzioni = {}) {
  const s = farmaco && farmaco.sospeso;
  if (!s) return false;
  if (!s.dal) return true;
  const oggi = opzioni.oggi;
  if (typeof oggi !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(oggi)) return true;
  return oggi >= s.dal;
}

export function valuta(pacchetto, caso, opzioni = {}) {
  const base = {
    formato: 'esito/1',
    motore: VERSIONE_MOTORE,
    nota: pacchetto.nota,
    farmaco: caso.farmaco ?? null,
    indicazione: caso.indicazione ?? null,
    esito: null,
    motivo: null,
    criteri: [],
    mancanti: [],
    adempimenti: [],
    errori: [],
  };
  const fine = (esito, motivo, extra = {}) => ({ ...base, esito, motivo, ...extra });

  if (pacchetto.formato !== FORMATO) return fine(ESITI.NON_COPERTO, 'formato_non_riconosciuto');
  if (pacchetto.stato === 'sospesa') return fine(ESITI.NOTA_SOSPESA, 'nota_in_revisione');
  if (opzioni.fonti_verificate === false) return fine(ESITI.NOTA_SOSPESA, 'fonti_non_verificate');
  if (pacchetto.stato !== 'firmata' && !(pacchetto.stato === 'bozza' && opzioni.ammetti_bozza === true)) {
    return fine(ESITI.NON_COPERTO, 'regole_non_firmate');
  }

  const valori = caso.valori || {};
  const errori = convalida(pacchetto, valori);
  if (errori.length) return fine(ESITI.INGRESSO_NON_VALIDO, 'dati_non_validi', { errori });

  const farmaco = pacchetto.farmaci.find((f) => f.id === caso.farmaco);
  if (!farmaco) return fine(ESITI.FUORI_NOTA, 'farmaco_non_in_nota');
  // Farmaco su cui le fonti ufficiali non concordano: nessun esito, qualunque sia il caso.
  if (farmacoSospeso(farmaco, opzioni)) return fine(ESITI.NOTA_SOSPESA, 'farmaco_sospeso');
  if (caso.indicazione === INDICAZIONE_ALTRO) return fine(ESITI.FUORI_NOTA, 'uso_non_regolato_dalla_nota');

  const ind = pacchetto.indicazioni.find((i) => i.id === caso.indicazione);
  if (!ind) return fine(ESITI.INGRESSO_NON_VALIDO, 'indicazione_sconosciuta', { errori: [{ variabile: null, motivo: 'indicazione_sconosciuta' }] });
  if (!ind.farmaci.includes(caso.farmaco)) return fine(ESITI.NON_RIMBORSABILE, 'farmaco_non_previsto_per_indicazione');

  const criteri = ind.criteri.map((c) => ({
    id: c.id,
    valore: valutaEspressione(c.condizione, valori, caso.farmaco),
    mancanti: mancanti(c.condizione, valori, caso.farmaco),
  }));
  const totale = e(criteri.map((c) => c.valore));

  if (totale === FALSO) return fine(ESITI.NON_RIMBORSABILE, 'criterio_non_soddisfatto', { criteri });
  if (totale === NON_NOTO) {
    const m = [];
    for (const c of criteri) for (const v of c.mancanti) if (!m.includes(v)) m.push(v);
    return fine(ESITI.NON_DETERMINABILE, 'dati_mancanti', { criteri, mancanti: m });
  }
  const adempimenti = [];
  for (const [i, a] of (ind.adempimenti || []).entries()) {
    const v = a.se ? valutaEspressione(a.se, valori, caso.farmaco) : VERO;
    if (v === FALSO) continue;
    adempimenti.push({ indice: i, da_verificare: v === NON_NOTO, mancanti: a.se ? mancanti(a.se, valori, caso.farmaco) : [] });
  }
  return fine(ESITI.RIMBORSABILE, 'criteri_soddisfatti', { criteri, adempimenti });
}

// ---- forma canonica e impronta ----------------------------------------------
// JSON con le chiavi in ordine alfabetico e senza spazi: la stessa struttura dà
// sempre la stessa stringa, in ogni linguaggio.

export function canonico(x) {
  if (x === null || typeof x !== 'object') return JSON.stringify(x);
  if (Array.isArray(x)) return '[' + x.map(canonico).join(',') + ']';
  return '{' + Object.keys(x).sort().map((k) => JSON.stringify(k) + ':' + canonico(x[k])).join(',') + '}';
}

export async function impronta(x) {
  const dati = new TextEncoder().encode(typeof x === 'string' ? x : canonico(x));
  const h = await globalThis.crypto.subtle.digest('SHA-256', dati);
  return Array.from(new Uint8Array(h)).map((b) => b.toString(16).padStart(2, '0')).join('');
}
