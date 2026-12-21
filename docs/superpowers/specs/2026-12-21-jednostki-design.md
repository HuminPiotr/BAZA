# Jednostki pracy, timer i projekty — projekt

_Data: 2026-12-21 · Status: zaakceptowany (2026-12-21)_

## Po co

Właściciel mierzy dzień pracy w jednostkach (1 jednostka = 1,5 h pracy w skupieniu, `asystenci/planista/cele.md`).
Chce, żeby każde zadanie w planie dnia miało wagę, żeby minimum 3 jednostek dziennie było widać w aplikacji,
a dane zbierały się same i odpowiadały na trzy pytania:

1. Czy robię minimum?
2. Czy idę do przodu?
3. Na co idzie mój czas (praca, fundacja, nauka i konkretne projekty)?

Do tego chce przy każdym zadaniu włączać timer w rytmie pomodoro, zależnym od wagi zadania.

## Cele, nie-cele, anty-cele

**Cele**
- Każde zadanie ma kolor (wagę) i obszar; projekt jest opcjonalny.
- Widok „Dziś” liczy jednostki i wyraźnie pokazuje zaliczone minimum.
- Timer pomodoro przy zadaniu.
- Widok „Statystyki” odpowiada na trzy pytania z „Po co”.

**Nie-cele**
- Mierzenie faktycznie przepracowanych minut (liczy się waga odhaczonego zadania; decyzja właściciela: droga A).
- Kilka timerów naraz, timer na telefonie.
- Edycja projektów poza nazwą, obszarem i statusem.

**Anty-cele**
- Dane poza Markdownem (osobna baza): statystyki muszą wynikać z plików, które widać w Obsidianie.
- Plik dnia, którego nie da się czytać i edytować ręcznie.
- Aplikacja, która nagabuje (powiadomienia tylko przy zmianie fazy timera i raz przy zaliczeniu minimum).

## Podejścia

| | Podejście | Plusy | Minusy |
|---|---|---|---|
| **A (wybrane)** | Kolor, obszar i projekt w linii zadania w `dni/RRRR-MM-DD.md`; projekty jako notatki; statystyki liczone z plików | Jedno źródło prawdy, Planista pisze to tekstem, Obsidian i git | Liczy wagę zadania, nie przesiedziane minuty |
| B | Jak A plus dziennik ukończonych bloków timera | Dokładny czas pracy | Dwa źródła mogą się rozjechać; zadania bez timera wypadają |
| C | Baza danych artefaktu | Prosto w kodzie | Dane poza Markdownem i Obsidianem (anty-cel) |

Właściciel wybrał **A** (2026-12-21).

## Projekt

### Waga, obszar i projekt w linii zadania

```
## Zadania
- [x] 🔴 Oferta warsztatów dla szkoły #fundacja [[projekty/warsztaty-ai]]
- [ ] 🟡 Kurs Pythona, rozdział 3 #nauka
- [ ] 🟢 Maile #praca
- [ ] Zakupy
```

- Kolor to pierwszy znak po checkboksie: 🔴 = 1 jednostka (90 min), 🟡 = 2/3 (60 min), 🟢 = 1/3 (25 min).
  Brak koloru = zadanie bez wagi (0 jednostek, np. zakupy).
- Obszar to jeden tag: `#praca`, `#fundacja` albo `#nauka`. Inne tagi są zwykłym tekstem.
- Projekt to link `[[projekty/<slug>]]`. Obszar zadania z projektem = obszar projektu (aplikacja dopisuje oba,
  żeby linia była czytelna sama w sobie).
- W widoku aplikacja pokazuje sam tekst zadania, a kolor, obszar i projekt jako znaczniki.
- Liczenie wewnętrznie w trzecich częściach jednostki (🔴 3, 🟡 2, 🟢 1), wyświetlanie jak „2⅓ / 3”.
- Stare linie `- [ ] tekst` dalej działają (zadanie bez wagi i obszaru). `narzedzia/plan_dnia.py` traktuje znaczniki
  jako część tekstu, więc nie trzeba go zmieniać.

### Projekty

Plik `asystenci/planista/projekty/<slug>.md`:

```
---
obszar: fundacja
status: aktywny
---
# Warsztaty AI dla szkół

Krótki opis celu projektu.
```

Projekt zakłada Planista w rozmowie albo właściciel w aplikacji („Nowy projekt”: nazwa + obszar). `status: zakończony`
chowa projekt z listy wyboru, ale zostaje w statystykach. Linia w `INDEX.md` Planisty: wzorzec folderu `projekty/`.

### Widok „Dziś”

