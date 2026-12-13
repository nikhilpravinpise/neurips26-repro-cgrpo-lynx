import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REQ = ROOT / "lynx-repro" / "requirements"


def _pins(name):
    return {
        ln.split("==")[0].lower(): ln.split("==")[1].split()[0]
        for ln in (REQ / name).read_text(encoding="utf-8").splitlines()
        if "==" in ln and not ln.startswith((" ", "#"))
    }


def test_lynx_lock_pins():
    p = _pins("lynx.lock.txt")
    assert p["vllm"] == "0.34.0"
    assert p["antlr4-python3-runtime"] == "4.7.2" and p["latex2sympy2"] == "1.9.1"
    assert p["transformers"].startswith("5.") and "5.16.1" <= p["transformers"] < "5.23"
    assert p["torch"] == "2.14.0"


def test_deer_lock_pins():
    p = _pins("deer.lock.txt")
    assert p["vllm"] == "0.6.1" and p["transformers"] == "4.45.2" and p["antlr4-python3-runtime"] == "4.7.2"
    assert p["torch"] == "2.4.0" and "nltk" in p
    assert "flash-attn" not in p  # never imported by vllm-deer.py


def test_modal_app_imports_offline_and_registers_all_functions():
    pytest.importorskip("modal")
    code = f"""
import socket, sys
def _b(*a, **k):
    raise RuntimeError("network access attempted")
socket.socket.connect = _b
socket.create_connection = _b
socket.getaddrinfo = _b
sys.path.insert(0, {str(ROOT / "lynx-repro")!r})
import modal_app as M
names = set(M.app.registered_functions)
want = {{
    "ledger_start", "ledger_finish", "ledger_status", "prefetch",
    "build_math", "cot_eval", "train_calib_eval", "verify_replay", "deer_eval",
}}
assert names == want, names
print("OK")
"""
    out = subprocess.run([sys.executable, "-I", "-W", "ignore", "-c", code], capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().endswith("OK")


def test_every_gpu_call_goes_through_the_timeout_backstop():
    pytest.importorskip("modal")
    import re

    import modal_app as M

    src = (ROOT / "lynx-repro" / "modal_app.py").read_text(encoding="utf-8")
    gpu_fns = ("build_math", "cot_eval", "train_calib_eval", "verify_replay", "deer_eval")
    # no GPU function is invoked directly; each goes through _bounded / _shards (which wrap with_options(timeout=...))
    assert not re.search(rf"\b(?:{'|'.join(gpu_fns)})\.(?:remote|spawn|map|starmap|aio)\b", src)
    assert "with_options(timeout=timeout_for_cap(" in src

    calls = []

    class Stub:
        def with_options(self, **kw):
            calls.append(kw)
            return self

        def starmap(self, args):
            return [{"status": "ok"} for _ in args]

    out = M._shards(Stub(), {"shards": 4}, 40.0)
    assert len(out) == 4 and calls == [{"timeout": M.timeout_for_cap(10.0, M.STATIC_TIMEOUT_S)}]
