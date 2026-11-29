"""Tek zaman sözleşmesi: kaynak saniyesi <-> final saniyesi/karesi.

timeline.json 'intervals' listesi (src_s, src_e, out_s, out_e, speed, item) tek gerçek kaynaktır.
Kesim, hız, tekrar kullanılan kaynak aralığı ve yeniden sıralamada aynı kural uygulanır:
- Bir kaynak anı birden çok aralıkta görünebilir; 'item' verilirse o keep öğesinin aralığı, yoksa finalde en erken görüneni seçilir.
- Ham Whisper zamanları (words.raw.json) değişmez; burada yalnız gösterim/plan zamanı çevrilir.
"""
import math

FPS = 30
EPS = 1e-3


def to_frame(t, fps=FPS):
    return int(math.floor(t * fps + 1e-6))


def src_to_out(intervals, t, item=None, snap_s=0.0):
    """Kaynak saniyesini final saniyesine çevirir. Kesilmiş bölgede ise snap_s içinde kalan
    bir sonraki kaynak aralığının başına oturur; yoksa None."""
    cands = [iv for iv in intervals if (item is None or iv.get('item') == item)
             and iv['src_s'] - EPS <= t <= iv['src_e'] + EPS]
    if cands:
        iv = min(cands, key=lambda iv: iv['out_s'])
        return round(iv['out_s'] + max(0.0, t - iv['src_s']) / iv.get('speed', 1), 4)
    if snap_s > 0:
        nxt = [iv for iv in intervals if (item is None or iv.get('item') == item) and 0 <= iv['src_s'] - t <= snap_s]
        if nxt:
            return round(min(nxt, key=lambda iv: (iv['src_s'], iv['out_s']))['out_s'], 4)
    return None


def out_to_src(intervals, t):
    """Final saniyesini kaynak saniyesine çevirir (son kare dahil)."""
    for iv in intervals:
        if iv['out_s'] - EPS <= t < iv['out_e']:
            return round(iv['src_s'] + max(0.0, t - iv['out_s']) * iv.get('speed', 1), 4)
    if intervals and abs(t - intervals[-1]['out_e']) <= EPS:
        iv = intervals[-1]
        return round(iv['src_e'], 4)
    return None


def item_start(intervals, item):
    hits = [iv['out_s'] for iv in intervals if iv.get('item') == item]
    return min(hits) if hits else None


def resolve(anchor, intervals, total, label='zaman'):
    """Plan çapası -> final saniyesi. Çapa biçimleri:
    {"start": final_sn} | {"src_time": kaynak_sn, "item"?: k} | {"at_item": k, "offset"?: sn}"""
    from .safety import number
    if 'start' in anchor:
        v = anchor['start']
        if not isinstance(v, bool) and isinstance(v, (int, float)) and v > total:
            raise ValueError(f'Bölümler: {label} {v} sn başlıyor ama hesaplanan final {total:.1f} sn. '
                             'Zamanı eski çizelgeden tahmin etme; {"at_item": k} veya {"src_time": kaynak_sn} kullan.')
        return number(v, f'{label}.start', hi=total)
    if intervals is None:
        raise ValueError(f'{label}: kaynağa bağlı zaman için zaman çizelgesi gerekli.')
    if 'at_item' in anchor:
        k = anchor['at_item']
        if isinstance(k, bool) or not isinstance(k, int):
            raise ValueError(f'{label}.at_item: tam sayı gerekli.')
        t = item_start(intervals, k)
        if t is None:
            raise ValueError(f'{label}: keep[{k}] finalde görünmüyor.')
        t += number(anchor.get('offset', 0), f'{label}.offset', -60, 3600)
    elif 'src_time' in anchor:
        number(anchor['src_time'], f'{label}.src_time')
        t = src_to_out(intervals, anchor['src_time'], anchor.get('item'), snap_s=2.0)
        if t is None:
            raise ValueError(f'{label}: kaynak {anchor["src_time"]} sn finalde kesilmiş (2 sn içinde kalan parça yok).')
    else:
        raise ValueError(f'{label}: start, src_time veya at_item gerekli.')
    if not 0 <= t <= total + EPS:
        raise ValueError(f'{label}: çözülen final zamanı {t:.2f} sn, final {total:.2f} sn dışında.')
    return round(min(t, total), 4)
