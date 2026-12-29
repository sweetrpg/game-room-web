# Contributing

Thanks for considering a contribution to `game-room-web`.

The [SweetRPG contribution policy](https://github.com/sweetrpg/.github/blob/master/CONTRIBUTING.md)
applies to this repo. Read it first: it covers signing, commit messages, AI-assisted work, review,
and credit. **All commits must be signed**, with a signature GitHub shows as Verified; we can't
merge a PR without that. This file covers what is specific to `game-room-web`.

## Branching

This repo follows the sweetrpg platform's git-flow convention:

* `develop` is the integration branch. All feature and fix branches merge here.
* `master` reflects the latest released state. Nothing is committed here directly.
* Branch names: `feature/<description>` for new functionality, `fix/<description>` for bug
  fixes, `hotfix/<description>` for urgent fixes to a released version.

```bash
git checkout develop
git pull
git checkout -b feature/my-change
# ... work, commit ...
git push -u origin feature/my-change
# open a PR: feature/my-change -> develop
```

## Running checks locally

Flask, Python 3.14, managed via [uv](https://docs.astral.sh/uv/) - do not use `pip`/`tox`
directly:

```bash
uv sync --group test   # create .venv and install deps
uv run pytest          # run tests
uv lock --upgrade      # update dependencies
```

## Releases

Dispatch the "Prepare Release" workflow - it computes the next version via `git-cliff`, bumps
`__version__` in `src/sweetrpg_game_room_web/__init__.py`, updates `CHANGELOG.md`, and opens a
`release/<version>` PR into `master`. Merging that PR tags the release, which builds and pushes
the Docker image.
