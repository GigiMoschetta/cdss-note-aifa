// Interfaccia della Guida alle Note AIFA. Nessuna dipendenza, nessuna richiesta a terzi.
// I dati inseriti dal medico vivono solo in memoria: non vengono inviati né salvati.
import { valuta, farmacoSospeso, variabiliDi, canonico, impronta, VERSIONE_MOTORE, ESITI, VERO, FALSO, INDICAZIONE_ALTRO } from './motore.js';

const $ = (sel, el = document) => el.querySelector(sel);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const piega = (s) => String(s).toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ').trim();
const data = (iso) => (iso ? new Date(iso).toLocaleDateString('it-IT', { day: 'numeric', month: 'long', year: 'numeric', ...(iso.length === 10 ? { timeZone: 'UTC' } : {}) }) : '');
const dataOra = (iso) => new Date(iso).toLocaleString('it-IT', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' });

const S = { indice: null, q: '', linguetta: {}, caso: null, cache: new Map(), ricerca: null };
const main = $('#contenuto');

async function carica(percorso, testo = false) {
  if (!S.cache.has(percorso)) {
    S.cache.set(percorso, fetch(percorso).then((r) => {
      if (!r.ok) throw new Error(`${percorso}: ${r.status}`);
      return testo ? r.text() : r.json();
    }));
  }
  return S.cache.get(percorso);
}

// ---- freschezza delle fonti --------------------------------------------------
function freschezza() {
  const eta = (Date.now() - new Date(S.indice.fonti_verificate_il).getTime()) / 3600000;
  return { ore: eta, valida: eta <= S.indice.validita_attestato_ore };
}
// In un sito pubblico un attestato scaduto sospende gli esiti. Nell'anteprima si avvisa soltanto.
const fontiVerificate = () => freschezza().valida || S.indice.anteprima;

function avvisi() {
  const a = [];
  if (S.indice.anteprima) {
    a.push('<div class="avviso"><strong>Anteprima.</strong> Le schede «In breve» e le regole della verifica guidata sono bozze lette da un programma e non ancora riviste da un clinico. Fa fede il testo ufficiale, sempre accanto. Nel sito pubblico queste parti restano spente finché non sono firmate.</div>');
  }
  if (!freschezza().valida) {
    a.push(`<div class="avviso grave"><strong>Fonti non verificate da più di ${S.indice.validita_attestato_ore} ore.</strong> L'ultimo controllo sui siti ufficiali è del ${dataOra(S.indice.fonti_verificate_il)}. ${S.indice.anteprima ? 'In un sito pubblico la verifica guidata sarebbe sospesa.' : 'La verifica guidata è sospesa: resta la consultazione.'}</div>`);
  }
  $('#avvisi').innerHTML = a.join('');
  $('#piede-fonti').textContent = `Fonti ufficiali verificate il ${dataOra(S.indice.fonti_verificate_il)}.`;
}

// ---- navigazione ---------------------------------------------------------------
function rotta() {
  const h = location.hash.replace(/^#/, '');
  if (h.startsWith('nota-')) return { vista: 'nota', slug: h.slice(5) };
  if (['verbale', 'stato', 'informazioni'].includes(h)) return { vista: h };
  return { vista: 'home' };
}

async function disegna() {
  const r = rotta();
  document.querySelectorAll('.testata nav a').forEach((a) => {
    const qui = a.getAttribute('href') === '#' + (r.vista === 'nota' ? 'home' : r.vista);
    if (qui) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  });
  try {
    if (r.vista === 'home') disegnaHome();
    else if (r.vista === 'nota') await disegnaNota(r.slug);
    else if (r.vista === 'verbale') disegnaVerifica();
    else if (r.vista === 'stato') await disegnaStato();
    else disegnaInformazioni();
  } catch (e) {
    main.innerHTML = `<div class="avviso grave"><strong>Qualcosa non ha funzionato.</strong> ${esc(e.message)}. Ricarica la pagina; se il problema resta, consulta direttamente <a href="https://www.aifa.gov.it/elenco-note-aifa">l'elenco delle Note sul sito AIFA</a>.</div>`;
  }
}

// ---- pagina iniziale -------------------------------------------------------------
function voceNota(n) {
  const segni = [];
  if (n.regole) segni.push(`<span class="segno attivo">verifica guidata${n.regole === 'bozza' ? ' · bozza' : ''}</span>`);
  if (n.piano_terapeutico === 'sì') segni.push('<span class="segno">piano terapeutico</span>');
  if (!n.in_vigore) segni.push('<span class="segno">abolita</span>');
  return `<a class="nota-voce${n.in_vigore ? '' : ' abolita'}" href="#nota-${esc(n.slug)}"><span class="numero">${esc(n.codice)}</span><span class="area">${esc(n.in_vigore && n.area ? n.area : 'Nota ' + n.codice)}</span><span class="segni">${segni.join('')}</span></a>`;
}

function disegnaHome() {
  const I = S.indice;
  const vigenti = I.note.filter((n) => n.in_vigore), abolite = I.note.filter((n) => !n.in_vigore);
  main.innerHTML = `
    <section class="apertura">
      <h1>Questo farmaco si può prescrivere a carico del Servizio sanitario?</h1>
      <p>Cerca un principio attivo o il numero di una Nota. Trovi le condizioni di rimborsabilità con il testo ufficiale accanto, i documenti e le ultime modifiche.</p>
      <form class="campo-ricerca" id="form-ricerca" role="search">
        <input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="Per esempio: apixaban, 97, statine" aria-label="Farmaco, numero di Nota o parola da cercare" value="${esc(S.q)}">
      </form>
      <div class="risultati" id="risultati" aria-live="polite"></div>
    </section>
    <section class="sezione">
      <header><h2>Le ${vigenti.length} Note in vigore</h2><p>Elenco verificato sul sito AIFA il ${data(I.fonti_verificate_il)}</p></header>
      <div class="griglia-note">${vigenti.map(voceNota).join('')}</div>
    </section>
    <section class="sezione">
      <header><h2>Modifiche pubblicate in Gazzetta nel 2026</h2><p>Gazzetta Ufficiale letta fino al ${data(I.gazzetta_controllata_fino_al)}</p></header>
      <ul class="elenco-atti">${I.novita.map((a) => `<li><span class="quando">${data(a.data)} · Gazzetta Ufficiale ${esc(a.gazzetta.replace(/ del .*/, ''))}</span><span>${esc(a.titolo)}</span><span class="piccolo"><a href="${esc(a.url)}" rel="noopener">Atto in Gazzetta</a>${a.note.map((x) => I.note.find((n) => n.codice === x)).filter(Boolean).map((n) => ` · <a href="#nota-${esc(n.slug)}">Nota ${esc(n.codice)}</a>`).join('')}</span></li>`).join('')}</ul>
    </section>
    <section class="sezione">
      <header><h2>Note abolite</h2><p>Restano consultabili con l'atto che le ha abolite</p></header>
      <div class="griglia-note">${abolite.map(voceNota).join('')}</div>
    </section>`;
  const q = $('#q');
  q.addEventListener('input', () => { S.q = q.value; cerca(); });
  $('#form-ricerca').addEventListener('submit', (e) => { e.preventDefault(); cerca(true); });
  cerca();
}

function evidenzia(testo, termini) {
  let out = esc(testo);
  for (const t of termini) {
    if (t.length < 2) continue;
    const re = new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/[aeiou]/g, (v) => ({ a: '[aàá]', e: '[eèé]', i: '[iìí]', o: '[oòó]', u: '[uùú]' }[v])) + ')', 'gi');
    out = out.replace(re, '<mark>$1</mark>');
  }
  return out;
}

