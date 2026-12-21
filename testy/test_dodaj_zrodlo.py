import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "narzedzia"))

import dodaj_zrodlo as dz  # noqa: E402

STRONA = """<!doctype html><html><head>
<title>Kumikata w 5 krokach | Blog Judo</title>
<meta property="og:title" content="Kumikata w 5 krokach">
<meta name="author" content="Jan Kowalski">
<meta property="article:published_time" content="2026-11-30T10:00:00Z">
<style>.x{color:red}</style><script>var a = "<p>nie</p>";</script>
</head><body>
<nav><a href="/">Start</a> <a href="/o-nas">O nas</a></nav>
<header>Menu strony</header>
<article><h1>Kumikata w 5 krokach</h1>
<p>Najpierw <b>rękaw</b>, potem kołnierz.</p>
<ul><li>Krok 1: rękaw</li><li>Krok 2: kołnierz</li></ul>
<p>Na koniec&nbsp;pchnięcie &amp; ciągnięcie.</p></article>
<aside>Polecane wpisy</aside><footer>© 2026</footer>
</body></html>"""

NAPISY_XML = """<?xml version="1.0" encoding="utf-8" ?><transcript>
<text start="0.0" dur="2.1">Cześć, dziś uchi mata.</text>
<text start="65.4" dur="3">Ręka &amp;amp; biodro</text>
<text start="3725" dur="1">Koniec</text>
</transcript>"""

VTT = """WEBVTT
Kind: captions
Language: pl

00:00:00.000 --> 00:00:02.000 align:start position:0%
Cześć<00:00:00.500><c> dziś</c>

00:00:02.000 --> 00:00:02.010
Cześć dziś

00:01:05.400 --> 00:01:08.000
Ręka i biodro
"""


class TestRozpoznanie(unittest.TestCase):
    def test_id_filmu(self):
        for url in ("https://www.youtube.com/watch?v=abcDEF12345&t=10s", "https://youtu.be/abcDEF12345?si=x",
                    "https://m.youtube.com/shorts/abcDEF12345", "https://www.youtube.com/live/abcDEF12345"):
            self.assertEqual(dz.id_filmu(url), "abcDEF12345", url)
        self.assertIsNone(dz.id_filmu("https://example.com/watch?v=abcDEF12345"))

    def test_rodzaj(self):
        self.assertEqual(dz.rodzaj("https://youtu.be/abcDEF12345"), "youtube")
        self.assertEqual(dz.rodzaj("https://example.com/artykul"), "strona")
        self.assertEqual(dz.rodzaj("/Users/x/Pobrane/Plik.PDF"), "pdf")
        self.assertEqual(dz.rodzaj("~/notatka.txt"), "tekst")
        self.assertEqual(dz.rodzaj("clip.md"), "tekst")
        with self.assertRaises(ValueError):
            dz.rodzaj("obraz.png")


class TestStrona(unittest.TestCase):
    def test_tekst_i_metadane(self):
        d = dz.ze_strony_html(STRONA, "https://blog.example.com/kumikata")
        self.assertEqual(d["tytul"], "Kumikata w 5 krokach")
        self.assertEqual(d["autor"], "Jan Kowalski")
        self.assertEqual(d["data"], "2026-11-30")
        self.assertEqual(d["link"], "https://blog.example.com/kumikata")
        t = d["tekst"]
        self.assertIn("Najpierw rękaw, potem kołnierz.", t)
        self.assertIn("- Krok 1: rękaw\n- Krok 2: kołnierz", t)
        self.assertIn("pchnięcie & ciągnięcie", t)
        for smiec in ("Menu strony", "O nas", "Polecane", "©", "color:red", "nie</p>"):
            self.assertNotIn(smiec, t)

    def test_bez_article_bierze_body(self):
        d = dz.ze_strony_html("<html><head><title>T</title></head><body><nav>x</nav><p>Treść</p></body></html>", "u")
        self.assertEqual(d["tytul"], "T")
        self.assertEqual(d["tekst"].strip(), "Treść")


