import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "narzedzia"))

from plan_dnia import dane_widzetu, parsuj_dzien  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