async function cerca(nelTesto = false) {
  const box = $('#risultati');
  if (!box) return;
  const q = piega(S.q);
  if (!q) { box.innerHTML = ''; return; }
  const I = S.indice, righe = [];
  const numero = q.replace(/^nota\s*/, '');
  for (const n of I.note) {
    if (piega(n.codice) === numero || piega(n.codice).replace(/^0+/, '') === numero.replace(/^0+/, '')) {
      righe.push(`<a class="risultato" href="#nota-${esc(n.slug)}"><span class="cosa">Nota ${esc(n.codice)}</span><span class="dove">${n.in_vigore ? esc(n.area) : 'Abolita'}</span><span class="freccia">Apri la Nota</span></a>`);
    }
  }
  const farmaci = I.farmaci.filter((f) => piega(f.nome).includes(q)).sort((a, b) => piega(a.nome).indexOf(q) - piega(b.nome).indexOf(q)).slice(0, 12);
  for (const f of farmaci) {
    for (const c of f.note) {
      const n = I.note.find((x) => x.codice === c);
      righe.push(`<a class="risultato" href="#nota-${esc(n.slug)}" data-farmaco="${esc(f.nome)}"><span class="cosa">${evidenzia(f.nome, [q])}</span><span class="dove">Nota ${esc(c)} · ${esc(n.area)}</span><span class="freccia">Apri la Nota</span></a>`);
    }
  }
  if (q.length >= 3) {
    for (const n of I.note) {
      if (n.in_vigore && piega(n.area).includes(q) && !righe.some((r) => r.includes(`#nota-${n.slug}"><span class="cosa">Nota`))) {
        righe.push(`<a class="risultato" href="#nota-${esc(n.slug)}"><span class="cosa">Nota ${esc(n.codice)}</span><span class="dove">${evidenzia(n.area, [q])}</span><span class="freccia">Apri la Nota</span></a>`);
      }
    }
  }
  let coda = '';
  if (q.length >= 3) {
    if (nelTesto || !righe.length) {
      coda = '<p class="vuoto">Cerco nei testi ufficiali…</p>';
      box.innerHTML = (righe.join('') || '<p class="vuoto">Nessun farmaco e nessuna Nota con questo nome nell\'elenco.</p>') + coda;
      const blocchi = await carica('dati/ricerca.json');
      if (piega(S.q) !== q) return;
      const termini = q.split(' ').filter((t) => t.length >= 2);
      const trovati = [];
      for (const b of blocchi) {
        const t = piega(b.t);
        if (!termini.every((x) => t.includes(x))) continue;
        const pos = t.indexOf(termini[0]);
        const conta = termini.reduce((s, x) => s + t.split(x).length - 1, 0);
        trovati.push({ b, pos, conta });
      }
      trovati.sort((a, b) => b.conta - a.conta);
      coda = trovati.length
        ? `<p class="vuoto">Nei testi ufficiali: ${trovati.length} ${trovati.length === 1 ? 'passo' : 'passi'}${trovati.length > 15 ? ', i primi 15' : ''}.</p>` + trovati.slice(0, 15).map(({ b, pos }) => {
          const da = Math.max(0, pos - 90);
          const brano = (da ? '…' : '') + b.t.slice(da, pos + 190) + '…';
          return `<a class="risultato" href="#nota-${esc(b.s)}" data-linguetta="testo"><span class="cosa">Nota ${esc(b.n)}</span><span class="dove">${esc(b.d)}${b.p ? ', pagina ' + b.p : ''}</span><span class="dove intera">${evidenzia(brano, termini)}</span></a>`;
        }).join('')
        : '<p class="vuoto">Nessun passo dei testi ufficiali contiene tutte le parole cercate.</p>';
    } else {
      coda = `<p class="vuoto">Premi Invio per cercare «${esc(S.q)}» anche dentro i testi ufficiali.</p>`;
    }
  }
  box.innerHTML = (righe.join('') || (coda ? '' : '<p class="vuoto">Nessun risultato. Prova con il principio attivo, non con il nome commerciale.</p>')) + coda;
  box.querySelectorAll('a[data-farmaco], a[data-linguetta]').forEach((a) => a.addEventListener('click', () => {
    const slug = a.getAttribute('href').slice(6);
    if (a.dataset.linguetta) S.linguetta[slug] = a.dataset.linguetta;
    if (a.dataset.farmaco) S.farmacoCercato = { slug, nome: a.dataset.farmaco };
  }));
}

