# Widżet — sprawdzenie możliwości (2026-12-20)

- Sesja Claude Code w chmurze **ma** narzędzia artefaktów: `db_get` i `db_write` działają (zapis testowy do
  `plan/dzis` z datą 2026-12-19 przeszedł, wersja 1).
- Baza danych zadeklarowana: odczyt `view`, zapis `owner`.
- Każdy kolejny zapis istniejącego dokumentu wymaga `ifVersion` (najpierw `db_get`).
- Sesja lokalna (np. Claude Code w terminalu) może nie mieć tych narzędzi — wtedy Planista mówi o tym wprost.

## Stany widżetu (test: `node widzet/test_widzet.js`)

| Dane w `plan/dzis` | Widżet pokazuje |
|---|---|
| brak dokumentu | „Brak planu na dziś. Porozmawiaj z Planistą.” |
| `data` ≠ dziś | „Brak planu na dziś. Porozmawiaj z Planistą.” |
| `data` = dziś, pusta lista | „Brak zadań na dziś.” |
| `data` = dziś, zadania | lista, zrobione przekreślone, licznik „zrobione / wszystkie” |

Tekst zadań wstawiany jest jako tekst (nie HTML).

## Edycja w widżecie (od 2026-12-21)

- Kliknięcie zadania odhacza / odznacza, `×` usuwa, pole „Dodaj zadanie…” dodaje na końcu.
- Każda zmiana zapisuje cały dokument `plan/dzis` (`doc.set`), jeden zapis naraz; szybkie zmiany łączą się.
- Edycja włącza się dopiero po świeżych danych z serwera (nie z cache).
- Gdy w bazie jest plan z innego dnia, dodanie zadania zaczyna nowy dzień (`data` = dziś).
- Planista na starcie rozmowy zgrywa stan widżetu do `dni/<data>.md` (`plan_dnia.py --z-widzetu`).
