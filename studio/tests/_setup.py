"""Shared set-up for the studio's tests: runs on any PC, no GPU, no internet, no sample libraries.

The heavy libraries (torch, librosa, the AI models, the MCP server ...) are replaced by empty stand-ins, so the tests
check the studio's own logic - forms, routing, rules, the composer's choices - in seconds. Import this first.
"""
import atexit
import importlib.abc
import importlib.machinery
import os
import shutil
import sys
import tempfile
import types
from unittest import mock

try:   # before torch is replaced below: scipy looks for it while it loads
    import scipy.signal  # noqa: F401
    import scipy.stats  # noqa: F401
except ImportError:
    pass

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if STUDIO not in sys.path:
    sys.path.insert(0, STUDIO)

import speed  # noqa: E402
speed.full_speed()

# the studio must never touch the real folders of whoever runs the tests
_TMP = tempfile.mkdtemp(prefix="beatlab_tests_")
os.environ["BEATLAB_DATA"] = _TMP   # beats + logs of the test run live here, never in the real studio
# 25 Dec: ... and a temp folder of its own: the studio's clean-up after a job deleted the work folder of a beat that was being mastered beside the tests
tempfile.tempdir = os.path.join(_TMP, "temp")
os.makedirs(tempfile.tempdir)
os.environ["TEMP"] = os.environ["TMP"] = tempfile.tempdir
atexit.register(shutil.rmtree, _TMP, ignore_errors=True)

HEAVY = ("librosa", "torch", "torchaudio", "demucs", "yt_dlp", "pyloudnorm", "essentia", "audio_separator",
         "transformers", "laion_clap", "pedalboard", "soundfile", "safetensors", "tensorflow")


class _StandIn(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path, target=None):
        if name.split(".")[0] in HEAVY:
            return importlib.machinery.ModuleSpec(name, self, is_package=True)
        return None

    def create_module(self, spec):
        m = mock.MagicMock(__name__=spec.name, __path__=[])
        m.__spec__ = spec
        return m

    def exec_module(self, module):
        pass


if not any(isinstance(f, _StandIn) for f in sys.meta_path):
    sys.meta_path.insert(0, _StandIn())


def _fake_mcp():
    class FastMCP:
        def __init__(self, *a, **k):
            self.tools = []

        def tool(self, *a, **k):
            def deco(fn):
                self.tools.append(fn.__name__)
                return fn
            return deco

        def run(self, *a, **k):
            pass
    for name in ("mcp", "mcp.server", "mcp.server.fastmcp", "mcp.server.mcpserver"):
        sys.modules[name] = types.ModuleType(name)
    sys.modules["mcp.server.fastmcp"].FastMCP = FastMCP
    sys.modules["mcp.server.mcpserver"].MCPServer = FastMCP


_fake_mcp()


import socket  # noqa: E402
_connect, _create = socket.socket.connect, socket.create_connection


def _only_here(real, i):   # tests never reach the internet (results must not depend on it); the app's own server on this PC is fine
    def call(*a, **k):
        if len(a) > i and isinstance(a[i], tuple) and a[i][0] == "127.0.0.1":
            return real(*a, **k)
        raise OSError("tests run offline")
    return call


for _k in [k for k in os.environ if k.lower() in ("http_proxy", "https_proxy", "all_proxy")]:
    os.environ.pop(_k)                        # a proxy on this PC would be a way out
socket.socket.connect = _only_here(_connect, 1)
socket.create_connection = _only_here(_create, 0)


import subprocess  # noqa: E402
OPENED = []   # what the tests asked Windows to open


class _NoWindows(subprocess.Popen):
    """No test opens a real window (Explorer, a player, Word)."""
    def __new__(cls, args, *a, **k):
        if os.path.basename(str(args if isinstance(args, str) else args[0]).split(" ")[0]).lower() in ("explorer", "explorer.exe"):
            OPENED.append(args)
            return mock.MagicMock()
        return super().__new__(cls)


subprocess.Popen = _NoWindows
os.startfile = lambda p, *a, **k: OPENED.append(p)


def studio():
    """The studio module (studio_mcp), loaded with the stand-ins."""
    import studio_mcp
    return studio_mcp
