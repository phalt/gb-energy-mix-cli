# Releasing gbeng

gbeng is published to [PyPI](https://pypi.org/project/gbeng/) from your machine with `make release`, the same way as paulblish.

## Before you start

- You can publish to the `gbeng` project on PyPI.
- `UV_PUBLISH_TOKEN` is set to a PyPI API token for the project. `uv publish` reads it. To make a token, go to PyPI, open Account settings, then API tokens, and scope the token to `gbeng`.

## Steps

1. Pick the version. Use [semantic versioning](https://semver.org): a patch for bug fixes, a minor version for new features, and a major version when a command or flag changes in a way that breaks existing use.

2. On a branch, bump the version. This updates `pyproject.toml` and `uv.lock`:

   ```bash
   uv version --bump minor   # or patch, or major
   ```

3. In `CHANGELOG.md`, rename `## [Unreleased]` to `## [X.Y.Z] - YYYY-MM-DD`. Add a new, empty `## [Unreleased]` section above it.

4. Commit, open a pull request, and merge it when CI is green.

5. Check that the app works against the live API:

   ```bash
   git switch main && git pull
   uv run gbeng mix
   uv run gbeng mix --live
   ```

6. Release:

   ```bash
   make release
   ```

   This stops if the working tree is not clean or you are not on `main`. Then it runs lint and tests, builds the package, and publishes only this version's files from `dist/`.

7. Check the published package:

   ```bash
   uvx gbeng@X.Y.Z --version
   uvx gbeng@X.Y.Z mix
   ```

## If something goes wrong

- **The build or upload failed.** Fix the problem and run `make release` again.
- **A bad version is on PyPI.** PyPI never lets you upload the same version number twice. Yank the bad release on PyPI (open Manage project, then Releases, then Options, then Yank), then release a fixed patch version. A yanked release can still be installed with an exact pin, but `uvx gbeng` and `pip install gbeng` skip it.
