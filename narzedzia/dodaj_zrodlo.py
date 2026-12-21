"""Dodaj źródło: pobiera tekst z YouTube, strony WWW, PDF-u albo pliku tekstowego i zapisuje go bez zmian
w `asystenci/<asystent>/zrodla/` (przez `zapisz_zrodlo.py`, z nagłówkiem: tytuł, link, autor, data).

Działa bez przeglądarki i bez modelu, więc tekst trafia do BAZY słowo w słowo. Uruchamia go aplikacja BAZA
(przycisk „Dodaj źródło”) albo asystent w terminalu. Potem asystent robi „Ingest” (CLAUDE.md, sekcja 3).

- YouTube (youtube.com/watch, youtu.be, shorts, live): napisy (ręczne przed automatycznymi, polskie przed
  angielskimi), kolejno przez bibliotekę `youtube-transcript-api`, program `yt-dlp` albo bezpośrednio z YouTube.
  Najpewniej działa z biblioteką: `pip3 install --user youtube-transcript-api`.
- Strona WWW: treść z <article>, <main> albo <body>, bez menu, stopek i skryptów.
- PDF: tekst przez `pypdf` (`pip3 install --user pypdf`), a na Macu bez instalacji przez PDFKit.
- .txt / .md (np. z Obsidian Web Clipper): zapisany bez zmian.

Użycie:
  python3 narzedzia/dodaj_zrodlo.py <asystent> <link-albo-ścieżka> [--tytul "…"] [--autor "…"]
Wypisuje JSON: {"plik": "asystenci/…/zrodla/….md", "tytul": "…", "znaki": 1234}. Błąd: `BŁĄD: …` i kod 1.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zapisz_zrodlo import zapisz_zrodlo  # noqa: E402

KORZEN = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
JEZYKI = ("pl", "en")
ID_YT = re.compile(r"^[A-Za-z0-9_-]{11}$")


# ---------- rozpoznanie ----------
def id_filmu(url: str) -> Optional[str]:
    u = urllib.parse.urlparse(url.strip())
    host = (u.hostname or "").lower()
    kandydat = None
    if host == "youtu.be":
        kandydat = u.path.strip("/").split("/")[0]
    elif host.endswith("youtube.com") or host.endswith("youtube-nocookie.com"):
        if u.path == "/watch":
            kandydat = urllib.parse.parse_qs(u.query).get("v", [""])[0]
        else:
            m = re.match(r"^/(shorts|live|embed|v)/([^/?#]+)", u.path)
            kandydat = m.group(2) if m else None
    return kandydat if kandydat and ID_YT.match(kandydat) else None


def rodzaj(zrodlo: str) -> str:
    if re.match(r"^https?://", zrodlo.strip(), re.I):
        return "youtube" if id_filmu(zrodlo) else "strona"
    ext = Path(zrodlo).suffix.lower()
    if ext == ".pdf":
        return "pdf"
    if ext in (".txt", ".md", ".markdown", ".srt", ".vtt"):
        return "tekst"
    raise ValueError(f"Nie umiem dodać pliku {Path(zrodlo).name}: obsługuję link, PDF, .txt i .md")


# ---------- sieć ----------
def pobierz(url: str, dane: Optional[bytes] = None, naglowki: Optional[Dict[str, str]] = None) -> str:
    h = {"User-Agent": UA, "Accept-Language": "pl,en;q=0.8", "Cookie": "CONSENT=YES+cb; SOCS=CAI"}
    h.update(naglowki or {})
    req = urllib.request.Request(url, data=dane, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        surowe = r.read()
        kodowanie = r.headers.get_content_charset() or "utf-8"
    return surowe.decode(kodowanie, errors="replace")


# ---------- strona WWW ----------
POMIJANE = {"script", "style", "noscript", "nav", "header", "footer", "aside", "form", "button", "svg",
            "iframe", "template", "select"}
AKAPIT = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "ul", "ol", "table", "figure",
          "section", "article", "main"}
LINIA = {"br", "div", "tr", "li", "dt", "dd", "figcaption"}
PUSTE = {"br", "img", "meta", "link", "input", "hr", "source", "wbr"}


class _Strona(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.meta: Dict[str, str] = {}
        self.tytul = ""
        self.pomin = 0
        self.w_tytule = self.w_head = False
        self.w_body = False
        self.glebokosc = {"article": 0, "main": 0}
        self.bufory: Dict[str, List[str]] = {"article": [], "main": [], "body": []}

    def _bufory(self) -> List[List[str]]:
        b = [self.bufory["body"]]
        b += [self.bufory[k] for k in ("article", "main") if self.glebokosc[k]]
        return b

    def _odstep(self, n: int) -> None:
        for b in self._bufory():
            tekst = "".join(b[-3:])
            while not tekst.endswith("\n" * n) and b:
                b.append("\n")
                tekst += "\n"

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "head":
            self.w_head = True
        elif tag == "body":
            self.w_body = True
        elif tag == "title":
            self.w_tytule = True
        elif tag == "meta":
            klucz = (a.get("property") or a.get("name") or "").lower()
            if klucz and "content" in a and klucz not in self.meta:
                self.meta[klucz] = a["content"].strip()
        elif tag == "time" and "datetime" in a:
            self.meta.setdefault("time", a["datetime"])
        if tag in PUSTE and tag != "br":
            return
        if tag in POMIJANE:
            self.pomin += 1
            return
        if self.pomin:
            return
        if tag in self.glebokosc:
            self.glebokosc[tag] += 1
        if tag in AKAPIT:
            self._odstep(2)
        elif tag in LINIA:
            self._odstep(1)
        if tag == "li":
            for b in self._bufory():
                b.append("- ")

    def handle_endtag(self, tag):
        if tag == "head":
            self.w_head = False
        elif tag == "title":
            self.w_tytule = False
        if tag in POMIJANE:
            self.pomin = max(0, self.pomin - 1)
            return
        if self.pomin:
            return
        if tag in AKAPIT:
            self._odstep(2)
        elif tag in LINIA:
            self._odstep(1)
        if tag in self.glebokosc and self.glebokosc[tag]:
            self.glebokosc[tag] -= 1

    def handle_data(self, data):
        if self.w_tytule:
            self.tytul += data
            return
        if self.pomin or self.w_head:
            return
        data = re.sub(r"\s+", " ", data.replace("\xa0", " "))
        for b in self._bufory():
            if data.strip() or (b and not b[-1].endswith((" ", "\n"))):
                b.append(data)


def _sprzataj(czesci: List[str]) -> str:
    linie = [ln.strip() for ln in "".join(czesci).split("\n")]
    tekst = "\n".join(linie)
    tekst = re.sub(r"\n{3,}", "\n\n", tekst).strip()
    return re.sub(r"^- \n+", "- ", tekst, flags=re.M)


def ze_strony_html(tresc: str, link: str) -> dict:
    p = _Strona()
    p.feed(tresc)
    p.close()
    tekst = ""
    for k in ("article", "main", "body"):
        tekst = _sprzataj(p.bufory[k])
        if len(tekst) > 0:
            break
    m = p.meta
    data = m.get("article:published_time") or m.get("date") or m.get("dc.date") or m.get("time") or ""
    return {
        "tytul": html.unescape(m.get("og:title") or p.tytul.strip() or link),
        "link": link,
        "autor": m.get("author") or m.get("article:author") or "",
        "data": data[:10],
        "tekst": tekst + "\n",
        "rodzaj_tresci": "Treść strony",
    }


MIN_ZNAKOW_STRONY = 200


def ze_strony(url: str) -> dict:
    dane = ze_strony_html(pobierz(url), url)
    if len(dane["tekst"].strip()) < MIN_ZNAKOW_STRONY:
        raise ValueError("Strona nie oddała treści bez przeglądarki (wymaga JavaScriptu albo logowania). "
                         "Zapisz ją w Obsidianie przez Web Clipper i dodaj jako plik .md.")
    return dane


# ---------- YouTube ----------
def czas(s: float) -> str:
    s = int(s)
    g, m, sek = s // 3600, s % 3600 // 60, s % 60
    return f"{g}:{m:02d}:{sek:02d}" if g else f"{m}:{sek:02d}"


def z_napisow_xml(xml: str) -> str:
    korzen = ET.fromstring(xml.encode("utf-8") if xml.startswith("<?xml") else xml)
    linie = []
    for el in korzen.iter():
        if el.tag in ("text", "p"):
            start = float(el.get("start") or (int(el.get("t", "0")) / 1000))
            t = html.unescape("".join(el.itertext()))
            t = re.sub(r"\s+", " ", t).strip()
            if t:
                linie.append(f"{czas(start)} {t}")
    return "\n".join(linie)


def z_vtt(vtt: str) -> str:
    linie, ostatni = [], None
    for blok in re.split(r"\n\s*\n", vtt.replace("\r", "")):
        wiersze = blok.strip().split("\n")
        idx = next((i for i, w in enumerate(wiersze) if "-->" in w), None)
        if idx is None:
            continue
        start = wiersze[idx].split("-->")[0].strip()
        h, m, s = (["0"] + start.replace(",", ".").split(":"))[-3:]
        sek = int(h) * 3600 + int(m) * 60 + float(s)
        tekst = " ".join(re.sub(r"<[^>]+>", "", w) for w in wiersze[idx + 1:])
        tekst = re.sub(r"\s+", " ", html.unescape(tekst)).strip()
        if not tekst or tekst == ostatni:
            continue
        ostatni = tekst
        linie.append(f"{czas(sek)} {tekst}")
    return "\n".join(linie)


def wybierz_sciezke(sciezki: List[dict]) -> Optional[dict]:
    """Ręczne napisy przed automatycznymi, polskie, potem angielskie, potem jakiekolwiek."""
    if not sciezki:
        return None

    def ocena(s: dict) -> Tuple[int, int]:
        jezyk = (s.get("languageCode") or "").split("-")[0]
        poz = JEZYKI.index(jezyk) if jezyk in JEZYKI else len(JEZYKI)
        return (s.get("kind") == "asr", poz)

    return sorted(sciezki, key=ocena)[0]


def meta_youtube(vid: str) -> dict:
    try:
        url = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
            f"https://www.youtube.com/watch?v={vid}")
        d = json.loads(pobierz(url))
        return {"tytul": d.get("title", ""), "autor": d.get("author_name", "")}
    except Exception:
        return {}


def _yt_biblioteka(vid: str) -> str:
    from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore

    api = YouTubeTranscriptApi()
    lista = api.list(vid) if hasattr(api, "list") else YouTubeTranscriptApi.list_transcripts(vid)
    sciezki = [{"languageCode": t.language_code, "kind": "asr" if t.is_generated else "", "t": t} for t in lista]
    wybrana = wybierz_sciezke(sciezki)
    if not wybrana:
        raise RuntimeError("film nie ma napisów")
    fragmenty = wybrana["t"].fetch()
    wiersze = []
    for f in fragmenty:
        tekst = f.text if hasattr(f, "text") else f["text"]
        start = f.start if hasattr(f, "start") else f["start"]
        tekst = re.sub(r"\s+", " ", tekst).strip()
        if tekst:
            wiersze.append(f"{czas(start)} {tekst}")
    return "\n".join(wiersze)


def _yt_dlp(vid: str) -> str:
    program = shutil.which("yt-dlp")
    if not program:
        raise RuntimeError("brak programu yt-dlp")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([program, "--skip-download", "--write-subs", "--write-auto-subs", "--sub-format", "vtt",
                        "--sub-langs", "pl.*,en.*", "-o", f"{tmp}/%(id)s", "--",
                        vid], capture_output=True, text=True, timeout=120, check=False)
        pliki = sorted(Path(tmp).glob("*.vtt"))
        if not pliki:
            raise RuntimeError("yt-dlp nie pobrał napisów")
        pliki.sort(key=lambda p: (0 if ".pl" in p.name else 1, "orig" in p.name))
        return z_vtt(pliki[0].read_text(encoding="utf-8"))


def _yt_bezposrednio(vid: str) -> str:
    strona = pobierz(f"https://www.youtube.com/watch?v={vid}")
    klucz = re.search(r'"INNERTUBE_API_KEY":\s*"([^"]+)"', strona)
    if not klucz:
        raise RuntimeError("YouTube nie zwrócił strony filmu (zgoda na cookies albo blokada)")
    cialo = json.dumps({"context": {"client": {"clientName": "ANDROID", "clientVersion": "20.10.38"}},
                        "videoId": vid}).encode("utf-8")
    odp = json.loads(pobierz(f"https://www.youtube.com/youtubei/v1/player?key={klucz.group(1)}", cialo,
                             {"Content-Type": "application/json"}))
    sciezki = (odp.get("captions", {}).get("playerCaptionsTracklistRenderer", {}).get("captionTracks") or [])
    wybrana = wybierz_sciezke(sciezki)
    if not wybrana:
        raise RuntimeError("film nie ma napisów albo YouTube ich nie udostępnił")
    xml = pobierz(re.sub(r"&fmt=[^&]*", "", wybrana["baseUrl"]))
    if not xml.strip():
        raise RuntimeError("YouTube zwrócił puste napisy")
    return z_napisow_xml(xml)


METODY_YT: List[Tuple[str, Callable[[str], str]]] = [
    ("youtube-transcript-api", _yt_biblioteka),
    ("yt-dlp", _yt_dlp),
    ("bezpośrednio", _yt_bezposrednio),
]


def z_youtube(url: str) -> dict:
    vid = id_filmu(url)
    if not vid:
        raise ValueError("To nie jest link do filmu z YouTube")
    bledy = []
    tekst = ""
    for nazwa, metoda in METODY_YT:
        try:
            tekst = metoda(vid)
            if tekst.strip():
                break
        except Exception as e:  # każda metoda może zawieść inaczej; próbujemy następnej
            bledy.append(f"{nazwa}: {e}")
    if not tekst.strip():
        raise ValueError("Nie udało się pobrać napisów (" + "; ".join(bledy) + "). Zainstaluj w Terminalu: "
                         "pip3 install --user youtube-transcript-api  i spróbuj jeszcze raz. Ostatecznie wklej "
                         "transkrypcję jako plik .txt.")
    m = meta_youtube(vid)
    return {"tytul": m.get("tytul") or f"Film {vid}", "link": f"https://www.youtube.com/watch?v={vid}",
            "autor": m.get("autor", ""), "data": "", "tekst": tekst + "\n", "rodzaj_tresci": "Transkrypt"}


# ---------- PDF ----------
def meta_pdf_pypdf(sciezka: Path) -> dict:
    from pypdf import PdfReader  # type: ignore

    info = PdfReader(str(sciezka)).metadata or {}
    data = str(info.get("/CreationDate") or "")
    m = re.match(r"D:(\d{4})(\d{2})(\d{2})", data)
    return {"tytul": str(info.get("/Title") or "").strip(), "autor": str(info.get("/Author") or "").strip(),
            "data": f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else ""}


def tekst_pdf_pypdf(sciezka: Path) -> str:
    from pypdf import PdfReader  # type: ignore

    strony = [s.extract_text() or "" for s in PdfReader(str(sciezka)).pages]
    return "\n\n".join(f"[strona {i}]\n{t.strip()}" for i, t in enumerate(strony, 1) if t.strip())


JXA_PDF = """ObjC.import('PDFKit');
function run(argv) {
  var d = $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(argv[0]));
  if (!d || d.isNil()) return '';
  var out = [];
  for (var i = 0; i < d.pageCount; i++) {
    var s = d.pageAtIndex(i).string;
    var t = (s && !s.isNil()) ? s.js.trim() : '';
    if (t) out.push('[strona ' + (i + 1) + ']\\n' + t);
  }
  return out.join('\\n\\n');
}"""


def tekst_pdf_macos(sciezka: Path) -> str:
    if not shutil.which("osascript"):
        raise RuntimeError("brak pypdf, a to nie jest Mac")
    r = subprocess.run(["osascript", "-l", "JavaScript", "-e", JXA_PDF, str(sciezka)],
                       capture_output=True, text=True, timeout=120, check=False)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or "PDFKit nie odczytał pliku")
    return r.stdout.rstrip("\n")


def z_pdf(sciezka: Path) -> dict:
    meta: dict = {}
    try:
        meta = meta_pdf_pypdf(sciezka)
        tekst = tekst_pdf_pypdf(sciezka)
    except ImportError:
        tekst = tekst_pdf_macos(sciezka)
    if not tekst.strip():
        raise ValueError("PDF nie ma warstwy tekstowej (to skan?). Potrzebny OCR, na razie nie obsługuję.")
    return {"tytul": meta.get("tytul") or sciezka.stem, "link": f"plik: {sciezka.name}",
            "autor": meta.get("autor", ""), "data": meta.get("data", ""), "tekst": tekst + "\n",
            "rodzaj_tresci": "Treść PDF"}


# ---------- całość ----------
def dodaj(korzen: Path, asystent: str, zrodlo: str, tytul: Optional[str] = None, autor: Optional[str] = None,
          pobrano: Optional[date] = None) -> dict:
    if not (korzen / "asystenci" / asystent).is_dir() or asystent.startswith(("_", ".")):
        raise ValueError(f"Nie ma asystenta asystenci/{asystent}/")
    r = rodzaj(zrodlo)
    if r == "youtube":
        dane = z_youtube(zrodlo)
    elif r == "strona":
        dane = ze_strony(zrodlo.strip())
    else:
        sciezka = Path(zrodlo).expanduser()
        if not sciezka.is_file():
            raise ValueError(f"Nie ma pliku {sciezka}")
        if r == "pdf":
            dane = z_pdf(sciezka)
        else:
            dane = {"tytul": sciezka.stem, "link": f"plik: {sciezka.name}", "autor": "", "data": "",
                    "tekst": sciezka.read_text(encoding="utf-8"), "rodzaj_tresci": "Treść"}
    if tytul:
        dane["tytul"] = tytul
    if autor:
        dane["autor"] = autor
    p = zapisz_zrodlo(korzen, asystent, dane, pobrano)
    return {"plik": p.relative_to(korzen).as_posix(), "tytul": dane["tytul"], "znaki": len(dane["tekst"])}


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Dodaj źródło (YouTube, strona, PDF, tekst) do mózgu asystenta.")
    ap.add_argument("asystent")
    ap.add_argument("zrodlo", help="link albo ścieżka do pliku .pdf/.txt/.md")
    ap.add_argument("--tytul")
    ap.add_argument("--autor")
    a = ap.parse_args(argv)
    try:
        wynik = dodaj(KORZEN, a.asystent, a.zrodlo, a.tytul, a.autor)
    except (ValueError, RuntimeError, OSError) as e:
        print(f"BŁĄD: {e}", file=sys.stderr)
        return 1
    print(json.dumps(wynik, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
