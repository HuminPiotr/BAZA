// Pobiera transkrypt filmu z YouTube. Uruchom w przeglądarce (np. narzędziem javascript Claude),
// na otwartej stronie filmu youtube.com/watch?v=... Wynik: JSON dla narzedzia/zapisz_zrodlo.py.
// YouTube blokuje pobieranie napisów spoza przeglądarki, więc skrypt otwiera panel „Wyświetl transkrypcję”
// i czyta go ze strony. Działa dla filmów z napisami (także automatycznymi).
(async () => {
  const czekaj = (ms) => new Promise((r) => setTimeout(r, ms));
  const segmenty = () => [...document.querySelectorAll(
    'ytd-transcript-segment-renderer, transcript-segment-view-model')];
  if (!segmenty().length) {
    document.querySelector('tp-yt-paper-button#expand, #description-inline-expander #expand')?.click();
    await czekaj(1000);
    const przycisk = [...document.querySelectorAll('button')].find((b) =>
      /transkrypcj|transcript/i.test(b.innerText || b.getAttribute('aria-label') || ''));
    if (!przycisk) return JSON.stringify({ blad: 'Nie znalazłem przycisku transkrypcji (film bez napisów?)' });
    przycisk.click();
    for (let i = 0; i < 20 && !segmenty().length; i++) await czekaj(500);
  }
  const linie = segmenty().map((s) => {
    const czas = s.querySelector('.segment-timestamp, .ytwTranscriptSegmentViewModelTimestamp')?.innerText.trim();
    const tekst = s.querySelector('.segment-text, span[role="text"], .ytAttributedStringHost')?.innerText.trim();
    return czas && tekst ? `${czas} ${tekst}` : s.innerText.replace(/\s+/g, ' ').trim();
  });
  if (!linie.length) return JSON.stringify({ blad: 'Panel transkrypcji jest pusty' });
  const d = window.ytInitialPlayerResponse?.videoDetails || {};
  const mf = window.ytInitialPlayerResponse?.microformat?.playerMicroformatRenderer || {};
  const id = d.videoId || new URL(location.href).searchParams.get('v');
  return JSON.stringify({
    tytul: d.title || document.title.replace(/ - YouTube$/, ''),
    link: `https://www.youtube.com/watch?v=${id}`,
    autor: d.author || '',
    data: (mf.publishDate || mf.uploadDate || '').slice(0, 10),
    tekst: linie.join('\n'),
  });
})()
