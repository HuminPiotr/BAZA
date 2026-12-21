# BAZA

Osobisty zespół asystentów AI z trwałymi mózgami. Działa w ramach subskrypcji Claude.

## Jak porozmawiać z asystentem

**Mac:** aplikacja Claude → zakładka **Code** → nowa sesja na repozytorium **BAZA**.
**iPhone:** aplikacja Claude → **Code** → nowa sesja na repozytorium **BAZA**.

W sesji wpisz komendę asystenta albo po prostu zwróć się do niego:

| Asystent | Komenda | Kiedy |
|---|---|---|
| Planista | `/planista` albo „Planisto, …” | rano: plan dnia, przegląd tygodnia, cele |
| Trener judo | `/trener-judo` albo „Trenerze, …” | wieczorem: raport z treningu, strategia, transkrypty |
| Kurier | `/kurier` albo „Kurierze, …” | sam o 12:00; w rozmowie: zmiana dziedzin i stron, wydanie na żądanie |

Na koniec rozmowy asystent sam zapisuje to, czego się nauczył, i wysyła zmiany do repozytorium.
Asystenci nie zaglądają sobie nawzajem do mózgów, chyba że o to poprosisz
(„Planisto, sprawdź, co trener kazał mi ćwiczyć”, „przekaż to trenerowi”).

## Aplikacja BAZA na Macu

Czat z umysłami w osobnym oknie, w ramach subskrypcji Claude: https://claude.ai/artifact/PZvnWkyszdjoyETJoTPTyv

1. Otwórz link w aplikacji Claude na Macu i z menu artefaktu wybierz **Zainstaluj jako aplikację**.
2. W aplikacji BAZA kliknij **Połącz z dyskiem** i zezwól na pełny dostęp (pliki i git).
3. Jeśli folder `~/Desktop/BAZA v2` jest pusty: **Ustawienia → Pobierz BAZĘ z GitHuba**
   (Mac musi mieć dostęp do GitHuba, np. przez GitHub Desktop). Ten sam folder otwierasz w Obsidianie.
4. **Diagnostyka** sprawdza, czy wszystko działa; raport można skopiować i wkleić Claude.

Wybierasz umysł z listy albo piszesz `@trener-judo …`. Na koniec **Zapisz wiedzę**: umysł proponuje notatki,
Ty je zatwierdzasz, a aplikacja zapisuje je i wysyła na `main`. Rozmowy lądują w `asystenci/<nazwa>/rozmowy/`.

## Widżet „BAZA — dziś” na Macu

Widżet to artefakt Claude: https://claude.ai/artifact/TJqNpAeKK5w9rXfQSN8p2X
Otwórz go w aplikacji Claude na Macu i z jego menu wybierz instalację jako aplikacja (pasek menu).
Pokazuje zadania na dziś, które Planista zapisuje po porannej rozmowie. Gdy planu na dziś jeszcze nie ma,
pokazuje „Brak planu na dziś. Porozmawiaj z Planistą.” Strzałki ‹ › przełączają dni. W widżecie kliknij zadanie, żeby je odhaczyć,
`×`, żeby usunąć, a pole „Dodaj zadanie…” dodaje nowe. Planista zgrywa te zmiany do repozytorium przy kolejnej rozmowie.

## Przeglądanie mózgów w Obsidianie

Sklonuj repozytorium na Maca (np. GitHub Desktop) i w Obsidianie wybierz **Open folder as vault** → folder BAZA.
Mózgi są w `asystenci/`. Przed edycją w Obsidianie pobierz najnowsze zmiany, a po edycji je wyślij.

## Dodanie nowego asystenta

1. Skopiuj `asystenci/_szablon/` do `asystenci/<nazwa>/`.
2. Skopiuj `.claude/skills/_szablon/` do `.claude/skills/<nazwa>/` i w `SKILL.md` ustaw `name: <nazwa>`, opis i treść.
3. Uruchom `python3 narzedzia/sprawdz_baze.py` — ma wypisać `BAZA OK`.

Albo poproś o to Claude w sesji na repozytorium BAZA.

## Zapis

Asystenci zapisują wiedzę prosto na gałąź `main` (procedura w `CLAUDE.md`, sekcja 4).
Sprawdzone 2026-12-20: sesja Claude Code w chmurze może pushować na `main`.

## Dla twórców

- Reguły wspólne asystentów: `CLAUDE.md`.
- Testy: `python3 -m unittest discover testy -v` oraz test widżetu `node widzet/test_widzet.js` (Playwright).
- Źródło widżetu: `widzet/index.html` (kopia strony artefaktu; po zmianie trzeba ją ponownie wgrać do artefaktu).
- Walidator struktury: `python3 narzedzia/sprawdz_baze.py`.
- Aplikacja: źródło `aplikacja/index.html` (po zmianie wgraj ponownie do artefaktu `b6c1ff46-2194-4c9d-95e5-d2c77d0b389d`), test `node aplikacja/test_aplikacja.js`.
