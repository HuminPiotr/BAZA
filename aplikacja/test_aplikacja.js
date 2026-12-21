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
      case 'writeFile': fs.writeFileSync(p, a); return;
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
      os: {homedir: async () => homeDir}, app: {dock: {setIcon: async () => ({written: false})}},
      window: {setOptions: async () => ({applied: 'now'})}, install: {state: async () => 'installed'}
    };
    window.__wywolania = []; window.__narz = [];
    const S = async (input, o) => {
      window.__wywolania.push({input, opts: {...o, tools: o.tools?.map(t => t.name)}});
      if (o.modelTier === 'quick') return {text: 'działa'};
      const t = Object.fromEntries((o.tools || []).map(x => [x.name, x]));
      if (t.czytaj_notatke) {
        window.__narz.push(await t.lista_plikow.execute({sciezka: ''}));
        window.__narz.push(await t.czytaj_notatke.execute({sciezka: 'profil.md'}));
        window.__narz.push(await t.czytaj_notatke.execute({sciezka: '../planista/cele.md'}).then(() => 'PRZECIEK', e => 'zablokowane: ' + e.message));
        window.__narz.push(await t.szukaj_w_mozgu.execute({fraza: 'kumikata'}));
        window.__narz.push(await t.zapisz_plik.execute({sciezka: 'treningi/2026-12-21.md', tresc: '# Trening\n\n## Co robiliśmy\nKumikata', tryb: 'zastap'}));
        window.__narz.push(await t.zapisz_plik.execute({sciezka: '../planista/cele.md', tresc: 'x'}).then(() => 'PRZECIEK', e => 'zablokowane'));
        window.__narz.push(await t.zapisz_plik.execute({sciezka: 'skrzynka.md', tresc: 'x', tryb: 'zastap'}).then(() => 'PRZECIEK', e => 'zablokowane'));
      }
      o.onText?.({text: 'Pracuję…', delta: ''});
      return {text: '## Rada\n\n**Kumikata**: łap rękaw *wcześniej*.\n\n- punkt <img src=x onerror="window.__xss=1">\n- [[wiedza/kumikata]]\n\nKliknij „Zapisz wiedzę”.', truncated: false};
    };
    S.json = async (input, o) => {
      window.__wywolania.push({json: true, input});
      return {zmiany: [
        {typ: 'nowy', sciezka: 'wiedza/kumikata.md', tresc: '# Kumikata\n\nŁap rękaw wcześniej. [[profil]]', indeks: '- [[wiedza/kumikata]] — chwyt rękawa', powod: 'Nowa wskazówka.'},
        {typ: 'nowy', sciezka: '../planista/cele.md', tresc: 'x', indeks: '', powod: 'nie wolno'},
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
  const log = sh(`git --git-dir="${zdalne}" log -1 --name-only --format=%s main`);
  sprawdz('commit na main w zdalnym repo', log.startsWith('trener-judo: notatka o kumikata (aplikacja)') && log.includes('wiedza/kumikata.md') && !log.includes('planista'), log);
  await pg.click('#p-stopka button');

  // Dziś: plan z pliku Planisty, odhaczanie, dodawanie, usuwanie, push, pasek menu.
  const dzien = (() => { const d = new Date(), p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`; })();
  const plikDnia = path.join(kat, 'asystenci/planista/dni', dzien + '.md');
  fs.writeFileSync(plikDnia, `# ${dzien}\n\n## Zadania\n- [x] Sprzątanie\n- [ ] Vibe coding\n- [ ] Trening <b>judo</b>\n\n## Notatki\n- U rodziców.\n`);
  await pg.click('#b-dzis');
  await pg.waitForSelector('#d-lista li');
  const li = () => pg.$$eval('#d-lista li', l => l.map(x => x.className + ':' + x.querySelector('.tx').textContent));
  sprawdz('Dziś: wczytanie', JSON.stringify(await li()) === JSON.stringify(['z:Sprzątanie', ':Vibe coding', ':Trening <b>judo</b>']) && (await pg.textContent('#d-licznik')) === '1 / 3' && (await pg.textContent('#d-tyt')) === 'Dziś', await li());
  await pg.click('#d-lista li:nth-child(2) .t'); await pg.waitForTimeout(150);
  await pg.click('#d-lista li:nth-child(1) .x'); await pg.waitForTimeout(150);
  await pg.fill('#d-nowe', '  Spacer   z psem '); await pg.press('#d-nowe', 'Enter'); await pg.waitForTimeout(200);
  sprawdz('Dziś: zmiany w widoku', JSON.stringify(await li()) === JSON.stringify(['z:Vibe coding', ':Trening <b>judo</b>', ':Spacer z psem']), await li());
  const tekst = fs.readFileSync(plikDnia, 'utf8');
  sprawdz('Dziś: plik', tekst.includes('- [x] Vibe coding\n- [ ] Trening <b>judo</b>\n- [ ] Spacer z psem\n') && !tekst.includes('Sprzątanie') && tekst.includes('## Notatki\n- U rodziców.'), tekst);
  const tray = await pg.evaluate(() => window.__tray);
  sprawdz('Dziś: pasek menu', tray?.title === '1/3' && tray.menu[0].label === 'Vibe coding' && tray.menu[0].checked === true, tray && {title: tray.title, m: tray.menu.map(m => m.label)});
  await pg.waitForTimeout(6000);
  const log2 = sh(`git --git-dir="${zdalne}" log -1 --name-only --format=%s main`);
  sprawdz('Dziś: push', log2.startsWith(`planista: zadania dnia ${dzien} (aplikacja)`) && log2.includes(`dni/${dzien}.md`), log2);
  if (process.argv[3]) await pg.screenshot({path: process.argv[3]});
  await pg.click('#d-next'); await pg.waitForTimeout(200);
  sprawdz('Dziś: jutro bez planu', (await pg.textContent('#d-tyt')) === 'Jutro' && (await pg.textContent('#d-info')) === 'Brak planu na ten dzień.', await pg.textContent('#d-info'));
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
