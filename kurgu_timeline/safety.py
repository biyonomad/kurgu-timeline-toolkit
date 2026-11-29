import math


def number(value, name, lo=0, hi=1e9):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not lo <= value <= hi:
        raise ValueError(f'{name}: {lo}–{hi} arasında sonlu sayı gerekli.')
    return value
