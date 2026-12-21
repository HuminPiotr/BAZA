# Jednostki pracy, timer i projekty — plan wdrożenia

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Zadania z wagą (🔴🟡🟢), obszarem i projektem, licznik minimum 3 jednostek, timer pomodoro i widok „Statystyki” w aplikacji BAZA, plus skrypt liczący jednostki dla Planisty.

**Architecture:** Jedno źródło prawdy: linie zadań w `asystenci/planista/dni/RRRR-MM-DD.md` i notatki `asystenci/planista/projekty/<slug>.md`. Aplikacja (`aplikacja/index.html`, jeden plik jak dotąd) parsuje je i liczy statystyki w przeglądarce; `narzedzia/jednostki.py` liczy to samo dla Planisty w Claude Code.

**Tech Stack:** HTML + JS bez bibliotek (artefakt Claude, capability `desktop`), Python 3 (stdlib), Playwright do testu aplikacji, `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-21-jednostki-design.md`

## Global Constraints

- Wagi w trzecich częściach jednostki: 🔴 = 3, 🟡 = 2, 🟢 = 1, brak koloru = 0. Minimum dnia = 9 trzecich (3 jednostki).
- Kolor = pierwszy znak tekstu po `- [ ] ` / `- [x] `; obszar = pierwszy tag z `#praca`, `#fundacja`, `#nauka`; projekt = pierwszy `[[projekty/<slug>]]`.
- Zadanie z projektem dostaje obszar projektu, gdy nie ma własnego tagu.
- Liczą się tylko zadania odhaczone (`[x]`/`[X]`) w sekcji `## Zadania`.
- Wyświetlanie jednostek: całość + ułamek `⅓`/`⅔` (np. `2⅓`, `0`, `⅔`, `3`).
- Rytm timera (minuty): 🔴 `[25,5,25,5,25]`, 🟡 `[25,5,25]`, 🟢 `[25]`; fazy nieparzyste (1., 3., 5.) to praca.
- Tydzień = poniedziałek–niedziela; daty lokalne (Europe/Warsaw na Macu właściciela), nigdy `toISOString` do dat.
- Nic z timera nie trafia do plików. Statystyki nie mają własnej bazy.
- Projekt: frontmatter `obszar:` (praca|fundacja|nauka) i `status:` (aktywny|zakończony), tytuł z `# `.

## Review Focus

1. Linia z tagiem obszaru i projektem w innej kolejności niż kanoniczna (`- [ ] Maile #praca 🟢`) — kolor tylko na początku, więc to zadanie bez koloru z obszarem praca; zapis z aplikacji normalizuje do kanonicznej kolejności dopiero po edycji tej linii.
2. Zadanie z nieznanym tagiem (`#zdrowie`) — tag zostaje w tekście, obszar pusty („bez obszaru”), nic się nie gubi.
3. Link do projektu, którego pliku nie ma — liczy się do projektu o tym slugu, obszar z tagu albo „bez obszaru”; brak błędu.
4. Odhaczenie, które przekracza próg, a potem cofnięcie — stan „Minimum zrobione” znika; powiadomienie tylko raz na dzień.
5. Uśpione okno w trakcie timera — po powrocie faza i odliczanie wynikają z czasu startu, a przegapione zmiany faz nie wyskakują kilka razy.

---

### Task 1: Skrypt `narzedzia/jednostki.py`

**Files:**
- Create: `narzedzia/jednostki.py`
- Test: `testy/test_jednostki.py`

