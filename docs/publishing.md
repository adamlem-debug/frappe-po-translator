# Publishing

The current release process is GitHub-first. PyPI publishing is optional and
deferred.

## Build locally

```bash
python -m pip install -e ".[test,release]"
python -m pytest --cov=po_localizer --cov-report=term-missing
python -m compileall po_localizer tests
rm -rf build dist
python -m build
python -m twine check dist/*
```

Expected files:

```text
dist/po_localizer-1.0.0-py3-none-any.whl
dist/po_localizer-1.0.0.tar.gz
```

## Create the GitHub release

Commit the final release assets, push `main`, and create the annotated tag:

```bash
git push origin main
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0
```

On GitHub:

1. open **Releases**;
2. choose **Draft a new release**;
3. select `v1.0.0`;
4. use `po-localizer v1.0.0` as the title;
5. paste the contents of `docs/release-notes-v1.0.0.md`;
6. attach both files from `dist/`;
7. publish the release.

## Optional PyPI publishing

`.github/workflows/publish.yml` is manual-only. It cannot run from a GitHub
Release automatically.

To use it later:

1. create a PyPI account;
2. configure PyPI Trusted Publishing;
3. create the GitHub `pypi` environment;
4. run the workflow manually.

Until that setup exists, do not trigger the workflow.
