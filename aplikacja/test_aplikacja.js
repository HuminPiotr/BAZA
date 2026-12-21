// Test aplikacji BAZA (Playwright). Pliki i git są prawdziwe (kopia repo w katalogu tymczasowym),
// a Claude (sample) jest podmieniony. Uruchom: node aplikacja/test_aplikacja.js [zrzut.png]
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const {execSync, exec} = require('child_process');

const REPO = path.resolve(__dirname, '..');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'baza-'));
const home = path.join(tmp, 'home'), zdalne = path.join(tmp, 'zdalne.git'), kat = path.join(home, 'Desktop', 'BAZA v2');
const sh = (c, cwd) => execSync(c, {cwd, stdio: 'pipe', env: {...process.env, HOME: home}}).toString();
fs.mkdirSync(path.join(home, 'Desktop'), {recursive: true});
sh(`git init -q --bare "${zdalne}"`);
sh(`git push -q "${zdalne}" HEAD:refs/heads/main`, REPO);
sh(`git clone -q "${zdalne}" "${kat}"`);
sh('git config user.name Test && git config user.email test@example.com', kat);
const ex = p => p.startsWith('~/') ? home + p.slice(1) : p;

let fail = 0;
const sprawdz = (n, ok, dane) => { console.log(ok ? 'ok  ' : 'FAIL', n, ok ? '' : JSON.stringify(dane)); if (!ok) fail++; };

