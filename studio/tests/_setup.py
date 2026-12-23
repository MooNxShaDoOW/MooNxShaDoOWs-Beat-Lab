"""Shared set-up for the studio's tests: runs on any PC, no GPU, no internet, no sample libraries.

The heavy libraries (torch, librosa, the AI models, the MCP server ...) are replaced by empty stand-ins, so the tests
check the studio's own logic - forms, routing, rules, the composer's choices - in seconds. Import this first.
"""
import importlib.abc
import importlib.machinery
import os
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

# the studio must never touch the real folders of whoever runs the tests
_TMP = tempfile.mkdtemp(prefix="beatlab_tests_")
os.environ["BEATLAB_DATA"] = _TMP   # beats + logs of the test run live here, never in the real studio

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


def _no_internet(*a, **k):
    raise OSError("tests run offline")


import socket  # noqa: E402
socket.socket.connect = _no_internet          # tests never reach the internet (results must not depend on it)
socket.create_connection = _no_internet


def studio():
    """The studio module (studio_mcp), loaded with the stand-ins."""
    import studio_mcp
    return studio_mcp