```
‹ ›  Dziś · poniedziałek, 21 grudnia                 2⅓ / 3 jednostki
─────────────────────────────────────────────────────────────────────
 ▶  ☑ 🔴 Oferta warsztatów dla szkoły   fundacja · Warsztaty AI      ×
 ▶  ☐ 🟡 Kurs Pythona, rozdział 3       nauka                        ×
    ☐    Zakupy                                                       ×
[🟢▾] [obszar ▾] [projekt ▾] [ Dodaj zadanie…            ] [Dodaj]
```

- Klik w kropkę koloru zmienia wagę po kolei: brak → 🟢 → 🟡 → 🔴 → brak. Klik w obszar zmienia go po kolei.
  Projekt wybiera się z małego menu (aktywne projekty + „Nowy projekt…” + „Bez projektu”).
- Licznik jednostek w nagłówku. Po osiągnięciu 3 jednostek: nagłówek w kolorze akcentu, napis „Minimum zrobione”,
  licznik w lewym pasku i w pasku menu z ✓, jedno powiadomienie „Minimum zrobione”. Cofnięcie odhaczenia cofa ten stan.

### Timer

- Przycisk ▶ przy niezrobionym zadaniu z kolorem. Naraz działa jeden timer.
- Rytm: 🔴 25 praca · 5 przerwa · 25 · 5 · 25 (85 min); 🟡 25 · 5 · 25 (55 min); 🟢 25.
- Pasek timera na górze widoku „Dziś”: zadanie, faza („Praca 2 z 3”, „Przerwa”), odliczanie mm:ss, Pauza, Stop.
  W pasku menu tytuł pokazuje odliczanie zamiast licznika.
- Zmiana fazy: krótki dźwięk i powiadomienie systemowe („Przerwa 5 min”, „Wracamy do pracy”).
- Po ostatnim bloku okno „Odhaczyć zadanie?” (Tak / Jeszcze nie).
- Czas liczony z momentu startu (odporny na uśpienie okna); stan timera zapamiętany lokalnie, więc ponowne
  otwarcie aplikacji go nie gubi.
- Timer nie zapisuje niczego do plików (droga A).

### Widok „Statystyki”

Nowa pozycja w lewym pasku pod „Dziś”. Dane z wszystkich plików `dni/` (po `git pull`).

1. **Minimum:** pasek ostatnich 30 dni (kwadrat na dzień: zaliczone ≥ 3, częściowo, brak planu), obecna seria
   zaliczonych dni z rzędu i najdłuższa seria.
2. **Postęp:** jednostki na tydzień (poniedziałek–niedziela), słupki z ostatnich 12 tygodni, bieżący tydzień
   wyróżniony, średnia dzienna w tygodniu.
3. **Na co idzie czas:** przełącznik okresu (ten tydzień / ten miesiąc / wszystko). Jednostki na obszar (praca,
   fundacja, nauka, bez obszaru) jako słupki z liczbą; pod każdym obszarem jego projekty z jednostkami.
4. **Projekty:** lista projektów z sumą jednostek, datą ostatniej pracy i statusem.

### Planista

- `SKILL.md`: przy układaniu planu każde zadanie robocze dostaje kolor i obszar (pyta, jeśli nie wie), opcjonalnie
  projekt; pilnuje minimum 3 jednostek (suma wag zaplanowanych zadań ≥ 3); format linii jak wyżej.
- Przegląd tygodnia korzysta z `python3 narzedzia/jednostki.py [od] [do]` — skrypt wypisuje jednostki na dzień,
  na obszar i na projekt (te same reguły co aplikacja), żeby Planista w Claude Code liczył tak samo.
- `cele.md` zostaje bez zmian (minimum 3 jednostki zapisane w nim pośrednio; dopisanie wymaga zgody właściciela).

## Decyzje właściciela

- Kolory i wagi: 🔴 1, 🟡 2/3, 🟢 1/3; minimum 3 jednostki dziennie.
- Obszary: praca, fundacja, nauka. Projekt opcjonalny, należy do obszaru.
- Rytm timera jak wyżej.
- Droga A.

## Zostaje wykonawcy (decyzje Claude, do sprawdzenia przez właściciela)

- Emoji kolorów i tagi `#obszar` jako format w pliku.
- Jednostki liczą się z odhaczonych zadań, także robionych bez timera.
- Po timerze pytanie „Odhaczyć?”, bez automatycznego odhaczania.
- Zakres statystyk (30 dni, 12 tygodni) i wygląd wykresów.
- Skrypt `narzedzia/jednostki.py` dla Planisty.
