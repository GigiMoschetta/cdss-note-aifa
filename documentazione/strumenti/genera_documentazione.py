#!/usr/bin/env python3
"""Rigenera i capitoli del piano, le schede delle Note e il registro delle ambiguita'.
Uso, dalla radice del repository: python3 documentazione/strumenti/genera_documentazione.py
Sorgenti: documentazione/piano/piano.html (pagina del piano), corpus_ufficiale/profili/ (schede strutturate),
documentazione/note/aree.json (etichette brevi). Richiede pandoc. Le figure in piano/figure/ non vengono rigenerate.
Attenzione: riscrive registro-ambiguita.md; quando il registro iniziera' a essere compilato a mano, togliere quella parte."""
import re,subprocess,json,glob,os,sys
OUT='documentazione'
os.makedirs(OUT+'/piano/figure',exist_ok=True); os.makedirs(OUT+'/note',exist_ok=True)
h=open(OUT+'/piano/piano.html',encoding='utf-8').read()
secs=re.findall(r'(?s)<section id="([^"]+)">(.*?)</section>',h)
FILES={'sintesi':('00-sintesi','In sintesi'),'fonti-ufficiali':('01-fonti-ufficiali','Fonti ufficiali'),'corpus':('02-corpus-completo','Il corpus completo delle Note'),
'difetti':('03-difetti-della-base','Difetti verificati nella base attuale'),'perfetta':('04-base-perfetta','Cosa vuol dire «perfetta»'),'lavoro':('05-lavoro-sulla-base','Lavoro sulla base'),
'funzioni':('06-funzioni-della-tesi','Le funzioni della tesi'),'catena':('07-catena-dei-documenti','Catena dei documenti e agente con browser'),'documenti':('08-documenti-del-paziente','Documenti del paziente in locale'),
'responsabilita':('09-responsabilita','Responsabilità'),'costi':('10-costi','Costo per utente'),'architettura':('11-architettura','Architettura'),'ux':('12-interfaccia','Interfaccia'),
'tutte':('13-tutte-le-note','Estensione a tutte le Note'),'roadmap':('14-roadmap','Roadmap'),'decisioni':('15-decisioni','Decisioni'),'fonti':('16-fonti','Fonti'),
'tracciabilita':('17-tracciabilita','Tracciabilità e osservabilità'),'infrastruttura':('18-infrastruttura','Dove gira il servizio'),'webapp':('19-web-app-e-verifica','Web app e verifica')}
anchor={k:v[0]+'.md' for k,v in FILES.items()}
figs=iter(['catena-nota-97','architettura'])
def prep(b):
    def svg(m):
        n=next(figs)
        alt=re.search(r'aria-label="([^"]*)"',m.group(0)); return f'<p><img src="figure/{n}.png" alt="{alt.group(1) if alt else n}"></p>'
    b=re.sub(r'(?s)<svg.*?</svg>',svg,b)
    b=re.sub(r'(?s)<figcaption>(.*?)</figcaption>',r'<p><em>\1</em></p>',b); b=re.sub(r'</?figure>','',b)
    b=re.sub(r'(?s)<div class="callout">(.*?)</div>',r'<blockquote>\1</blockquote>',b)
    b=re.sub(r'<div class="when">(.*?)</div>',r'<p><em>\1</em></p>',b)
    b=re.sub(r'<div class="[^"]*">|</div>','',b)
    b=re.sub(r'<span class="pill[^"]*">(.*?)</span>',r'<strong>[\1]</strong>',b)
    b=re.sub(r'<span class="nota">(.*?)</span>',r'<code>\1</code>',b)
    b=re.sub(r'href="#([a-z-]+)"',lambda m:'href="%s"'%anchor.get(m.group(1),'#'+m.group(1)),b)
    return b
index=[]
for sid,body in secs:
    fn,title=FILES[sid]
    b=prep(body)
    if sid=='sintesi': b='<h2>In sintesi</h2>'+b
    r=subprocess.run(['pandoc','-f','html','-t','gfm','--wrap=none'],input=b,capture_output=True,text=True,check=True)
    md=r.stdout
    md=re.sub(r'^## ',lambda m:'# ',md,count=1,flags=re.M)
    md=re.sub(r'^### ','## ',md,flags=re.M)
    md=re.sub(r'\n{3,}','\n\n',md).strip()+'\n'
    assert '<div' not in md and '<span' not in md,(sid,re.findall(r'<(?:div|span)[^>]*>',md)[:3])
    open(f'{OUT}/piano/{fn}.md','w',encoding='utf-8').write(md)
    index.append((fn,title))
# ---- schede delle Note
prof={}
for f in glob.glob('corpus_ufficiale/profili/nota-*.json'):
    p=json.load(open(f,encoding='utf-8')); prof[os.path.basename(f)[5:-5]]=p
