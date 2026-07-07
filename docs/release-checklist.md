# Release checklist

## Repository safety

- [ ] `.env` is not tracked.
- [ ] `.coverage`, `.pytest_cache`, `__pycache__`, build output, SQLite files,
      editable-install metadata, and generated PO files are not tracked.
- [ ] The working tree is clean.
- [ ] `main` is current with `origin/main`.

Check tracked sensitive/generated files:

```bash
git ls-files | grep -E '(^|/)(\.env|\.coverage|translation_memory\.db)$'
git ls-files | grep -E '(__pycache__|\.pyc$|^dist/|^build/|\.egg-info/)'
```

Both commands should produce no output.

## Quality gates

- [ ] `python -m pytest --cov=po_localizer --cov-report=term-missing` passes.
- [ ] Coverage meets the configured threshold.
- [ ] `python -m compileall po_localizer tests` passes.
- [ ] GitHub Actions is green.
- [ ] `po-localizer stats examples/messages.po` succeeds.
- [ ] `po-localizer check examples/messages.po` succeeds.
- [ ] `python benchmarks/benchmark_core.py` completes.

## Package verification

```bash
python -m pip install -e ".[test,release]"
rm -rf build dist
python -m build
python -m twine check dist/*
```

- [ ] Wheel and sdist are both created.
- [ ] Archive contents contain no secrets, databases, coverage data, caches, or
      generated translations.
- [ ] A clean virtual environment installs the wheel.
- [ ] `po-localizer --help` works from the wheel installation.

## Release metadata

- [ ] `po_localizer.__version__` is `1.0.0`.
- [ ] `CHANGELOG.md` includes the final v1.0.0 notes.
- [ ] `TODO.md` marks the public-release milestone complete.
- [ ] `docs/release-notes-v1.0.0.md` is final.

## GitHub release

```bash
git push origin main
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0
```

- [ ] Create GitHub Release `po-localizer v1.0.0`.
- [ ] Attach the wheel and source distribution.
- [ ] Paste the prepared release notes.
- [ ] Verify both assets download successfully.

PyPI publication is optional and not required for this release.
