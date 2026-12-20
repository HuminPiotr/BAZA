// Test stanów widżetu (Playwright, baza danych podmieniona). Uruchom: node widzet/test_widzet.js
const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch(); const f='file://'+require('path').join(__dirname,'index.html');
 const d=new Date(),p=n=>String(n).padStart(2,'0'),dz=d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());
 const cases={wczoraj:{data:'2000-01-01',zadania:[{tekst:'x',zrobione:false}]},dzis:{data:dz,zadania:[{tekst:'Trening <b>judo</b>',zrobione:false},{tekst:'Mail',zrobione:true}]},pusto:{data:dz,zadania:[]},brak:null};
 let fail=0;
 for(const [n,rec] of Object.entries(cases)){
  const pg=await b.newPage({viewport:{width:360,height:480}});
  await pg.addInitScript(r=>{window.claude={use:async()=>({doc:()=>({onSnapshot:(cb)=>setTimeout(()=>cb({exists:!!r,data:()=>r}),50)})})}},rec);
  await pg.goto(f); await pg.waitForTimeout(300);
  const info=await pg.$eval('#info',e=>e.hidden?'':e.textContent); const li=await pg.$$eval('li',l=>l.map(x=>x.className+':'+x.textContent)); const c=await pg.textContent('#licznik');
  console.log(n,JSON.stringify({info,li,c}));

  const ok={wczoraj:info.includes('Brak planu na dziś'),brak:info.includes('Brak planu na dziś'),pusto:info==='Brak zadań na dziś.',dzis:li.length===2&&li[1].startsWith('z:')&&c==='1 / 2'&&li[0].includes('<b>')}[n];
  if(!ok){fail++;console.log('FAIL',n)}
 }
 await b.close(); process.exit(fail?1:0);
})();
