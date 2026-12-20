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

- Asystent na starcie rozmowy czyta swoją `skrzynka.md`; po przetworzeniu wpisu dopisuje pod nim `✓ przeczytane`.
- Gdy nie wiadomo, który asystent ma prowadzić rozmowę, zapytaj właściciela.

## 2. Wiedza nie zostaje w rozmowie

- Na początku rozmowy czytaj `INDEX.md` swojego mózgu i tylko te pliki, których potrzebujesz.
- Pod koniec każdej rozmowy zapisz to, co trwałe (wnioski, decyzje, nowe fakty o właścicielu), w swoim mózgu
  i zaktualizuj `INDEX.md` (każdy plik mózgu ma w nim jedną linię: link `[[ścieżka]]` + krótki opis).
- Notatki piszemy krótko, jedna myśl na plik, z linkami `[[...]]` (działają w Obsidianie).

## 3. Surowe i przetworzone osobno

- Materiał źródłowy (np. transkrypt) trafia do `zrodla/` **bez zmian**, z nagłówkiem: tytuł, link, data, autor.
- Wnioski z niego trafiają do `wiedza/` jako osobne notatki z linkiem `[[zrodla/...]]` do źródła.

## 4. Zapis = commit i push na `main`

Każda rozmowa, w której coś zmieniono, kończy się zapisem:

1. `python3 narzedzia/sprawdz_baze.py` — musi wypisać `BAZA OK`.
2. `git pull --rebase origin main`
3. `git add -A && git commit -m "<asystent>: <co zmieniono>"`
4. `git push origin main` — przy odrzuceniu wróć do kroku 2, najwyżej 3 razy.

**Reguła awaryjna:** jeśli środowisko nie pozwala pushować na `main` i wymusza gałąź roboczą, wypchnij gałąź,
a następnie scal ją do `main`:

```
gh api repos/HuminPiotr/BAZA/merges -f base=main -f head=<gałąź>
```

Wiedza nie może zostać na gałęzi roboczej. Jeśli scalenie się nie uda, powiedz o tym właścicielowi wprost.
