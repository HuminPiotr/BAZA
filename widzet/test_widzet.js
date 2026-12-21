// Test widżetu (Playwright, baza danych podmieniona). Uruchom: node widzet/test_widzet.js
const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch(); const f='file://'+require('path').join(__dirname,'index.html');
 const d=new Date(),p=n=>String(n).padStart(2,'0'),dz=d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());
 const mock=r=>{window.__zapisy=[];window.claude={use:async()=>({doc:()=>({
   onSnapshot:(cb)=>{setTimeout(()=>cb({exists:!!r,data:()=>r,metadata:{fromCache:false}}),50)},
   set:async(x)=>{await new Promise(s=>setTimeout(s,30));window.__zapisy.push(JSON.parse(JSON.stringify(x)))}})})}};
 const stan=async pg=>({info:await pg.$eval('#info',e=>e.hidden?'':e.textContent),li:await pg.$$eval('li',l=>l.map(x=>x.className+':'+x.querySelector('.tx').textContent)),c:await pg.textContent('#licznik'),form:await pg.$eval('#formularz',e=>!e.hidden)});
 let fail=0; const sprawdz=(n,ok,dane)=>{console.log(n,JSON.stringify(dane));if(!ok){fail++;console.log('FAIL',n)}};
 const otworz=async rec=>{const pg=await b.newPage({viewport:{width:360,height:480}});await pg.addInitScript(mock,rec);await pg.goto(f);await pg.waitForTimeout(300);return pg};

 const cases={wczoraj:{data:'2000-01-01',zadania:[{tekst:'x',zrobione:false}]},dzis:{data:dz,zadania:[{tekst:'Trening <b>judo</b>',zrobione:false},{tekst:'Mail',zrobione:true}]},pusto:{data:dz,zadania:[]},brak:null};
 for(const [n,rec] of Object.entries(cases)){
  const pg=await otworz(rec); const s=await stan(pg);
  sprawdz(n,{wczoraj:s.info.includes('Brak planu na dziś'),brak:s.info.includes('Brak planu na dziś'),pusto:s.info==='Brak zadań na dziś.',dzis:s.li.length===2&&s.li[1].startsWith('z:')&&s.c==='1 / 2'&&s.li[0].includes('<b>')}[n]&&s.form,s);
  await pg.close();
 }

 // Odhaczanie, usuwanie, dodawanie
 let pg=await otworz(cases.dzis);
 await pg.click('li:nth-child(1) .t'); await pg.waitForTimeout(100);
 let s=await stan(pg); let z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('odhacz',s.c==='2 / 2'&&z.at(-1).zadania[0].zrobione===true&&z.at(-1).data===dz,{s,z:z.at(-1)});
 await pg.click('li:nth-child(2) .x'); await pg.waitForTimeout(100);
 s=await stan(pg); z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('usun',s.li.length===1&&z.at(-1).zadania.length===1,{s,z:z.at(-1)});
 await pg.fill('#nowe','  Spacer   z psem '); await pg.press('#nowe','Enter'); await pg.waitForTimeout(100);
 s=await stan(pg); z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('dodaj',s.li.length===2&&s.li[1]===':Spacer z psem'&&z.at(-1).zadania[1].tekst==='Spacer z psem',{s,z:z.at(-1)});
 // szybkie kliknięcia: ostatni zapis ma końcowy stan
 await pg.click('li:nth-child(1) .t'); await pg.click('li:nth-child(2) .t'); await pg.waitForTimeout(200);
 z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('seria',z.at(-1).zadania.map(x=>x.zrobione).join()==='false,true',{z:z.at(-1)});
 await pg.screenshot({path:'/tmp/widzet.png'});
 await pg.close();

 // Dodanie, gdy nie ma planu na dziś, zaczyna nowy dzień
 pg=await otworz(cases.wczoraj);
 await pg.fill('#nowe','Pierwsze'); await pg.click('#dodaj'); await pg.waitForTimeout(100);
 z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('nowy dzień',z.at(-1).data===dz&&z.at(-1).zadania.length===1,{z:z.at(-1)});
 await b.close(); process.exit(fail?1:0);
})();
