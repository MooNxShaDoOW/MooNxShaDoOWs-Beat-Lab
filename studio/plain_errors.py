"""What went wrong, in one plain sentence that ends with something to do. The technical text goes to logs/errors.log, never on the screen."""
import errno
import linecache
import os
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
HELD = "Windows won't let Beat Lab use that file. Close other programs that have it open, then try again."
FULL = "The disk is full. Free some space, then try again."
MEMORY = "The PC ran out of memory. Close other programs, then try again."
CARD = "The graphics card ran out of memory. Close games and other programs, then try again."
ONLINE = "No answer from the internet. Check your connection, then try again."
GONE = "A file isn't there any more. If you didn't move it, open Setup and press Repair."
MISSING = "A part of Beat Lab is missing. Open Setup and press Repair."
OTHER = "Something went wrong inside Beat Lab. Try again. If it keeps happening, open Health and run the health check."
ALL = (HELD, FULL, MEMORY, CARD, ONLINE, GONE, MISSING, OTHER)
KEEP = 400_000                                                                # bytes of errors.log that are kept


def _meant(e) -> str:
    """The text of an error the studio raised itself, on purpose: those are sentences already."""
    tb = traceback.extract_tb(e.__traceback__) if e.__traceback__ else []
    if not tb or getattr(e, "errno", None) is not None or type(e).__module__.split(".")[0] in ("urllib", "urllib3", "http", "requests", "socket", "ssl"):                       # (a number from Windows: that text is no sentence)
        return ""
    f, text = os.path.abspath(tb[-1].filename), str(e).strip()
    own = f.lower().startswith(HERE.lower() + os.sep) and "site-packages" not in f and os.sep + ".venv" not in f
    said = linecache.getline(tb[-1].filename, tb[-1].lineno).strip().startswith("raise ")
    return text if own and said and " " in text and len(text) < 300 and "\n" not in text and "Traceback" not in text else ""


def _known(e) -> str:
    n, t = getattr(e, "errno", None), f"{type(e).__name__} {e}".lower()
    if n == errno.ENOSPC or getattr(e, "winerror", None) in (39, 112) or "no space left" in t:
        return FULL
    if "out of memory" in t and ("cuda" in t or "gpu" in t):
        return CARD
    if isinstance(e, MemoryError) or "out of memory" in t or "unable to allocate" in t or getattr(e, "winerror", None) == 1455:
        return MEMORY
    if isinstance(e, PermissionError):
        return HELD
    if isinstance(e, ImportError):
        return MISSING
    if type(e).__name__ in ("URLError", "HTTPError", "ConnectionError", "ConnectTimeout", "ReadTimeout", "SSLError", "gaierror") or isinstance(e, ConnectionError) or "getaddrinfo" in t:
        return ONLINE
    if isinstance(e, FileNotFoundError):
        return GONE
    return ""


def keep(e, log_dir=None):
    """The technical side, for whoever has to look at it."""
    try:
        if log_dir is None:
            import studio_paths
            log_dir = studio_paths.LOG_DIR
        p = os.path.join(log_dir, "errors.log")
        old = ""
        if os.path.isfile(p) and os.path.getsize(p) > KEEP:
            with open(p, encoding="utf-8", errors="replace") as f:
                old = f.read()[-KEEP // 2:]
            with open(p, "w", encoding="utf-8") as f:
                f.write(old)
        with open(p, "a", encoding="utf-8", errors="replace") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "".join(traceback.format_exception(type(e), e, e.__traceback__)) + "\n")
    except Exception:
        pass


def say(e, log_dir=None) -> str:
    """-> the sentence for the screen (every one of ALL has its translations in app/ui/i18n.js)."""
    keep(e, log_dir)
    k = _known(e)
    return k if k in (FULL, MEMORY, CARD) else _meant(e) or k or OTHER
