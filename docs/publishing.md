# Publishing to PyPI

The repository uses GitHub Actions and PyPI Trusted Publishing. No long-lived PyPI API token is stored in GitHub.

## One-time PyPI configuration

Create the `po-localizer` project on PyPI or configure a pending trusted publisher with:

- Owner: `adamlem-debug`
- Repository: `frappe-po-translator`
- Workflow: `publish.yml`
- Environment: `pypi`

Create a protected GitHub environment named `pypi`. Environment approval rules are optional but recommended.

## Publishing flow

The workflow in `.github/workflows/publish.yml` runs when a GitHub Release is published. It:

1. checks out the tagged source;
2. builds the wheel and source distribution;
3. verifies both with Twine;
4. stores the distributions as a workflow artifact;
5. publishes them to PyPI using an OpenID Connect identity token.

The workflow can also be started manually with `workflow_dispatch`, but a release tag should normally be used for production publishing.

## Local package verification

Install release tooling:

```bash
python -m pip install -e ".[release]"
```

Build and verify:

```bash
rm -rf build dist
python -m build
python -m twine check dist/*
```

Inspect the archive contents:

```bash
python -m zipfile -l dist/po_localizer-1.0.0-py3-none-any.whl
```

The wheel must not contain `.env`, translation-memory databases, coverage files, generated PO files, or Python bytecode.

## Tagging

```bash
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin main
git push origin v1.0.0
```

Create the GitHub Release only after CI passes for the tagged commit.
