// Homework snapshots from the HTML study guides (Frank 16 Dec: the HTML guides are now the source).
// Crop = all week rows of the chapter (from the week with "Ch<n>:" to the week with "Test Chapter <n>"),
// details column hidden, red ellipse round the lesson's line. Usage: node sgsnap.js
const {chromium}=require('playwright');
const JOBS=[['1HVT',4,'51','Wed','1HVT-4.1B'],['1HVT',4,'51','Thu','1HVT-4.1C'],['1HVT',4,'1','Tue','1HVT-4.2A'],
 ['2HT',4,'51','Wed','2HT-4.1A'],['2HT',4,'51','Thu','2HT-4.1B'],['2VTb',4,'51','Wed','2VTb-4.1C'],['3VT',3,'51','Thu','3VT-3.4B']];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:700,height:900},deviceScaleFactor:2});
for(const [c,ch,wk,day,out] of JOBS){
 await p.goto('http://localhost:8765/studyguides/'+c+'.html');
 const box=await p.evaluate(([ch,wk,day])=>{
  document.querySelectorAll('td.det,th:last-child,header,p.note,h2,table.tests').forEach(e=>e.style.display='none');
  document.querySelectorAll('tr.now').forEach(r=>r.classList.remove('now'));
  document.querySelector('main').style.padding='0';document.querySelector('table.sg').style.width='520px';
  const rows=[...document.querySelectorAll('table.sg tr[data-week]')];
  const i0=rows.findIndex(r=>r.textContent.includes('Ch'+ch+':'));
  const i1=rows.findIndex((r,i)=>i>=i0&&r.textContent.includes('Test Chapter '+ch));
  const row=rows.find(r=>r.dataset.week===wk);const ln=[...row.querySelectorAll('.ln')].find(l=>l.querySelector('.day').textContent===day);
  const a=ln.querySelector('.asg').getBoundingClientRect();
  const e=document.createElement('div');Object.assign(e.style,{position:'absolute',left:(a.left-16)+'px',top:(a.top+scrollY-5)+'px',width:(Math.min(a.width,330)+30)+'px',height:(a.height+10)+'px',border:'3px solid #d72323',borderRadius:'50%',pointerEvents:'none'});document.body.appendChild(e);
  const t=rows[i0].getBoundingClientRect(),u=rows[i1].getBoundingClientRect();
  return {x:t.left,y:t.top+scrollY-2,width:t.width,height:u.bottom-t.top+4};},[ch,wk,day]);
 await p.screenshot({path:'/home/user/lessons/img/sg/'+out+'.png',clip:box,fullPage:true});console.log(out,Math.round(box.width),Math.round(box.height));}
await b.close();})();
