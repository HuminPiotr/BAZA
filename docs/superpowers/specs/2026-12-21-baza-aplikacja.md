# BAZA jako aplikacja — decyzje

_Data: 2026-12-21 · Status: zaakceptowany przez właściciela (2026-12-21)_
Pełny plan: dokument „BAZA jako aplikacja — plan” (https://claude.ai/artifact/C37txYDpwHw2tYaMTsUxn6).

## Co się zmienia względem projektu z 2026-12-20

- Nie-cel „własna aplikacja z czatem” zostaje zniesiony. Aplikacja to artefakt Claude zainstalowany na Macu
  jako osobna aplikacja: myśli Claude'em z subskrypcji (capability `sample`), czyta i zapisuje Markdown na dysku
  i robi git (capability `desktop`, pełny dostęp). Bez płatnego API.
- Źródłem prawdy zostaje repozytorium GitHub. Aplikacja pracuje na jego klonie (domyślnie `~/Desktop/BAZA v2`),
  robi `pull` na starcie i zapis wg `CLAUDE.md` sekcja 4 po „Zapisz wiedzę”.
- Wspólny profil `wspolne/o-mnie.md` czytają wszystkie umysły (tylko do odczytu).
- Rozmowy z aplikacji trafiają do `asystenci/<nazwa>/rozmowy/RRRR-MM-DD-GGMM.md`.
- Umysły z Hi Alice (Mentor Logiki, Fizjoterapeuta, sensei-goku) przenosimy w etapie 2.

## Etapy

0. Próba techniczna: diagnostyka w aplikacji (dysk, git, GitHub, walidator, Claude, Claude Code).
1. Czat z umysłem: lista umysłów, `@nazwa`, narzędzia do czytania mózgu, zapis rozmowy, „Zapisz wiedzę” z zatwierdzaniem, push.
2. Umysły i kreator nowego umysłu.
3. Wiedza i historia: przeglądarka notatek, wyszukiwarka, „Wklej źródło”.
4. Ręce: „Zleć zadanie” (Claude Code), pasek menu z planem dnia, skrót, głos.

Etapy 0 i 1 są zbudowane w `aplikacja/index.html` (artefakt `b6c1ff46-2194-4c9d-95e5-d2c77d0b389d`).

## Wyniki

- 2026-12-21: etap 0 zaliczony na Macu właściciela. Diagnostyka 8/8: dysk, folder `~/Desktop/BAZA v2`, git 2.36.1,
  GitHub, walidator, 3 umysły, Claude z subskrypcji, Claude Code 2.1.353 w `~/.local/bin/claude`.

## Ograniczenia

- Pełna aplikacja działa tylko na Macu w aplikacji Claude. Telefon: sesje Claude Code jak dotąd.
- Tylko modele Claude; bez generowania obrazów; connectory tylko te z claude.ai, deklarowane z góry.
- Claude w artefakcie nie ma pamięci między wywołaniami: aplikacja wysyła kontekst umysłu i do 40 ostatnich wiadomości.
- Szukanie w sieci nie łączy się z narzędziami do notatek (osobny przełącznik).
