// Test widżetu (Playwright, baza danych podmieniona). Uruchom: node widzet/test_widzet.js
const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch(); const f='file://'+require('path').join(__dirname,'index.html');
 const p=n=>String(n).padStart(2,'0'),tx=d=>d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());
 const dz=tx(new Date()),jt=(()=>{const d=new Date();d.setDate(d.getDate()+1);return tx(d)})(),wcz=(()=>{const d=new Date();d.setDate(d.getDate()-1);return tx(d)})();
 // Baza w pamięci: dokumenty dni/<data>, nasłuch zwraca funkcję wyłączającą.
 const mock=baza=>{window.__zapisy=[];window.__baza=baza;const sl={};window.claude={use:async()=>({doc:path=>({
   onSnapshot:(cb)=>{(sl[path]??=[]).push(cb);const r=baza[path];setTimeout(()=>cb({exists:!!r,data:()=>r,metadata:{fromCache:false}}),50);return()=>{sl[path]=sl[path].filter(x=>x!==cb)}},
   set:async(x)=>{await new Promise(s=>setTimeout(s,30));const c=JSON.parse(JSON.stringify(x));baza[path]=c;window.__zapisy.push({path,...c});(sl[path]||[]).forEach(cb=>cb({exists:true,data:()=>c,metadata:{fromCache:false}}))}})})}};
 const stan=async pg=>({tyt:await pg.textContent('#tytul'),info:await pg.$eval('#info',e=>e.hidden?'':e.textContent),li:await pg.$$eval('li',l=>l.map(x=>x.className+':'+x.querySelector('.tx').textContent)),c:await pg.textContent('#licznik'),form:await pg.$eval('#formularz',e=>!e.hidden)});
 let fail=0; const sprawdz=(n,ok,dane)=>{console.log(ok?'ok  ':'FAIL',n,JSON.stringify(dane));if(!ok)fail++};
 const otworz=async baza=>{const pg=await b.newPage({viewport:{width:360,height:520}});await pg.addInitScript(mock,baza);await pg.goto(f);await pg.waitForTimeout(300);return pg};

 const dzis={data:dz,zadania:[{tekst:'Trening <b>judo</b>',zrobione:false},{tekst:'Mail',zrobione:true}]};
 let s,z,pg;
 pg=await otworz({}); s=await stan(pg); sprawdz('brak planu',s.info.includes('Brak planu na dziś')&&s.form&&s.tyt==='Dziś',s); await pg.close();
 pg=await otworz({['dni/'+dz]:{data:dz,zadania:[]}}); s=await stan(pg); sprawdz('pusto',s.info==='Brak zadań na ten dzień.',s); await pg.close();
 pg=await otworz({['dni/'+dz]:{data:'2000-01-01',zadania:[{tekst:'x'}]}}); s=await stan(pg); sprawdz('zła data w dokumencie',s.li.length===0,s); await pg.close();

 pg=await otworz({['dni/'+dz]:dzis,['dni/'+jt]:{data:jt,zadania:[{tekst:'Jutrzejsze',zrobione:false}]}});
 s=await stan(pg); sprawdz('dziś',s.li.length===2&&s.li[1].startsWith('z:')&&s.c==='1 / 2'&&s.li[0].includes('<b>'),s);
 await pg.click('li:nth-child(1) .t'); await pg.waitForTimeout(100);
 s=await stan(pg); z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('odhacz',s.c==='2 / 2'&&z.at(-1).path==='dni/'+dz&&z.at(-1).zadania[0].zrobione,{s,z:z.at(-1)});
 await pg.click('li:nth-child(2) .x'); await pg.waitForTimeout(100);
 s=await stan(pg); sprawdz('usuń',s.li.length===1,s);
 await pg.fill('#nowe','  Spacer   z psem '); await pg.press('#nowe','Enter'); await pg.waitForTimeout(100);
 s=await stan(pg); z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('dodaj',s.li[1]===':Spacer z psem'&&z.at(-1).zadania[1].tekst==='Spacer z psem',{s,z:z.at(-1)});
 await pg.click('li:nth-child(1) .t'); await pg.click('li:nth-child(2) .t'); await pg.waitForTimeout(200);
 z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('seria',z.at(-1).zadania.map(x=>x.zrobione).join()==='false,true',{z:z.at(-1)});
 // Zmiana dni
 await pg.click('#dalej'); await pg.waitForTimeout(150); s=await stan(pg);
 sprawdz('jutro',s.tyt==='Jutro'&&s.li.join()===':Jutrzejsze'&&!(await pg.$eval('#naDzis',e=>e.hidden)),s);
 await pg.fill('#nowe','Na jutro'); await pg.click('#dodaj'); await pg.waitForTimeout(100);
 z=await pg.evaluate(()=>window.__zapisy);
 sprawdz('dodaj jutro',z.at(-1).path==='dni/'+jt&&z.at(-1).data===jt&&z.at(-1).zadania.length===2,{z:z.at(-1)});
 await pg.screenshot({path:'/tmp/widzet.png'});
 await pg.evaluate(()=>document.activeElement.blur()); await pg.keyboard.press('ArrowLeft'); await pg.keyboard.press('ArrowLeft'); await pg.waitForTimeout(150); s=await stan(pg);
 sprawdz('wczoraj (klawisze)',s.tyt==='Wczoraj'&&s.info==='Brak zadań na ten dzień.',s);
 await pg.click('#naDzis'); await pg.waitForTimeout(150); s=await stan(pg);
 sprawdz('powrót na dziś',s.tyt==='Dziś'&&s.li.length===2&&(await pg.$eval('#naDzis',e=>e.hidden)),s);
 // Szybka zmiana dnia w trakcie zapisu
 await pg.click('li:nth-child(1) .t'); await pg.click('#dalej'); await pg.waitForTimeout(200); s=await stan(pg);
 z=await pg.evaluate(()=>window.__baza);
 sprawdz('zmiana dnia w trakcie zapisu',s.tyt==='Jutro'&&s.li.length===2&&z['dni/'+dz].zadania[0].zrobione===true,s);
 await pg.close();
 await b.close(); process.exit(fail?1:0);
})();
