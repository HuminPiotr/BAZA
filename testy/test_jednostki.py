import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "narzedzia"))
import jednostki  # noqa: E402


def dzien(korzen: Path, data: str, linie: list[str]) -> None:
    p = korzen / "asystenci/planista/dni"
    p.mkdir(parents=True, exist_ok=True)
    (p / f"{data}.md").write_text(f"# {data}\n\n## Zadania\n" + "\n".join(linie) + "\n\n## Notatki\n- [x] 🔴 nie liczy się\n", encoding="utf-8")


class TestJednostki(unittest.TestCase):
    def test_parsuj_pelna_linia(self):
        z = jednostki.parsuj_zadanie("- [x] 🔴 Oferta #fundacja [[projekty/warsztaty-ai]]")
        self.assertEqual(z, {"zrobione": True, "kolor": "🔴", "trzecie": 3, "obszar": "fundacja",
                             "projekt": "warsztaty-ai", "tekst": "Oferta"})

    def test_bez_koloru_i_obce_tagi(self):
        z = jednostki.parsuj_zadanie("- [ ] Zakupy #zdrowie")
        self.assertEqual((z["trzecie"], z["obszar"], z["tekst"], z["zrobione"]), (0, None, "Zakupy #zdrowie", False))

    def test_kolor_tylko_na_poczatku(self):
        z = jednostki.parsuj_zadanie("- [x] Maile #praca 🟢")
        self.assertEqual((z["kolor"], z["obszar"], z["trzecie"]), (None, "praca", 0))

    def test_nie_zadanie(self):
        self.assertIsNone(jednostki.parsuj_zadanie("- zwykły punkt"))

    def test_format(self):
        self.assertEqual([jednostki.format_jednostek(n) for n in (0, 1, 2, 7, 9)], ["0", "⅓", "⅔", "2⅓", "3"])

    def test_podsumowanie(self):
        with tempfile.TemporaryDirectory() as t:
            k = Path(t)
            pr = k / "asystenci/planista/projekty"
            pr.mkdir(parents=True)
            (pr / "x.md").write_text("---\nobszar: nauka\nstatus: aktywny\n---\n# X\n", encoding="utf-8")
            dzien(k, "2026-12-21", ["- [x] 🟡 Kurs [[projekty/x]]", "- [x] 🔴 A #fundacja", "- [ ] 🔴 B #praca",
                                    "- [x] 🟢 C", "- [x] 🟢 D [[projekty/brak]]"])
            dzien(k, "2026-12-20", ["- [x] 🔴 E #praca"])
            s = jednostki.podsumuj(k, None, None)
            self.assertEqual(s["dni"], {"2026-12-20": 3, "2026-12-21": 7})
            self.assertEqual(s["obszary"], {"nauka": 2, "fundacja": 3, "bez obszaru": 2, "praca": 3})
            self.assertEqual(s["projekty"], {"x": 2, "brak": 1})
            self.assertEqual(jednostki.podsumuj(k, "2026-12-21", "2026-12-21")["dni"], {"2026-12-21": 7})


if __name__ == "__main__":
    unittest.main()