**Interfaces:**
- Produces: `parsuj_zadanie(linia: str) -> dict | None` → `{"zrobione": bool, "kolor": "🔴"|"🟡"|"🟢"|None, "trzecie": int, "obszar": str|None, "projekt": str|None, "tekst": str}` (`tekst` bez koloru, tagu obszaru i linku projektu, ze ściśniętymi spacjami); `zadania_dnia(tekst: str) -> list[dict]`; `podsumuj(korzen: Path, od: str|None, do: str|None) -> dict` → `{"dni": {data: trzecie}, "obszary": {obszar|"bez obszaru": trzecie}, "projekty": {slug: trzecie}}`; `format_jednostek(trzecie: int) -> str`.
- CLI: `python3 narzedzia/jednostki.py [od] [do]` wypisuje trzy sekcje: „Dni”, „Obszary”, „Projekty” z jednostkami w formacie `format_jednostek`, oraz linię `Minimum (3): X z Y dni`.

- [ ] **Step 1: Write the failing tests** — `test_parsuj_pelna_linia` (`- [x] 🔴 Oferta #fundacja [[projekty/warsztaty-ai]]` → zrobione, `trzecie == 3`, obszar fundacja, projekt warsztaty-ai, tekst `Oferta`); `test_bez_koloru_i_obce_tagi` (`- [ ] Zakupy #zdrowie` → trzecie 0, obszar None, tekst `Zakupy #zdrowie`); `test_kolor_tylko_na_poczatku` (`- [x] Maile #praca 🟢` → kolor None, obszar praca); `test_obszar_z_projektu` (plik `projekty/x.md` z `obszar: nauka`, zadanie `- [x] 🟡 Kurs [[projekty/x]]` → w `podsumuj` obszary `{"nauka": 2}`); `test_liczy_tylko_odhaczone_w_sekcji_zadania`; `test_format` (`0→"0"`, `1→"⅓"`, `2→"⅔"`, `7→"2⅓"`, `9→"3"`); `test_zakres_dat` (`podsumuj(korzen, "2026-12-21", "2026-12-21")` pomija inne dni).
- [ ] **Step 2:** `python3 -m unittest testy.test_jednostki -v` → FAIL (brak modułu).
- [ ] **Step 3:** Implement in `narzedzia/jednostki.py`; reuse the `## Zadania` section rule from `narzedzia/plan_dnia.py` (import `parsuj_dzien` is not enough, it drops metadata — parse lines with the same section logic). Projects read from `asystenci/planista/projekty/*.md`.
- [ ] **Step 4:** `python3 -m unittest discover testy -v` → wszystkie PASS.
- [ ] **Step 5:** Commit `planista: skrypt jednostek pracy`.

### Task 2: Zadania z wagą, obszarem i projektem w widoku „Dziś”

**Files:**
- Modify: `aplikacja/index.html`
- Test: `aplikacja/test_aplikacja.js`

**Interfaces:**
- Consumes: reguły z Global Constraints (te same co Task 1).
- Produces (w `aplikacja/index.html`, dostępne dla testów jako `window.__bazaTest`): `parsujZadanie(linia) -> {zrobione, kolor, trzecie, obszar, projekt, tekst} | null`; `liniaZadania(z) -> string` w kanonicznej kolejności `- [x] 🔴 tekst #obszar [[projekty/slug]]`; `formatJednostek(trzecie) -> string`; `czytajProjekty() -> Promise<Array<{slug, tytul, obszar, status}>>`; `nowyProjekt(tytul, obszar) -> Promise<string slug>` (slug: małe litery, bez polskich znaków, spacje → `-`, zapis `asystenci/planista/projekty/<slug>.md`). `edytujDzien` pracuje na obiektach z `parsujZadanie` i zapisuje przez `liniaZadania`.

