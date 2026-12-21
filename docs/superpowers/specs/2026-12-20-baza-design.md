# BAZA — projekt systemu

_Data: 2026-12-20 · Status: zaakceptowany przez właściciela (2026-12-20)_

## 1. Po co to jest

BAZA to osobisty zespół asystentów AI, który towarzyszy właścicielowi przez cały dzień. Każdy asystent ma swoją rolę (planista, trener judo, kurier newsów, później np. game developer czy generator filmów) i swój własny, trwały „mózg”, czyli notatki w stylu second brain, które sam uzupełnia. Dzięki temu nie trzeba w każdej rozmowie tłumaczyć wszystkiego od nowa, a wiedza z różnych dziedzin życia nie rozprasza się po przypadkowych czatach.

Całość działa w ramach subskrypcji Claude właściciela, bez płatnego API.

Wizja długoterminowa: BAZA ma wyrosnąć na potężne narzędzie wspierające właściciela w pracy w szeroko pojętej AI. Ten projekt to świadomie skromny początek; struktura (asystent = skill + folder) ma pozwolić dokładać kolejnych asystentów bez przebudowy.

## 2. Jak wygląda dzień z BAZĄ (scenariusze właściciela)

1. **Rano, Planista.** Właściciel rozmawia z Planistą i ustala zadania na dziś. Lista od razu pojawia się w widżecie na MacBooku. Planista prowadzi też plany tygodniowe i cele długoterminowe, a zadania dnia wynikają z nich.
2. **W południe, Kurier.** Działa sam, bez udziału właściciela. Przegląda internet i przygotowuje 5 najciekawszych wiadomości z wybranej dziedziny, wyłącznie z rzetelnych źródeł.
3. **Wieczorem, Trener judo.** Właściciel opisuje trening, a trener mówi, co poprawić. Razem układają strategię walki. Właściciel dostarcza też transkrypty filmów z YouTube (trener judo), a trener trwale zapisuje z nich wiedzę w swoim mózgu.

## 3. Cele, nie-cele, anty-cele

**Cele**
- Każdy asystent ma trwały, samouzupełniający się mózg.
- Działa na MacBooku (główne urządzenie) i na telefonie.
- Widżet z zadaniami dnia na Macu.
- Asystenci mogą działać sami o stałej porze (Kurier).
- Nowego asystenta dodaje się łatwo, bez ruszania pozostałych.
- Wszystko w ramach subskrypcji Claude.

**Nie-cele (na teraz)**
- ~~Własna aplikacja z interfejsem czatu i przełącznikiem asystentów.~~ Zniesione 2026-12-21: zob. `2026-12-21-baza-aplikacja.md`.
- Automatyczna wymiana informacji między asystentami.
- Wielu użytkowników.
- Generator filmów i game developer: przewidziani w strukturze, ale budowani później.

**Anty-cele (porażka, nawet jeśli działa)**
- Asystenci mieszają sobie konteksty (trener wie o rzeczach, o których nie powinien, planista sam zmienia plan na podstawie notatek trenera).
- Wiedza ginie: zostaje w rozmowie, a nie trafia do mózgu, albo ląduje gdzieś, skąd następna sesja jej nie widzi.
- System wymaga codziennego „sprzątania” przez właściciela.
- Koszty poza subskrypcją.

## 4. Ograniczenia

- **Subskrypcja, nie API.** Od lutego 2026 Anthropic zabrania używania logowania subskrypcją Pro/Max we własnych aplikacjach i nakładkach. Subskrypcja działa tylko w oficjalnych narzędziach: aplikacja Claude (Mac, iPhone, web), Claude Code, Cowork. Silnikiem BAZY musi więc być Claude Code / aplikacja Claude, a nie nasz kod wołający model.
- **Telefon.** Wiedza musi być dostępna z każdego urządzenia, więc źródłem prawdy jest repozytorium GitHub `HuminPiotr/BAZA` (prywatne). Folder lokalny lub iCloud odpada, bo Claude na telefonie go nie widzi.
- **Izolacja asystentów** (decyzja właściciela): każdy asystent ma osobny mózg. Kontakt między asystentami tylko na wyraźne polecenie właściciela.

## 5. Rozważone podejścia

| | Podejście | Plusy | Minusy |
|---|---|---|---|
| **A (wybrane)** | Repozytorium z mózgami w Markdownie, Claude Code jako silnik, każdy asystent jako skill + folder | W subskrypcji; działa na Macu i telefonie; asystent sam zapisuje wiedzę; historia zmian w git; zadania zaplanowane; widżet | Wymaga jednorazowego, porządnego ułożenia struktury i reguł |
| B | Osobny Projekt w claude.ai dla każdego asystenta | Zero budowania | Asystent nie zapisuje sam trwałej wiedzy; brak widżetu; trudno rozwijać |
| C | Własna aplikacja z przełącznikiem | Pełna kontrola nad wyglądem | Płatne API poza subskrypcją; dużo kodu; sprzeczne z założeniem |

Właściciel wybrał **A**.

## 6. Projekt

### 6.0 Gdzie odbywają się rozmowy

