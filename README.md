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
Ty je zatwierdzasz, a aplikacja zapisuje je i wysyła na `main`. Rozmowy lądują w `asystenci/<nazwa>/rozmowy/`
(na GitHub trafiają minutę po ostatniej odpowiedzi albo przy zmianie umysłu); **Historia** otwiera dawne rozmowy
i pozwala je kontynuować.

**Dodaj źródło** (w nagłówku czatu): wklej link do YouTube albo strony, albo wybierz PDF, .txt lub .md. Aplikacja zapisuje
tekst bez zmian w `zrodla/` umysłu (skrypt `narzedzia/dodaj_zrodlo.py`), wysyła go na `main` i prosi umysł o Ingest.
Do napisów YouTube i PDF-ów najlepiej raz w Terminalu: `pip3 install --user youtube-transcript-api pypdf`
(Diagnostyka to sprawdza).

## Plan dnia: widok „Dziś” i pasek menu

W aplikacji BAZA kliknij **Dziś**: zadania z planu Planisty (`asystenci/planista/dni/RRRR-MM-DD.md`), strzałki ‹ ›
przełączają dni, kliknięcie odhacza, `×` usuwa, pole „Dodaj zadanie…” dodaje. Przycisk **Pokaż w pasku menu**
dodaje ikonkę „B” z licznikiem i listą zadań na dziś, które można odhaczać z paska. Zmiany trafiają na `main`
kilka sekund po ostatnim kliknięciu. Stary widżet „BAZA — dziś” jest wycofany (można go odinstalować).

Zadania mają wagę: 🔴 = 1 jednostka (90 min), 🟡 = ⅔ (60 min), 🟢 = ⅓ (25 min), obszar (praca, fundacja, nauka)
i czasem projekt (`asystenci/planista/projekty/`). Minimum dnia to 3 jednostki; po jego zrobieniu nagłówek zmienia
kolor i przychodzi powiadomienie. Przycisk ▶ przy zadaniu uruchamia timer pomodoro (🔴 25/5/25/5/25, 🟡 25/5/25,
🟢 25) z pauzą i czasem w pasku menu; na końcu pyta, czy odhaczyć zadanie.

**Statystyki** pokazują ostatnie 30 dni (czy minimum zrobione), serię dni, 12 tygodni, podział na obszary i projekty
(ten tydzień, miesiąc, od początku). To samo w terminalu: `python3 narzedzia/jednostki.py [od] [do]`.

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
- Testy: `python3 -m unittest discover testy -v` oraz test aplikacji `node aplikacja/test_aplikacja.js` (Playwright).
- Stary widżet (wycofany): `widzet/`.
- Walidator struktury: `python3 narzedzia/sprawdz_baze.py` (na końcu wypisuje też uwagi higienisty).
- Higienista: `python3 narzedzia/higiena.py` — martwe linki `[[...]]`, puste pliki, notatki spoza `INDEX.md`,
  duplikaty. Uruchamia się też sam raz w tygodniu (zadanie „Higiena BAZY”, niedziela 17:48).
- Dodaj źródło: `python3 narzedzia/dodaj_zrodlo.py <asystent> <link-albo-plik>` (YouTube, strona, PDF, .txt/.md → `zrodla/`; na Macu warto `pip3 install --user youtube-transcript-api pypdf`), test `python3 -m unittest testy/test_dodaj_zrodlo.py`.
- Wrzuć link: `narzedzia/transkrypt_yt.js` (w przeglądarce, na stronie filmu) + `python3 narzedzia/zapisz_zrodlo.py`;
  procedura w `CLAUDE.md`, sekcja 3.
- Aplikacja: źródło `aplikacja/index.html` (po zmianie wgraj ponownie do artefaktu `b6c1ff46-2194-4c9d-95e5-d2c77d0b389d`), test `node aplikacja/test_aplikacja.js`.
