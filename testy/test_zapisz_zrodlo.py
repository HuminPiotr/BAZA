import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "narzedzia"))

from zapisz_zrodlo import slug, tresc_zrodla, zapisz_zrodlo  # noqa: E402

DANE = {
    "tytul": "Uchi mata: 5 błędów, które robisz!",
    "link": "https://www.youtube.com/watch?v=abc123",
    "autor": "Żaneta Łęcka",
    "data": "2026-11-05",
    "tekst": "0:00 Cześć.\n0:05 Dziś   uchi mata.\n",
}


class TestZapiszZrodlo(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.korzen = Path(self._tmp.name)
        (self.korzen / "asystenci" / "trener-judo").mkdir(parents=True)

    def tearDown(self):
        self._tmp.cleanup()

    def test_slug_polskie_znaki(self):
        self.assertEqual(slug("Uchi mata: 5 błędów, które robisz!"), "uchi-mata-5-bledow-ktore-robisz")
        self.assertEqual(slug("Żółć ŁĄKA"), "zolc-laka")
        self.assertEqual(slug("!!!"), "film")

    def test_slug_przycina_dlugi_tytul(self):
        s = slug("słowo " * 40)
        self.assertLessEqual(len(s), 60)
        self.assertFalse(s.endswith("-"))

    def test_tresc_ma_naglowek_i_transkrypt_bez_zmian(self):
        t = tresc_zrodla(DANE, pobrano=date(2026, 12, 21))
        self.assertTrue(t.startswith("# Uchi mata: 5 błędów, które robisz!\n"))
        self.assertIn("- Link: https://www.youtube.com/watch?v=abc123", t)
        self.assertIn("- Autor: Żaneta Łęcka", t)
        self.assertIn("- Data publikacji: 2026-11-05", t)
        self.assertIn("- Pobrano: 2026-12-21", t)
        self.assertIn("0:00 Cześć.\n0:05 Dziś   uchi mata.\n", t)

    def test_zapis_do_zrodel_asystenta(self):
        p = zapisz_zrodlo(self.korzen, "trener-judo", DANE, pobrano=date(2026, 12, 21))
        self.assertEqual(
            p.relative_to(self.korzen).as_posix(),
            "asystenci/trener-judo/zrodla/2026-12-21-uchi-mata-5-bledow-ktore-robisz.md")
        self.assertIn("Dziś   uchi mata.", p.read_text(encoding="utf-8"))

    def test_nie_nadpisuje_istniejacego(self):
        p1 = zapisz_zrodlo(self.korzen, "trener-judo", DANE, pobrano=date(2026, 12, 21))
        p2 = zapisz_zrodlo(self.korzen, "trener-judo", DANE, pobrano=date(2026, 12, 21))
        self.assertNotEqual(p1, p2)
        self.assertTrue(p2.name.endswith("-2.md"))

    def test_nieznany_asystent(self):
        with self.assertRaises(ValueError):
            zapisz_zrodlo(self.korzen, "nie-ma", DANE)

    def test_blad_z_przegladarki(self):
        with self.assertRaises(ValueError):
            zapisz_zrodlo(self.korzen, "trener-judo", {"blad": "Panel transkrypcji jest pusty"})

    def test_brak_tekstu(self):
        with self.assertRaises(ValueError):
            zapisz_zrodlo(self.korzen, "trener-judo", {**DANE, "tekst": "  "})

    def test_json_z_przegladarki_dziala(self):
        dane = json.loads(json.dumps(DANE))
        p = zapisz_zrodlo(self.korzen, "trener-judo", dane, pobrano=date(2026, 12, 21))
        self.assertTrue(p.is_file())


if __name__ == "__main__":
    unittest.main()
