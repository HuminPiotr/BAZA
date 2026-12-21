"""Zapisuje surowy materiał (np. transkrypt filmu) do `asystenci/<asystent>/zrodla/` bez zmian.

Nazwa pliku: `RRRR-MM-DD-<slug-tytułu>.md` (data pobrania). Nagłówek: tytuł, link, autor, data publikacji,
data pobrania (CLAUDE.md, sekcja 3). Istniejącego pliku nie nadpisuje (dokleja `-2`, `-3`…).

Dane wejściowe to JSON `{"tytul", "link", "autor", "data", "tekst"}` — taki zwraca
`narzedzia/transkrypt_yt.js` uruchomiony na stronie filmu w przeglądarce.

Użycie:
  python3 narzedzia/zapisz_zrodlo.py <asystent> dane.json
  python3 narzedzia/zapisz_zrodlo.py <asystent> - < dane.json
  python3 narzedzia/zapisz_zrodlo.py <asystent> transkrypt.txt --tytul "…" --link "…" [--autor "…"] [--data RRRR-MM-DD]
    (wariant dla transkryptu wklejonego ręcznie jako zwykły tekst)
Wypisuje ścieżkę zapisanego pliku.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

POLSKIE = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
MAX_SLUG = 60


def slug(tytul: str) -> str:
    t = unicodedata.normalize("NFKD", tytul.translate(POLSKIE))
    t = t.encode("ascii", "ignore").decode("ascii").lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    if len(t) > MAX_SLUG:
        t = t[:MAX_SLUG].rsplit("-", 1)[0]
    return t or "film"


def tresc_zrodla(dane: dict, pobrano: date) -> str:
    naglowek = [
        f"# {dane.get('tytul') or 'Bez tytułu'}",
        "",
        f"- Link: {dane.get('link', '')}",
        f"- Autor: {dane.get('autor', '')}",
        f"- Data publikacji: {dane.get('data', '')}",
        f"- Pobrano: {pobrano.isoformat()}",
        "",
        f"## {dane.get('rodzaj_tresci') or 'Transkrypt'} (bez zmian)",
        "",
    ]
    tekst = dane["tekst"]
    return "\n".join(naglowek) + tekst + ("" if tekst.endswith("\n") else "\n")


def zapisz_zrodlo(korzen: Path, asystent: str, dane: dict, pobrano: date | None = None) -> Path:
    if dane.get("blad"):
        raise ValueError(f"Przeglądarka zgłosiła błąd: {dane['blad']}")
    if not str(dane.get("tekst", "")).strip():
        raise ValueError("Brak tekstu źródła")
    mozg = korzen / "asystenci" / asystent
    if not mozg.is_dir() or asystent.startswith(("_", ".")):
        raise ValueError(f"Nie ma asystenta asystenci/{asystent}/")
    pobrano = pobrano or datetime.now(ZoneInfo("Europe/Warsaw")).date()
    folder = mozg / "zrodla"
    folder.mkdir(exist_ok=True)
    baza = f"{pobrano.isoformat()}-{slug(dane.get('tytul') or '')}"
    p, n = folder / f"{baza}.md", 2
    while p.exists():
        p, n = folder / f"{baza}-{n}.md", n + 1
    p.write_text(tresc_zrodla(dane, pobrano), encoding="utf-8")
    return p


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Zapisz surowe źródło do mózgu asystenta.")
    ap.add_argument("asystent")
    ap.add_argument("plik", help="JSON z przeglądarki, zwykły tekst (z --tytul) albo - dla stdin")
    ap.add_argument("--tytul")
    ap.add_argument("--link", default="")
    ap.add_argument("--autor", default="")
    ap.add_argument("--data", default="")
    a = ap.parse_args(argv)
    surowe = sys.stdin.read() if a.plik == "-" else Path(a.plik).read_text(encoding="utf-8")
    if a.tytul:
        dane = {"tytul": a.tytul, "link": a.link, "autor": a.autor, "data": a.data, "tekst": surowe}
    else:
        dane = json.loads(surowe)
    korzen = Path(__file__).resolve().parent.parent
    try:
        p = zapisz_zrodlo(korzen, a.asystent, dane)
    except ValueError as e:
        print(f"BŁĄD: {e}", file=sys.stderr)
        return 1
    print(p.relative_to(korzen).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
