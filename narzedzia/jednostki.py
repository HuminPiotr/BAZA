"""Jednostki pracy z planów dnia Planisty.

Zadanie w sekcji `## Zadania` pliku `asystenci/planista/dni/RRRR-MM-DD.md`:
    - [x] 🔴 Tekst #obszar [[projekty/slug]]
Kolor (pierwszy znak po checkboksie): 🔴 = 1 jednostka, 🟡 = 2/3, 🟢 = 1/3; liczymy w trzecich częściach.
Obszar: pierwszy z tagów #praca, #fundacja, #nauka; bez tagu obszar bierze się z projektu.
Liczą się tylko zadania odhaczone.

Użycie: python3 narzedzia/jednostki.py [od RRRR-MM-DD] [do RRRR-MM-DD]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

WAGI = {"🔴": 3, "🟡": 2, "🟢": 1}
OBSZARY = ("praca", "fundacja", "nauka")
MINIMUM = 9
_ZADANIE = re.compile(r"^- \[( |x|X)\] (.+?)\s*$")
_OBSZAR = re.compile(r"(?<!\S)#(praca|fundacja|nauka)(?!\S)")
_PROJEKT = re.compile(r"\[\[projekty/([^\]|#]+)\]\]")


def parsuj_zadanie(linia: str) -> dict | None:
    m = _ZADANIE.match(linia)
    if not m:
        return None
    tekst = m.group(2)
    kolor = next((k for k in WAGI if tekst.startswith(k)), None)
    if kolor:
        tekst = tekst[len(kolor):]
    o = _OBSZAR.search(tekst)
    p = _PROJEKT.search(tekst)
    if o:
        tekst = tekst[:o.start()] + tekst[o.end():]
    if p:
        p2 = _PROJEKT.search(tekst)
        tekst = tekst[:p2.start()] + tekst[p2.end():]
    return {"zrobione": m.group(1) != " ", "kolor": kolor, "trzecie": WAGI.get(kolor, 0),
            "obszar": o.group(1) if o else None, "projekt": p.group(1).strip() if p else None,
            "tekst": " ".join(tekst.split())}


def zadania_dnia(tekst: str) -> list[dict]:
    wynik, w_sekcji = [], False
    for linia in tekst.splitlines():
        if linia.startswith("## "):
            w_sekcji = linia[3:].strip().lower() == "zadania"
            continue
        if linia.startswith("# "):
            w_sekcji = False
            continue
        z = parsuj_zadanie(linia) if w_sekcji else None
        if z:
            wynik.append(z)
    return wynik


def projekty(korzen: Path) -> dict[str, dict]:
    wynik = {}
    for p in sorted((korzen / "asystenci/planista/projekty").glob("*.md")):
        fm = {}
        linie = p.read_text(encoding="utf-8").splitlines()
        if linie and linie[0].strip() == "---":
            for l in linie[1:]:
                if l.strip() == "---":
                    break
                k, _, v = l.partition(":")
                fm[k.strip()] = v.strip()
        wynik[p.stem] = fm
    return wynik


def podsumuj(korzen: Path, od: str | None, do: str | None) -> dict:
    proj = projekty(korzen)
    dni: dict[str, int] = {}
    obszary: dict[str, int] = {}
    pr: dict[str, int] = {}
    for plik in sorted((korzen / "asystenci/planista/dni").glob("*.md")):
        data = plik.stem
        if (od and data < od) or (do and data > do):
            continue
        suma = 0
        for z in zadania_dnia(plik.read_text(encoding="utf-8")):
            if not z["zrobione"] or not z["trzecie"]:
                continue
            suma += z["trzecie"]
            obszar = z["obszar"] or (proj.get(z["projekt"], {}).get("obszar") if z["projekt"] else None)
            obszar = obszar if obszar in OBSZARY else "bez obszaru"
            obszary[obszar] = obszary.get(obszar, 0) + z["trzecie"]
            if z["projekt"]:
                pr[z["projekt"]] = pr.get(z["projekt"], 0) + z["trzecie"]
        dni[data] = suma
    return {"dni": dni, "obszary": obszary, "projekty": pr}


def format_jednostek(trzecie: int) -> str:
    calosc, reszta = divmod(trzecie, 3)
    ulamek = {0: "", 1: "⅓", 2: "⅔"}[reszta]
    if not calosc:
        return ulamek or "0"
    return f"{calosc}{ulamek}"


def main(argv: list[str]) -> int:
    korzen = Path(__file__).resolve().parent.parent
    s = podsumuj(korzen, argv[1] if len(argv) > 1 else None, argv[2] if len(argv) > 2 else None)
    print("Dni:")
    for d, t in s["dni"].items():
        print(f"  {d}: {format_jednostek(t)}{' ✓' if t >= MINIMUM else ''}")
    print("Obszary:")
    for o, t in sorted(s["obszary"].items(), key=lambda x: -x[1]):
        print(f"  {o}: {format_jednostek(t)}")
    print("Projekty:")
    for p, t in sorted(s["projekty"].items(), key=lambda x: -x[1]):
        print(f"  {p}: {format_jednostek(t)}")
    zal = sum(1 for t in s["dni"].values() if t >= MINIMUM)
    print(f"Minimum (3): {zal} z {len(s['dni'])} dni")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
