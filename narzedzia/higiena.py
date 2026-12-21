"""Higienista BAZY: sprawdza porządek w mózgach (nie strukturę — to robi sprawdz_baze.py).

Szuka w `asystenci/<nazwa>/` i `wspolne/`:
- martwych linków `[[...]]` (link działa jak w Obsidianie: pełna ścieżka albo sama nazwa pliku;
  linki w `kod` i w blokach kodu są pomijane; `rozmowy/` i `zrodla/` nie są sprawdzane, bo to zapisy
  i surowy materiał),
- pustych plików,
- notatek, których nie ma w `INDEX.md` swojego mózgu (pojedyncze pliki w mózgu i notatki z `wiedza/`;
  podfolder `wiedza/<coś>/` może być opisany w INDEX jednym wzorcem; pliki datowane i `projekty/` są
  opisane wzorcem folderu, więc nie wymagają linii),
- sierot: notatek `wiedza/<slug>.md`, do których nie linkuje żadna inna notatka mózgu (link tylko z `INDEX.md`,
  `log.md`, `rozmowy/` albo z samej siebie się nie liczy; podfoldery `wiedza/<coś>/` są pomijane),
- duplikatów (pliki o tej samej treści, dłuższe niż kilka linijek).

To są uwagi, nie błędy: nie blokują zapisu. Foldery zaczynające się od `_` lub `.` są pomijane.

Użycie: python3 narzedzia/higiena.py  (wypisuje uwagi albo `Higiena OK`; kod wyjścia zawsze 0)
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[\[([^\[\]]+)\]\]")
BLOK_KODU = re.compile(r"```.*?```", re.S)
KOD = re.compile(r"`[^`\n]*`")
BEZ_SPRAWDZANIA_LINKOW = {"rozmowy", "zrodla"}
MIN_DLUGOSC_DUPLIKATU = 200


def _cel_linku(surowy: str) -> str:
    cel = surowy.split("|", 1)[0].split("#", 1)[0].strip()
    if cel.lower().endswith(".md"):
        cel = cel[:-3]
    return cel.strip("/").lower()


def _linki(tekst: str, pomin_kod: bool = True) -> list[str]:
    if pomin_kod:
        tekst = KOD.sub("", BLOK_KODU.sub("", tekst))
    return LINK.findall(tekst)


def _pliki_skarbca(korzen: Path) -> set[str]:
    """Wszystkie pliki repozytorium jako ścieżki względne, małymi literami (md bez rozszerzenia)."""
    wynik: set[str] = set()
    for p in korzen.rglob("*"):
        if not p.is_file():
            continue
        czesci = p.relative_to(korzen).parts
        if any(c in (".git", "node_modules") for c in czesci):
            continue
        rel = "/".join(czesci).lower()
        wynik.add(rel[:-3] if rel.endswith(".md") else rel)
    return wynik


def _link_istnieje(cel: str, pliki: set[str]) -> bool:
    if not cel:
        return True  # [[#Nagłówek]] — link w obrębie pliku
    return any(p == cel or p.endswith("/" + cel) for p in pliki)


def _mozgi(korzen: Path) -> list[Path]:
    asystenci = korzen / "asystenci"
    if not asystenci.is_dir():
        return []
    return sorted(p for p in asystenci.iterdir()
                  if p.is_dir() and not p.name.startswith(("_", ".")))


def _pliki_md(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*.md")
                  if not any(c.startswith(".") for c in p.relative_to(folder).parts))


def _rel(p: Path, korzen: Path) -> str:
    return p.relative_to(korzen).as_posix()


def _brak_w_index(mozg: Path, korzen: Path) -> list[str]:
    index = mozg / "INDEX.md"
    if not index.is_file():
        return []  # brak INDEX zgłasza sprawdz_baze.py
    tekst_index = index.read_text(encoding="utf-8")
    linki = {_cel_linku(l) for l in _linki(tekst_index, pomin_kod=False)}
    uwagi = []
    for p in _pliki_md(mozg):
        wzgl = p.relative_to(mozg)
        czesci = wzgl.parts
        if wzgl.as_posix() == "INDEX.md":
            continue
        if len(czesci) > 1 and czesci[0] != "wiedza":
            continue  # pliki datowane i projekty/ są opisane wzorcem folderu
        bez_md = wzgl.as_posix()[:-3].lower()
        if bez_md in linki or p.stem.lower() in linki:
            continue
        if len(czesci) > 2 and (wzgl.parent.as_posix() + "/") in tekst_index:
            continue  # podfolder wiedzy opisany wzorcem, np. `wiedza/strategie/`
        uwagi.append(f"{_rel(p, korzen)}: brak linii w {_rel(index, korzen)}")
    return uwagi


def _sieroty(mozg: Path, korzen: Path, pomin: set[str]) -> list[str]:
    """Notatki wiedza/<slug>.md bez linków przychodzących z innych notatek mózgu."""
    notatki = [p for p in _pliki_md(mozg / "wiedza") if p.parent == mozg / "wiedza"] \
        if (mozg / "wiedza").is_dir() else []
    if not notatki:
        return []
    linki_od: list[tuple[Path, str]] = []
    for p in _pliki_md(mozg):
        wzgl = p.relative_to(mozg)
        if wzgl.as_posix() in ("INDEX.md", "log.md") or wzgl.parts[0] == "rozmowy":
            continue
        linki_od += [(p, _cel_linku(l)) for l in _linki(p.read_text(encoding="utf-8"))]
    uwagi = []
    for n in notatki:
        if _rel(n, korzen) in pomin or not n.read_text(encoding="utf-8").strip():
            continue
        klucz = n.relative_to(mozg).as_posix()[:-3].lower()
        if not any(zrodlo != n and cel and (klucz == cel or klucz.endswith("/" + cel))
                   for zrodlo, cel in linki_od):
            uwagi.append(f"{_rel(n, korzen)}: sierota (linkuje do niej tylko INDEX.md; "
                         "dodaj link z pokrewnej notatki)")
    return uwagi


def higiena(korzen: Path) -> list[str]:
    uwagi: list[str] = []
    pliki_skarbca = _pliki_skarbca(korzen)

    foldery = _mozgi(korzen)
    wspolne = korzen / "wspolne"
    do_sprawdzenia: list[tuple[Path, Path]] = []  # (plik, folder bazowy)
    for f in foldery + ([wspolne] if wspolne.is_dir() else []):
        do_sprawdzenia += [(p, f) for p in _pliki_md(f)]

    for p, baza in do_sprawdzenia:
        tekst = p.read_text(encoding="utf-8")
        if not tekst.strip():
            uwagi.append(f"{_rel(p, korzen)}: pusty plik")
            continue
        if p.relative_to(baza).parts[0] in BEZ_SPRAWDZANIA_LINKOW:
            continue
        for surowy in _linki(tekst):
            if not _link_istnieje(_cel_linku(surowy), pliki_skarbca):
                uwagi.append(f"{_rel(p, korzen)}: martwy link [[{surowy}]]")

    for mozg in foldery:
        brak = _brak_w_index(mozg, korzen)
        uwagi += brak
        uwagi += _sieroty(mozg, korzen, {u.split(":", 1)[0] for u in brak})

    wg_tresci: dict[str, list[str]] = {}
    for p, _ in do_sprawdzenia:
        tresc = " ".join(p.read_text(encoding="utf-8").split())
        if len(tresc) < MIN_DLUGOSC_DUPLIKATU:
            continue
        klucz = hashlib.sha1(tresc.encode("utf-8")).hexdigest()
        wg_tresci.setdefault(klucz, []).append(_rel(p, korzen))
    for grupa in wg_tresci.values():
        if len(grupa) > 1:
            uwagi.append("duplikat: " + ", ".join(grupa))
    return uwagi


def main() -> int:
    korzen = Path(__file__).resolve().parent.parent
    uwagi = higiena(korzen)
    for u in uwagi:
        print(f"UWAGA: {u}")
    print("Higiena OK" if not uwagi else f"Higiena: {len(uwagi)} uwag(i)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
