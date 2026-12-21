import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "narzedzia"))

from higiena import higiena  # noqa: E402


class TestHigiena(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.korzen = Path(self._tmp.name)
        self.mozg = self.korzen / "asystenci" / "x"
        self.pisz("INDEX.md", "# Mapa\n\n- [[profil]] — o mnie\n- [[skrzynka]] — poczta\n")
        self.pisz("profil.md", "# Profil\nTreść.\n")
        self.pisz("skrzynka.md", "# Skrzynka\n")

    def tearDown(self):
        self._tmp.cleanup()

    def pisz(self, sciezka: str, tresc: str, mozg: Path | None = None) -> Path:
        p = (mozg or self.mozg) / sciezka
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(tresc, encoding="utf-8")
        return p

    def test_czysty_mozg_bez_uwag(self):
        self.assertEqual(higiena(self.korzen), [])

    # --- martwe linki ---
    def test_martwy_link(self):
        self.pisz("profil.md", "Zobacz [[wiedza/nie-ma-takiej]].\n")
        uwagi = higiena(self.korzen)
        self.assertEqual(len(uwagi), 1)
        self.assertIn("martwy link [[wiedza/nie-ma-takiej]]", uwagi[0])
        self.assertIn("asystenci/x/profil.md", uwagi[0])

    def test_link_po_nazwie_pliku_jak_w_obsidianie(self):
        self.pisz("wiedza/uchi-mata.md", "# Uchi mata\nŹródło: [[zrodla/2026-12-21-film]]\n")
        self.pisz("zrodla/2026-12-21-film.md", "# Film\n")
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- [[wiedza/uchi-mata]] — rzut\n"
                  "- [[uchi-mata|alias]] i [[profil#Cele]]\n")
        self.pisz("profil.md", "# Profil\nUlubiony rzut: [[uchi-mata]].\n")
        self.assertEqual(higiena(self.korzen), [])

    def test_linki_w_kodzie_pomijane(self):
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- `[[wiedza/slug]]` — wzór\n"
                  "```\n[[cos/innego]]\n```\n")
        self.assertEqual(higiena(self.korzen), [])

    def test_rozmowy_i_zrodla_nie_sa_sprawdzane_pod_katem_linkow(self):
        self.pisz("rozmowy/2026-12-21-1200.md", "Mówiłem o [[czyms]].\n")
        self.pisz("zrodla/2026-12-21-film.md", "Transkrypt z [[nawiasami]].\n")
        self.assertEqual(higiena(self.korzen), [])

    def test_wspolne_tez_sprawdzane(self):
        (self.korzen / "wspolne").mkdir()
        (self.korzen / "wspolne" / "o-mnie.md").write_text("[[brak]]\n", encoding="utf-8")
        uwagi = higiena(self.korzen)
        self.assertTrue(any("wspolne/o-mnie.md" in u and "[[brak]]" in u for u in uwagi))

    # --- puste pliki ---
    def test_pusty_plik(self):
        self.pisz("wiedza/pusta.md", "  \n\n")
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- [[wiedza/pusta]]\n")
        uwagi = higiena(self.korzen)
        self.assertEqual(len(uwagi), 1)
        self.assertIn("pusty plik", uwagi[0])

    # --- brak w INDEX ---
    def test_notatka_wiedzy_spoza_index(self):
        self.pisz("wiedza/seoi-nage.md", "# Seoi nage\nTreść.\n")
        uwagi = higiena(self.korzen)
        self.assertEqual(len(uwagi), 1)
        self.assertIn("asystenci/x/wiedza/seoi-nage.md", uwagi[0])
        self.assertIn("INDEX.md", uwagi[0])

    def test_pojedynczy_plik_spoza_index(self):
        self.pisz("cele.md", "# Cele\nTreść.\n")
        uwagi = higiena(self.korzen)
        self.assertEqual(len(uwagi), 1)
        self.assertIn("asystenci/x/cele.md", uwagi[0])

    def test_podfolder_wiedzy_opisany_wzorcem(self):
        self.pisz("wiedza/strategie/zawody.md", "# Plan\nTreść.\n")
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- `wiedza/strategie/` — strategie\n")
        self.assertEqual(higiena(self.korzen), [])

    def test_wzmianka_o_calym_folderze_wiedza_nie_wystarcza(self):
        self.pisz("wiedza/kumikata.md", "# Kumikata\nTreść.\n")
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- notatki w `wiedza/`\n")
        uwagi = higiena(self.korzen)
        self.assertTrue(any("wiedza/kumikata.md" in u for u in uwagi))

    def test_pliki_datowane_nie_wymagaja_linii_w_index(self):
        for f in ("dni/2026-12-21.md", "treningi/2026-12-21.md", "projekty/baza.md",
                  "wydania/2026-12-21.md", "tygodnie/2026-W52.md"):
            self.pisz(f, "# Coś\nTreść.\n")
        self.assertEqual(higiena(self.korzen), [])

    def test_szablon_pomijany(self):
        szablon = self.korzen / "asystenci" / "_szablon"
        self.pisz("INDEX.md", "[[nie-istnieje]]\n", mozg=szablon)
        self.pisz("cos.md", "", mozg=szablon)
        self.assertEqual(higiena(self.korzen), [])

    # --- sieroty ---
    def test_sierota_tylko_w_index(self):
        self.pisz("wiedza/kumikata.md", "# Kumikata\nTreść.\n")
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- [[log]]\n- [[wiedza/kumikata]] — chwyt\n")
        self.pisz("log.md", "## [2026-12-21] ingest | Film\n- zmienione: [[wiedza/kumikata]]\n")
        uwagi = higiena(self.korzen)
        self.assertEqual(len(uwagi), 1)
        self.assertIn("asystenci/x/wiedza/kumikata.md", uwagi[0])
        self.assertIn("sierota", uwagi[0])

    def test_link_z_innej_notatki_lub_treningu_wystarcza(self):
        self.pisz("wiedza/kumikata.md", "# Kumikata\nZob. [[uchi-mata]].\n")
        self.pisz("wiedza/uchi-mata.md", "# Uchi mata\nZacznij od [[wiedza/kumikata|chwytu]].\n")
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- [[wiedza/kumikata]]\n- [[wiedza/uchi-mata]]\n")
        self.assertEqual(higiena(self.korzen), [])

    def test_link_do_samej_siebie_i_z_rozmowy_sie_nie_liczy(self):
        self.pisz("wiedza/kumikata.md", "# Kumikata\nTa notatka: [[kumikata]].\n")
        self.pisz("rozmowy/2026-12-21-1200.md", "Mówiliśmy o [[kumikata]].\n")
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- [[wiedza/kumikata]]\n")
        uwagi = higiena(self.korzen)
        self.assertEqual(len(uwagi), 1)
        self.assertIn("sierota", uwagi[0])

    def test_notatka_spoza_index_nie_jest_dodatkowo_sierota(self):
        self.pisz("wiedza/seoi-nage.md", "# Seoi nage\nTreść.\n")
        uwagi = higiena(self.korzen)
        self.assertEqual(len(uwagi), 1)
        self.assertNotIn("sierota", uwagi[0])

    # --- duplikaty ---
    def test_duplikat(self):
        tekst = "# Uchi mata\n" + "Długi opis techniki, który powtarza się słowo w słowo. " * 5
        self.pisz("wiedza/a.md", tekst)
        self.pisz("wiedza/b.md", tekst + "\n\n")
        self.pisz("profil.md", "# Profil\n[[wiedza/a]] i [[wiedza/b]]\n")
        self.pisz("INDEX.md", "- [[profil]]\n- [[skrzynka]]\n- [[wiedza/a]]\n- [[wiedza/b]]\n")
        uwagi = higiena(self.korzen)
        self.assertEqual(len(uwagi), 1)
        self.assertIn("duplikat", uwagi[0])
        self.assertIn("wiedza/a.md", uwagi[0])
        self.assertIn("wiedza/b.md", uwagi[0])

    def test_krotkie_identyczne_pliki_to_nie_duplikaty(self):
        inny = self.korzen / "asystenci" / "y"
        self.pisz("INDEX.md", "- [[skrzynka]]\n", mozg=inny)
        self.pisz("skrzynka.md", "# Skrzynka\n", mozg=inny)
        self.assertEqual(higiena(self.korzen), [])


if __name__ == "__main__":
    unittest.main()
