"""Odczyt pliku dnia Planisty (asystenci/planista/dni/RRRR-MM-DD.md).

Zadania to pozycje `- [ ]` / `- [x]` na najwyższym poziomie w sekcji `## Zadania`.
Wszystko inne (wstęp, notatki, zagnieżdżone punkty) jest ignorowane.

Użycie:
  python3 narzedzia/plan_dnia.py <plik>                 → wypisuje JSON dla widżetu.
  python3 narzedzia/plan_dnia.py <plik> --z-widzetu <json>
      → wpisuje do pliku zadania z widżetu (JSON dokumentu `dni/RRRR-MM-DD` z pliku albo `-` = stdin).
        Podmienia tylko pozycje `- [ ]` / `- [x]` w `## Zadania`; reszta pliku zostaje.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

_ZADANIE = re.compile(r"^- \[( |x|X)\] (.+?)\s*$")


def parsuj_dzien(tekst: str) -> list[dict]:
    zadania: list[dict] = []
    w_sekcji = False
    for linia in tekst.splitlines():
        if linia.startswith("## "):
            w_sekcji = linia[3:].strip().lower() == "zadania"
            continue
        if linia.startswith("# "):
            w_sekcji = False
            continue
        if not w_sekcji:
            continue
        m = _ZADANIE.match(linia)
        if m:
            zadania.append({"tekst": m.group(2), "zrobione": m.group(1) != " "})
    return zadania


def wstaw_zadania(tekst: str, zadania: list[dict]) -> str:
    """Zwraca tekst dnia, w którym zadania z sekcji `## Zadania` zastąpiono podanymi.

    Inne linie sekcji (np. zwykłe punkty) zostają pod listą zadań. Brak sekcji → dopisana na końcu.
    """
    nowe = [f"- [{'x' if z.get('zrobione') else ' '}] {' '.join(str(z.get('tekst', '')).split())}"
            for z in zadania if str(z.get("tekst", "")).strip()]
    linie = tekst.splitlines()
    wynik: list[str] = []
    w_sekcji = False
    wstawione = False
    for linia in linie:
        if linia.startswith("## ") or linia.startswith("# "):
            w_sekcji = linia.startswith("## ") and linia[3:].strip().lower() == "zadania"
            wynik.append(linia)
            if w_sekcji:
                wynik.extend(nowe)
                wstawione = True
            continue
        if w_sekcji and _ZADANIE.match(linia):
            continue
        wynik.append(linia)
    if not wstawione:
        if wynik and wynik[-1].strip():
            wynik.append("")
        wynik += ["## Zadania", *nowe]
    return "\n".join(wynik) + "\n"


def dane_widzetu(sciezka: Path) -> dict:
    return {
        "data": sciezka.stem,
        "zadania": parsuj_dzien(sciezka.read_text(encoding="utf-8")),
    }


def main(argv: list[str]) -> int:
    if len(argv) == 2:
        print(json.dumps(dane_widzetu(Path(argv[1])), ensure_ascii=False))
        return 0
    if len(argv) == 4 and argv[2] == "--z-widzetu":
        plik = Path(argv[1])
        zrodlo = sys.stdin.read() if argv[3] == "-" else Path(argv[3]).read_text(encoding="utf-8")
        rec = json.loads(zrodlo)
        if rec.get("data") != plik.stem:
            print(f"Data w widżecie ({rec.get('data')}) ≠ plik {plik.name} — nic nie zmieniam.", file=sys.stderr)
            return 1
        tekst = plik.read_text(encoding="utf-8") if plik.exists() else f"# {plik.stem}\n\n## Zadania\n\n## Notatki\n"
        plik.write_text(wstaw_zadania(tekst, rec.get("zadania") or []), encoding="utf-8")
        print(f"Zapisano zadania z widżetu do {plik}")
        return 0
    print("Użycie: python3 narzedzia/plan_dnia.py <plik dnia> [--z-widzetu <json|->]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
