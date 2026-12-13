# LYNX reproduction: runnable code

This folder is the code behind the results page of this Space. It is copied from the project repository by
`tools/p2_bundle.py`; every file is listed with its sha256 in `MANIFEST.sha256`. The files under `lynx-repro/` and
`tests/` are the files of the commit the headline run recorded (checked at build time), with one exception: one string
literal in `tests/test_cli.py` is replaced by a neutral one, because the original text is on the project's publication
denylist, so the sha256 of that file differs from the file at the commit. The page-pipeline code (`tools/`) is not part
of this bundle.

| Path | What it is |
|---|---|
| `lynx-repro/repro_lynx.py` | the runner: one CLI (`--stage none` is the $0 dry-run) |
| `lynx-repro/*.py` | protocol pins, verdict rule, exit rule, replay, probe, ledger, cues, container code, ablations |
| `lynx-repro/grader/`, `lynx-repro/patches/` | the vendored DEER grader (MIT, licence kept) and the published patches |
| `lynx-repro/requirements/` | the pinned container environments |
| `tests/` | the runner and protocol tests (no GPU, no network, no Modal calls) |
| `paper-only-spec.md` | the written spec the implementation followed |
| `requirements-dev.txt` | what the local driver and the tests need |

Quick start (from this folder):

```
pip install -r requirements-dev.txt
python lynx-repro/repro_lynx.py --stage none
python -m pytest -q
sha256sum -c MANIFEST.sha256
```

Vendored text: files under `lynx-repro/grader/` and the `.patch` files are third-party or derived from third-party
text and are shipped unchanged. The project's rule against the em dash applies to our own files only.