- [ ] **Step 1: Write the failing tests** — w `test_aplikacja.js`: `__bazaTest` daje te same wyniki co przypadki z Task 1 Step 1 (parsowanie i format); plik dnia z `- [x] 🔴 A #fundacja`, `- [x] 🟢 B #nauka`, `- [ ] 🟡 C #praca`, `- [ ] Zakupy` → licznik `1⅓ / 3`, znaczniki koloru i obszaru widoczne, tekst bez emoji i tagów; klik w kropkę zadania C zmienia 🟡→🔴 i plik zawiera `- [ ] 🔴 C #praca`; klik w obszar C → `#fundacja`; odhaczenie C → licznik `2⅓ / 3`; dodanie przez formularz z 🔴, obszar nauka, „Nowy projekt…” o nazwie „Aplikacja BAZA” z obszarem nauka → plik projektu `projekty/aplikacja-baza.md` z `obszar: nauka` i `status: aktywny`, linia `- [ ] 🔴 D #nauka [[projekty/aplikacja-baza]]`; odhaczenie D → `3⅓ / 3`, `#m-dzis` ma klasę `minimum`, tekst „Minimum zrobione”, tytuł paska menu kończy się `✓`; cofnięcie D usuwa klasę.
- [ ] **Step 2:** `node aplikacja/test_aplikacja.js` → nowe sprawdzenia FAIL.
- [ ] **Step 3:** Implement: kropka koloru (przycisk, cykl brak→🟢→🟡→🔴→brak), znacznik obszaru (cykl brak→praca→fundacja→nauka→brak), znacznik projektu (menu: aktywne projekty, „Bez projektu”, „Nowy projekt…” z polami nazwa + obszar w panelu), formularz dodawania z wyborem koloru, obszaru i projektu; licznik w nagłówku, lewym pasku i pasku menu (`2⅓/3`, po minimum `3⅓/3 ✓`); przy pierwszym przekroczeniu progu w danym dniu powiadomienie „Minimum zrobione” (`desktop.notification.show`, uprawnienie `notifications` w manifeście; flaga dnia w `localStorage` `baza.minimum.<data>`).
- [ ] **Step 4:** `node aplikacja/test_aplikacja.js` → `Wszystko OK`.
- [ ] **Step 5:** Commit `baza: waga, obszar i projekt zadań w widoku Dziś`.

### Task 3: Timer pomodoro

**Files:**
- Modify: `aplikacja/index.html`
- Test: `aplikacja/test_aplikacja.js`

**Interfaces:**
- Consumes: `parsujZadanie`, `edytujDzien(d, f)`.
- Produces: `fazaTimera(kolor, start: number, teraz: number, pauzy: number) -> {faza: number (0-based), praca: boolean, zostalo: number (ms), koniec: boolean}`; stan w `localStorage` `baza.timer` = `{data, tekst, kolor, start, pauzaOd|null, pauzy}` (zadanie wskazane po dacie i tekście).

- [ ] **Step 1: Write the failing tests** — `fazaTimera('🔴', 0, 26*60e3, 0)` → faza 1, praca false, zostało 4 min; `('🔴', 0, 85*60e3, 0)` → koniec; `('🟢', 0, 10*60e3, 0)` → faza 0, zostało 15 min; w UI z `page.clock`: start ▶ przy zadaniu 🟡 pokazuje pasek „Praca 1 z 2” i `25:00`; po 25 min „Przerwa” i jedno powiadomienie; Pauza na 3 min wydłuża koniec o 3 min; po 55 min panel „Odhaczyć zadanie?”, „Tak” odhacza zadanie w pliku; przeładowanie strony w trakcie zachowuje timer; skok zegara o 30 min przy zadaniu 🔴 daje jedno powiadomienie (stan bieżący), nie kilka.
- [ ] **Step 2:** `node aplikacja/test_aplikacja.js` → FAIL.
- [ ] **Step 3:** Implement: ▶ tylko przy niezrobionych zadaniach z kolorem; jeden timer naraz (start innego pyta „Zastąpić?”); pasek timera nad listą (zadanie, faza „Praca N z M”/„Przerwa”, `mm:ss`, Pauza/Wznów, Stop); tick co 1 s liczony z `fazaTimera`; przy zmianie fazy dźwięk (Web Audio, 2 krótkie tony) i powiadomienie „Przerwa 5 min” / „Wracamy do pracy: <zadanie>” / „Koniec: <zadanie>”; tytuł paska menu w trakcie = `mm:ss`.
- [ ] **Step 4:** `node aplikacja/test_aplikacja.js` → `Wszystko OK`.
- [ ] **Step 5:** Commit `baza: timer pomodoro przy zadaniach`.

