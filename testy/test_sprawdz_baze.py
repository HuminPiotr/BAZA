import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "narzedzia"))

from sprawdz_baze import sprawdz_baze  # noqa: E402


def zrob_asystenta(korzen: Path, nazwa: str, name_w_skillu: str | None = None,
                   index: bool = True, skill: bool = True) -> None:
    folder = korzen / "asystenci" / nazwa
    folder.mkdir(parents=True)
    if index:
        (folder / "INDEX.md").write_text("# Index\n", encoding="utf-8")
    (folder / "skrzynka.md").write_text("# Skrzynka\n", encoding="utf-8")
    if skill:
        sk = korzen / ".claude" / "skills" / nazwa
        sk.mkdir(parents=True)
        (sk / "SKILL.md").write_text(
            f"---\nname: {name_w_skillu or nazwa}\ndescription: Opis\n---\n\n"
            f"Mózg: asystenci/{nazwa}/\n",
            encoding="utf-8",
        )


class TestSprawdzBaze(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.korzen = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_kompletny_asystent_ok(self):
        zrob_asystenta(self.korzen, "x")
        self.assertEqual(sprawdz_baze(self.korzen), [])

    def test_brak_index(self):
        zrob_asystenta(self.korzen, "X", index=False)
        bledy = sprawdz_baze(self.korzen)
        self.assertEqual(len(bledy), 1)
        self.assertIn("asystenci/X/INDEX.md", bledy[0])

    def test_brak_skilla(self):
        zrob_asystenta(self.korzen, "X", skill=False)
        bledy = sprawdz_baze(self.korzen)
        self.assertTrue(any(".claude/skills/X/SKILL.md" in b for b in bledy))

    def test_zla_nazwa_w_frontmatter(self):
        zrob_asystenta(self.korzen, "X", name_w_skillu="Y")
        bledy = sprawdz_baze(self.korzen)
        self.assertTrue(any("name" in b for b in bledy))

    def test_szablon_pomijany(self):
        zrob_asystenta(self.korzen, "_szablon", skill=False)
        self.assertEqual(sprawdz_baze(self.korzen), [])

    def test_brak_sciezki_mozgu_w_skillu(self):
        zrob_asystenta(self.korzen, "x")
        p = self.korzen / ".claude/skills/x/SKILL.md"
        p.write_text("---\nname: x\ndescription: Opis\n---\nnic\n", encoding="utf-8")
        bledy = sprawdz_baze(self.korzen)
        self.assertTrue(any("asystenci/x/" in b for b in bledy))

    def test_skill_bez_folderu_mozgu(self):
        sk = self.korzen / ".claude/skills/nowy"
        sk.mkdir(parents=True)
        (sk / "SKILL.md").write_text(
            "---\nname: nowy\ndescription: Opis\n---\nasystenci/nowy/\n", encoding="utf-8")
        bledy = sprawdz_baze(self.korzen)
        self.assertTrue(any("asystenci/nowy/" in b for b in bledy))

    def test_szablon_skilla_pomijany(self):
        sk = self.korzen / ".claude/skills/_szablon"
        sk.mkdir(parents=True)
        (sk / "SKILL.md").write_text("---\nname: _szablon\ndescription: x\n---\n", encoding="utf-8")
        self.assertEqual(sprawdz_baze(self.korzen), [])


if __name__ == "__main__":
    unittest.main()
