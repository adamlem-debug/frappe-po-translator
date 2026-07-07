# Release checklist

Use this checklist for the `v1.0.0` release and future releases.

## Before tagging

- [ ] The working tree is clean.
- [ ] `main` is up to date with `origin/main`.
- [ ] The version in `po_localizer/__init__.py` matches the intended tag.
- [ ] `CHANGELOG.md` contains the release notes.
- [ ] `TODO.md` reflects the completed milestone.
- [ ] The full test suite passes.
- [ ] Coverage meets the configured threshold.
- [ ] The package compiles.
- [ ] Wheel and source distribution build successfully.
- [ ] `twine check` passes for every distribution.
- [ ] A clean virtual environment can install the wheel.
- [ ] `po-localizer --help` works from the wheel installation.
- [ ] Local secrets, databases, coverage files, and generated PO files are not tracked.

## Build verification

```bash
python -m pip install -e ".[test,release]"
python -m pytest --cov=po_localizer --cov-report=term-missing
python -m compileall po_localizer tests
rm -rf build dist
python -m build
python -m twine check dist/*
```

On Windows PowerShell, remove build artifacts with:

```powershell
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
```

## Clean wheel-install test

```bash
python -m venv .release-venv
```

Activate the environment, then run:

```bash
python -m pip install --upgrade pip
python -m pip install dist/po_localizer-1.0.0-py3-none-any.whl
po-localizer --help
po-localizer stats --help
```

Delete `.release-venv` after testing.

## Publish

1. Push the release commit to `main`.
2. Create and push the annotated tag.
3. Create a GitHub Release using the same tag.
4. Publishing the GitHub Release triggers the PyPI workflow.
5. Verify the package page and installation command on PyPI.

## After publishing

- [ ] Install `po-localizer==<version>` from PyPI in a clean environment.
- [ ] Run `po-localizer --help`.
- [ ] Verify the GitHub Release assets and notes.
- [ ] Announce or document any known limitations.