### Task 4: Widok „Statystyki”

**Files:**
- Modify: `aplikacja/index.html`
- Test: `aplikacja/test_aplikacja.js`

**Interfaces:**
- Consumes: `parsujZadanie`, `czytajProjekty`, `formatJednostek`.
- Produces: `statystyki(dni: Record<data, zadania[]>, projekty, dzisData) -> {ostatnie30: Array<{data, trzecie, stan: 'zaliczone'|'czesciowo'|'brak'}>, seria: number, najdluzszaSeria: number, tygodnie: Array<{poniedzialek, trzecie, sredniaDzienna}>, obszary: {okres -> {obszar -> {trzecie, projekty: {slug -> trzecie}}}}, projekty: Array<{slug, tytul, obszar, status, trzecie, ostatnio}>}`; okresy: `tydzien`, `miesiac`, `wszystko`.

- [ ] **Step 1: Write the failing tests** — dane z 4 dni (dziś 9 trzecich, wczoraj 10, przedwczoraj 3, 8 dni temu 9) → `seria === 2` (dziś i wczoraj), `najdluzszaSeria === 2`, stan przedwczoraj `czesciowo`, dzień bez pliku `brak`; suma tygodnia bieżącego zgodna z poniedziałkową granicą; w UI klik „Statystyki” pokazuje 30 kwadratów, liczbę serii, 12 słupków tygodni, obszary z jednostkami w formacie `formatJednostek` i przełącznik okresu zmieniający liczby; lista projektów z sumą.
- [ ] **Step 2:** `node aplikacja/test_aplikacja.js` → FAIL.
- [ ] **Step 3:** Implement: pozycja „Statystyki” w lewym pasku pod „Dziś”; czyta wszystkie `dni/*.md`; słupki jako wiersze HTML z szerokością w %; kolory obszarów stałe (praca `#8fc8ff`, fundacja `#ffc46b`, nauka `#8fe3b0`, bez obszaru `#7d6a8d`); dane odświeżane przy wejściu w widok.
- [ ] **Step 4:** `node aplikacja/test_aplikacja.js` → `Wszystko OK`.
- [ ] **Step 5:** Commit `baza: widok Statystyki`.

### Task 5: Planista, dokumentacja, artefakt

**Files:**
- Modify: `.claude/skills/planista/SKILL.md`, `asystenci/planista/INDEX.md`, `README.md`, `docs/superpowers/specs/2026-12-21-jednostki-design.md`
- Create: `asystenci/planista/projekty/.gitkeep`

- [ ] **Step 1:** SKILL.md: sekcja „Wagi, obszary, projekty” (format linii, tabela kolorów, minimum 3 jednostki = suma wag zaplanowanych zadań, pytaj o kolor i obszar, projekty w `projekty/` z frontmatterem), przegląd tygodnia z `python3 narzedzia/jednostki.py <pon> <nd>`. INDEX.md: linia wzorca `projekty/<slug>.md`. README: opis kolorów, timera i Statystyk. Spec: status „zaakceptowany (2026-12-21)”.
- [ ] **Step 2:** `python3 narzedzia/sprawdz_baze.py` → `BAZA OK`; `python3 -m unittest discover testy` → OK; `node aplikacja/test_aplikacja.js` → `Wszystko OK`.
- [ ] **Step 3:** Wgranie `aplikacja/index.html` do artefaktu `b6c1ff46-2194-4c9d-95e5-d2c77d0b389d`.
- [ ] **Step 4:** Commit i push na `main` wg `CLAUDE.md` sekcja 4.