def key(s): return (0,int(s)) if s.isdigit() else (1,0)
order=sorted(prof,key=key)
AREA={k:[k,v['area'],v['complessita'],v['farmaci'],v['indicazioni'],v['dati_paziente'],v['piano_terapeutico'],v['uso_medicina_generale']] for k,v in json.load(open(OUT+'/note/aree.json',encoding='utf-8')).items()}
def lst(v):
    if v is None or v==[] or v=='' : return '_non indicato_\n'
    if isinstance(v,list): return ''.join('- '+one(x)+'\n' for x in v)
    if isinstance(v,dict): return ''.join(f'- **{k.replace("_"," ")}**: {one(x)}\n' for k,x in v.items() if x not in (None,[],''))
    return one(v)+'\n'
def one(x):
    if isinstance(x,bool): return 'sì' if x else 'no'
    if isinstance(x,list): return '; '.join(one(y) for y in x) if x else '—'
    if isinstance(x,dict): return '; '.join(f'{k.replace("_"," ")}: {one(y)}' for k,y in x.items() if y not in (None,[],''))
    return re.sub(r'\s+',' ',str(x)).replace('|','\\|')
LAB=[('area_terapeutica','Area'),('fonte_testo_vigente','Testo vigente'),('ultimo_atto','Ultimo atto'),('in_vigore_dal','In vigore dal'),
('farmaci','Farmaci'),('indicazioni','Indicazioni rimborsate'),('tipi_condizione','Tipi di condizione'),('soglie_numeriche','Soglie numeriche'),('punteggi_o_carte','Punteggi e carte del rischio'),
('prescrittore','Chi può prescrivere'),('piano_terapeutico','Piano terapeutico'),('scheda_o_registro','Scheda o registro'),('dosi_nel_testo','Dosi nel testo della Nota'),('dosi_dove','Dove sono le dosi'),
('durata_trattamento_nel_testo','Durata del trattamento nel testo'),('pagine_solo_immagine_rilevanti','Pagine solo immagine rilevanti'),('rimandi','Rimandi ad altri documenti'),
('termini_di_giudizio','Termini che richiedono giudizio clinico'),('incoerenze_o_ambiguita','Incoerenze e ambiguità'),('variabili_paziente_stimate','Dati del paziente (stima)'),('variabili_paziente_dettaglio','Dati del paziente (dettaglio)'),
('complessita','Complessità'),('motivo_complessita','Motivo della complessità'),('adatta_a_mmg','Uso in medicina generale'),('non_verificato','Non verificato')]
known={k for k,_ in LAB}|{'nota','farmaci_n','indicazioni_n'}
amb=[]; rows=[]
for s in order:
    p=prof[s]; name='N01' if s=='n01' else s
    a=AREA.get(s.lower(),[name,'','','','','','','',''])
    md=f'# Nota {name} · {a[1]}\n\n> Scheda di lettura compilata da un modello linguistico il 16 dicembre 2026 sui documenti ufficiali in `corpus_ufficiale/`. Non è una revisione clinica e non va usata per decidere una prescrizione. Pagina ufficiale: <https://www.aifa.gov.it/nota-{s}>\n\n'
    for k,l in LAB:
        if k in p:
            v=p[k]; md+=f'## {l}\n\n'+lst(v)+'\n'
    extra=[k for k in p if k not in known]
    if extra:
        md+='## Altre annotazioni\n\n'+''.join(f'- **{k.replace("_"," ")}**: {one(p[k])}\n' for k in extra)+'\n'
    open(f'{OUT}/note/nota-{s}.md','w',encoding='utf-8').write(md)
    for x in p.get('incoerenze_o_ambiguita') or []: amb.append((name,one(x)))
    rows.append((name,s,a))
t='# Le 30 Note in vigore\n\nUna riga per Nota, dalle schede di lettura. La complessità (S, M, L, XL) stima il lavoro di formalizzazione. «Uso in medicina generale» è il giudizio del lettore sul testo e va corretto da un medico di base.\n\n| Nota | Area | Complessità | Farmaci | Indicazioni | Dati paziente | Piano terap. | Uso in medicina generale |\n|---|---|---|---:|---:|---:|---|---|\n'
for name,s,a in rows:
    t+=f'| [{name}](nota-{s}.md) | {a[1]} | {a[2]} | {a[3]} | {a[4]} | {a[5]} | {a[6]} | {a[7]} |\n'
open(f'{OUT}/note/README.md','w',encoding='utf-8').write(t)
r='# Registro delle ambiguità, prima stesura\n\nI punti in cui i testi ufficiali sono ambigui, incompleti o in contraddizione, come annotati nelle schede di lettura. Sono la materia prima del registro delle interpretazioni: per ciascuno il revisore clinico sceglie una lettura, la motiva e la firma. Finché una voce è aperta, la regola che ne dipende non può dare un esito automatico.\n\nStato di tutte le voci: **aperta**. Annotazioni: %d.\n\n'%len(amb)
cur=None;i=0
for name,x in amb:
    if name!=cur:
        cur=name; i=0; r+=f'\n## Nota {name}\n\n| N. | Punto | Stato | Lettura scelta | Firma |\n|---|---|---|---|---|\n'
    i+=1; r+=f'| {name}-{i:02d} | {x} | aperta | | |\n'
open(f'{OUT}/registro-ambiguita.md','w',encoding='utf-8').write(r)
print('sezioni',len(index),'schede',len(order),'ambiguita',len(amb))
