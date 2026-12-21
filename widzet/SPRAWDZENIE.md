# Widżet — sprawdzenie możliwości (2026-12-20)

- Sesja Claude Code w chmurze **ma** narzędzia artefaktów: `db_get` i `db_write` działają (zapis testowy do
  `plan/dzis` z datą 2026-12-19 przeszedł, wersja 1).
- Baza danych zadeklarowana: odczyt `view`, zapis `owner`.
- Każdy kolejny zapis istniejącego dokumentu wymaga `ifVersion` (najpierw `db_get`).
- Sesja lokalna (np. Claude Code w terminalu) może nie mieć tych narzędzi — wtedy Planista mówi o tym wprost.

## Stany widżetu (test: `node widzet/test_widzet.js`)

| Dane w `dni/<wybrany dzień>` | Widżet pokazuje |
|---|---|
| brak dokumentu (dziś) | „Brak planu na dziś. Porozmawiaj z Planistą albo dodaj zadanie.” |
| `data` w dokumencie ≠ wybrany dzień | traktowane jak brak dokumentu |
| pusta lista albo inny dzień bez dokumentu | „Brak zadań na ten dzień.” |
| zadania | lista, zrobione przekreślone, licznik „zrobione / wszystkie” |

Tekst zadań wstawiany jest jako tekst (nie HTML).

## Edycja w widżecie (od 2026-12-21)

- Każdy dzień to osobny dokument `dni/RRRR-MM-DD` (wcześniej jeden dokument `plan/dzis`, już nieużywany).
- Strzałki ‹ › (i klawisze ← →) zmieniają dzień, „Dziś” wraca na dziś; po północy widżet sam przechodzi
  na nowy dzień, jeśli pokazywał „dziś”.

- Kliknięcie zadania odhacza / odznacza, `×` usuwa, pole „Dodaj zadanie…” dodaje na końcu.
- Każda zmiana zapisuje cały dokument dnia (`doc.set`), jeden zapis naraz; szybkie zmiany łączą się.
- Edycja włącza się dopiero po świeżych danych z serwera (nie z cache).
- Planista na starcie rozmowy zgrywa stan widżetu do `dni/<data>.md` (`db_list` kolekcji `dni`, potem `plan_dnia.py --z-widzetu`).
