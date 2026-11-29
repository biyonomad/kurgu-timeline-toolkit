import math
import unicodedata


def clean_text(text):
    # Keep spoken meaning and Turkish letters; no speculative synonym rewriting.
    return ''.join(c for c in str(text) if unicodedata.category(c) != 'Cf').replace('\u00a0', ' ').strip()


def mmss(seconds):
    seconds = int(seconds)
    return f'{seconds//3600}:{seconds//60%60:02}:{seconds%60:02}' if seconds >= 3600 else f'{seconds//60:02}:{seconds%60:02}'


def resolve_chapters(chapters, total, intervals=None):
    """YouTube bölümleri: start (final sn) veya src_time/at_item (kaynağa bağlı) çapası -> tam saniye.
    YouTube kuralları: ilk bölüm 00:00, en az üç bölüm, her bölüm en az 10 sn. Hata ayrıntılı döner."""
    from .timemap import resolve
    if not chapters:
        return []
    if not isinstance(chapters, list):
        raise ValueError('publication.youtube.chapters liste olmalı.')
    out = []
    for i, c in enumerate(chapters):
        if not isinstance(c, dict) or not isinstance(c.get('title'), str) or not clean_text(c['title']):
            raise ValueError(f'Bölümler: {i+1}. bölümde başlık gerekli.')
        t = resolve(c, intervals, total, f'chapter[{i}]')
        # Açık final saniyesi eski davranışla tabana yuvarlanır; kaynağa bağlı çapa bir sonraki tam saniyeye
        # yuvarlanır ki YouTube bölümü önceki parçanın kuyruğunda başlamasın.
        whole = int(t) if 'start' in c else math.ceil(t - 1e-6)
        out.append({'title': clean_text(c['title']), 'start': whole})
    problems = []
    if len(out) < 3:
        problems.append(f'{len(out)} bölüm var')
    if out[0]['start'] != 0:
        problems.append(f'ilk bölüm {mmss(out[0]["start"])} başlıyor')
    starts = [c['start'] for c in out]
    for k, (a, b) in enumerate(zip(starts, starts[1:] + [total])):
        if b - a < 10:
            problems.append(f'{k+1}. bölüm "{out[k]["title"]}" {mmss(a)} başlıyor, {b-a:.1f} sn sürüyor')
    if problems:
        raise ValueError('Bölümler: ilk başlangıç 0, en az üç bölüm ve her bölüm en az 10 saniye olmalı. '
                         f'Hesaplanan final {total:.1f} sn ({mmss(total)}). Sorun: ' + '; '.join(problems) +
                         '. Bölüm zamanını eski çizelgeden tahmin etme; {"at_item": k} veya {"src_time": kaynak_sn} kullan.')
    return out