(async () => {
  const b = await chromium.launch();
  const url = 'file://' + path.join(__dirname, 'index.html');

  // 1. Bez aplikacji desktopowej: brama z informacją.
  let pg = await b.newPage();
  await pg.addInitScript(() => { window.claude = {use: async n => n === 'desktop' ? {install: {state: async () => 'unavailable'}} : null}; });
  await pg.goto(url); await pg.waitForTimeout(200);
  sprawdz('brama bez aplikacji', (await pg.textContent('#brama-tekst')).includes('tylko jako aplikacja'));
  await pg.close();

  // 2. Pełna aplikacja.
  pg = await b.newPage({viewport: {width: 1100, height: 760}});
  pg.on('pageerror', e => { console.log('BŁĄD STRONY', e.message); fail++; });
  await pg.exposeFunction('__fs', async (op, p, a, c) => {
    p = ex(p);
    switch (op) {
      case 'readFile': return fs.readFileSync(p, 'utf8');
      case 'writeFile': fs.writeFileSync(p, c === 'base64' ? Buffer.from(a, 'base64') : a); return;
      case 'appendFile': fs.appendFileSync(p, a); return;
      case 'readdir': return fs.readdirSync(p, {withFileTypes: true}).map(d => ({name: d.name, isFile: d.isFile(), isDirectory: d.isDirectory(), isSymbolicLink: false}));
      case 'exists': return fs.existsSync(p);
      case 'mkdir': fs.mkdirSync(p, a); return;
    }
  });
  await pg.exposeFunction('__exec', c => new Promise(r => exec(c, {shell: '/bin/bash', env: {...process.env, HOME: home}},
    (e, so, se) => r({stdout: so, stderr: se, code: e ? e.code || 1 : 0, signal: null, truncated: false}))));
  await pg.addInitScript(homeDir => {
    const f = (op) => (p, a, c) => window.__fs(op, p, a, c).catch(e => { throw new Error(e.message); });
    const D = {
      fs: {readFile: f('readFile'), writeFile: f('writeFile'), appendFile: f('appendFile'), readdir: f('readdir'), exists: f('exists'), mkdir: f('mkdir')},
      childProcess: {exec: (c, o) => window.__exec(c, o)},
      permissions: {state: async () => 'granted', request: async () => ({}), manage: async () => {}},
      tray: {set: async o => { window.__tray = o; return true; }, remove: async () => {}},
      notification: {show: async o => { window.__powiad.push(o.body); }},
      os: {homedir: async () => homeDir, tmpdir: async () => homeDir + '/tmp'}, app: {dock: {setIcon: async () => ({written: false})}},
      window: {setOptions: async () => ({applied: 'now'})}, install: {state: async () => 'installed'}
    };
    window.__wywolania = []; window.__narz = []; window.__powiad = [];
    const S = async (input, o) => {
      window.__wywolania.push({input, opts: {...o, tools: o.tools?.map(t => t.name)}});
      if (o.modelTier === 'quick') return {text: 'działa'};
      const t = Object.fromEntries((o.tools || []).map(x => [x.name, x]));
      if (t.czytaj_notatke && /Ingest/.test(input.at(-1)?.content)) {
        window.__dlugie = [await t.czytaj_notatke.execute({sciezka: 'zrodla/dlugie.md'}), await t.czytaj_notatke.execute({sciezka: 'zrodla/dlugie.md', od: 60000})];
      } else if (t.czytaj_notatke) {
        window.__narz.push(await t.lista_plikow.execute({sciezka: ''}));
        window.__narz.push(await t.czytaj_notatke.execute({sciezka: 'profil.md'}));
        window.__narz.push(await t.czytaj_notatke.execute({sciezka: '../planista/cele.md'}).then(() => 'PRZECIEK', e => 'zablokowane: ' + e.message));
        window.__narz.push(await t.szukaj_w_mozgu.execute({fraza: 'kumikata'}));
        window.__narz.push(await t.zapisz_plik.execute({sciezka: 'treningi/2026-12-21.md', tresc: '# Trening\n\n## Co robiliśmy\nKumikata', tryb: 'zastap'}));
        window.__narz.push(await t.zapisz_plik.execute({sciezka: '../planista/cele.md', tresc: 'x'}).then(() => 'PRZECIEK', e => 'zablokowane'));
        window.__narz.push(await t.zapisz_plik.execute({sciezka: 'skrzynka.md', tresc: 'x', tryb: 'zastap'}).then(() => 'PRZECIEK', e => 'zablokowane'));
      }
      o.onText?.({text: 'Pracuję…', delta: ''});
      if (/długą/.test(input.at(-1)?.content)) return {text: Array.from({length: 120}, (_, i) => 'Akapit ' + i + ' długiej odpowiedzi.').join('\n\n'), truncated: false};
      return {text: '## Rada\n\n**Kumikata**: łap rękaw *wcześniej*.\n\n- punkt <img src=x onerror="window.__xss=1">\n- [[wiedza/kumikata]]\n\nKliknij „Zapisz wiedzę”.', truncated: false};
    };
    S.json = async (input, o) => {
      window.__wywolania.push({json: true, input});
      return {zmiany: [
        {typ: 'nowy', sciezka: 'wiedza/kumikata.md', tresc: '# Kumikata\n\nŁap rękaw wcześniej. [[profil]]', indeks: '- [[wiedza/kumikata]] — chwyt rękawa', powod: 'Nowa wskazówka.'},
        {typ: 'nowy', sciezka: '../planista/cele.md', tresc: 'x', indeks: '', powod: 'nie wolno'},
        {typ: 'dopisz', sciezka: 'log.md', tresc: 'x', indeks: '', powod: 'log pisze aplikacja'},
        {typ: 'zastap', sciezka: 'INDEX.md', tresc: 'x', indeks: '', powod: 'nie wolno'}
      ], commit: 'notatka o kumikata'};
    };
    window.claude = {use: async n => n === 'desktop' ? D : n === 'sample' ? S : null};
  }, home);
  await pg.goto(url);
  await pg.waitForSelector('#umysly .um', {timeout: 15000});
  const umysly = await pg.$$eval('#umysly .um', l => l.map(x => x.dataset.id));
  sprawdz('lista umysłów', JSON.stringify(umysly) === JSON.stringify(['kurier', 'planista', 'trener-judo']), umysly);
  sprawdz('stan synchronizacji', (await pg.textContent('#sync')).startsWith('Aktualne'), await pg.textContent('#sync'));

  await pg.fill('#wiad', '@trener-judo Jak poprawić kumikata?');
  await pg.press('#wiad', 'Enter');
  await pg.waitForFunction(() => !document.querySelector('#wyslij').disabled && document.querySelectorAll('.wiad').length === 2, null, {timeout: 30000});
  sprawdz('przełączenie @', (await pg.textContent('#h-nazwa')) === 'Trener judo');
  const w = await pg.evaluate(() => window.__wywolania.at(-1));
  sprawdz('kontekst na start', w.input[0].role === 'user' && w.input[0].content.includes('asystenci/trener-judo/INDEX.md') && w.input[0].content.includes('name: trener-judo') && w.input.at(-1).content === 'Jak poprawić kumikata?', w.input.map(x => x.role));
  sprawdz('narzędzia', JSON.stringify(w.opts.tools) === '["lista_plikow","czytaj_notatke","szukaj_w_mozgu","zapisz_plik"]' && w.opts.cache === false, w.opts);
  const narz = await pg.evaluate(() => window.__narz);
  sprawdz('narzędzie: lista i odczyt', narz[0].includes('profil.md') && narz[0].includes('treningi/') && typeof narz[1] === 'string' && narz[1].length > 0, narz.slice(0, 2));
  sprawdz('narzędzie: blokada wyjścia z mózgu', String(narz[2]).startsWith('zablokowane'), narz[2]);
  sprawdz('zapis pliku przez umysł', narz[4] === 'Zapisano treningi/2026-12-21.md' && narz[5] === 'zablokowane' && narz[6] === 'zablokowane' && fs.readFileSync(path.join(kat, 'asystenci/trener-judo/treningi/2026-12-21.md'), 'utf8').includes('Kumikata'), narz.slice(4));
  const log1 = sh(`git --git-dir="${zdalne}" log -1 --name-only --format=%s main`);
  sprawdz('automatyczny push po zapisie', log1.startsWith('trener-judo: treningi/2026-12-21.md (aplikacja)') && log1.includes('treningi/2026-12-21.md') && log1.includes('rozmowy/'), log1);
  sprawdz('informacja o zapisie', (await pg.textContent('.wiad.on')).includes('Zapisano i wysłano: treningi/2026-12-21.md'), await pg.textContent('.wiad.on'));
  const html = await pg.innerHTML('.wiad.on .tresc');
  sprawdz('markdown', html.includes('<b>Kumikata</b>') && html.includes('<i>wcześniej</i>') && html.includes('<li>') && html.includes('class="wl"'), html);
  sprawdz('bez XSS', !(await pg.evaluate(() => window.__xss)) && !(await pg.$('.tresc img')), html);
  const rozm = fs.readdirSync(path.join(kat, 'asystenci/trener-judo/rozmowy'));
  sprawdz('zapis rozmowy na dysku', rozm.length === 1 && fs.readFileSync(path.join(kat, 'asystenci/trener-judo/rozmowy', rozm[0]), 'utf8').includes('Jak poprawić kumikata?'), rozm);
  if (process.argv[2]) await pg.screenshot({path: process.argv[2]});

  await pg.click('#b-zapisz');
  await pg.waitForSelector('#panel:not([hidden]) .zm');
  const zm = await pg.$$eval('.zm code', l => l.map(x => x.textContent));
  sprawdz('propozycje odfiltrowane', JSON.stringify(zm) === '["wiedza/kumikata.md"]', zm);
  await pg.click('#p-stopka button:last-child');
  await pg.waitForFunction(() => document.querySelector('#p-tyt').textContent !== 'Zapisz wiedzę', null, {timeout: 30000});
  sprawdz('zapis zakończony', (await pg.textContent('#p-tyt')) === 'Zapisane', await pg.textContent('#p-srodek'));
  const idx = fs.readFileSync(path.join(kat, 'asystenci/trener-judo/INDEX.md'), 'utf8');
  sprawdz('INDEX uzupełniony', idx.includes('- [[wiedza/kumikata]] — chwyt rękawa') && idx.includes('rozmowy/'), idx);
  const dz0 = (() => { const d = new Date(), p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`; })();
  const lg = fs.readFileSync(path.join(kat, 'asystenci/trener-judo/log.md'), 'utf8');
  sprawdz('log.md: wpis rozmowa', lg.includes(`## [${dz0}] rozmowa | notatka o kumikata\n- zmienione: [[wiedza/kumikata]]\n`), lg);
  const pz = await pg.evaluate(() => window.__wywolania.filter(w => w.json).at(-1)?.input || '');
  sprawdz('prompt: linki i uzupełnianie', /linkuj/.test(pz) && /uzupełni/.test(pz) && /log\.md/.test(pz), pz.slice(-900));
  const log = sh(`git --git-dir="${zdalne}" log -1 --name-only --format=%s main`);
  sprawdz('commit na main w zdalnym repo', log.startsWith('trener-judo: notatka o kumikata (aplikacja)') && log.includes('wiedza/kumikata.md') && !log.includes('planista'), log);
  await pg.click('#p-stopka button');

  // Dodaj źródło: plik z dysku → skrypt → zrodla/ → commit → prośba o Ingest.
  fs.writeFileSync(path.join(kat, 'asystenci/trener-judo/zrodla/dlugie.md'), 'a'.repeat(59990) + 'ŚRODEK' + 'b'.repeat(10000) + 'KONIEC\n');
  await pg.click('#b-zrodlo'); await pg.waitForSelector('#panel:not([hidden]) #z-link');
  sprawdz('źródło: panel', (await pg.textContent('#p-tyt')) === 'Dodaj źródło');
  await pg.setInputFiles('#z-plik', {name: 'notatka.txt', mimeType: 'text/plain', buffer: Buffer.from('Ala ma kota. Kumikata zaczyna się od rękawa.\n')});
  await pg.click('#p-stopka button:last-child');
  await pg.waitForFunction(() => window.__wywolania.some(w => !w.json && Array.isArray(w.input) && /Ingest/.test(w.input.at(-1).content)), null, {timeout: 30000});
  const plikZr = path.join(kat, `asystenci/trener-judo/zrodla/${dz0}-notatka.md`);
  sprawdz('źródło: zapisane bez zmian', fs.existsSync(plikZr) && fs.readFileSync(plikZr, 'utf8').includes('Ala ma kota. Kumikata zaczyna się od rękawa.'), fs.readdirSync(path.join(kat, 'asystenci/trener-judo/zrodla')));
  const pIn = await pg.evaluate(() => window.__wywolania.filter(w => !w.json && Array.isArray(w.input) && /Ingest/.test(w.input.at(-1).content)).at(-1).input.at(-1).content);
  const dl = await pg.evaluate(() => window.__dlugie);
  sprawdz('czytaj_notatke: długi plik w częściach', dl[0].length < 61000 && dl[0].includes('ŚROD') && /czytaj dalej.*od=60000/.test(dl[0]) && !dl[0].includes('KONIEC') && dl[1].includes('KONIEC') && !/ucięte/.test(dl[1]), [dl[0].slice(-120), dl[1].slice(-60)]);
  sprawdz('źródło: prośba o Ingest', pIn.includes(`zrodla/${dz0}-notatka.md`) && pIn.includes('CLAUDE.md'), pIn.slice(-400));
  await pg.waitForFunction(() => !document.querySelector('#wyslij').disabled, null, {timeout: 30000});
  const logZr = sh(`git --git-dir="${zdalne}" log -3 --name-only --format=%s main`);
  sprawdz('źródło: commit na main', logZr.includes('trener-judo: źródło „notatka” (aplikacja)') && logZr.includes(`zrodla/${dz0}-notatka.md`), logZr);
  await pg.click('#b-zrodlo'); await pg.waitForSelector('#panel:not([hidden]) #z-link');
  await pg.fill('#z-link', '/nie/ma/takiego.pdf'); await pg.click('#p-stopka button:last-child');
  await pg.waitForFunction(() => document.querySelector('#p-tyt').textContent === 'Nie udało się dodać źródła', null, {timeout: 30000});
  sprawdz('źródło: błąd z podpowiedzią', /\S/.test(await pg.textContent('#p-srodek')) && !(await pg.textContent('#p-srodek')).includes('Traceback'), await pg.textContent('#p-srodek'));
  await pg.click('#p-stopka button');
  await pg.click('#b-zapisz'); await pg.waitForSelector('#panel:not([hidden]) .zm');
  await pg.click('#p-stopka button:last-child');
  await pg.waitForFunction(() => document.querySelector('#p-tyt').textContent === 'Zapisane', null, {timeout: 30000});
  const pz2 = await pg.evaluate(() => window.__wywolania.filter(w => w.json).at(-1).input);
  sprawdz('źródło: Zapisz wiedzę wymaga notatki ze źródła', pz2.includes(`[[zrodla/${dz0}-notatka]]`) && /co najmniej jedną notatkę/.test(pz2), pz2.slice(-1200));
  const lg2 = fs.readFileSync(path.join(kat, 'asystenci/trener-judo/log.md'), 'utf8');
  sprawdz('źródło: log.md ma wpis ingest', lg2.includes(`## [${dz0}] ingest | notatka o kumikata\n`), lg2);
  await pg.click('#p-stopka button');

  // Długa odpowiedź da się przewinąć.
  await pg.fill('#wiad', 'Napisz długą odpowiedź'); await pg.press('#wiad', 'Enter');
  await pg.waitForFunction(() => !document.querySelector('#wyslij').disabled && /Akapit 119/.test(document.querySelector('#rozmowa').textContent), null, {timeout: 30000});
  const scr = await pg.evaluate(() => { const e = document.querySelector('#rozmowa'); const r = {sh: e.scrollHeight, ch: e.clientHeight, dol: Math.abs(e.scrollHeight - e.clientHeight - e.scrollTop) < 4}; e.scrollTop = 0; r.gora = e.scrollTop === 0; return r; });
  sprawdz('czat: długa odpowiedź przewija się', scr.sh > scr.ch && scr.ch < 760 && scr.dol && scr.gora, scr);
  // Historia: zapis na GitHubie i ponowne otwarcie.
  await pg.click('#b-nowa'); await pg.waitForTimeout(200);
  await pg.waitForFunction(() => !/Zapisuję/.test(document.querySelector('#sync').textContent), null, {timeout: 30000});
  const plikH = fs.readdirSync(path.join(kat, 'asystenci/trener-judo/rozmowy')).sort().at(-1);
  const zdalH = sh(`git --git-dir="${zdalne}" show main:asystenci/trener-judo/rozmowy/${plikH}`);
  sprawdz('historia: rozmowa na GitHubie', zdalH.includes('Akapit 119') && zdalH.includes('Jak poprawić kumikata?'), zdalH.slice(0, 300));
  await pg.click('#b-historia'); await pg.waitForSelector('#panel:not([hidden]) .hist');
  const hist = await pg.$$eval('.hist', l => l.map(x => x.textContent));
  sprawdz('historia: lista', (await pg.textContent('#p-tyt')) === 'Historia rozmów' && hist.length >= 1 && hist[0].includes('Jak poprawić kumikata?'), hist);
  const ileRozm = fs.readdirSync(path.join(kat, 'asystenci/trener-judo/rozmowy')).length;
  await pg.click('.hist >> nth=0'); await pg.waitForTimeout(300);
  const wiad = await pg.$$eval('.wiad', l => l.map(x => x.className + ':' + x.textContent.slice(0, 40)));
  sprawdz('historia: otwarcie', (await pg.isHidden('#panel')) && wiad.length >= 4 && wiad[0].includes('Jak poprawić kumikata?') && wiad.some(x => x.includes('Napisz długą odpowiedź')) && (await pg.textContent('.wiad.on')).includes('Kumikata'), wiad);
  await pg.fill('#wiad', 'Kontynuuję starą rozmowę'); await pg.press('#wiad', 'Enter');
  await pg.waitForFunction(() => !document.querySelector('#wyslij').disabled && /Kontynuuję/.test(document.querySelector('#rozmowa').textContent), null, {timeout: 30000});
  const pliki = fs.readdirSync(path.join(kat, 'asystenci/trener-judo/rozmowy')).sort();
  const ostatnia = await pg.evaluate(() => window.__wywolania.filter(w => !w.json && Array.isArray(w.input)).at(-1).input.map(x => x.content.slice(0, 30)));
  sprawdz('historia: kontynuacja w tym samym pliku', pliki.length === ileRozm && pliki.some(p => fs.readFileSync(path.join(kat, 'asystenci/trener-judo/rozmowy', p), 'utf8').includes('Kontynuuję starą rozmowę') && fs.readFileSync(path.join(kat, 'asystenci/trener-judo/rozmowy', p), 'utf8').includes('Jak poprawić kumikata?')) && ostatnia.some(x => x.startsWith('Jak poprawić kumikata?')), [pliki, ostatnia]);

  // Dziś: plan z pliku Planisty z wagą, obszarem i projektem.
  const dzien = (() => { const d = new Date(), p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`; })();
  const plikDnia = path.join(kat, 'asystenci/planista/dni', dzien + '.md');
  const T = await pg.evaluate(() => {
    const t = window.__bazaTest; if (!t) return null;
    return {a: t.parsujZadanie('- [x] 🔴 Oferta #fundacja [[projekty/warsztaty-ai]]'), b: t.parsujZadanie('- [ ] Zakupy #zdrowie'),
            c: t.parsujZadanie('- [x] Maile #praca 🟢'), f: [0, 1, 2, 7, 9].map(t.formatJednostek),
            l: t.liniaZadania({zrobione: false, kolor: '🟡', tekst: 'Kurs', obszar: 'nauka', projekt: 'x'})};
  });
  sprawdz('reguły jak w jednostki.py', T && JSON.stringify(T.a) === JSON.stringify({zrobione: true, kolor: '🔴', trzecie: 3, obszar: 'fundacja', projekt: 'warsztaty-ai', tekst: 'Oferta'})
    && T.b.trzecie === 0 && T.b.obszar === null && T.b.tekst === 'Zakupy #zdrowie' && T.c.kolor === null && T.c.obszar === 'praca'
    && T.f.join() === '0,⅓,⅔,2⅓,3' && T.l === '- [ ] 🟡 Kurs #nauka [[projekty/x]]', T);
  fs.writeFileSync(plikDnia, `# ${dzien}\n\n## Zadania\n- [x] 🔴 A #fundacja\n- [x] 🟢 B #nauka\n- [ ] 🟡 C #praca\n- [ ] Zakupy <b>x</b>\n\n## Notatki\n- U rodziców.\n`);
  await pg.click('#b-dzis');
  await pg.waitForSelector('#d-lista li');
  const li = () => pg.$$eval('#d-lista li', l => l.map(x => [x.className, x.querySelector('.kol').textContent, x.querySelector('.tx').textContent, x.querySelector('.obs').textContent].join('|')));
  sprawdz('Dziś: wczytanie', JSON.stringify(await li()) === JSON.stringify(['z|🔴|A|fundacja', 'z|🟢|B|nauka', '|🟡|C|praca', '|○|Zakupy <b>x</b>|obszar']) && (await pg.textContent('#d-licznik')) === '1⅓ / 3', await li());
  await pg.click('#d-lista li:nth-child(3) .kol'); await pg.waitForTimeout(150);
  await pg.click('#d-lista li:nth-child(3) .obs'); await pg.waitForTimeout(150);
  sprawdz('Dziś: kolor i obszar', fs.readFileSync(plikDnia, 'utf8').includes('- [ ] 🔴 C #fundacja\n'), fs.readFileSync(plikDnia, 'utf8'));
  await pg.click('#d-lista li:nth-child(3) .t'); await pg.waitForTimeout(150);
  sprawdz('Dziś: licznik', (await pg.textContent('#d-licznik')) === '2⅓ / 3' && !(await pg.$eval('#m-dzis', e => e.classList.contains('minimum'))), await pg.textContent('#d-licznik'));
  await pg.selectOption('#d-kolor', '🔴'); await pg.selectOption('#d-obszar', 'nauka');
  await pg.selectOption('#d-projekt', '__nowy');
  await pg.waitForSelector('#np-nazwa');
  await pg.fill('#np-nazwa', 'Aplikacja BAZA'); await pg.selectOption('#np-obszar', 'nauka');
  await pg.click('#p-stopka button:last-child'); await pg.waitForTimeout(200);
  await pg.fill('#d-nowe', '  D   '); await pg.press('#d-nowe', 'Enter'); await pg.waitForTimeout(200);
  const pp = path.join(kat, 'asystenci/planista/projekty/aplikacja-baza.md');
  sprawdz('Dziś: nowy projekt', fs.existsSync(pp) && /obszar: nauka/.test(fs.readFileSync(pp, 'utf8')) && /status: aktywny/.test(fs.readFileSync(pp, 'utf8')) && fs.readFileSync(pp, 'utf8').includes('# Aplikacja BAZA'), fs.existsSync(pp) && fs.readFileSync(pp, 'utf8'));
  sprawdz('Dziś: dodanie z wagą i projektem', fs.readFileSync(plikDnia, 'utf8').includes('- [ ] 🔴 D #nauka [[projekty/aplikacja-baza]]\n') && (await pg.textContent('#d-lista li:nth-child(5) .proj')) === 'Aplikacja BAZA', fs.readFileSync(plikDnia, 'utf8'));
  await pg.click('#d-lista li:nth-child(5) .t'); await pg.waitForTimeout(200);
  const tray = await pg.evaluate(() => window.__tray);
  const powiad = await pg.evaluate(() => window.__powiad);
  sprawdz('Dziś: minimum', (await pg.textContent('#d-licznik')) === '3⅓ / 3' && await pg.$eval('#m-dzis', e => e.classList.contains('minimum')) && (await pg.textContent('#d-min')).includes('Minimum zrobione') && tray?.title === '3⅓/3 ✓' && powiad.filter(x => x.includes('Minimum')).length === 1, {t: tray?.title, powiad});
  await pg.click('#d-lista li:nth-child(5) .t'); await pg.waitForTimeout(200);
  await pg.click('#d-lista li:nth-child(5) .t'); await pg.waitForTimeout(200);
  sprawdz('Dziś: powiadomienie raz', (await pg.evaluate(() => window.__powiad)).filter(x => x.includes('Minimum')).length === 1);
  await pg.click('#d-lista li:nth-child(5) .t'); await pg.waitForTimeout(200);
  sprawdz('Dziś: cofnięcie minimum', !(await pg.$eval('#m-dzis', e => e.classList.contains('minimum'))));
  await pg.click('#d-lista li:nth-child(4) .x'); await pg.waitForTimeout(150);
  sprawdz('Dziś: usuń', !fs.readFileSync(plikDnia, 'utf8').includes('Zakupy') && fs.readFileSync(plikDnia, 'utf8').includes('## Notatki\n- U rodziców.'));
  await pg.waitForTimeout(6000);
  const log2 = sh(`git --git-dir="${zdalne}" log -1 --name-only --format=%s main`);
  sprawdz('Dziś: push', log2.startsWith(`planista: zadania dnia ${dzien} (aplikacja)`) && log2.includes(`dni/${dzien}.md`) && log2.includes('projekty/aplikacja-baza.md'), log2);
  if (process.argv[3]) await pg.screenshot({path: process.argv[3]});

  // Timer pomodoro.
  const F = await pg.evaluate(() => { const f = window.__bazaTest.fazaTimera; return f ? [f('🔴', 0, 26 * 60e3, 0), f('🔴', 0, 85 * 60e3, 0), f('🟢', 0, 10 * 60e3, 0), f('🟡', 0, 30 * 60e3, 3 * 60e3)] : null; });
  sprawdz('fazaTimera', F && F[0].faza === 1 && !F[0].praca && F[0].zostalo === 4 * 60e3 && F[1].koniec && F[2].faza === 0 && F[2].praca && F[2].zostalo === 15 * 60e3 && F[3].faza === 1 && F[3].zostalo === 3 * 60e3, F);
  fs.writeFileSync(plikDnia, `# ${dzien}\n\n## Zadania\n- [ ] 🟡 Kurs #nauka\n- [ ] 🔴 Oferta #fundacja\n- [ ] Zakupy\n`);
  await pg.click('#d-prev'); await pg.click('#d-next'); await pg.waitForTimeout(200);
  sprawdz('timer: ▶ tylko przy zadaniach z wagą', (await pg.$$eval('#d-lista li', l => l.map(x => !!x.querySelector('.start')))).join() === 'true,true,false');
  await pg.click('#d-lista li:nth-child(1) .start'); await pg.waitForTimeout(1200);
  const pasek = () => pg.evaluate(() => [document.querySelector('#timer').hidden, document.querySelector('#t-zad').textContent, document.querySelector('#t-faza').textContent, document.querySelector('#t-czas').textContent]);
  let pk = await pasek();
  sprawdz('timer: start', !pk[0] && pk[1] === 'Kurs' && pk[2] === 'Praca 1 z 2' && /^2[45]:\d\d$/.test(pk[3]), pk);
  const przesun = ms => pg.evaluate(ms => { const t = JSON.parse(localStorage.getItem('baza.timer')); t.start -= ms; if (t.pauzaOd) t.pauzaOd -= ms; localStorage.setItem('baza.timer', JSON.stringify(t)); window.__bazaTest.tickTimera(); }, ms);
  const ilePow = () => pg.evaluate(() => window.__powiad.length);
  let p0 = await ilePow();
  await przesun(25.5 * 60e3); pk = await pasek();
  sprawdz('timer: przerwa', pk[2] === 'Przerwa' && (await ilePow()) === p0 + 1 && (await pg.evaluate(() => window.__powiad.at(-1))).includes('Przerwa'), [pk, await pg.evaluate(() => window.__powiad)]);
  await pg.click('#t-pauza'); await przesun(3 * 60e3); await pg.click('#t-pauza'); await pg.evaluate(() => window.__bazaTest.tickTimera());
  pk = await pasek();
  sprawdz('timer: pauza nie zjada czasu', pk[2] === 'Przerwa' && /^0[34]:\d\d$/.test(pk[3]), pk);
  await pg.reload(); await pg.waitForSelector('#umysly .um'); await pg.click('#b-dzis'); await pg.waitForSelector('#d-lista li'); await pg.waitForTimeout(300);
  pk = await pasek();
  sprawdz('timer: przetrwa przeładowanie', !pk[0] && pk[1] === 'Kurs' && pk[2] === 'Przerwa', pk);
  await przesun(40 * 60e3); await pg.waitForSelector('#panel:not([hidden])');
  sprawdz('timer: koniec pyta', (await pg.textContent('#p-tyt')) === 'Odhaczyć zadanie?', await pg.textContent('#p-tyt'));
  await pg.click('#p-stopka button:last-child'); await pg.waitForTimeout(300);
  sprawdz('timer: Tak odhacza', fs.readFileSync(plikDnia, 'utf8').includes('- [x] 🟡 Kurs #nauka') && (await pasek())[0], fs.readFileSync(plikDnia, 'utf8'));
  await pg.click('#d-lista li:nth-child(2) .start'); await pg.waitForTimeout(300);
  p0 = await ilePow(); await przesun(30 * 60e3);
  sprawdz('timer: skok = jedno powiadomienie', (await ilePow()) === p0 + 1 && (await pasek())[2] === 'Praca 2 z 3', [await ilePow(), p0, await pasek()]);
  const tt = await pg.evaluate(() => window.__tray?.title);
  sprawdz('timer: czas w pasku menu', /^\d\d:\d\d$/.test(tt || ''), tt);
  await pg.click('#t-stop'); await pg.waitForTimeout(200);
  sprawdz('timer: stop', (await pasek())[0] && !(await pg.evaluate(() => localStorage.getItem('baza.timer'))));
  await pg.click('#d-next'); await pg.waitForTimeout(200);
  sprawdz('Dziś: jutro bez planu', (await pg.textContent('#d-tyt')) === 'Jutro' && (await pg.textContent('#d-info')) === 'Brak planu na ten dzień.', await pg.textContent('#d-info'));
  // Statystyki: czysta funkcja.
  const S1 = await pg.evaluate(() => {
    const t = window.__bazaTest, z = (...l) => l.map(t.parsujZadanie);
    const dni = {'2026-12-23': z('- [x] 🔴 A #praca [[projekty/a]]', '- [x] 🔴 G #praca', '- [x] 🔴 H #nauka', '- [ ] 🔴 nie #praca'),
      '2026-12-22': z('- [x] 🔴 B #fundacja', '- [x] 🔴 B2 #fundacja', '- [x] 🔴 B3 #fundacja', '- [x] 🟢 C #fundacja'),
      '2026-12-21': z('- [x] 🔴 D #nauka'), '2026-12-15': z('- [x] 🟡 E #praca [[projekty/a]]', '- [x] 🟢 F', '- [x] 🔴 X', '- [x] 🔴 Y')};
    return t.statystyki(dni, [{slug: 'a', tytul: 'Projekt A', obszar: 'praca', status: 'aktywny'}], '2026-12-23');
  });
  const ost = d => S1.ostatnie30.find(x => x.data === d);
  sprawdz('stat: ostatnie 30 dni', S1.ostatnie30.length === 30 && S1.ostatnie30.at(-1).data === '2026-12-23' && ost('2026-12-21').stan === 'czesciowo' && ost('2026-12-20').stan === 'brak' && ost('2026-12-22').stan === 'zaliczone', S1.ostatnie30.slice(-4));
  sprawdz('stat: seria', S1.seria === 2 && S1.najdluzszaSeria === 2, [S1.seria, S1.najdluzszaSeria]);
  sprawdz('stat: tygodnie od poniedziałku', S1.tygodnie.length === 12 && S1.tygodnie.at(-1).poniedzialek === '2026-12-21' && S1.tygodnie.at(-1).trzecie === 22 && S1.tygodnie.at(-2).trzecie === 9 && Math.abs(S1.tygodnie.at(-1).sredniaDzienna - 22 / 3) < 1e-9, S1.tygodnie.slice(-2));
  sprawdz('stat: obszary w okresach', S1.obszary.tydzien.praca.trzecie === 6 && S1.obszary.tydzien.fundacja.trzecie === 10 && S1.obszary.tydzien.nauka.trzecie === 6 && S1.obszary.miesiac.praca.trzecie === 8 && S1.obszary.wszystko.bez.trzecie === 7 && S1.obszary.miesiac.praca.projekty.a === 5, S1.obszary);
  sprawdz('stat: projekty', S1.projekty.length === 1 && S1.projekty[0].trzecie === 5 && S1.projekty[0].ostatnio === '2026-12-23' && S1.projekty[0].tytul === 'Projekt A', S1.projekty);
  // Statystyki: widok.
  const dniTemu = n => { const d = new Date(); d.setDate(d.getDate() - n); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
  fs.writeFileSync(path.join(kat, `asystenci/planista/dni/${dniTemu(8)}.md`), `# ${dniTemu(8)}\n\n## Zadania\n- [x] 🔴 Stary #fundacja [[projekty/aplikacja-baza]]\n`);
  fs.writeFileSync(path.join(kat, `asystenci/planista/dni/${dniTemu(2)}.md`), `# ${dniTemu(2)}\n\n## Zadania\n- [x] 🟢 Mały #nauka\n`);
  await pg.click('#b-stat'); await pg.waitForSelector('#s-dni .kw');
  sprawdz('stat: widok', !(await pg.isVisible('#m-dzis')) && (await pg.$$('#s-dni .kw')).length === 30 && (await pg.$$('#s-tyg .tydz')).length === 12 && /\d/.test(await pg.textContent('#s-seria')), await pg.textContent('#m-stat'));
  const fund = () => pg.$eval('#s-obszary [data-obszar="fundacja"]', e => +e.dataset.trzecie).catch(() => 0);
  await pg.click('#s-okres [data-okres="tydzien"]'); const fT = await fund();
  await pg.click('#s-okres [data-okres="wszystko"]'); const fW = await fund();
  if (process.argv[4]) await pg.screenshot({path: process.argv[4]});
  sprawdz('stat: przełącznik okresu', fW - fT >= 3 && (await pg.textContent('#s-obszary')).includes('fundacja'), [fT, fW, await pg.textContent('#s-obszary')]);
  const pr = await pg.textContent('#s-proj');
  sprawdz('stat: lista projektów', pr.includes('Aplikacja BAZA') && pr.includes('1'), pr);
  await pg.click('#b-dzis');
  sprawdz('stat: powrót do Dziś', (await pg.isVisible('#m-dzis')) && !(await pg.isVisible('#m-stat')));
  await pg.click('.um[data-id="planista"]');
  sprawdz('powrót do czatu', !(await pg.isVisible('#m-dzis')) && (await pg.textContent('#h-nazwa')) === 'Planista');

  await pg.click('#b-diag');
  await pg.waitForFunction(() => /Wszystko|Część/.test(document.querySelector('#p-opis').textContent), null, {timeout: 30000});
  const testy = await pg.$$eval('.test', l => l.map(x => x.querySelector('.ik').textContent + ' ' + x.children[1].textContent));
  sprawdz('diagnostyka', testy.slice(0, 7).every(t => t.startsWith('✓')), testy);
  await b.close();
  fs.rmSync(tmp, {recursive: true, force: true});
  console.log(fail ? `\n${fail} błędów` : '\nWszystko OK');
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