// ---- pagina di una Nota ------------------------------------------------------------
const lista = (xs) => (xs && xs.length ? `<ul>${xs.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : '');

function schedaInBreve(N) {
  const s = N.scheda;
  if (!s) {
    return `<div class="carta larga"><h3>Scheda non ancora disponibile</h3><p>Per questa Nota la scheda riassuntiva non è stata ancora rivista da un clinico, quindi non viene mostrata. Trovi il testo ufficiale nella linguetta «Testo» e i documenti in «Documenti».</p></div>`;
  }
  const rim = s.rimandi || {};
  const rimandi = [...(rim.allegati || []), ...(rim.altre_note || []).map((x) => 'Altre Note: ' + x), rim.rcp ? 'Schede tecniche: ' + rim.rcp : null, rim.regioni ? 'Regioni: ' + rim.regioni : null].filter(Boolean);
  return `
    ${s.rivista ? `<p class="nota-margine">Scheda rivista da ${esc(s.rivista_da)} il ${data(s.rivista_il)}.</p>` : '<div class="avviso"><strong>Scheda di lettura non rivista.</strong> È un riassunto compilato da un programma sul testo ufficiale. Serve a orientarsi: prima di prescrivere leggi il testo della Nota.</div>'}
    <div class="carte">
      <div class="carta"><h3>Quali farmaci</h3><ul class="farmaci">${s.farmaci.map((f) => `<li title="${esc(f.voce)}">${esc(f.nome)}</li>`).join('')}</ul>${s.farmaci.some((f) => !f.nel_testo) ? '<p class="nota-margine">Alcune voci non sono state ritrovate alla lettera nel testo ufficiale: controlla sul documento.</p>' : ''}</div>
      <div class="carta"><h3>Chi può prescrivere</h3><p>${esc(s.prescrittore || 'Non indicato nella scheda.')}</p>${s.prescrittore_frase ? `<p class="frase">«${esc(s.prescrittore_frase)}»</p>` : ''}</div>
      <div class="carta larga"><h3>Quando è a carico del Servizio sanitario</h3>${lista(s.indicazioni)}${s.indicazioni_nota ? `<p class="nota-margine">${esc(s.indicazioni_nota)}</p>` : ''}</div>
      <div class="carta"><h3>Piano terapeutico, scheda, registro</h3><p><span class="pillola ${s.piano_terapeutico ? 'forse' : ''}">${s.piano_terapeutico === true ? 'Piano terapeutico richiesto' : s.piano_terapeutico === false ? 'Nessun piano terapeutico' : 'Vedi nota'}</span></p>${s.piano_terapeutico_nota ? `<p>${esc(s.piano_terapeutico_nota)}</p>` : ''}${s.scheda_o_registro ? `<p>${esc(s.scheda_o_registro)}</p>` : ''}</div>
      <div class="carta"><h3>Durata e rivalutazione</h3><p>${esc(s.durata || 'La scheda non riporta indicazioni di durata: vedi il testo.')}</p></div>
      ${s.ultimo_atto ? `<div class="carta"><h3>Ultimo atto</h3><p>${esc(s.ultimo_atto)}</p>${s.in_vigore_dal ? `<p class="nota-margine">In vigore dal ${esc(s.in_vigore_dal)}</p>` : ''}</div>` : ''}
      ${rimandi.length ? `<div class="carta"><h3>Rimanda a</h3>${lista(rimandi)}</div>` : ''}
    </div>`;
}

function puntiAperti(N, pac) {
  const s = N.scheda;
  const parti = [];
  if (pac?.interpretazioni?.length) {
    parti.push(`<div class="carta larga"><h3>Letture scelte nelle regole della verifica guidata</h3><ul>${pac.interpretazioni.map((x) => `<li><strong>${esc(x.punto)}</strong><br>Lettura adottata: ${esc(x.lettura)}${x.alternativa ? `<br><span class="nota-margine">Alternativa: ${esc(x.alternativa)}</span>` : ''}</li>`).join('')}</ul></div>`);
  }
  if (pac?.non_formalizzato?.length) {
    parti.push(`<div class="carta larga"><h3>Parti della Nota che la verifica guidata non copre</h3><ul>${pac.non_formalizzato.map((x) => `<li>${esc(x.testo)}<br><span class="nota-margine">${esc(x.motivo || '')}</span></li>`).join('')}</ul></div>`);
  }
  if (s?.ambiguita?.length) parti.push(`<div class="carta larga"><h3>Punti ambigui o incoerenti nei testi ufficiali</h3>${lista(s.ambiguita)}</div>`);
  if (s?.termini_di_giudizio?.length) parti.push(`<div class="carta"><h3>Termini lasciati al giudizio del medico</h3>${lista(s.termini_di_giudizio)}</div>`);
  if (s?.non_verificato?.length) parti.push(`<div class="carta"><h3>Non verificato nella lettura</h3>${lista(s.non_verificato)}</div>`);
  return parti.length ? `<p class="nota-margine">Questi punti aspettano la decisione di un revisore clinico. Finché restano aperti, dove contano per l'esito la verifica guidata chiede al medico di dichiarare lui il dato.</p><div class="carte">${parti.join('')}</div>` : '<p class="vuoto">Nessun punto aperto registrato per questa Nota.</p>';
}

function documenti(N) {
  const doc = N.documenti.map((d) => `<li><a href="${esc(d.url)}" rel="noopener">${esc(d.etichetta)}</a><span class="dettagli">${d.tipo ? `<span>${esc(d.tipo)}</span>` : ''}${d.pagine ? `<span>${d.pagine} ${d.pagine === 1 ? 'pagina' : 'pagine'}</span>` : ''}${d.solo_immagine.length ? `<span>${d.solo_immagine.length} solo immagine</span>` : ''}${d.scaricato_il ? `<span>letto il ${data(d.scaricato_il)}</span>` : ''}</span>${d.sha256 ? `<span class="impronta" title="Impronta SHA-256 del file letto">${esc(d.sha256)}</span>` : ''}</li>`).join('');
  const atti = N.atti_gazzetta.map((a) => `<li><a href="${esc(a.url)}" rel="noopener">${esc(a.titolo)}</a><span class="dettagli"><span>Gazzetta Ufficiale ${esc(a.gazzetta)}</span></span></li>`).join('');
  return `<div class="sezione"><header><h2>Dalla pagina AIFA della Nota</h2><p><a href="${esc(N.url)}" rel="noopener">Apri la pagina ufficiale</a> · letta il ${data(N.scaricata_il)}</p></header><ul class="documenti">${doc || '<li>Nessun documento collegato.</li>'}</ul></div>
    ${atti ? `<div class="sezione"><header><h2>Atti in Gazzetta Ufficiale</h2></header><ul class="documenti">${atti}</ul></div>` : ''}`;
}

function testo(N) {
  const parti = [];
  if (N.testo) {
    parti.push(`<div class="testo-ufficiale"><p class="nota-margine in-testa">Testo estratto dal documento <a href="${esc(N.testo.url)}" rel="noopener">${esc(N.testo.fonte)}</a>${N.testo.riparato ? ', con le legature dei caratteri ricostruite' : ''}. Tabelle e immagini possono risultare disordinate o mancare: fa fede il documento.</p>${N.testo.pagine.map((p, i) => `<h3>Pagina ${i + 1}</h3><pre>${esc(p)}</pre>`).join('')}</div>`);
  }
  parti.push(`<div class="testo-ufficiale"><p class="nota-margine in-testa">Testo della <a href="${esc(N.url)}" rel="noopener">pagina AIFA della Nota</a>, letta il ${data(N.scaricata_il)}.</p><pre>${esc(N.testo_pagina)}</pre></div>`);
  return parti.join('');
}