class TestYoutube(unittest.TestCase):
    def test_czas(self):
        self.assertEqual(dz.czas(0), "0:00")
        self.assertEqual(dz.czas(65.4), "1:05")
        self.assertEqual(dz.czas(3725), "1:02:05")

    def test_napisy_xml(self):
        self.assertEqual(dz.z_napisow_xml(NAPISY_XML),
                         "0:00 Cześć, dziś uchi mata.\n1:05 Ręka & biodro\n1:02:05 Koniec")

    def test_vtt_bez_tagow_i_powtorzen(self):
        self.assertEqual(dz.z_vtt(VTT), "0:00 Cześć dziś\n1:05 Ręka i biodro")

    def test_wybor_sciezki_napisow(self):
        sciezki = [{"languageCode": "en", "kind": "asr", "baseUrl": "a"},
                   {"languageCode": "pl", "kind": "asr", "baseUrl": "b"},
                   {"languageCode": "pl", "baseUrl": "c"}]
        self.assertEqual(dz.wybierz_sciezke(sciezki)["baseUrl"], "c")
        self.assertEqual(dz.wybierz_sciezke(sciezki[:1])["baseUrl"], "a")
        self.assertIsNone(dz.wybierz_sciezke([]))

    def test_brak_wszystkich_metod_daje_podpowiedz(self):
        with mock.patch.object(dz, "METODY_YT", [("x", mock.Mock(side_effect=RuntimeError("blokada")))]), \
             mock.patch.object(dz, "meta_youtube", return_value={}):
            with self.assertRaises(ValueError) as e:
                dz.z_youtube("https://youtu.be/abcDEF12345")
        self.assertIn("pip3 install", str(e.exception))
        self.assertIn("blokada", str(e.exception))


class TestZapis(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.korzen = Path(self._tmp.name)
        (self.korzen / "asystenci" / "trener-judo").mkdir(parents=True)

    def tearDown(self):
        self._tmp.cleanup()

    def test_plik_tekstowy_zapisany_bez_zmian(self):
        src = self.korzen / "Mój clip.md"
        src.write_text("---\ntitle: X\n---\nTreść  z   klipera\n", encoding="utf-8")
        wynik = dz.dodaj(self.korzen, "trener-judo", str(src), pobrano=date(2026, 12, 21))
        self.assertEqual(wynik["plik"], "asystenci/trener-judo/zrodla/2026-12-21-moj-clip.md")
        tresc = (self.korzen / wynik["plik"]).read_text(encoding="utf-8")
        self.assertIn("# Mój clip", tresc)
        self.assertIn("## Treść (bez zmian)", tresc)
        self.assertTrue(tresc.endswith("---\ntitle: X\n---\nTreść  z   klipera\n"))

    def test_strona_przez_pobranie(self):
        with mock.patch.object(dz, "pobierz", return_value=STRONA), mock.patch.object(dz, "MIN_ZNAKOW_STRONY", 50):
            wynik = dz.dodaj(self.korzen, "trener-judo", "https://blog.example.com/kumikata",
                             pobrano=date(2026, 12, 21))
        tresc = (self.korzen / wynik["plik"]).read_text(encoding="utf-8")
        self.assertEqual(wynik["tytul"], "Kumikata w 5 krokach")
        self.assertIn("- Link: https://blog.example.com/kumikata", tresc)
        self.assertIn("Krok 2: kołnierz", tresc)

    def test_strona_bez_tresci_to_blad(self):
        with mock.patch.object(dz, "pobierz", return_value="<html><body><p>Client Challenge</p></body></html>"):
            with self.assertRaises(ValueError) as e:
                dz.dodaj(self.korzen, "trener-judo", "https://example.com/x")
        self.assertIn("Web Clipper", str(e.exception))
        self.assertFalse((self.korzen / "asystenci/trener-judo/zrodla").exists())

    def test_pdf(self):
        try:
            import pypdf  # noqa: F401
        except ImportError:
            self.skipTest("brak pypdf")
        from pypdf import PdfWriter
        pdf = self.korzen / "Regulamin zawodów.pdf"
        w = PdfWriter()
        w.add_blank_page(100, 100)
        w.add_metadata({"/Title": "Regulamin", "/Author": "PZJudo"})
        with open(pdf, "wb") as f:
            w.write(f)
        with mock.patch.object(dz, "tekst_pdf_pypdf", return_value="Strona 1\nArt. 1"):
            wynik = dz.dodaj(self.korzen, "trener-judo", str(pdf), pobrano=date(2026, 12, 21))
        tresc = (self.korzen / wynik["plik"]).read_text(encoding="utf-8")
        self.assertIn("# Regulamin", tresc)
        self.assertIn("- Autor: PZJudo", tresc)
        self.assertIn("Art. 1", tresc)

    def test_main_wypisuje_json(self):
        src = self.korzen / "t.txt"
        src.write_text("abc\n", encoding="utf-8")
        with mock.patch.object(dz, "KORZEN", self.korzen), mock.patch("builtins.print") as p:
            kod = dz.main(["trener-judo", str(src), "--tytul", "Notatki z obozu"])
        self.assertEqual(kod, 0)
        out = json.loads(p.call_args[0][0])
        self.assertEqual(out["tytul"], "Notatki z obozu")
        self.assertTrue(out["plik"].startswith("asystenci/trener-judo/zrodla/"))

    def test_main_blad(self):
        with mock.patch.object(dz, "KORZEN", self.korzen), mock.patch("sys.stderr"):
            self.assertEqual(dz.main(["nie-ma", "x.txt"]), 1)


if __name__ == "__main__":
    unittest.main()