Wszystkie rozmowy z asystentami to **sesje Claude Code w chmurze na repozytorium BAZA**, otwierane z aplikacji Claude (zakładka Code na Macu, aplikacja na iPhonie). Tak samo na obu urządzeniach, więc skille, reguły z `CLAUDE.md` i zapis do repo działają wszędzie. Zwykły czat claude.ai nie jest wspieraną drogą, bo nie potrafi zapisać wiedzy w repo. _(Decyzja projektanta, wynikająca z wymogu „Mac i telefon” oraz „wiedza nie ginie”.)_

### 6.1 Struktura repozytorium

```
BAZA/
├── CLAUDE.md                 # reguły wspólne dla całej BAZY (izolacja, zapis wiedzy, commity)
├── README.md                 # jak korzystać z BAZY (dla człowieka)
├── .claude/
│   └── skills/
│       ├── planista/SKILL.md
│       ├── trener-judo/SKILL.md
│       └── kurier/SKILL.md
├── asystenci/
│   ├── planista/
│   │   ├── INDEX.md          # mapa mózgu: co gdzie jest
│   │   ├── cele.md           # cele długoterminowe
│   │   ├── tygodnie/2026-W51.md
│   │   └── dni/2026-12-20.md # zadania dnia (źródło dla widżetu)
│   ├── trener-judo/
│   │   ├── INDEX.md
│   │   ├── profil.md         # o zawodniku: poziom, waga, mocne/słabe strony
│   │   ├── wiedza/           # trwałe notatki: techniki, zasady, strategie
│   │   ├── treningi/2026-12-20.md
│   │   └── zrodla/           # surowe transkrypty, każdy z linkiem do filmu
│   └── kurier/
│       ├── INDEX.md
│       ├── zrodla-zaufane.md # lista rzetelnych źródeł i dziedzin
│       └── wydania/2026-12-20.md
└── docs/
```

Repozytorium można otworzyć na Macu w Obsidianie jako „vault”, żeby przeglądać mózgi jak zwykłe notatki. Notatki używają linków `[[...]]`, które działają w Obsidianie i są czytelne dla Claude.

### 6.2 Asystent = skill + folder

Każdy asystent to:
- **skill** w `.claude/skills/<nazwa>/SKILL.md`: osobowość, rola, styl rozmowy, które pliki czytać na start, jak zapisywać wiedzę. Właściciel wywołuje go np. `/trener-judo` albo pisząc „trenerze, …”.
- **folder** `asystenci/<nazwa>/`: jego mózg. Zaczyna od `INDEX.md`, więc nie musi czytać wszystkiego, a tylko to, co potrzebne.

Dodanie nowego asystenta = nowy skill + nowy folder z `INDEX.md`. Warto mieć szablon (`asystenci/_szablon/`) i skill `/nowy-asystent`, który to zakłada (decyzja wykonawcy, czy w pierwszej wersji).

### 6.3 Reguły wspólne (CLAUDE.md)

1. **Izolacja.** Asystent czyta i zapisuje wyłącznie swój folder. Do cudzego folderu zagląda tylko, gdy właściciel wyraźnie o to poprosi w tej rozmowie, i wtedy tylko czyta. Zapis w cudzym folderze tylko na wyraźne polecenie („przekaż trenerowi…”), jako krótka notatka w `asystenci/<adresat>/skrzynka.md` z datą i nadawcą.
2. **Wiedza nie zostaje w rozmowie.** Pod koniec każdej rozmowy asystent zapisuje to, co trwałe (wnioski, decyzje, nowe fakty), w swoim mózgu i aktualizuje `INDEX.md`.
3. **Zapis = commit i push na główną gałąź.** Każda sesja kończy się commitem z opisem i pushem na `main`, żeby następna sesja (także na innym urządzeniu) od razu widziała nową wiedzę. Brak gałęzi roboczych dla zmian w mózgach.
4. **Surowe i przetworzone osobno.** Materiał źródłowy (transkrypt) trafia do `zrodla/` bez zmian, z linkiem i datą. Wnioski z niego trafiają do `wiedza/` jako krótkie notatki z odnośnikiem do źródła.

### 6.4 Planista i widżet

- Rano właściciel rozmawia z Planistą (Mac lub telefon). Planista czyta `cele.md`, bieżący tydzień i wczorajszy dzień (co zostało niezrobione), proponuje plan, a po ustaleniu zapisuje `dni/RRRR-MM-DD.md` jako listę zadań z checkboxami.
- **Widżet**: mały artefakt Claude zainstalowany na Macu jako aplikacja w pasku menu. Pokazuje zadania na dziś.
- **Skąd widżet bierze dane** (decyzja wykonawcy, ale z tym wymaganiem): plik `dni/…md` w repo jest źródłem prawdy, a widżet ma pokazać aktualny plan najpóźniej kilka minut po zakończeniu porannej rozmowy, bez ręcznego kroku. Wykonawca najpierw sprawdza, czy sesja Claude Code w chmurze ma dostęp do narzędzi artefaktów. Jeśli tak: Planista po zapisie pliku wysyła listę do bazy danych artefaktu-widżetu. Jeśli nie: widżet sam czyta plik z GitHuba (connector GitHub artefaktu).
- Wersja 1: widżet tylko pokazuje. Odhaczanie zadań odbywa się w rozmowie z Planistą (moja decyzja; odhaczanie w widżecie to dobra wersja 2).
- Planista prowadzi też przeglądy: tygodniowy (np. w niedzielę) i cele długoterminowe. Na wyraźną prośbę może zajrzeć do innych asystentów, np. „sprawdź, co trener kazał mi ćwiczyć”.