async function disegnaNota(slug) {
  const voce = S.indice.note.find((n) => n.slug === slug);
  if (!voce) { main.innerHTML = '<p class="vuoto">Questa Nota non esiste. <a href="#home">Torna alla ricerca</a>.</p>'; return; }
  const N = await carica(`dati/nota-${slug}.json`);
  let pac = null;
  if (N.regole) {
    const grezzo = await carica(`dati/regole/nota-${slug}.json`, true);
    pac = JSON.parse(grezzo);
    pac.__sha256 = await impronta(grezzo);
  }
  if (rotta().slug !== slug) return;
  const linguette = [['breve', 'In breve'], ['caso', 'Controlla un caso'], ['documenti', 'Documenti'], ['testo', 'Testo'], ['aperti', 'Punti aperti']];
  let att = S.linguetta[slug] || (S.farmacoCercato?.slug === slug && pac ? 'caso' : 'breve');
  if (!N.in_vigore && (att === 'caso' || att === 'aperti')) att = 'breve';
  S.linguetta[slug] = att;
  main.innerHTML = `
    <div class="capo-nota">
      <span class="caselle grandi${N.in_vigore ? '' : ' spente'}" aria-hidden="true">${[...N.codice.padStart(3, ' ')].map((c) => `<i>${c === ' ' ? '&nbsp;' : esc(c)}</i>`).join('')}</span>
      <div class="titoli">
        <h1>Nota ${esc(N.codice)}${N.area && N.in_vigore ? ' · ' + esc(N.area) : ''}</h1>
        <div class="sotto"><span class="pillola ${N.in_vigore ? 'si' : 'no'}">${N.in_vigore ? 'In vigore' : 'Abolita'}</span><span>Pagina AIFA letta il ${data(N.scaricata_il)}</span><a href="${esc(N.url)}" rel="noopener">Apri su aifa.gov.it</a></div>
      </div>
    </div>
    <div class="linguette" role="tablist">${linguette.filter(([id]) => N.in_vigore || id === 'documenti' || id === 'testo' || id === 'breve').map(([id, nome]) => `<button role="tab" aria-selected="${id === att}" data-l="${id}">${nome}</button>`).join('')}</div>
    <div class="pannello" id="pannello"></div>`;
  main.querySelectorAll('.linguette button').forEach((b) => b.addEventListener('click', () => { S.linguetta[slug] = b.dataset.l; disegnaNota(slug); }));
  const P = $('#pannello');
  if (att === 'breve') P.innerHTML = N.in_vigore ? schedaInBreve(N) : `<div class="carta"><h3>Nota abolita</h3><p>${esc(N.etichetta)}. I medicinali che ne facevano parte non seguono più questa Nota: l'atto di abolizione è nella linguetta «Documenti».</p></div>`;
  else if (att === 'documenti') P.innerHTML = documenti(N);
  else if (att === 'testo') P.innerHTML = testo(N);
  else if (att === 'aperti') P.innerHTML = puntiAperti(N, pac);
  else disegnaCaso(P, N, pac);
}

// ---- verifica guidata -----------------------------------------------------------------
function citazione(pac, id) {
  const c = pac.citazioni[id];
  if (!c) return '';
  const dove = c.file.startsWith('docs/') ? `${pac.fonte.file === c.file ? pac.fonte.etichetta : c.file.replace(/^docs\/\d+__/, '')}${c.pagina ? ', pagina ' + c.pagina : ''}` : c.file.startsWith('pages/') ? 'Pagina AIFA della Nota' : c.file.startsWith('collegati/') ? 'Documento AIFA: ' + c.file.replace(/^collegati\/(docs|pages)\/(\d+__)?/, '').replace(/[_-]+/g, ' ').replace(/\.(pdf|html)$/, '') + (c.pagina ? ', pagina ' + c.pagina : '') : 'Gazzetta Ufficiale, atto ' + c.file.replace(/^gu_atti\/|\.txt$/g, '');
  return `<blockquote class="citazione"><q>${esc(c.testo)}</q><span class="fonte">${esc(dove)}</span></blockquote>`;
}

function leggiNumero(s) {
  const t = s.trim();
  if (!t) return { vuoto: true };
  if (!/^\d+([.,]\d+)?$/.test(t)) return { errore: 'Scrivi un numero, per esempio 2 oppure 2,5.' };
  return { valore: Number(t.replace(',', '.')) };
}

const MOTIVI = { atteso_numero: 'non è un numero', fuori_intervallo: 'è fuori dai valori ammessi', troppi_decimali: 'ha troppi decimali', atteso_si_no: 'deve essere sì o no', valore_non_previsto: 'non è fra i valori previsti', variabile_sconosciuta: 'dato non previsto' };

// La data di oggi in Italia (AAAA-MM-GG): serve alle sospensioni che cominciano a una data.
function oggiInItalia() {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Rome', year: 'numeric', month: '2-digit', day: '2-digit' }).formatToParts(new Date()).map((x) => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day}`;
}
const opzioniMotore = () => ({ ammetti_bozza: S.indice.anteprima, fonti_verificate: fontiVerificate(), oggi: oggiInItalia() });

function variabiliIndicazione(pac, ind) {
  const vs = [];
  for (const c of ind.criteri) for (const v of variabiliDi(c.condizione)) if (!vs.includes(v)) vs.push(v);
  for (const a of ind.adempimenti || []) if (a.se) for (const v of variabiliDi(a.se)) if (!vs.includes(v)) vs.push(v);
  return vs;
}

