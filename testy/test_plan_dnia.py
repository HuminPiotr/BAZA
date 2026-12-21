import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "narzedzia"))

from plan_dnia import dane_widzetu, parsuj_dzien, wstaw_zadania  # noqa: E402

PRZYKLAD = """# 2026-12-21 (poniedziałek)

## Zadania
- [ ] Treść zadania
- [x] Zrobione zadanie

## Notatki
"""


class TestPlanDnia(unittest.TestCase):
    def test_parsuj_podstawowe(self):
        self.assertEqual(
            parsuj_dzien(PRZYKLAD),
            [
                {"tekst": "Treść zadania", "zrobione": False},
                {"tekst": "Zrobione zadanie", "zrobione": True},
            ],
        )

    def test_parsuj_ignoruje_reszte(self):
        tekst = """# 2026-12-21

Jakiś wstęp
- [ ] poza sekcją

## Zadania
- [ ] Treść zadania
  - [ ] pod
- zwykły punkt
- [X] Zrobione zadanie

## Notatki
- [ ] w notatkach
"""
        self.assertEqual(
            parsuj_dzien(tekst),
            [
                {"tekst": "Treść zadania", "zrobione": False},
                {"tekst": "Zrobione zadanie", "zrobione": True},
            ],
        )

    def test_parsuj_bez_sekcji(self):
        self.assertEqual(parsuj_dzien("# 2026-12-21\n- [ ] coś\n"), [])

    def test_dane_widzetu_data_z_nazwy(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "2026-12-21.md"
            p.write_text(PRZYKLAD, encoding="utf-8")
            dane = dane_widzetu(p)
        self.assertEqual(dane["data"], "2026-12-21")
        self.assertEqual(len(dane["zadania"]), 2)

    def test_wstaw_zadania_podmienia_tylko_liste(self):
        tekst = "# 2026-12-21\n\n## Zadania\n- [ ] Stare\n- zwykły punkt\n\n## Notatki\n- [ ] w notatkach\n"
        nowy = wstaw_zadania(tekst, [{"tekst": "Nowe", "zrobione": True}, {"tekst": "Drugie", "zrobione": False}])
        self.assertEqual(
            nowy,
            "# 2026-12-21\n\n## Zadania\n- [x] Nowe\n- [ ] Drugie\n- zwykły punkt\n\n## Notatki\n- [ ] w notatkach\n",
        )
        self.assertEqual(parsuj_dzien(nowy), [
            {"tekst": "Nowe", "zrobione": True}, {"tekst": "Drugie", "zrobione": False}])

    def test_wstaw_zadania_bez_sekcji_i_puste_teksty(self):
        nowy = wstaw_zadania("# 2026-12-21\n", [{"tekst": "  A\nB ", "zrobione": False}, {"tekst": " "}])
        self.assertEqual(nowy, "# 2026-12-21\n\n## Zadania\n- [ ] A B\n")


if __name__ == "__main__":
    unittest.main()
