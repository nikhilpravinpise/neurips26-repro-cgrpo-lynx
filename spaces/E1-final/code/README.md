# C-GRPO reproduction: runnable code

This folder is the code behind the results page of this Space (the project's GitHub repository is private). It is
copied from the repository by `tools/bundle_code.py`; every file is listed with its sha256 in `MANIFEST.sha256`.

| Path | What it is |
|---|---|
| `cgrpo-repro/repro_cgrpo.py` | the runner: one Modal app and one CLI (`--stage none` is the $0 dry-run) |
| `cgrpo-repro/cgrpo_*.py`, `verdict.py`, `falsify_cgrpo.py` | our modules: protocol pins, ledger, run state, loops, reward, verdict rule |
| `cgrpo-repro/upstream/` | vendored upstream C-GRPO (MIT, `LICENSE` kept, commit in `UPSTREAM_SHA.txt`), copied byte for byte |
| `cgrpo-repro/patches/` | the two patches we apply to upstream (binary reward; evaluation sampling at T=1) |
| `cgrpo-repro/requirements.lock` | the pinned container environment (`uv pip compile`, Linux, CUDA 12.1) |
| `cgrpo-repro/README.md`, `cgrpo-repro/STATUS.md` | runner documentation and the build status log |
| `tests/` | the runner and protocol tests (no GPU, no network, no Modal calls) |
| `requirements-local.txt` | what the local launcher and the tests need on your machine |

Quick start (from this folder):

```
pip install -r requirements-local.txt
python cgrpo-repro/repro_cgrpo.py --stage none        # $0 dry-run: validates the pins, prints plan and projected cost
python -m pytest tests -q
sha256sum -c MANIFEST.sha256                          # every file is the one the results page was built from
```

The Modal stages spend money and are documented in `cgrpo-repro/README.md` and in the "Re-run it" section of the
results page.

Vendored text: files under `cgrpo-repro/upstream/` and the `.patch` files are third-party or derived from third-party
text and are shipped unchanged. The project's rule against the em dash applies to our own files only; the check skips
exactly those paths.