function disegnaCaso(P, N, pac) {
  if (!pac) {
    P.innerHTML = `<div class="carta"><h3>Verifica guidata non attiva per questa Nota</h3><p>La verifica guidata si accende Nota per Nota, quando le regole sono state confrontate con il testo ufficiale e firmate da un clinico. Per la Nota ${esc(N.codice)} non lo sono ancora: usa «In breve» e «Testo».</p></div>`;
    return;
  }
  if (!S.caso || S.caso.slug !== N.slug) S.caso = { slug: N.slug, farmaco: null, indicazione: null, valori: {}, testi: {} };
  const K = S.caso;
  if (S.farmacoCercato?.slug === N.slug) {
    const f = pac.farmaci.find((x) => piega(x.nome) === piega(S.farmacoCercato.nome));
    if (f && !K.farmaco) K.farmaco = f.id;
    S.farmacoCercato = null;
  }
  const gruppi = new Map();
  for (const f of pac.farmaci) { const g = f.gruppo || ''; if (!gruppi.has(g)) gruppi.set(g, []); gruppi.get(g).push(f); }
  const sospeso = farmacoSospeso(pac.farmaci.find((f) => f.id === K.farmaco), opzioniMotore());
  if (sospeso) K.indicazione = null;
  const inds = K.farmaco && !sospeso ? pac.indicazioni.filter((i) => i.farmaci.includes(K.farmaco)) : [];
  if (K.indicazione && K.indicazione !== INDICAZIONE_ALTRO && !inds.some((i) => i.id === K.indicazione)) K.indicazione = null;
  const ind = pac.indicazioni.find((i) => i.id === K.indicazione);
  const vs = ind ? variabiliIndicazione(pac, ind) : [];
  for (const v of Object.keys(K.valori)) if (!vs.includes(v)) { delete K.valori[v]; delete K.testi[v]; }

  const domanda = (v) => {
    const d = pac.variabili[v];
    let campo;
    if (d.tipo === 'numero') {
      campo = `<div class="numero-campo"><input id="v-${esc(v)}" type="text" inputmode="decimal" autocomplete="off" data-v="${esc(v)}" value="${esc(K.testi[v] ?? '')}" aria-describedby="e-${esc(v)}"><span>${esc(d.unita)}</span><span class="piccolo">da ${d.min} a ${d.max}</span></div>`;
    } else {
      const opz = d.tipo === 'booleano' ? [[true, 'Sì'], [false, 'No']] : d.valori.map((x) => [x.id, x.etichetta]);
      campo = `<div class="scelte" role="group" aria-label="${esc(d.etichetta)}">${opz.map(([val, et]) => `<button type="button" class="scelta" data-v="${esc(v)}" data-val="${esc(JSON.stringify(val))}" aria-pressed="${K.valori[v] === val}">${esc(et)}</button>`).join('')}<button type="button" class="scelta" data-v="${esc(v)}" data-val="null" aria-pressed="${K.valori[v] === undefined}">Non so</button></div>`;
    }
    return `<div class="domanda" data-d="${esc(v)}"><label class="testo-domanda" for="v-${esc(v)}">${esc(d.domanda)}</label>${d.giudizio ? '<span class="piccolo">La Nota non definisce questo termine: la valutazione è tua.</span>' : ''}${d.aiuto ? `<span class="aiuto">${esc(d.aiuto)}</span>` : ''}${campo}<span class="errore" id="e-${esc(v)}" role="alert"></span><span class="superflua-nota" hidden>Con i dati già inseriti questa risposta non cambia l'esito.</span>${d.citazione ? `<details class="perche"><summary>Perché te lo chiedo</summary>${citazione(pac, d.citazione)}</details>` : ''}</div>`;
  };

  P.innerHTML = `
    ${pac.stato === 'bozza' ? '<div class="avviso"><strong>Regole in bozza, non firmate.</strong> Sono state confrontate dal programma con il testo ufficiale, frase per frase, ma nessun clinico le ha ancora riviste. L\'esito qui sotto serve a provare lo strumento: non usarlo per decidere una prescrizione.</div>' : ''}
    <div class="caso">
      <div class="passi">
        <div class="passo"><h3><span class="n">1</span>Quale farmaco?</h3>
          ${[...gruppi].map(([g, fs]) => `<div class="gruppo-farmaci">${g ? `<span>${esc(g)}</span>` : ''}<div class="scelte">${fs.map((f) => `<button type="button" class="scelta" data-farmaco="${esc(f.id)}" aria-pressed="${K.farmaco === f.id}">${esc(f.nome)}${farmacoSospeso(f, opzioniMotore()) ? '<small>nessun esito: vedi perché</small>' : f.sospeso?.dal ? `<small>cambia dal ${esc(data(f.sospeso.dal))}</small>` : ''}</button>`).join('')}</div></div>`).join('')}
        </div>
        ${K.farmaco && !sospeso ? `<div class="passo"><h3><span class="n">2</span>Per quale uso lo prescrivi?</h3>
          <div class="scelte colonna">${inds.map((i) => `<button type="button" class="scelta" data-ind="${esc(i.id)}" aria-pressed="${K.indicazione === i.id}">${esc(i.titolo)}${i.descrizione ? `<small>${esc(i.descrizione)}</small>` : ''}</button>`).join('')}
          <button type="button" class="scelta" data-ind="${INDICAZIONE_ALTRO}" aria-pressed="${K.indicazione === INDICAZIONE_ALTRO}">Un altro uso<small>Non è fra quelli che la Nota ${esc(N.codice)} prevede per questo farmaco</small></button></div>
        </div>` : ''}
        ${ind ? `<div class="passo"><h3><span class="n">3</span>Che cosa sai del caso?</h3><p class="piccolo">Rispondi a ciò che sai. Ciò che lasci su «Non so» o vuoto non viene mai contato come un sì o come un no.</p>${vs.map(domanda).join('')}</div>` : ''}
      </div>
      <aside class="esito" id="esito" aria-live="polite"></aside>
    </div>
    <button type="button" class="barra-esito" id="barra-esito" hidden></button>`;
  $('#barra-esito', P).addEventListener('click', () => $('#esito', P).scrollIntoView({ block: 'start' }));

  P.querySelectorAll('[data-farmaco]').forEach((b) => b.addEventListener('click', () => { K.farmaco = b.dataset.farmaco; disegnaCaso(P, N, pac); }));
  P.querySelectorAll('[data-ind]').forEach((b) => b.addEventListener('click', () => { K.indicazione = b.dataset.ind; disegnaCaso(P, N, pac); }));
  P.querySelectorAll('.scelta[data-v]').forEach((b) => b.addEventListener('click', () => {
    const val = JSON.parse(b.dataset.val);
    if (val === null) delete K.valori[b.dataset.v]; else K.valori[b.dataset.v] = val;
    b.parentElement.querySelectorAll('.scelta').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    aggiornaEsito(P, N, pac);
  }));
  P.querySelectorAll('input[data-v]').forEach((inp) => inp.addEventListener('input', () => {
    K.testi[inp.dataset.v] = inp.value;
    aggiornaEsito(P, N, pac);
  }));
  aggiornaEsito(P, N, pac);
}