### 6.5 Kurier

- Zadanie zaplanowane Claude Code **w chmurze** (nie lokalne na Macu, bo Mac w południe może spać), codziennie o 12:00 czasu warszawskiego, działające na repo BAZA, z dostępem do sieci i prawem zapisu na `main`. _(Decyzja projektanta.)_
- Czyta `zrodla-zaufane.md` (dziedziny i lista rzetelnych źródeł), wyszukuje w sieci, wybiera 5 najciekawszych wiadomości z ostatniej doby. Każda: tytuł, 2–3 zdania, dlaczego ważne, link do źródła.
- Zapisuje wydanie w `wydania/RRRR-MM-DD.md`. Powiadomienie w wersji 1: standardowe powiadomienie aplikacji Claude o zakończeniu zadania, którego treść to 5 tytułów; pełne wydanie w pliku. Bez maila, Slacka ani innych usług. _(Decyzja projektanta.)_
- Dziedziny na start: **AI oraz vibe coding** (decyzja właściciela).
- Dziedziny i źródła są zmienne. Właściciel może: (a) w rozmowie z Kurierem dodać lub usunąć dziedzinę albo konkretną stronę („dodaj dziedzinę judo”, „bierz newsy z tej strony”), a Kurier sam aktualizuje `zrodla-zaufane.md`; (b) poprosić o wydanie na żądanie z wybranej dziedziny lub tylko z konkretnych stron, poza stałą porą. Plik `zrodla-zaufane.md` ma więc sekcje per dziedzina, a w każdej listę stron; strona może być oznaczona jako „tylko ta” (wydanie wyłącznie z niej).
- „Rzetelne” w wersji 1 = tylko domeny z listy w `zrodla-zaufane.md`, którą właściciel edytuje (moja decyzja; listę startową proponuje kurier przy pierwszym uruchomieniu, właściciel ją zatwierdza).
- Unika powtórzeń: sprawdza 7 poprzednich wydań.

### 6.6 Trener judo

- Wieczorna rozmowa: właściciel opisuje trening, trener zapisuje `treningi/RRRR-MM-DD.md` (co robiono, co wyszło, co poprawić), aktualizuje `profil.md`, jeśli dowiedział się czegoś trwałego, i daje informację zwrotną opartą na swojej wiedzy i historii treningów.
- Strategia walki: rozmowa o konkretnym przeciwniku/zawodach, wynik zapisany w `wiedza/strategie/`.
- Transkrypty z YouTube: właściciel wkleja transkrypt (i link). Trener zapisuje go w `zrodla/`, wyciąga konkretne techniki i wskazówki do `wiedza/` jako osobne notatki z linkiem do źródła, aktualizuje `INDEX.md` i mówi właścicielowi, czego się nauczył. Automatyczne pobieranie transkryptu z linku to wersja 2.

## 7. Kolejność budowy

1. Szkielet repo: `CLAUDE.md`, `README.md`, struktura folderów, szablon asystenta.
2. Planista (skill + mózg) i widżet: codzienny rytuał właściciela, więc pierwszy.
3. Trener judo.
4. Kurier jako zadanie zaplanowane.
5. Później: kolejni asystenci (game developer, generator filmów), odhaczanie w widżecie, automatyczne pobieranie transkryptów.

## 8. Co zostaje wykonawcy

- Dokładna treść skilli (osobowości, prompty), z zachowaniem reguł z 6.3.
- Mechanizm przekazania danych do widżetu (6.4), spełniający wymaganie aktualności.
- Wygląd widżetu.
- Format notatek i nagłówków w Markdownie.
- Czy skill `/nowy-asystent` wchodzi do wersji 1.

## 9. Ryzyka do sprawdzenia przy budowie

- **Zapis na `main`.** Sesje Claude Code w chmurze domyślnie pracują na osobnych gałęziach. Trzeba sprawdzić i ustawić tak, żeby zmiany w mózgach trafiały na `main`, inaczej wiedza rozjedzie się po gałęziach (anty-cel).
- **Konflikty.** Dwie sesje naraz (np. Kurier w południe i rozmowa z Planistą) mogą pushować jednocześnie. Izolacja folderów ogranicza konflikty, ale potrzebny jest prosty „pull przed zapisem, ponów przy odrzuceniu”.
- **Limity subskrypcji.** Zadania zaplanowane i sesje w chmurze zużywają limit subskrypcji. Kurier ma być oszczędny (jedno przejście, bez długich pętli).
- **Rozrost mózgu.** `INDEX.md` musi być utrzymywany, żeby asystent nie czytał coraz więcej plików przy każdej rozmowie.
