"""Walidator struktury BAZY.

Asystent X jest kompletny, gdy istnieją:
- asystenci/X/INDEX.md
- asystenci/X/skrzynka.md
- .claude/skills/X/SKILL.md z frontmatterem `name: X` i niepustym `description`,
  a treść zawiera ścieżkę `asystenci/X/`.
Foldery zaczynające się od `_` (np. `_szablon`) są pomijane.

Na końcu wypisuje też uwagi higienisty (`narzedzia/higiena.py`); uwagi nie zmieniają kodu wyjścia.

Użycie: python3 narzedzia/sprawdz_baze.py  (kod wyjścia 0 = OK, 1 = błędy)
"""
from __future__ import annotations

import sys
from pathlib import Path


def _frontmatter(tekst: str) -> dict[str, str] | None:
    linie = tekst.splitlines()
    if not linie or linie[0].strip() != "---":
        return None
    pola: dict[str, str] = {}
    for linia in linie[1:]:
        if linia.strip() == "---":
            return pola
        if ":" in linia:
            klucz, _, wartosc = linia.partition(":")
            pola[klucz.strip()] = wartosc.strip()
    return None


def sprawdz_baze(korzen: Path) -> list[str]:
    bledy: list[str] = []
    asystenci = korzen / "asystenci"
    skille = korzen / ".claude" / "skills"
    if skille.is_dir():
        for sk in sorted(p for p in skille.iterdir() if p.is_dir()):
            if sk.name.startswith(("_", ".")):
                continue
            if not (asystenci / sk.name).is_dir():
                bledy.append(
                    f"Skill .claude/skills/{sk.name}/ nie ma mózgu asystenci/{sk.name}/"
                )
    if not asystenci.is_dir():
        return bledy
    for folder in sorted(p for p in asystenci.iterdir() if p.is_dir()):
        nazwa = folder.name
        if nazwa.startswith("_") or nazwa.startswith("."):
            continue
        for plik in ("INDEX.md", "skrzynka.md"):
            if not (folder / plik).is_file():
                bledy.append(f"Brak pliku asystenci/{nazwa}/{plik}")
        skill = korzen / ".claude" / "skills" / nazwa / "SKILL.md"
        if not skill.is_file():
            bledy.append(f"Brak skilla .claude/skills/{nazwa}/SKILL.md")
            continue
        tekst = skill.read_text(encoding="utf-8")
        fm = _frontmatter(tekst)
        if fm is None:
            bledy.append(f".claude/skills/{nazwa}/SKILL.md: brak frontmattera")
            continue
        if fm.get("name") != nazwa:
            bledy.append(
                f".claude/skills/{nazwa}/SKILL.md: pole name to "
                f"'{fm.get('name')}', a powinno być '{nazwa}'"
            )
        if not fm.get("description"):
            bledy.append(f".claude/skills/{nazwa}/SKILL.md: puste pole description")
        if f"asystenci/{nazwa}/" not in tekst:
            bledy.append(
                f".claude/skills/{nazwa}/SKILL.md: brak ścieżki mózgu asystenci/{nazwa}/"
            )
    return bledy


def main() -> int:
    korzen = Path(__file__).resolve().parent.parent
    bledy = sprawdz_baze(korzen)
    for b in bledy:
        print(f"BŁĄD: {b}")
    if not bledy:
        print("BAZA OK")
    # Higiena (martwe linki, puste pliki, brak w INDEX, duplikaty) — tylko uwagi, nie blokują zapisu.
    from higiena import higiena
    for u in higiena(korzen):
        print(f"UWAGA: {u}")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