function aggiornaEsito(P, N, pac) {
  const K = S.caso, box = $('#esito', P);
  const ind = pac.indicazioni.find((i) => i.id === K.indicazione);
  // numeri: dal testo scritto al valore, con i messaggi di errore accanto al campo
  let erroriCampo = false;
  for (const inp of P.querySelectorAll('input[data-v]')) {
    const v = inp.dataset.v, r = leggiNumero(inp.value), e = $('#e-' + CSS.escape(v), P);
    let msg = '';
    if (r.vuoto) delete K.valori[v];
    else if (r.errore) { delete K.valori[v]; msg = r.errore; }
    else K.valori[v] = r.valore;
    if (!msg && !r.vuoto) {
      const d = pac.variabili[v];
      if (r.valore < d.min || r.valore > d.max) msg = `Il valore deve stare fra ${d.min} e ${d.max} ${d.unita}.`;
      else if (Number(r.valore.toFixed(d.decimali || 0)) !== r.valore) msg = (d.decimali || 0) === 0 ? 'Scrivi un numero intero.' : `Al più ${d.decimali} decimali.`;
    }
    e.textContent = msg; inp.setAttribute('aria-invalid', String(!!msg));
    if (msg) erroriCampo = true;
  }
  const fSel = pac.farmaci.find((f) => f.id === K.farmaco);
  if (farmacoSospeso(fSel, opzioniMotore())) {
    const barra = $('#barra-esito', P);
    barra.hidden = false; barra.className = 'barra-esito forse'; barra.textContent = 'Nessun esito per questo farmaco · vedi perché';
    box.innerHTML = `<div class="verdetto forse"><strong>Nessun esito per ${esc(fSel.nome)}</strong><span>${esc(fSel.sospeso.motivo)}</span></div>${citazione(pac, fSel.sospeso.citazione)}<p class="piccolo">Il punto è descritto nella linguetta «Punti aperti». Per gli altri farmaci della Nota la verifica funziona.</p>`;
    return;
  }
  if (!K.farmaco || !K.indicazione) {
    const barra = $('#barra-esito', P); if (barra) barra.hidden = true;
    box.innerHTML = `<div class="verdetto"><strong>Nessun esito ancora</strong><span>${K.farmaco ? 'Scegli l\'uso per cui prescrivi il farmaco.' : 'Scegli il farmaco.'}</span></div><p class="piccolo">La verifica confronta i dati che inserisci con le condizioni scritte nella Nota ${esc(N.codice)}. Non calcola dosi e non valuta se la terapia è appropriata.</p>`;
    return;
  }
  const opzioni = opzioniMotore();
  const caso = { farmaco: K.farmaco, indicazione: K.indicazione, valori: { ...K.valori } };
  const R = erroriCampo ? { esito: ESITI.INGRESSO_NON_VALIDO, motivo: 'dati_non_validi', criteri: [], mancanti: [], adempimenti: [], errori: [] } : valuta(pac, caso, opzioni);
  const nomeF = pac.farmaci.find((f) => f.id === K.farmaco)?.nome;
  // domande che non servono più
  P.querySelectorAll('.domanda').forEach((d) => {
    const v = d.dataset.d, data = K.valori[v] !== undefined || (K.testi[v] || '').trim() !== '';
    const superflua = R.esito !== ESITI.NON_DETERMINABILE && R.esito !== ESITI.INGRESSO_NON_VALIDO ? !data : !data && !R.mancanti.includes(v);
    d.classList.toggle('superflua', superflua && R.esito !== ESITI.INGRESSO_NON_VALIDO);
    $('.superflua-nota', d).hidden = !(superflua && R.esito !== ESITI.INGRESSO_NON_VALIDO);
  });
  const T = {
    [ESITI.RIMBORSABILE]: ['si', `Rimborsabile secondo la Nota ${N.codice}`, 'Le condizioni della Nota risultano soddisfatte dai dati che hai inserito. Rimborsabile non vuol dire appropriato: la scelta della terapia resta tua.'],
    [ESITI.NON_RIMBORSABILE]: ['no', `Non rimborsabile secondo la Nota ${N.codice}`, R.motivo === 'farmaco_non_previsto_per_indicazione' ? 'La Nota non prevede questo farmaco per questo uso.' : 'Almeno una condizione della Nota non risulta soddisfatta dai dati inseriti. Il farmaco resta prescrivibile a carico dell\'assistito.'],
    [ESITI.NON_DETERMINABILE]: ['forse', 'Non determinabile: mancano dati', 'Con i dati inseriti non si può dire né sì né no. Qui sotto trovi che cosa manca.'],
    [ESITI.FUORI_NOTA]: ['', `Fuori dalla Nota ${N.codice}`, 'La Nota non regola questo uso: non lo rende rimborsabile e non lo esclude. Valgono classe e regime di fornitura del medicinale per l\'indicazione autorizzata.'],
    [ESITI.NOTA_SOSPESA]: ['forse', 'Esito sospeso', R.motivo === 'fonti_non_verificate' ? 'Le fonti ufficiali non sono state verificate di recente. Resta la consultazione del testo.' : 'Una fonte di questa Nota è cambiata e le regole sono in revisione. Resta la consultazione del testo.'],
    [ESITI.NON_COPERTO]: ['', 'Verifica guidata non attiva', 'Le regole di questa Nota non sono ancora firmate da un clinico.'],
    [ESITI.INGRESSO_NON_VALIDO]: ['forse', 'Controlla i dati inseriti', 'Un valore non è scritto correttamente o è fuori dai limiti. Finché non lo correggi non viene dato alcun esito.'],
  }[R.esito];
  const segno = { [VERO]: 'sì', [FALSO]: 'no', non_noto: '?' };
  const criteri = ind ? R.criteri.map((c) => {
    const def = ind.criteri.find((x) => x.id === c.id);
    return `<li class="${c.valore}"><span class="segnale" title="${c.valore === VERO ? 'Soddisfatto' : c.valore === FALSO ? 'Non soddisfatto' : 'Non determinabile'}">${segno[c.valore]}</span><div>${esc(def.testo)}${c.valore === 'non_noto' ? `<br><span class="piccolo">Manca: ${c.mancanti.map((v) => esc(pac.variabili[v].etichetta)).join(', ')}</span>` : ''}<details class="perche"><summary>Che cosa dice la Nota</summary>${citazione(pac, def.citazione)}</details></div></li>`;
  }).join('') : '';
  const adempimenti = R.esito === ESITI.RIMBORSABILE ? R.adempimenti.map((a) => ind.adempimenti[a.indice]) : [];
  const fuori = R.esito === ESITI.FUORI_NOTA && pac.fuori_nota?.length ? `<h4>Che cosa dice la Nota sugli altri usi</h4>${pac.fuori_nota.map((x) => `<p>${esc(x.testo)}</p>${citazione(pac, x.citazione)}`).join('')}` : '';
  const conEsito = [ESITI.RIMBORSABILE, ESITI.NON_RIMBORSABILE, ESITI.NON_DETERMINABILE, ESITI.FUORI_NOTA].includes(R.esito);
  const barra = $('#barra-esito', P);
  barra.hidden = false; barra.className = 'barra-esito ' + T[0]; barra.textContent = T[1] + ' · vedi il dettaglio';
  box.innerHTML = `
    <div class="verdetto ${T[0]}"><strong>${esc(T[1])}</strong><span>${esc(T[2])}</span></div>
    ${fSel?.sospeso?.dal ? `<div class="avviso"><strong>Cambia dal ${esc(data(fSel.sospeso.dal))}.</strong> ${esc(fSel.sospeso.motivo)}</div>` : ''}
    <p class="piccolo">${esc(nomeF)}${ind ? ' · ' + esc(ind.titolo) : K.indicazione === INDICAZIONE_ALTRO ? ' · un altro uso' : ''}</p>
    ${criteri ? `<h4>Condizioni della Nota</h4><ul class="criteri">${criteri}</ul>` : ''}
    ${adempimenti.length ? `<h4>Per prescrivere a carico del Servizio sanitario</h4><ul>${adempimenti.map((a) => `<li>${esc(a.testo)}</li>`).join('')}</ul>` : ''}
    ${fuori}
    ${conEsito && pac.avvertenze?.length ? `<details class="perche"><summary>Avvertenze riportate nella Nota (${pac.avvertenze.length})</summary>${pac.avvertenze.map((x) => `<p class="staccato">${esc(x.testo)}</p>${citazione(pac, x.citazione)}`).join('')}</details>` : ''}
    ${conEsito ? `<div class="azioni"><button type="button" class="bottone" id="copia-testo">Copia per la cartella</button><button type="button" class="bottone secondario" id="mostra-verbale">Verbale completo</button><span class="fatto" id="copiato" role="status"></span></div><div id="verbale-box"></div>
    <p class="piccolo">Il verbale non contiene nome né dati che identificano il paziente. Si può <a href="#verbale">rieseguire</a> per controllare che dia lo stesso esito.</p>` : ''}`;
  if (!conEsito) return;
  const chiave = canonico({ p: pac.__sha256, caso, opzioni });
  const fai = async () => {
    if (S.verbale?.chiave !== chiave) S.verbale = { chiave, V: await verbale(N, pac, caso, R, opzioni) };
    return S.verbale.V;
  };
  $('#copia-testo', box).addEventListener('click', async () => {
    const V = await fai(), t = verbaleTesto(V, pac);
    try { await navigator.clipboard.writeText(t); $('#copiato', box).textContent = 'Copiato.'; }
    catch { $('#verbale-box', box).innerHTML = `<p class="piccolo">Copia a mano il testo qui sotto.</p><textarea readonly aria-label="Testo per la cartella">${esc(t)}</textarea>`; }
  });
  $('#mostra-verbale', box).addEventListener('click', async () => {
    const V = await fai();
    $('#verbale-box', box).innerHTML = `<p class="piccolo">Verbale in formato JSON. Conservalo: basta a rifare il calcolo.</p><textarea readonly id="verbale-json" aria-label="Verbale completo">${esc(JSON.stringify(V, null, 1))}</textarea>`;
    try { await navigator.clipboard.writeText(JSON.stringify(V)); $('#copiato', box).textContent = 'Verbale copiato.'; } catch { /* resta il testo da copiare a mano */ }
  });
}

