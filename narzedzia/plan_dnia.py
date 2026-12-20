"""Odczyt pliku dnia Planisty (asystenci/planista/dni/RRRR-MM-DD.md).

Zadania to pozycje `- [ ]` / `- [x]` na najwyższym poziomie w sekcji `## Zadania`.
Wszystko inne (wstęp, notatki, zagnieżdżone punkty) jest ignorowane.

Użycie: python3 narzedzia/plan_dnia.py <plik>   → wypisuje JSON dla widżetu.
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


def dane_widzetu(sciezka: Path) -> dict:
    return {
        "data": sciezka.stem,
        "zadania": parsuj_dzien(sciezka.read_text(encoding="utf-8")),
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Użycie: python3 narzedzia/plan_dnia.py <plik dnia>", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(dane_widzetu(Path(sys.argv[1])), ensure_ascii=False))
