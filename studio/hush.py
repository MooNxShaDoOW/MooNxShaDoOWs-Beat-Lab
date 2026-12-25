"""scipy's lfilter, quick on silence too.

A filter that rings out into silence goes on counting with numbers far below anything a sound file can hold (under 1e-307), and the processor works
those out many times slower than normal ones: most parts of a beat rest somewhere, so half of the filtering time went into nothing. While a filter runs
here, such numbers count as zero. Every sample stays the same: one of 32 bits ends at 1e-45."""
import ctypes
import os

FLUSH, MASK = 0x01000000, 0x03000000             # _DN_FLUSH, _MCW_DN (Microsoft's float.h); the setting belongs to the running thread only
try:
    _set = ctypes.CDLL("ucrtbase")._controlfp_s if os.name == "nt" else None
    if _set is not None:
        _set.argtypes, _set.restype = [ctypes.POINTER(ctypes.c_uint), ctypes.c_uint, ctypes.c_uint], ctypes.c_int
except Exception:
    _set = None


def lfilter(b, a, x, axis=-1):
    import numpy as np
    from scipy.signal import lfilter as lf
    x = np.asarray(x, np.float64)                                             # (scipy's own first step; done before the switch, so the quietest samples stay)
    if _set is None:
        return lf(b, a, x, axis=axis)
    was = ctypes.c_uint(0)
    if _set(ctypes.byref(was), 0, 0):
        return lf(b, a, x, axis=axis)
    now = ctypes.c_uint(0)
    _set(ctypes.byref(now), FLUSH, MASK)
    try:
        return lf(b, a, x, axis=axis)
    finally:
        _set(ctypes.byref(now), was.value & MASK, MASK)