// ---- verbale -------------------------------------------------------------------------
async function verbale(N, pac, caso, R, opzioni) {
  const ind = pac.indicazioni.find((i) => i.id === caso.indicazione);
  const cit = (id) => (id && pac.citazioni[id] ? { id, ...pac.citazioni[id] } : null);
  const corpo = {
    formato: 'verbale/1',
    creato_il: new Date().toISOString().replace(/\.\d+Z$/, 'Z'),
    avvertenza: 'Verifica delle condizioni di rimborsabilità scritte nella Nota AIFA, sui dati dichiarati dal medico. Non valuta appropriatezza, dosi o controindicazioni. Nessun dato identificativo del paziente.',
    nota: pac.nota,
    pacchetto: { stato: pac.stato, sha256: pac.__sha256, formato: pac.formato },
    fonte: pac.fonte,
    fonti_verificate_il: S.indice.fonti_verificate_il,
    motore: VERSIONE_MOTORE,
    opzioni,
    caso: { farmaco: caso.farmaco, indicazione: caso.indicazione, valori: caso.valori },
    origini: Object.fromEntries(Object.keys(caso.valori).map((v) => [v, pac.variabili[v].giudizio ? 'giudizio del medico su un termine non definito dalla Nota' : 'dichiarato dal medico'])),
    esito: R,
    lettura: {
      farmaco: pac.farmaci.find((f) => f.id === caso.farmaco)?.nome ?? null,
      indicazione: ind ? ind.titolo : 'Un altro uso, non previsto dalla Nota',
      dati: Object.fromEntries(Object.keys(caso.valori).map((v) => [pac.variabili[v].etichetta, etichettaValore(pac, v, caso.valori[v])])),
      criteri: ind ? R.criteri.map((c) => { const d = ind.criteri.find((x) => x.id === c.id); return { id: c.id, testo: d.testo, valore: c.valore, citazione: cit(d.citazione) }; }) : [],
      adempimenti: ind && R.esito === ESITI.RIMBORSABILE ? R.adempimenti.map((a) => ({ ...ind.adempimenti[a.indice], se: undefined, citazione: cit(ind.adempimenti[a.indice].citazione) })) : [],
    },
  };
  const pulito = JSON.parse(JSON.stringify(corpo));
  return { ...pulito, impronta: await impronta(pulito) };
}

function etichettaValore(pac, v, x) {
  const d = pac.variabili[v];
  if (d.tipo === 'booleano') return x ? 'sì' : 'no';
  if (d.tipo === 'numero') return `${String(x).replace('.', ',')} ${d.unita}`;
  return d.valori.find((o) => o.id === x)?.etichetta ?? String(x);
}

const NOME_ESITO = { rimborsabile: 'RIMBORSABILE secondo la Nota', non_rimborsabile: 'NON RIMBORSABILE secondo la Nota', non_determinabile: 'NON DETERMINABILE (mancano dati)', fuori_nota: 'FUORI DALLA NOTA (uso non regolato dalla Nota)' };

function verbaleTesto(V, pac) {
  const r = [];
  r.push(`Verifica di rimborsabilità · Nota AIFA ${V.nota}${V.pacchetto.stato === 'bozza' ? ' · REGOLE IN BOZZA, NON FIRMATE' : ''}`);
  r.push(`Farmaco: ${V.lettura.farmaco}. Uso: ${V.lettura.indicazione}.`);
  r.push(`Esito: ${NOME_ESITO[V.esito.esito] || V.esito.esito}.`);
  const dati = Object.entries(V.lettura.dati);
  if (dati.length) r.push('Dati dichiarati dal medico: ' + dati.map(([k, v]) => `${k}: ${v}`).join('; ') + '.');
  for (const c of V.lettura.criteri) r.push(` [${c.valore === 'vero' ? 'sì' : c.valore === 'falso' ? 'no' : '?'}] ${c.testo}`);
  if (V.esito.mancanti.length) r.push('Dati mancanti: ' + V.esito.mancanti.map((v) => pac.variabili[v].etichetta).join(', ') + '.');
  for (const a of V.lettura.adempimenti) r.push(` Adempimento: ${a.testo}`);
  r.push(`Fonte: ${V.fonte.etichetta || V.fonte.file}${V.fonte.in_vigore_dal && !/in vigore dal/i.test(V.fonte.etichetta || '') ? ', in vigore dal ' + data(V.fonte.in_vigore_dal) : ''}. Fonti ufficiali verificate il ${dataOra(V.fonti_verificate_il)}.`);
  r.push(`Verbale ${V.impronta.slice(0, 16)} del ${dataOra(V.creato_il)}. Verifica solo le condizioni scritte nella Nota; non valuta appropriatezza, dosi, controindicazioni.`);
  return r.join('\n');
}

function disegnaVerifica() {
  main.innerHTML = `<div class="prosa"><h1>Verifica un verbale</h1><p>Incolla un verbale completo prodotto da questo sito. La pagina controlla che non sia stato modificato, ricarica le regole e ripete il calcolo: deve uscire lo stesso esito. Tutto avviene su questo dispositivo.</p></div>
    <div class="verifica"><textarea id="verbale-ingresso" aria-label="Verbale da verificare" placeholder='{"formato":"verbale/1", …}'></textarea><div class="azioni"><button type="button" class="bottone" id="verifica-avvia">Verifica</button></div><ul class="controlli" id="verifica-esito" aria-live="polite"></ul></div>`;
  $('#verifica-avvia').addEventListener('click', async () => {
    const out = $('#verifica-esito'), righe = [];
    const riga = (ok, t) => righe.push(`<li class="${ok === null ? '' : ok ? 'ok' : 'ko'}">${ok === null ? '' : ok ? '<strong>Confermato.</strong> ' : '<strong>Attenzione.</strong> '}${t}</li>`);
    let V;
    try { V = JSON.parse($('#verbale-ingresso').value); } catch { out.innerHTML = '<li class="ko"><strong>Non è un verbale.</strong> Il testo incollato non è JSON valido: incolla il «Verbale completo», non il testo per la cartella.</li>'; return; }
    if (V?.formato !== 'verbale/1' || !V.impronta) { out.innerHTML = '<li class="ko"><strong>Formato non riconosciuto.</strong></li>'; return; }
    const { impronta: dichiarata, ...corpo } = V;
    const integro = (await impronta(corpo)) === dichiarata;
    riga(integro, integro ? 'Il verbale è integro: l\'impronta dichiarata coincide con il contenuto.' : 'Il verbale è stato modificato dopo la sua creazione: l\'impronta dichiarata non coincide con il contenuto. Non fidarti di ciò che riporta.');
    const voce = S.indice.note.find((n) => n.codice === V.nota);
    if (!voce || !voce.regole) { riga(false, `Le regole della Nota ${esc(V.nota)} non sono disponibili in questo sito: il calcolo non si può ripetere.`); out.innerHTML = righe.join(''); return; }
    const grezzo = await carica(`dati/regole/nota-${voce.slug}.json`, true);
    const stesso = (await impronta(grezzo)) === V.pacchetto?.sha256;
    riga(stesso, stesso ? 'Le regole in uso oggi sono le stesse del verbale.' : 'Le regole sono cambiate dopo questo verbale. Il sito conserva solo la versione corrente: il calcolo qui sotto usa le regole di oggi e può dare un esito diverso.');
    const R = valuta(JSON.parse(grezzo), V.caso, V.opzioni || {});
    const uguale = canonico(R) === canonico(V.esito);
    riga(uguale, uguale ? `Ripetendo il calcolo esce lo stesso esito: ${esc(NOME_ESITO[R.esito] || R.esito)}.` : `Ripetendo il calcolo esce un esito diverso: ${esc(NOME_ESITO[R.esito] || R.esito)} invece di ${esc(NOME_ESITO[V.esito?.esito] || V.esito?.esito)}.`);
    riga(null, `Verbale del ${dataOra(V.creato_il)}, motore ${esc(V.motore)}, fonti verificate il ${dataOra(V.fonti_verificate_il)}.`);
    out.innerHTML = righe.join('');
  });
}

