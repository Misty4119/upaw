# Development

## Requirements

- Python 3.11 or later.
- Git for source control.
- No third-party runtime packages. Wheel/sdist builds use the exact isolated
  setuptools backend from `pyproject.toml` and the hash-locked build tools in
  `.github/build-requirements.txt`.

## Setup

```sh
python -m venv .venv
python -m pip install -e .
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1` if desired.

## Checks

Linux/macOS/Git Bash:

```sh
PYTHONUTF8=1 PYTHONPATH=src python -X utf8 -B -m unittest discover -s tests -v
python -B scripts/run_v4_evals.py
python -B scripts/run_v42_evals.py
python -B scripts/validate_package.py
```

Windows PowerShell:

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = 'src'
python -X utf8 -B -m unittest discover -s tests -v
python -B scripts/run_v4_evals.py
python -B scripts/run_v42_evals.py
python -B scripts/validate_package.py
```

Use UTF-8 mode for tests that write Traditional Chinese fixtures on systems
whose default text encoding is not UTF-8.

To update the release build-tool lock after an intentional version change, use
the pinned inputs and review the resulting hashes:

```sh
uv pip compile --generate-hashes --universal --python-version 3.11 \
  --output-file .github/build-requirements.txt .github/build-requirements.in
```

## Rebuild a distribution

When release-intended source files change, explicitly review the inventory:

```sh
python scripts/build_release.py --refresh-manifest --output ../UPAW-review.zip
```

Review the `MANIFEST.json` diff. Then build again without the refresh flag to
confirm the manifest is now exact:

```sh
python scripts/build_release.py --output ../UPAW-rebuild.zip
python scripts/build_openai_plugin.py --output ../UPAW-openai-plugin-review.zip
```

Both builders refuse unlisted files and exclude private/local state. The
OpenAI-specific builder creates a root-layout skills-only package; it does not
include the Python runtime or an MCP server. Do not use `--refresh-manifest` as
a substitute for reviewing newly included files.

## Validation boundaries

The package validator checks deterministic structures, local links, skill
metadata, bundled-resource parity, archive paths, checksums, and a heuristic
text secret scan. It is not a complete security audit, model benchmark, host
activation test, or legal review. CI and evaluation fixture results are
reported separately from those limits.
