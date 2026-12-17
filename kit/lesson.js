'use strict';
(function(){
const stage=document.getElementById('stage');
const slides=[...stage.querySelectorAll('section.slide')];
let S=0,K=0;
const steps=s=>[...s.querySelectorAll('.step')].sort((a,b)=>(+a.dataset.s||0)-(+b.dataset.s||0));
function groups(s){const g=[];let last=null;for(const e of steps(s)){const k=e.dataset.s||Math.random();if(k===last&&e.dataset.s)g[g.length-1].push(e);else g.push([e]);last=k;}return g;}
function fit(){const sc=Math.min(innerWidth/1280,(innerHeight-82)/720);stage.style.transform=`translate(-50%,-50%) scale(${sc})`;resizePen();}
function render(){
  slides.forEach((s,i)=>s.classList.toggle('on',i===S));
  const g=groups(slides[S]);
  g.forEach((grp,i)=>grp.forEach(e=>{e.classList.toggle('shown',i<K);e.classList.toggle('now',false);}));
  slides[S].querySelectorAll('.opt.right').forEach(o=>{const w=o.closest('.mc')&&o.closest('.mc').querySelector('.why.step');o.classList.toggle('shown',w?w.classList.contains('shown'):true);});
  slides[S].querySelectorAll('[data-hl-at]').forEach(el=>el.classList.toggle('lit',K>=+el.dataset.hlAt));
  slides[S].querySelectorAll('[data-hl-on]').forEach(el=>el.classList.toggle('lit',el.dataset.hlOn.split(',').includes(String(K))));
  document.getElementById('pos').textContent=`slide ${S+1}/${slides.length}`+(g.length?` · step ${K}/${g.length}`:'');
  const n=slides[S].querySelector('.notes');
  document.getElementById('notestext').innerHTML=n?n.innerHTML:'<i>No notes for this slide.</i>';
  location.hash=S+1;
  clearPen();
}
function go(d){const g=groups(slides[S]).length;
  if(d>0){if(K<g){K++;}else if(S<slides.length-1){S++;K=0;}}
  else{if(K>0){K--;}else if(S>0){S--;K=groups(slides[S]).length;}}
  render();}
function jump(i){S=Math.max(0,Math.min(slides.length-1,i));K=0;render();}
// bar
const bar=document.createElement('div');bar.id='bar';
bar.innerHTML=`<a id="bhome" href="${window.LESSON_HOME||'../index.html'}" title="All lessons">⌂ All lessons</a><button id="prev" title="Back (←)">◀</button><span id="pos"></span><button id="next" title="Next (→ or space)">▶</button>
<button id="bnotes">Notes</button><button id="bov">Overview</button><button id="bpen">Pen</button><button id="tminus" title="One minute less">−</button><button id="timer" title="Click: start / pause">10:00</button><button id="tplus" title="One minute more">+</button><button id="treset" title="Reset the timer">R</button><button id="bpick" title="Random student: one name per pull">🎲 Name</button><button id="bfs">Full screen</button>`;
document.body.appendChild(bar);
const notes=document.createElement('div');notes.id='notes';notes.innerHTML='<h3>Teacher notes</h3><div id="notestext"></div>';document.body.appendChild(notes);
const ov=document.createElement('div');ov.id='overview';document.body.appendChild(ov);
document.getElementById('prev').onclick=()=>go(-1);document.getElementById('next').onclick=()=>go(1);
document.getElementById('bnotes').onclick=e=>{notes.classList.toggle('on');e.target.classList.toggle('on');};
document.getElementById('bfs').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
function overview(){ov.innerHTML=`<h2>${document.title} · <a href="${window.LESSON_HOME||'../index.html'}">all lessons</a></h2><div class="grid">`+slides.map((s,i)=>{const t=(s.dataset.title||(s.querySelector('h1,.title-box')||{}).textContent||'').trim();return `<div class="tile${i===S?' cur':''}" data-i="${i}"><small>${i+1}</small>${t}</div>`}).join('')+'</div>';
  ov.querySelectorAll('.tile').forEach(t=>t.onclick=()=>{jump(+t.dataset.i);ov.classList.remove('on');});}
document.getElementById('bov').onclick=()=>{overview();ov.classList.toggle('on');};
// timer
let tLeft=10*60,tTotal=10*60,tRun=null;const tb=document.getElementById('timer');
tb.innerHTML='<svg viewBox="0 0 40 40"><circle class="tbg" cx="20" cy="20" r="16"/><circle class="tfg" cx="20" cy="20" r="16" pathLength="100" transform="rotate(-90 20 20)"/></svg><span class="tt">10:00</span>';
const tfg=tb.querySelector('.tfg'),ttx=tb.querySelector('.tt');
const fmt=s=>`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;
function tShow(){ttx.textContent=fmt(tLeft);tfg.style.strokeDashoffset=String(100-100*(tTotal?tLeft/tTotal:0));tb.classList.toggle('low',tLeft<=60);tb.classList.toggle('on',!!tRun);}
tb.onclick=()=>{if(tRun){clearInterval(tRun);tRun=null;}else{tRun=setInterval(()=>{tLeft=Math.max(0,tLeft-1);if(!tLeft){clearInterval(tRun);tRun=null;}tShow();},1000);}tShow();};
tb.oncontextmenu=e=>{e.preventDefault();const m=prompt('Minutes?',String(Math.round(tLeft/60)||15));if(m&&+m>0){clearInterval(tRun);tRun=null;tLeft=tTotal=Math.round(+m*60);tShow();}};
function setTimer(min){clearInterval(tRun);tRun=null;tLeft=tTotal=min*60;tShow();}
// TIMER RULE (Frank 15 Dec): 6 minutes on slide 1, 10 minutes on every other slide; − / + one minute, R = reset to the slide's default
const tDefault=()=>S===0?6:10;
document.getElementById('tminus').onclick=()=>{tLeft=Math.max(0,tLeft-60);if(!tRun)tTotal=tLeft;tShow();};
document.getElementById('tplus').onclick=()=>{tLeft+=60;tTotal=tRun?Math.max(tTotal,tLeft):tLeft;tShow();};
document.getElementById('treset').onclick=()=>setTimer(tDefault());
// pen
const pen=document.createElement('canvas');pen.id='pen';document.body.appendChild(pen);
const pt=document.createElement('div');pt.id='pentools';
const cols=['#d72323','#1f5fd6','#2d8a4e','#26285e','#ffd54a'];
pt.innerHTML=cols.map((c,i)=>`<button style="background:${c}" data-c="${c}" class="${i?'':'sel'}"></button>`).join('')+'<button class="clear">Clear</button>';
document.body.appendChild(pt);
let pc=cols[0],drawing=false;const ctx=pen.getContext('2d');
function resizePen(){const d=ctx.getImageData?null:null;pen.width=innerWidth;pen.height=innerHeight;}
function clearPen(){ctx.clearRect(0,0,pen.width,pen.height);}
pt.querySelectorAll('button[data-c]').forEach(b=>b.onclick=()=>{pc=b.dataset.c;pt.querySelectorAll('button').forEach(x=>x.classList.remove('sel'));b.classList.add('sel');});
pt.querySelector('.clear').onclick=clearPen;
document.getElementById('bpen').onclick=e=>{pen.classList.toggle('on');pt.classList.toggle('on');e.target.classList.toggle('on');};
pen.onpointerdown=e=>{drawing=true;ctx.beginPath();ctx.moveTo(e.clientX,e.clientY);ctx.strokeStyle=pc;ctx.lineWidth=pc==='#ffd54a'?22:4;ctx.globalAlpha=pc==='#ffd54a'?.35:1;ctx.lineCap='round';ctx.lineJoin='round';};
pen.onpointermove=e=>{if(drawing){ctx.lineTo(e.clientX,e.clientY);ctx.stroke();}};
pen.onpointerup=pen.onpointerleave=()=>drawing=false;
// keys (also presenter clickers: PageDown/PageUp)
addEventListener('keydown',e=>{if(e.target.closest&&e.target.closest('input,textarea'))return;
  if(['ArrowRight','PageDown',' ','Enter'].includes(e.key)){e.preventDefault();go(1);}
  else if(['ArrowLeft','PageUp','Backspace'].includes(e.key)){e.preventDefault();go(-1);}
  else if(e.key==='Home')jump(0);else if(e.key==='End')jump(slides.length-1);
  else if(e.key==='f')document.getElementById('bfs').click();
  else if(e.key==='n')document.getElementById('bnotes').click();
  else if(e.key==='o')document.getElementById('bov').click();
  else if(e.key==='p')document.getElementById('bpen').click();
  else if(e.key==='Escape'){ov.classList.remove('on');}});
stage.addEventListener('click',e=>{if(pen.classList.contains('on')||e.target.closest('a,button,iframe,input,.nostep'))return;go(1);});

// slides may set a timer: data-timer="15"
const obs=()=>{if(!tRun)setTimer(tDefault());};
addEventListener('resize',fit);fit();
const h=parseInt(location.hash.slice(1));if(h)S=Math.min(slides.length,h)-1;
render();obs();
const _r=render;render=function(){_r();obs();};
})();

/* wall clock in the top bar (Frank 16 Dec) */
(function(){function tick(){var d=new Date(),s=d.getHours()+':'+String(d.getMinutes()).padStart(2,'0');document.querySelectorAll('section.slide>.clock').forEach(function(e){e.textContent=s})}tick();setInterval(tick,5000);})();

/* PRIVATE DATA (Frank 17 Dec): student names and seating plans are NOT on this public site. They come from Frank's private
   Google Sheet / Drive folder through its Apps Script (window.NAMES_API), only with the staff password (asked once per computer). */
async function staffGet(what){const api=window.NAMES_API||'';if(!api)return {ok:false,error:'not set up'};
 let pw=localStorage.getItem('names-key')||localStorage.getItem('cup')||'';
 for(let t=0;t<3;t++){if(!pw){pw=prompt(t?'Wrong password. Staff password:':'Staff password (seating plan and name picker):')||'';if(!pw)return {ok:false,error:'no password'};}
  let j;try{const r=await fetch(api,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify({key:pw,cls:window.LESSON_CLASS||'',what:what})});j=await r.json();}
  catch(e){return {ok:false,error:'no connection'};}
  if(j&&j.ok){try{localStorage.setItem('names-key',pw);}catch(e){}return j;}
  pw='';try{localStorage.removeItem('names-key');}catch(e){}}
 return {ok:false,error:'wrong password'};}
/* seating plan on slide 1: loads by itself when this computer knows the password, otherwise after a click */
(function(){document.querySelectorAll('.seatwrap').forEach(w=>{const img=w.querySelector('img'),btn=w.querySelector('.seatbtn');
 async function load(){btn.textContent='Loading the seating plan…';const j=await staffGet('plan');
  if(j.ok&&j.plan){img.src=j.plan;w.classList.add('loaded');}else{btn.textContent=j.error==='not set up'?'Seating plan: not set up yet':(j.ok?'No seating plan in the folder yet':'Show the seating plan');}}
 btn.onclick=e=>{e.stopPropagation();load();};
 if(window.NAMES_API&&(localStorage.getItem('names-key')||localStorage.getItem('cup')))load();});})();
/* random name picker (Frank 17 Dec): one name per pull, nobody twice until everyone had a turn;
   small card that fades out 0.5 s after the name lands; the last name stays on the button. */
(function(){const b=document.getElementById('bpick');if(!b)return;const cls=window.LESSON_CLASS||'';
const key='pick-'+cls;let all=null,bag=[],busy=false,hide=null;
const box=document.createElement('div');box.id='picker';box.innerHTML='<div class="pk"><div class="pn"></div></div>';document.body.appendChild(box);
const pn=box.querySelector('.pn');
function note(t){clearTimeout(hide);pn.classList.remove('spin');pn.classList.add('note');pn.textContent=t;box.classList.add('on');hide=setTimeout(()=>{box.classList.remove('on');pn.classList.remove('note')},2200);}
async function load(){if(all)return true;const j=await staffGet('names');
 if(!j.ok){note(j.error==='not set up'?'The names are not set up yet':j.error==='no connection'?'No connection to the names':'No names: password needed');return false;}
 all=(j.names||[]).filter(Boolean);if(!all.length){all=null;note('No names for '+cls+' in the sheet');return false;}
 try{bag=JSON.parse(localStorage.getItem(key)||'[]').filter(n=>all.includes(n));}catch(e){bag=[];}return true;}
async function pull(){if(busy)return;busy=true;const ok=await load();if(!ok){busy=false;return;}clearTimeout(hide);pn.classList.remove('note');
 if(!bag.length)bag=all.slice();const i=Math.floor(Math.random()*bag.length);const name=bag.splice(i,1)[0];try{localStorage.setItem(key,JSON.stringify(bag));}catch(e){}
 box.classList.add('on');pn.classList.add('spin');let t=0;const iv=setInterval(()=>{pn.textContent=all[Math.floor(Math.random()*all.length)];if(++t>10){clearInterval(iv);pn.textContent=name;pn.classList.remove('spin');b.textContent='🎲 '+name;b.title=(bag.length?bag.length+' names left this round':'Everyone had a turn: next pull starts a new round');busy=false;hide=setTimeout(()=>box.classList.remove('on'),500);}},60);}
b.onclick=e=>{e.stopPropagation();pull();};})();