async function disegnaStato() {
  const I = S.indice, f = freschezza();
  const conRegole = I.note.filter((n) => n.regole);
  const dati = await Promise.all(conRegole.map((n) => carica(`dati/nota-${n.slug}.json`)));
  main.innerHTML = `<div class="prosa"><h1>Stato delle fonti</h1><p>Il sito dà risposte solo su ciò che è stato verificato di recente sulle fonti ufficiali. Se la verifica si ferma per più di ${I.validita_attestato_ore} ore, la verifica guidata si sospende da sola e resta la consultazione.</p></div>
    <div class="tabella"><table><tbody>
      <tr><th scope="row">Ultima verifica delle fonti</th><td>${dataOra(I.fonti_verificate_il)} <span class="pillola ${f.valida ? 'si' : 'no'}">${f.valida ? 'valida' : 'scaduta'}</span></td></tr>
      <tr><th scope="row">Fonti controllate</th><td>${I.fonti_controllate} fra pagine AIFA, documenti, atti e norme</td></tr>
      <tr><th scope="row">Gazzetta Ufficiale letta fino al</th><td>${data(I.gazzetta_controllata_fino_al)}</td></tr>
      <tr><th scope="row">Note</th><td>${I.conteggi.in_vigore} in vigore, ${I.conteggi.abolite} abolite</td></tr>
      <tr><th scope="row">Documenti e atti nel corpus</th><td>${I.conteggi.documenti} documenti dalle pagine delle Note, ${I.conteggi.atti_gazzetta} atti in Gazzetta</td></tr>
      <tr><th scope="row">Sito costruito il</th><td>${dataOra(I.generato_il)}${I.anteprima ? ' · anteprima' : ''}</td></tr>
    </tbody></table></div>
    <section class="sezione"><header><h2>Verifica guidata: regole per Nota</h2></header>
    ${conRegole.length ? `<div class="tabella"><table><thead><tr><th>Nota</th><th>Stato</th><th>Indicazioni</th><th>Impronta delle regole</th></tr></thead><tbody>${conRegole.map((n, i) => `<tr><td><a href="#nota-${esc(n.slug)}">Nota ${esc(n.codice)}</a></td><td><span class="pillola ${n.regole === 'firmata' ? 'si' : 'forse'}">${n.regole === 'firmata' ? 'firmate' : 'bozza'}</span></td><td>${dati[i].regole.indicazioni}</td><td class="impronta">${esc(dati[i].regole.sha256)}</td></tr>`).join('')}</tbody></table></div>` : '<p class="vuoto">Nessuna Nota ha regole firmate: la verifica guidata è spenta ovunque. La consultazione è completa.</p>'}
    </section>`;
}

function disegnaInformazioni() {
  main.innerHTML = `<div class="prosa">
    <h1>Che cos'è questo sito</h1>
    <p>Una guida per il medico alle Note AIFA: le regole con cui l'Agenzia Italiana del Farmaco limita la rimborsabilità di alcuni medicinali a precise condizioni. Raccoglie in un posto solo il testo di ogni Nota, i documenti collegati e le modifiche, e li tiene allineati alle fonti ufficiali.</p>
    <h2>Che cosa fa</h2>
    <ul><li>Trova la Nota a partire dal principio attivo o dal numero.</li><li>Mostra condizioni, prescrittore, piano terapeutico e documenti, sempre con il testo ufficiale accanto.</li><li>Per le Note che hanno regole verificate, confronta i dati che inserisci con le condizioni scritte nella Nota e ti dice se risultano soddisfatte, quali no, e che cosa manca.</li><li>Produce un verbale che puoi conservare e che chiunque può rieseguire.</li></ul>
    <h2>Che cosa non fa</h2>
    <ul><li>Non decide la terapia e non valuta se è appropriata per il paziente.</li><li>Non calcola dosi, punteggi di rischio o interazioni.</li><li>Non sostituisce il testo ufficiale: in caso di differenza fa fede il documento pubblicato da AIFA e in Gazzetta Ufficiale.</li><li>Non conosce le regole regionali.</li></ul>
    <h2>I tuoi dati</h2>
    <p>Ciò che scrivi nella verifica guidata resta nella memoria di questa pagina e sparisce quando la chiudi. La pagina non invia nulla, non usa cookie e non carica file da altri siti. Non chiede e non deve ricevere nome, codice fiscale o altri dati che identificano il paziente.</p>
    <h2>Come è fatta la verifica guidata</h2>
    <p>Ogni condizione delle regole porta la frase della Nota da cui deriva, controllata alla lettera sul documento ufficiale. Un dato mancante non è mai contato come un sì o come un no: l'esito resta «non determinabile». Lo stesso calcolo è scritto due volte, in due linguaggi diversi, e le due versioni vengono confrontate su tutte le combinazioni di valori prima di ogni pubblicazione.</p>
    <h2>Fonti</h2>
    <p>Pagine e documenti delle Note dal sito <a href="https://www.aifa.gov.it/elenco-note-aifa" rel="noopener">aifa.gov.it</a>, atti dalla <a href="https://www.gazzettaufficiale.it" rel="noopener">Gazzetta Ufficiale</a>. Questo sito è indipendente e non è affiliato ad AIFA.</p>
  </div>`;
}

// ---- avvio ----------------------------------------------------------------------------
async function avvia() {
  try {
    S.indice = await carica('dati/indice.json');
  } catch (e) {
    main.innerHTML = `<div class="avviso grave"><strong>I dati non si caricano.</strong> ${esc(e.message)}</div>`;
    return;
  }
  avvisi();
  window.addEventListener('hashchange', () => { disegna(); main.focus({ preventScroll: true }); window.scrollTo(0, 0); });
  await disegna();
}
avvia();
