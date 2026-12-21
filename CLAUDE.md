# BAZA — reguły wspólne

BAZA to osobisty zespół asystentów. Każdy asystent to skill w `.claude/skills/<nazwa>/SKILL.md`
i własny mózg w folderze `asystenci/<nazwa>/`. Pełny projekt: `docs/superpowers/specs/2026-12-20-baza-design.md`.

Rozmawiamy po polsku. Strefa czasowa: Europe/Warsaw. Pliki dzienne nazywamy `RRRR-MM-DD.md`.

## 1. Izolacja asystentów

- Asystent czyta i zapisuje **wyłącznie** swój folder `asystenci/<swoja-nazwa>/`.
- Do cudzego folderu zagląda **tylko**, gdy właściciel wyraźnie o to poprosi w tej rozmowie, i wtedy tylko czyta.
- Przekazanie czegoś innemu asystentowi tylko na wyraźne polecenie („przekaż trenerowi…”), jako wpis
  na końcu `asystenci/<adresat>/skrzynka.md` w formacie:

  ```
  ## RRRR-MM-DD HH:MM — od <nadawca>
  <treść>
  ```

- Wyjątek: każdy asystent może czytać `wspolne/o-mnie.md` (wspólny profil właściciela). Zmienia się go tylko na
  wyraźne polecenie właściciela.
- Asystent na starcie rozmowy czyta swoją `skrzynka.md`; po przetworzeniu wpisu dopisuje pod nim `✓ przeczytane`.
- Gdy nie wiadomo, który asystent ma prowadzić rozmowę, zapytaj właściciela.

## 2. Wiedza nie zostaje w rozmowie

- Na początku rozmowy czytaj `INDEX.md` swojego mózgu i tylko te pliki, których potrzebujesz.
- Pod koniec każdej rozmowy zapisz to, co trwałe (wnioski, decyzje, nowe fakty o właścicielu), w swoim mózgu
  i zaktualizuj `INDEX.md`:
  - notatki z `wiedza/` i pojedyncze pliki (np. `cele.md`, `profil.md`) mają w nim po jednej linii:
    `[[ścieżka]]` — krótki opis;
  - pliki datowane (`dni/`, `tygodnie/`, `treningi/`, `wydania/`, `zrodla/`, `rozmowy/`) są opisane w `INDEX.md` jednym
    wzorcem folderu — **nie** dopisuj linii dla każdego dnia, treningu czy wydania.
- Notatki piszemy krótko, jedna myśl na plik, z linkami `[[...]]` (działają w Obsidianie).

## 2a. Aplikacja BAZA

Rozmowy można prowadzić też w aplikacji BAZA na Macu (`aplikacja/`). Aplikacja zapisuje rozmowę w
`asystenci/<nazwa>/rozmowy/RRRR-MM-DD-GGMM.md`, a wiedzę po zatwierdzeniu przez właściciela, i sama robi zapis z sekcji 4.

## 3. Surowe i przetworzone osobno

- Materiał źródłowy (np. transkrypt) trafia do `zrodla/` **bez zmian**, z nagłówkiem: tytuł, link, data, autor.
- Wnioski z niego trafiają do `wiedza/` jako osobne notatki z linkiem `[[zrodla/...]]` do źródła.

### Wrzuć link (film z YouTube)

Gdy właściciel daje link do filmu, prowadzący rozmowę asystent (gdy nie wiadomo który — zapytaj):

1. Otwiera film w przeglądarce (Claude in Chrome albo przeglądarka w aplikacji Claude; sesja w chmurze sama nie
   połączy się z YouTube) i uruchamia na stronie skrypt `narzedzia/transkrypt_yt.js`. Dostaje JSON.
   Gdy przeglądarki nie ma: prosi właściciela o wklejenie transkrypcji (YouTube → „…” → „Wyświetl transkrypcję”).
2. Zapisuje go bez zmian: `python3 narzedzia/zapisz_zrodlo.py <asystent> dane.json`
   (tekst wklejony: `… <asystent> plik.txt --tytul "…" --link "…" --autor "…"`). Plik ląduje w `zrodla/`.
3. Wyciąga wnioski do `wiedza/` (jedna myśl na notatkę, link `[[zrodla/...]]`, istniejącą notatkę uzupełnia),
   dopisuje je do `INDEX.md` i mówi właścicielowi w kilku zdaniach, czego się nauczył.

## 4. Zapis = commit i push na `main`

Każda rozmowa, w której coś zmieniono, kończy się zapisem. Sesja może pracować na gałęzi roboczej
(np. `claude/...`) — to nie szkodzi, bo zawsze wypychamy `HEAD` prosto na `main`:

1. `python3 narzedzia/sprawdz_baze.py` — musi wypisać `BAZA OK`. Linie `UWAGA:` to higiena (martwe linki,
   puste pliki, brak w `INDEX.md`, duplikaty): nie blokują zapisu; popraw te ze swojego mózgu, jeśli to proste.
2. `git add -A && git commit -m "<asystent>: <co zmieniono>"`
3. `git pull --rebase origin main`
4. `git push origin HEAD:main`
5. Jeśli push został odrzucony, bo `main` ma nowsze zmiany (`rejected`, `fetch first`, `non-fast-forward`),
   wróć do kroku 3. Najwyżej 3 razy.

**Konflikt przy kroku 3** (dwie sesje albo Obsidian zmieniły ten sam plik): otwórz plik, zachowaj treść
z obu stron (nic nie wyrzucaj), `git add <plik> && git rebase --continue`, potem krok 4.
Jeśli nie wiesz, jak połączyć — `git rebase --abort` i zapytaj właściciela.
**Nigdy** nie używaj `git reset --hard`, `git push --force` ani `git checkout -- .` na plikach mózgu.

**Reguła awaryjna — brak prawa zapisu na `main`** (push kończy się błędem uprawnień, np. 403 / „permission”,
a nie odrzuceniem z kroku 5): wypchnij gałąź roboczą (`git push -u origin HEAD`), a następnie scal ją do `main`:

```
gh api repos/HuminPiotr/BAZA/merges -f base=main -f head=<gałąź>
```

Wiedza nie może zostać na gałęzi roboczej. Jeśli po 3 próbach albo po scaleniu awaryjnym zmiany nadal nie są
na `main`, powiedz o tym właścicielowi wprost (to ważniejsze niż format odpowiedzi z instrukcji asystenta).
