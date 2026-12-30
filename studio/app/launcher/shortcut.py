"""Puts the shortcut to "ShaDoOWs Studio.exe" on the Desktop and in the Start menu (build_app.bat): shortcut.py [folder ...]
Straight through Windows' own Unicode functions: a script written by cmd lost every letter that isn't in the PC's own code page, and then there was no shortcut."""
import ctypes
import os
import sys
import uuid
from ctypes import wintypes

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME, OLD = "MooNxShaDoOW's Beat Lab.lnk", "ShaDoOW's Studio.lnk"
DESKTOP, PROGRAMS = "B4BFCC3A-DB2C-424C-B029-7FE99A87C641", "A77F5D77-2E2B-44C3-A6A2-ABA601054A51"


def _id(text):
    return (ctypes.c_ubyte * 16).from_buffer_copy(uuid.UUID(text).bytes_le)


def places() -> list:
    """This user's Desktop and Start menu, wherever they are (OneDrive moves the Desktop)."""
    out, sh = [], ctypes.WinDLL("shell32")
    for k in (DESKTOP, PROGRAMS):
        p = ctypes.c_void_p()
        if sh.SHGetKnownFolderPath(_id(k), 0, None, ctypes.byref(p)) == 0:
            out.append(ctypes.wstring_at(p.value))
        ctypes.WinDLL("ole32").CoTaskMemFree(p)
    return out


def there(folders=None) -> list:
    """The shortcuts to this copy that exist."""
    return [p for p in (os.path.join(f, NAME) for f in (places() if folders is None else folders)) if _target(p) == os.path.normcase(os.path.join(APP, "ShaDoOWs Studio.exe"))]


def _link():
    """(IShellLinkW, IPersistFile, how to call them, how to let them go)"""
    ole, P = ctypes.OleDLL("ole32"), ctypes.c_void_p

    def call(obj, i, *a, types=()):
        return ctypes.WINFUNCTYPE(ctypes.HRESULT, P, *types)(ctypes.cast(ctypes.cast(obj, ctypes.POINTER(P))[0], ctypes.POINTER(P))[i])(obj, *a)

    def done():
        for o in (pf, sl):
            if o:
                ctypes.WINFUNCTYPE(ctypes.c_ulong, P)(ctypes.cast(ctypes.cast(o, ctypes.POINTER(P))[0], ctypes.POINTER(P))[2])(o)
        ole.CoUninitialize()
    ole.CoInitialize(None)
    sl, pf = P(), P()
    ole.CoCreateInstance(_id("00021401-0000-0000-C000-000000000046"), None, 1, _id("000214F9-0000-0000-C000-000000000046"), ctypes.byref(sl))
    call(sl, 0, _id("0000010B-0000-0000-C000-000000000046"), ctypes.byref(pf), types=(P, P))
    return sl, pf, call, done


def _target(link) -> str:
    """What a shortcut opens, "" if it can't be read."""
    if not os.path.isfile(link):
        return ""
    try:
        sl, pf, call, done = _link()
    except OSError:
        return ""
    try:
        t = ctypes.create_unicode_buffer(1024)
        call(pf, 5, link, 0, types=(wintypes.LPCWSTR, wintypes.DWORD))        # Load
        call(sl, 3, t, 1024, None, 4, types=(wintypes.LPWSTR, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD))   # GetPath
        return os.path.normcase(t.value)
    except OSError:
        return ""
    finally:
        done()


def save(link, target, icon, about):
    W = wintypes.LPCWSTR
    sl, pf, call, done = _link()
    try:
        call(sl, 20, target, types=(W,))                                      # SetPath
        call(sl, 9, os.path.dirname(target), types=(W,))                      # SetWorkingDirectory
        call(sl, 17, icon, 0, types=(W, ctypes.c_int))                        # SetIconLocation
        call(sl, 7, about, types=(W,))                                        # SetDescription
        call(pf, 6, link, True, types=(W, wintypes.BOOL))                     # Save
    finally:
        done()


def main(folders) -> int:
    exe, made = os.path.join(APP, "ShaDoOWs Studio.exe"), 0
    for f in folders or places():
        try:
            if _target(os.path.join(f, OLD)) == os.path.normcase(exe):        # its name before version 1.0
                os.remove(os.path.join(f, OLD))
            save(os.path.join(f, NAME), exe, os.path.join(APP, "app.ico"), NAME[:-4])
            made += 1
        except OSError as e:
            print(f"No shortcut in {f}: {e}")
    return 0 if made else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
