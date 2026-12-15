"""Silent gaps removed from the VO (original time, seconds removed); shared by audio.py."""
CUTS = [(0.10, 0.45), (16.85, 0.23), (22.78, 0.36), (25.16, 0.15)]


def warp(t):
    out = t
    for cs, ln in CUTS:
        if t >= cs + ln:
            out -= ln
        elif t > cs:
            out -= t - cs
    return out
