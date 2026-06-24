#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genere le tableau de bord interactif autonome a partir de donnees/marches.json."""
import json
import os

OUT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(OUT, "donnees", "marches.json"), encoding="utf-8") as f:
    DATA = json.load(f)

DATA_JS = json.dumps(DATA, ensure_ascii=False)

HTML = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tableau de bord - Marches DPA Ouezzane</title>
<style>
:root{
  --bg:#0f1722; --panel:#16212e; --panel2:#1d2b3a; --line:#26384b;
  --txt:#e8eef5; --muted:#93a4b8; --accent:#38bdf8;
  --c1:#e76f51; --c2:#2a9d8f; --c3:#e9a000;
  --ok:#3ddc97; --warn:#f4b740; --bad:#ef5e6b;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:
  radial-gradient(1200px 600px at 80% -10%,#1b2a3d 0%,transparent 60%),var(--bg);
  color:var(--txt);line-height:1.45}
a{color:var(--accent)}
.wrap{max-width:1280px;margin:0 auto;padding:24px}
header.hero{padding:28px 24px;border-bottom:1px solid var(--line);
  background:linear-gradient(180deg,rgba(56,189,248,.08),transparent)}
.hero h1{margin:0 0 6px;font-size:26px;letter-spacing:.2px}
.hero .sub{color:var(--muted);font-size:14px}
.badge-org{display:inline-block;margin-top:10px;background:var(--panel2);border:1px solid var(--line);
  padding:5px 12px;border-radius:999px;font-size:12.5px;color:var(--muted)}
nav.tabs{display:flex;flex-wrap:wrap;gap:8px;position:sticky;top:0;z-index:30;
  background:rgba(15,23,34,.92);backdrop-filter:blur(8px);padding:12px 24px;border-bottom:1px solid var(--line)}
.tab{cursor:pointer;border:1px solid var(--line);background:var(--panel);color:var(--muted);
  padding:9px 15px;border-radius:10px;font-size:13.5px;font-weight:600;transition:.15s;white-space:nowrap}
.tab:hover{color:var(--txt);border-color:var(--accent)}
.tab.active{background:var(--accent);color:#06222f;border-color:var(--accent)}
.tab .dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;vertical-align:middle}
section.view{display:none;animation:fade .35s ease}
section.view.active{display:block}
@keyframes fade{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
h2.sec{font-size:19px;margin:30px 0 4px;display:flex;align-items:center;gap:10px}
h2.sec .bar{width:5px;height:22px;border-radius:3px;background:var(--accent)}
.sec-note{color:var(--muted);font-size:13px;margin:0 0 14px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:18px 0}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px;position:relative;overflow:hidden}
.kpi::after{content:"";position:absolute;left:0;top:0;width:4px;height:100%;background:var(--accent)}
.kpi.c1::after{background:var(--c1)}.kpi.c2::after{background:var(--c2)}.kpi.c3::after{background:var(--c3)}
.kpi .lab{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}
.kpi .val{font-size:23px;font-weight:700;margin-top:6px}
.kpi .unit{font-size:13px;color:var(--muted);font-weight:500}
.grid{display:grid;gap:18px}
.grid.cols2{grid-template-columns:1fr 1fr}
.grid.cols3{grid-template-columns:1fr 1fr 1fr}
.card{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:18px}
.card h3{margin:0 0 4px;font-size:15px}
.card .hint{color:var(--muted);font-size:12px;margin:0 0 14px}
.legend{display:flex;flex-wrap:wrap;gap:12px;margin-top:12px;font-size:12.5px;color:var(--muted)}
.legend span{display:inline-flex;align-items:center;gap:6px}
.legend i{width:11px;height:11px;border-radius:3px;display:inline-block}
table{width:100%;border-collapse:collapse;font-size:13px;margin-top:6px}
th,td{text-align:left;padding:10px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-size:11.5px;text-transform:uppercase;letter-spacing:.4px;cursor:pointer;user-select:none;white-space:nowrap}
th:hover{color:var(--txt)}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
tr:hover td{background:rgba(56,189,248,.05)}
.tag{display:inline-block;padding:3px 9px;border-radius:999px;font-size:11.5px;font-weight:600;white-space:nowrap}
.tag.c1{background:rgba(231,111,81,.16);color:#f0a58f;border:1px solid rgba(231,111,81,.4)}
.tag.c2{background:rgba(42,157,143,.16);color:#7fd6c9;border:1px solid rgba(42,157,143,.4)}
.tag.c3{background:rgba(233,160,0,.16);color:#f3cd6b;border:1px solid rgba(233,160,0,.4)}
.tag.ok{background:rgba(61,220,151,.16);color:var(--ok);border:1px solid rgba(61,220,151,.4)}
.tag.warn{background:rgba(244,183,64,.16);color:var(--warn);border:1px solid rgba(244,183,64,.4)}
.tag.bad{background:rgba(239,94,107,.16);color:var(--bad);border:1px solid rgba(239,94,107,.4)}
.tag.neu{background:var(--panel2);color:var(--muted);border:1px solid var(--line)}
.mcard{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:18px;display:flex;flex-direction:column;gap:12px}
.mcard .top{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.mcard .num{font-weight:700;font-size:14px}
.mcard .obj{font-size:12.8px;color:var(--muted);margin-top:3px}
.mcard .ent{font-size:12.5px;margin-top:4px}
.mcard .ent b{color:var(--txt)}
.gauges{display:flex;gap:18px;justify-content:space-around;flex-wrap:wrap}
.gauge{text-align:center}
.gauge .glab{font-size:11.5px;color:var(--muted);margin-top:4px}
.moneyrow{display:flex;justify-content:space-between;font-size:12.8px;padding:4px 0;border-top:1px dashed var(--line)}
.moneyrow span:last-child{font-variant-numeric:tabular-nums;font-weight:600}
.pay-timeline{display:flex;flex-direction:column;gap:6px;margin-top:4px}
.pay-item{display:flex;justify-content:space-between;font-size:12px;color:var(--muted)}
.pay-item b{color:var(--txt);font-variant-numeric:tabular-nums}
.tooltip{position:fixed;pointer-events:none;background:#07131f;border:1px solid var(--accent);
  color:var(--txt);padding:8px 11px;border-radius:9px;font-size:12.5px;opacity:0;transition:opacity .12s;z-index:99;max-width:260px;box-shadow:0 8px 24px rgba(0,0,0,.4)}
.bar-row{display:grid;grid-template-columns:200px 1fr;gap:12px;align-items:center;margin:9px 0;font-size:12.5px}
.bar-row .name{color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.track{background:var(--panel2);border-radius:8px;height:26px;position:relative;overflow:hidden;border:1px solid var(--line)}
.fill{height:100%;border-radius:8px 0 0 8px;display:flex;align-items:center;justify-content:flex-end;
  padding-right:8px;font-size:11.5px;font-weight:700;color:#06222f;min-width:2px;transition:width .9s cubic-bezier(.2,.7,.2,1)}
.note-box{background:linear-gradient(180deg,rgba(244,183,64,.08),transparent);border:1px solid rgba(244,183,64,.35);
  border-left:4px solid var(--warn);border-radius:12px;padding:14px 16px;margin:16px 0;font-size:13.5px}
.note-box.info{background:linear-gradient(180deg,rgba(56,189,248,.08),transparent);border-color:rgba(56,189,248,.35);border-left-color:var(--accent)}
.note-box b{color:var(--txt)}
ul.clean{margin:8px 0;padding-left:20px;font-size:13px;color:var(--muted)}
ul.clean li{margin:5px 0}
.footer{color:var(--muted);font-size:12px;text-align:center;padding:30px 0 10px;border-top:1px solid var(--line);margin-top:40px}
.svgwrap{width:100%;overflow:visible}
.sev-moyenne{color:var(--warn)}.sev-faible{color:var(--muted)}.sev-haute{color:var(--bad)}
@media(max-width:900px){.grid.cols2,.grid.cols3{grid-template-columns:1fr}.bar-row{grid-template-columns:120px 1fr}}
@media print{nav.tabs{display:none}section.view{display:block!important}.tab{display:none}}
</style>
</head>
<body>
<header class="hero">
  <div class="wrap" style="padding:0">
    <h1>Situation d'avancement des marches UV en cours de realisation</h1>
    <div class="sub">Tableau de bord interactif de suivi physique &amp; financier des marches publics</div>
    <span class="badge-org" id="org"></span>
    <span class="badge-org" id="dateA"></span>
    <span class="badge-org" id="devise"></span>
  </div>
</header>

<nav class="tabs" id="tabs"></nav>

<div class="wrap">
  <!-- GLOBAL -->
  <section class="view active" id="view-global">
    <div class="note-box info" id="discrepancy"></div>
    <h2 class="sec"><span class="bar"></span>Synthese globale du portefeuille</h2>
    <p class="sec-note" id="rule-note"></p>
    <div class="kpis" id="kpis-global"></div>

    <div class="grid cols2">
      <div class="card">
        <h3>Avancement global</h3>
        <p class="hint">Physique (indicatif, pondere par l'engage) vs Financier (paye / engage)</p>
        <div id="global-gauges" class="gauges"></div>
      </div>
      <div class="card">
        <h3>Repartition du montant engage par composante</h3>
        <p class="hint">Poids financier de chaque composante</p>
        <div id="donut-eng"></div>
      </div>
    </div>

    <div class="grid cols2" style="margin-top:18px">
      <div class="card">
        <h3>Paye vs Reste a payer par composante</h3>
        <p class="hint">Montant engage decompose</p>
        <div id="bars-paye"></div>
      </div>
      <div class="card">
        <h3>Taux d'avancement par composante</h3>
        <p class="hint">Comparaison physique / financier</p>
        <div id="bars-taux"></div>
      </div>
    </div>

    <div class="card" style="margin-top:18px">
      <h3>Avancement financier de chaque marche</h3>
      <p class="hint">Part payee du montant engage (survolez les barres)</p>
      <div id="bars-all-markets"></div>
    </div>

    <div class="card" style="margin-top:18px">
      <h3>Tableau de bord detaille des marches</h3>
      <p class="hint">Cliquez sur un en-tete de colonne pour trier</p>
      <div style="overflow-x:auto"><table id="table-global"></table></div>
    </div>
  </section>

  <!-- COMPONENT VIEWS injected -->
  <section class="view" id="view-C1"></section>
  <section class="view" id="view-C2"></section>
  <section class="view" id="view-C3"></section>

  <!-- DATA QUALITY -->
  <section class="view" id="view-qualite">
    <h2 class="sec"><span class="bar"></span>Qualite, nettoyage &amp; methodologie des donnees</h2>
    <div class="note-box info">
      <b>Methodologie de calcul.</b> Le <b>taux financier</b> est recalcule comme
      <i>cumul des Decomptes Provisoires (DP1..DP6) / Montant engage</i> et a ete verifie comme
      strictement egal au taux du fichier source pour les 8 marches. Le <b>taux physique</b> est
      repris tel quel lorsqu'il est chiffre ; lorsqu'il est decrit par un statut textuel
      (ex. &laquo; second oeuvre &raquo;, &laquo; installation de chantier &raquo;), il est converti
      en pourcentage <b>indicatif</b> via une echelle de phases standardisee.
    </div>
    <div class="card">
      <h3>Operations de nettoyage &amp; structuration appliquees</h3>
      <ul class="clean">
        <li>Suppression des cellules fusionnees / lignes de titre ; reconstitution d'une table a plat (1 ligne = 1 marche).</li>
        <li>Rattachement de chaque marche a sa composante (Programme lutte incendie, Souks, Mise a niveau).</li>
        <li>Normalisation des montants (numerique) et des dates de decomptes (JJ/MM/AAAA).</li>
        <li>Reconstitution de l'historique des paiements (DP) en sequence chronologique, gaps signales.</li>
        <li>Calcul des indicateurs derives : montant paye, reste a payer, avenant, taux d'avenant, taux financier.</li>
        <li>Homogeneisation de l'avancement physique (texte -&gt; % indicatif + phase).</li>
        <li>Detection automatique des incoherences (voir tableau ci-dessous).</li>
      </ul>
    </div>
    <div class="card" style="margin-top:18px">
      <h3>Anomalies &amp; points de vigilance detectes</h3>
      <p class="hint">Elements a verifier / actualiser lors du prochain point de suivi</p>
      <div style="overflow-x:auto"><table id="table-anomalies"></table></div>
    </div>
    <div class="note-box" id="cpce-note">
      <b>Champs CP / CE.</b> Les colonnes CP (Credit de Paiement) et CE (Credit d'Engagement) sont
      partiellement renseignees et non homogenes dans la source : pour 2 marches CP+CE = Montant engage,
      pour les autres un seul des deux est saisi. Ces champs sont conserves a titre indicatif mais ne
      servent pas de base au calcul de la situation des paiements (fonde sur engage / paye / DP).
    </div>
  </section>

  <div class="footer" id="footer"></div>
</div>

<div class="tooltip" id="tt"></div>

<script>
const DATA = __DATA__;
const COLORS = {C1:'#e76f51',C2:'#2a9d8f',C3:'#e9a000'};
const tt = document.getElementById('tt');
function showTT(html,e){tt.innerHTML=html;tt.style.opacity=1;moveTT(e);}
function moveTT(e){const p=12;let x=e.clientX+p,y=e.clientY+p;
  if(x+tt.offsetWidth>innerWidth)x=e.clientX-tt.offsetWidth-p;
  if(y+tt.offsetHeight>innerHeight)y=e.clientY-tt.offsetHeight-p;tt.style.left=x+'px';tt.style.top=y+'px';}
function hideTT(){tt.style.opacity=0;}

const fmt=n=>n==null?'-':n.toLocaleString('fr-FR',{minimumFractionDigits:0,maximumFractionDigits:0});
const fmt2=n=>n==null?'-':n.toLocaleString('fr-FR',{minimumFractionDigits:2,maximumFractionDigits:2});
function fmtShort(n){if(n==null)return'-';const a=Math.abs(n);
  if(a>=1e6)return (n/1e6).toLocaleString('fr-FR',{maximumFractionDigits:2})+' M';
  if(a>=1e3)return (n/1e3).toLocaleString('fr-FR',{maximumFractionDigits:0})+' k';return fmt(n);}
const pc=x=>(x*100).toLocaleString('fr-FR',{maximumFractionDigits:1})+' %';
function rateClass(r){return r>=0.7?'ok':r>=0.3?'warn':'bad';}

// ---------- META ----------
document.getElementById('org').textContent='🏛 '+DATA.meta.organisme;
document.getElementById('dateA').textContent='📅 Analyse du '+DATA.meta.date_analyse;
document.getElementById('devise').textContent='💰 '+DATA.meta.devise;
document.getElementById('rule-note').textContent='Regle de calcul : '+DATA.meta.regle_taux_financier+'.';
document.getElementById('discrepancy').innerHTML='<b>Note sur le perimetre.</b> '+DATA.meta.note_composantes+
  ' Les trois infographies ci-dessous portent donc sur les composantes <b>reellement presentes</b> dans le fichier.';
document.getElementById('footer').innerHTML=DATA.meta.titre+' — '+DATA.meta.organisme+
  '. Tableau de bord autonome (hors-ligne). Donnees source : situation des marches UV en cours.';

// ---------- TABS ----------
const TABS=[
  {id:'global',label:'Synthese globale',dot:'var(--accent)'},
  {id:'C1',label:'1 · Lutte incendie (Mielleries)',dot:COLORS.C1},
  {id:'C2',label:'2 · Souks',dot:COLORS.C2},
  {id:'C3',label:'3 · Mise a niveau',dot:COLORS.C3},
  {id:'qualite',label:'Qualite des donnees',dot:'var(--muted)'},
];
const tabsEl=document.getElementById('tabs');
TABS.forEach((t,i)=>{const b=document.createElement('div');b.className='tab'+(i==0?' active':'');
  b.innerHTML=(t.dot?'<span class="dot" style="background:'+t.dot+'"></span>':'')+t.label;
  b.onclick=()=>{document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
    document.querySelectorAll('.view').forEach(x=>x.classList.remove('active'));
    b.classList.add('active');document.getElementById('view-'+t.id).classList.add('active');
    window.scrollTo({top:0,behavior:'smooth'});};
  tabsEl.appendChild(b);});

// ---------- KPI ----------
function kpi(lab,val,unit,cls){return '<div class="kpi '+(cls||'')+'"><div class="lab">'+lab+
  '</div><div class="val">'+val+(unit?' <span class="unit">'+unit+'</span>':'')+'</div></div>';}
const G=DATA.global;
document.getElementById('kpis-global').innerHTML=
  kpi('Marches suivis',G.nb_marches,'')+
  kpi('Montant engage',fmtShort(G.montant_engage),'MAD')+
  kpi('Montant paye',fmtShort(G.montant_paye),'MAD')+
  kpi('Reste a payer',fmtShort(G.reste_a_payer),'MAD')+
  kpi('Taux financier',pc(G.taux_financier),'')+
  kpi('Avenants',('+'+pc(G.taux_avenant)),'');

// ---------- GAUGE (circular) ----------
function animateGauges(container){container.querySelectorAll('circle[data-off]').forEach(c=>{
  setTimeout(()=>{c.style.transition='stroke-dashoffset 1.1s cubic-bezier(.2,.7,.2,1)';
    c.setAttribute('stroke-dashoffset',c.dataset.off);},60);});}

function gaugePair(phys,fin,physEstimated){
  const r=46,c=2*Math.PI*r;
  function one(val,color,lab,est){
    const off=c*(1-val/100);
    return '<div class="gauge"><svg width="118" height="118" viewBox="0 0 120 120">'+
      '<circle cx="60" cy="60" r="'+r+'" fill="none" stroke="var(--panel2)" stroke-width="12"/>'+
      '<circle cx="60" cy="60" r="'+r+'" fill="none" stroke="'+color+'" stroke-width="12" stroke-linecap="round" '+
      'stroke-dasharray="'+c+'" data-off="'+off+'" stroke-dashoffset="'+c+'" transform="rotate(-90 60 60)"/>'+
      '<text x="60" y="58" text-anchor="middle" fill="var(--txt)" font-size="21" font-weight="700">'+
      val.toLocaleString('fr-FR',{maximumFractionDigits:1})+'%</text>'+
      (est?'<text x="60" y="75" text-anchor="middle" fill="var(--muted)" font-size="9">indicatif</text>':'')+
      '</svg><div class="glab">'+lab+'</div></div>';
  }
  return one(phys,'#8b9cf0','Physique',physEstimated)+one(fin,fin>=70?'var(--ok)':fin>=30?'var(--warn)':'var(--bad)','Financier',false);
}

// global gauges
const gg=document.getElementById('global-gauges');
gg.innerHTML=gaugePair(G.taux_physique_pondere, G.taux_financier*100, true);
animateGauges(gg);

// ---------- DONUT ----------
function donut(segments,target){ // segments:[{label,value,color}]
  const total=segments.reduce((s,x)=>s+x.value,0);
  const R=80,r=50,cx=110,cy=110;let ang=-Math.PI/2;
  let paths='';
  segments.forEach(s=>{
    const frac=s.value/total,a2=ang+frac*2*Math.PI;
    const large=frac>0.5?1:0;
    const x1=cx+R*Math.cos(ang),y1=cy+R*Math.sin(ang);
    const x2=cx+R*Math.cos(a2),y2=cy+R*Math.sin(a2);
    const xi2=cx+r*Math.cos(a2),yi2=cy+r*Math.sin(a2);
    const xi1=cx+r*Math.cos(ang),yi1=cy+r*Math.sin(ang);
    paths+='<path d="M'+x1+' '+y1+' A'+R+' '+R+' 0 '+large+' 1 '+x2+' '+y2+
      ' L'+xi2+' '+yi2+' A'+r+' '+r+' 0 '+large+' 0 '+xi1+' '+yi1+' Z" fill="'+s.color+'" '+
      'data-l="'+s.label+'" data-v="'+s.value+'" data-p="'+(frac*100).toFixed(1)+'" '+
      'style="cursor:pointer;transition:.15s" opacity="0.92"/>';
    ang=a2;
  });
  let leg='<div class="legend">'+segments.map(s=>'<span><i style="background:'+s.color+'"></i>'+
    s.label+' — <b style="color:var(--txt)">'+fmtShort(s.value)+'</b> ('+(s.value/total*100).toFixed(1)+'%)</span>').join('')+'</div>';
  target.innerHTML='<svg class="svgwrap" viewBox="0 0 220 220" width="220" height="220">'+paths+
    '<text x="110" y="106" text-anchor="middle" fill="var(--muted)" font-size="11">Total engage</text>'+
    '<text x="110" y="126" text-anchor="middle" fill="var(--txt)" font-size="16" font-weight="700">'+fmtShort(total)+'</text>'+
    '</svg>'+leg;
  target.querySelectorAll('path').forEach(p=>{
    p.onmousemove=e=>{p.setAttribute('opacity','1');showTT('<b>'+p.dataset.l+'</b><br>'+fmt2(+p.dataset.v)+' MAD<br>'+p.dataset.p+'% du portefeuille',e);};
    p.onmouseleave=()=>{p.setAttribute('opacity','0.92');hideTT();};
  });
}
donut(DATA.composantes.map(c=>({label:c.nom.length>28?c.code+' · '+c.sous_titre:c.nom,value:c.agregats.montant_engage,color:c.couleur})),
  document.getElementById('donut-eng'));

// ---------- STACKED BARS paye/reste ----------
function stackedPaye(target){
  const comps=DATA.composantes;const max=Math.max(...comps.map(c=>c.agregats.montant_engage));
  let h='';
  comps.forEach(c=>{const a=c.agregats;const wp=a.montant_paye/max*100,wr=a.reste_a_payer/max*100;
    h+='<div class="bar-row"><div class="name" title="'+c.nom+'">'+c.nom+'</div>'+
      '<div class="track" style="display:flex">'+
      '<div class="fill" data-t="'+c.nom+'" data-k="Paye" data-v="'+a.montant_paye+'" style="width:'+wp+'%;background:'+c.couleur+'">'+
      (wp>12?fmtShort(a.montant_paye):'')+'</div>'+
      '<div class="fill" data-t="'+c.nom+'" data-k="Reste" data-v="'+a.reste_a_payer+'" style="width:'+wr+'%;background:var(--panel2);color:var(--muted);border-radius:0">'+
      (wr>12?fmtShort(a.reste_a_payer):'')+'</div></div></div>';});
  h+='<div class="legend"><span><i style="background:var(--accent)"></i>Paye</span><span><i style="background:var(--panel2)"></i>Reste a payer</span></div>';
  target.innerHTML=h;
  target.querySelectorAll('.fill').forEach(f=>{f.onmousemove=e=>showTT('<b>'+f.dataset.t+'</b><br>'+f.dataset.k+' : '+fmt2(+f.dataset.v)+' MAD',e);f.onmouseleave=hideTT;});
}
stackedPaye(document.getElementById('bars-paye'));

// ---------- GROUPED BARS taux ----------
function barLine(lab,color,val){
  return '<div class="bar-row" style="grid-template-columns:150px 1fr"><div class="name">'+lab+'</div>'+
    '<div class="track" style="height:20px"><div class="fill" style="width:'+Math.min(val,100)+'%;background:'+color+';height:100%">'+
    val.toLocaleString('fr-FR',{maximumFractionDigits:1})+'%</div></div></div>';
}
(function(){const comps=DATA.composantes;let h='';
  comps.forEach(c=>{const a=c.agregats;
    h+='<div style="margin:16px 0 6px"><div style="font-size:12.8px;font-weight:600;margin-bottom:8px;color:'+c.couleur+'">'+c.nom+'</div>'+
      barLine('Physique (indic.)','#8b9cf0',a.taux_physique_pondere)+
      barLine('Financier','var(--accent)',a.taux_financier*100)+'</div>';});
  document.getElementById('bars-taux').innerHTML=h;})();

// ---------- ALL MARKETS financial bars ----------
function allMarketsBars(target){
  let h='';
  DATA.marches.forEach(m=>{const f=m.taux_financier*100;
    h+='<div class="bar-row"><div class="name" title="'+m.objet+'"><span class="tag '+m.composante.toLowerCase()+'" style="margin-right:6px">'+m.composante+'</span>'+m.num_marche+'</div>'+
      '<div class="track"><div class="fill" data-m="'+m.num_marche+'" data-o="'+esc(m.objet)+'" data-e="'+m.montant_engage+'" data-p="'+m.montant_paye+'" '+
      'style="width:'+Math.max(f,1.5)+'%;background:'+COLORS[m.composante]+'">'+(f>8?f.toFixed(1)+'%':'')+'</div></div></div>';});
  target.innerHTML=h;
  target.querySelectorAll('.fill').forEach(f=>{f.onmousemove=e=>showTT('<b>'+f.dataset.m+'</b><br>'+f.dataset.o+
    '<br>Engage : '+fmtShort(+f.dataset.e)+' MAD<br>Paye : '+fmtShort(+f.dataset.p)+' MAD',e);f.onmouseleave=hideTT;});
}
function esc(s){return (s||'').replace(/"/g,'&quot;');}
allMarketsBars(document.getElementById('bars-all-markets'));

// ---------- GLOBAL TABLE (sortable) ----------
const COLS=[
  {k:'num_marche',l:'Marche N°'},
  {k:'composante',l:'Comp.'},
  {k:'objet',l:'Objet'},
  {k:'entreprise',l:'Entreprise'},
  {k:'montant_initial',l:'Initial',num:1},
  {k:'montant_engage',l:'Engage',num:1},
  {k:'montant_paye',l:'Paye',num:1},
  {k:'reste_a_payer',l:'Reste',num:1},
  {k:'taux_financier',l:'Financier',num:1,pct:1},
  {k:'avancement_physique_pct',l:'Physique',num:1},
  {k:'phase',l:'Phase'},
];
let sortState={k:'montant_engage',dir:-1};
function renderTable(){
  const t=document.getElementById('table-global');
  let head='<thead><tr>'+COLS.map(c=>'<th class="'+(c.num?'num':'')+'" data-k="'+c.k+'">'+c.l+
    (sortState.k===c.k?(sortState.dir>0?' ▲':' ▼'):'')+'</th>').join('')+'</tr></thead>';
  const rows=[...DATA.marches].sort((a,b)=>{let x=a[sortState.k],y=b[sortState.k];
    if(typeof x==='string'){return sortState.dir*(x||'').localeCompare(y||'');}
    return sortState.dir*((x||0)-(y||0));});
  let body='<tbody>'+rows.map(m=>'<tr>'+
    '<td><b>'+m.num_marche+'</b></td>'+
    '<td><span class="tag '+m.composante.toLowerCase()+'">'+m.composante+'</span></td>'+
    '<td style="max-width:280px;color:var(--muted);font-size:12px">'+m.objet+'</td>'+
    '<td>'+m.entreprise+'</td>'+
    '<td class="num">'+fmt(m.montant_initial)+'</td>'+
    '<td class="num">'+fmt(m.montant_engage)+'</td>'+
    '<td class="num">'+fmt(m.montant_paye)+'</td>'+
    '<td class="num">'+fmt(m.reste_a_payer)+'</td>'+
    '<td class="num"><span class="tag '+rateClass(m.taux_financier)+'">'+pc(m.taux_financier)+'</span></td>'+
    '<td class="num">'+(m.avancement_physique_pct!=null?m.avancement_physique_pct+'%'+(m.avancement_physique_estime?'*':''):'-')+'</td>'+
    '<td style="font-size:11.5px;color:var(--muted)">'+m.phase+'</td>'+
    '</tr>').join('')+'</tbody>';
  // totals
  body+='<tfoot><tr style="font-weight:700;border-top:2px solid var(--accent)">'+
    '<td colspan="4">TOTAL ('+G.nb_marches+' marches)</td>'+
    '<td class="num">'+fmt(G.montant_initial)+'</td>'+
    '<td class="num">'+fmt(G.montant_engage)+'</td>'+
    '<td class="num">'+fmt(G.montant_paye)+'</td>'+
    '<td class="num">'+fmt(G.reste_a_payer)+'</td>'+
    '<td class="num"><span class="tag '+rateClass(G.taux_financier)+'">'+pc(G.taux_financier)+'</span></td>'+
    '<td class="num">'+G.taux_physique_pondere+'%*</td><td></td></tr></tfoot>';
  t.innerHTML=head+body+'<caption style="caption-side:bottom;text-align:left;color:var(--muted);font-size:11px;padding-top:8px">* valeur indicative (statut converti depuis un libelle textuel)</caption>';
  t.querySelectorAll('th').forEach(th=>th.onclick=()=>{const k=th.dataset.k;
    sortState.dir=(sortState.k===k)?-sortState.dir:-1;sortState.k=k;renderTable();});
}
renderTable();

// ---------- COMPONENT VIEWS ----------
function statusBadge(m){
  if(m.taux_financier>=0.9)return '<span class="tag ok">Acheve / Reception</span>';
  if(m.montant_paye===0)return '<span class="tag neu">Demarrage</span>';
  if(m.taux_financier>=0.3)return '<span class="tag warn">En cours avance</span>';
  return '<span class="tag bad">En cours initial</span>';
}
DATA.composantes.forEach(c=>{
  const items=DATA.marches.filter(m=>m.composante===c.code);const a=c.agregats;
  const v=document.getElementById('view-'+c.code);
  let html='<h2 class="sec"><span class="bar" style="background:'+c.couleur+'"></span>'+c.nom+'</h2>'+
    '<p class="sec-note">'+c.sous_titre+' — '+a.nb_marches+' marche(s)</p>'+
    '<div class="kpis">'+
      kpi('Marches',a.nb_marches,'','')+
      kpi('Montant engage',fmtShort(a.montant_engage),'MAD','')+
      kpi('Paye',fmtShort(a.montant_paye),'MAD','')+
      kpi('Reste a payer',fmtShort(a.reste_a_payer),'MAD','')+
      kpi('Taux financier',pc(a.taux_financier),'','')+
      kpi('Physique (indic.)',a.taux_physique_pondere+' %','','')+
    '</div>';
  html+='<div class="grid cols3" style="margin-top:6px">';
  items.forEach(m=>{
    html+='<div class="mcard">'+
      '<div class="top"><div><div class="num">'+m.num_marche+'</div>'+
      '<div class="obj">'+m.objet+'</div>'+
      '<div class="ent">Entreprise : <b>'+m.entreprise+'</b></div></div>'+statusBadge(m)+'</div>'+
      '<div class="gauges" data-anim>'+gaugePair(m.avancement_physique_pct||0,m.taux_financier*100,m.avancement_physique_estime)+'</div>'+
      '<div>'+
        money('Montant initial',m.montant_initial)+
        money('Montant engage',m.montant_engage)+
        (m.avenant?money('Avenant ('+pc(m.taux_avenant)+')',m.avenant):'')+
        money('Montant paye',m.montant_paye)+
        money('Reste a payer',m.reste_a_payer)+
      '</div>'+
      '<div><div style="font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.4px;margin-bottom:4px">Statut physique</div>'+
        '<div style="font-size:12.5px">'+(m.statut_physique_texte?m.statut_physique_texte:(m.avancement_physique_pct+'% (chiffre source)'))+
        ' <span class="tag neu" style="margin-left:4px">'+m.phase+'</span></div></div>'+
      paymentsBlock(m)+
      '</div>';
  });
  html+='</div>';
  v.innerHTML=html;
  v.querySelectorAll('[data-anim]').forEach(animateGauges);
});
function money(lab,val){return '<div class="moneyrow"><span style="color:var(--muted)">'+lab+'</span><span>'+fmt2(val)+' MAD</span></div>';}
function paymentsBlock(m){
  const ps=m.paiements.filter(p=>p.montant);
  if(!ps.length)return '<div style="font-size:12px;color:var(--muted)">Aucun decompte paye a ce jour.</div>';
  let h='<div><div style="font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.4px;margin-bottom:4px">Historique des decomptes ('+m.nb_decomptes+')</div><div class="pay-timeline">';
  ps.forEach(p=>{h+='<div class="pay-item"><span>'+p.dp+' · '+(p.date||'date n/c')+'</span><b>'+fmt2(p.montant)+' MAD</b></div>';});
  h+='</div></div>';return h;
}

// ---------- ANOMALIES TABLE ----------
(function(){
  const t=document.getElementById('table-anomalies');
  const sevTag=s=>'<span class="tag '+(s==='moyenne'?'warn':s==='haute'?'bad':'neu')+'">'+s+'</span>';
  let h='<thead><tr><th>Marche</th><th>Type</th><th>Detail</th><th>Severite</th></tr></thead><tbody>';
  DATA.anomalies.forEach(a=>{h+='<tr><td><b>'+a.marche+'</b></td><td>'+a.type+'</td>'+
    '<td style="color:var(--muted);font-size:12px">'+a.detail+'</td><td>'+sevTag(a.severite)+'</td></tr>';});
  h+='</tbody>';t.innerHTML=h;
})();
</script>
</body>
</html>
"""

HTML = HTML.replace("__DATA__", DATA_JS)
with open(os.path.join(OUT, "tableau-de-bord.html"), "w", encoding="utf-8") as f:
    f.write(HTML)
print("tableau-de-bord.html ecrit (", len(HTML), "octets )")
