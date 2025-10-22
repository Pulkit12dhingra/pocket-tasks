BUILD, RUN & DEPLOY — task_manager (Kivy + Buildozer)

This document describes the repository files that matter for building Android APK/AABs inside Docker, running the app locally for development, and producing release artifacts. It also includes the exact terminal commands (macOS zsh) you can run.

## Detailed file descriptions

This project adds a few helper artifacts to make Docker-based Buildozer builds repeatable and debuggable. Below each file is explained (what it is, why it exists, and how to use it).

### `Dockerfile`
- What: The Dockerfile used to build the `kivy-build-env` image.
- Why: Reproducible environment — installs a pinned Ubuntu base, system development packages, Android commandline tools, and a small set of Python packages so `buildozer` and `python-for-android` can run inside the container without interactive provisioning.
- Where used: `make build-image` / `docker build -t kivy-build-env .`
- Notes and tips:
  - Installs `libffi-dev`, `libssl-dev`, `zlib1g-dev`, and other `-dev` packages required so hostpython and extension modules (for example `_ctypes`) build correctly inside p4a.
  - Pre-installs Android commandline tools and common SDK packages (`platform-tools`, `platforms;android-33`, `build-tools;33.0.2`). You can edit the file if you need a different Android API or build-tools version.

### `docker-entrypoint.sh`
- What: Small shell script copied into the image and used as the container's `ENTRYPOINT`.
- Why: Provides a consistent entrypoint that sets the working directory to `/app`, ensures environment vars are present (if needed), and forwards arguments to `buildozer` or `/bin/bash` when running the container. It simplifies `docker run` commands so you only need to mount your project.
- Where used: invoked automatically when starting the container image; `docker run ... kivy-build-env <buildozer-args>` will call the entrypoint.
- How to use manually: you can override the entrypoint to run an interactive shell (`--entrypoint /bin/bash`) for debugging.

### `Makefile`
- What: Convenience targets that wrap common `docker` + `buildozer` flows.
- Why: Avoid long docker commands in your head; make reproducible operations like building the image, opening a shell, or running non-interactive builds trivial.
- Key targets (what they do):
  - `build-image`: builds the `kivy-build-env` Docker image from `Dockerfile`.
  - `shell`: opens an interactive shell inside the image with the project mounted so you can run `buildozer` manually.
  - `check-ctypes`: runs a short Python command inside the image to verify `ctypes` (and therefore `_ctypes`) is available — useful immediately after image builds or when debugging hostpython build failures.
  - `build-log`: runs `buildozer -v android debug` inside the container non-interactively and redirects full output to a timestamped file in `./logs` so you can triage failures offline.
  - `last-log`, `tail-log`, `grep-errors` (if present) surface the most recent logs and error snippets without manually hunting timestamps.

### `scripts/summarize-log.sh`
- What: A small helper shell script that extracts the last ~200 lines of a build log, looks for common error keywords (`Traceback`, `ERROR`, `ModuleNotFoundError`, `failed`) and prints any Python traceback blocks it finds.
- Why: Buildozer and p4a produce very large logs (thousands of lines). This script lets you find the important bits quickly without opening massive files in the terminal or pasting huge content into issues.
- How to use: After `make build-log`, run:

```bash
./scripts/summarize-log.sh ./logs/build-YYYYMMDD-HHMMSS.log
```

### `docs/BUILD_RUN_DEPLOY.md` (this file)
- What: The canonical, human-readable guide for building, running, and deploying the app.
- Why: Centralizes commands, troubleshooting notes, and file references so contributors and CI scripts follow the same process.
- Where to edit: update when you change the Docker image, `Makefile`, or the app packaging strategy.

### `README.md`
- What: Short project summary and quick-start pointers that link to this docs file.
- Why: Provides a friendly entry for people that open the repo on GitHub/local machine.

### `.gitignore`
- What: Git ignore rules for the repo.
- Why: Keeps build artifacts, logs, virtualenvs and large generated directories out of source control. The file has been updated to ignore `logs/`, `.buildozer/`, `bin/`, `.venv/`, compiled `.so` files and common IDE files.

### `buildozer.spec`
- What: Buildozer configuration driving how the Kivy app is packaged for Android.
- Why: Change app metadata (name, version), permissions, and the `requirements` list (Python packages or recipes) here.

### `app/` (source tree)
- What: Your Kivy application source code. Typical files in this project:
  - `main.py` — application entrypoint used by Buildozer.
  - `ui.kv` — Kivy language layout file.
- Why: Edit these when changing UI or app behavior; Buildozer packages the `app/` contents into the APK.

### `logs/` and `bin/`
- `logs/` — non-interactive build logs created by `make build-log`. Keep these out of Git and use the summarizer to inspect failures.
- `bin/` — build artifacts (APK/AAB) created by Buildozer. These are the files you will install or upload to the Play Store.

### Hidden build outputs (`.buildozer/`, `android` / `build-*` folders)
- What: Buildozer and python-for-android create caches and intermediate build artifacts under `.buildozer/` and nested `build-*` directories inside `/.buildozer/android/platform/`.
- Why: They are intentionally ignored in Git because they are large and machine-specific — the Docker workflow reprovision them on demand.

If you want, I can add a brief table summarizing which files are generated during a successful build and where to look for the final APK/AAB and key logs.


## Common Commands (macOS zsh)

# 1) Build the Docker image (one-time or after Dockerfile changes)

- Build image:

```zsh
make build-image
# or (manual):
docker build -t kivy-build-env .
```

# 2) Open an interactive shell in the container (useful for debugging)

```zsh
make shell
# or (manual):
docker run --rm -it -v "$PWD":/app --entrypoint /bin/bash kivy-build-env
```

Inside the container the project is mounted at `/app`. You can run `buildozer android debug` interactively.

# 3) Quick: verify that Python in the image can import ctypes (diagnostic)

```zsh
make check-ctypes
# (manual):
docker run --rm -v "$PWD":/app --entrypoint /bin/bash kivy-build-env -c "python3 -c 'import ctypes; print(getattr(ctypes, "__name__", "ctypes OK"))'"
```

# 4) Run a non-interactive Android debug build (logs saved)

This runs Buildozer inside the container and redirects full verbose output to `./logs/build-<timestamp>.log`.

```zsh
make build-log
# Then inspect the most recent log with:
make last-log
# or:
less ./logs/build-<timestamp>.log
./scripts/summarize-log.sh ./logs/build-<timestamp>.log
```

Notes:
- Non-interactive builds are ideal for CI and to avoid interactive prompts.
- Large logs are saved to `./logs`. Use `scripts/summarize-log.sh` to quickly find tracebacks and errors.

# 5) Run an interactive Buildozer build (for manual debugging)

```zsh
make android-debug
# or (manual):
docker run --rm -it -v "$PWD":/app kivy-build-env /bin/bash -c "buildozer android debug"
```

If you get an 'Are you sure you want to continue [y/n]?' prompt, re-run interactive mode so you can answer.

# 6) Create a release AAB/APK locally (not in Docker) using Buildozer

If you prefer to build locally (outside Docker), ensure `buildozer`, Android SDK/NDK and required tools are installed and in PATH. Then:

```zsh
buildozer android release aab
```

This will create an unsigned release `aab` under `bin/` — see `buildozer.spec` for signing instructions.

# 7) Collect artifacts

Artifacts (APK/AAB) end up in `bin/` inside the project. If using Docker, artifacts will appear in the mounted `bin/` on the host. Use `make collect-artifacts` if available in the Makefile.

## Troubleshooting & tips

- Missing `_ctypes` during p4a hostpython setuptools install
  - Symptom: `ModuleNotFoundError: No module named '_ctypes'` appears while python-for-android installs `setuptools` into the hostpython build.
  - Cause: system Python dev libraries (`libffi-dev` etc.) missing when building hostpython and extension modules.
  - Fix: Ensure `libffi-dev`, `libssl-dev`, `libbz2-dev`, `libreadline-dev`, `libsqlite3-dev`, `libgdbm-dev`, `tk-dev` are installed in the Docker image. The included `Dockerfile` already installs these.

- Android API not found
  - Symptom: p4a complains `Requested API target 33 is not available`.
  - Fix: Either install the SDK platform inside the container, or set `ANDROIDAPI` in `buildozer.spec` to an installed API. Current `Dockerfile` installs `platforms;android-33`.

- Very long logs
  - Use `make build-log` and `scripts/summarize-log.sh` to capture and triage errors offline.

## Files to edit for configuration

- `buildozer.spec` — main build configuration. Edit app title, package name, requirements, version, and Android settings.
- `Dockerfile` — system dependencies and SDK versions. Edit if you need a different Android API level or host image.

## Recommended workflow

1. Edit app code in `app/` and `buildozer.spec`.
2. If Dockerfile or system deps changed: `make build-image`.
3. For fast iteration use interactive container builds: `make shell` then inside container `buildozer android debug`.
4. For CI-style reproducible builds: `make build-log` and check `./logs`.
5. Collect artifacts from `bin/` and sign if needed for release.

---

## CI / GitHub Actions

Two workflows are included to help CI runs and PR checks:

- `.github/workflows/ci-build.yml` — full CI build (push / PR to main/master)
  - What it does:
    - Checks out the repo, sets up QEMU and Buildx.
    - Logs into GitHub Container Registry (GHCR).
    - Builds the Docker image with `docker/build-push-action` and pushes the image to `ghcr.io/<owner>/<repo>/kivy-build-env:latest` — this acts as a remote cache for Docker layers and speeds up subsequent runs.
    - Runs `make build-log` (non-interactive) to perform a full Buildozer build and writes logs to `./logs`.
    - Uploads `logs/` and `bin/` as workflow artifacts.
  - Notes:
    - The job has an extended timeout (180 minutes) because native Android builds can take a long time on CI runners.
    - Pushing the built image to GHCR helps subsequent jobs (or runs) reuse cached layers instead of re-installing system packages and SDKs.

    - Linting and secret scanning:
      - The CI run performs a Python linter (`flake8`) and shell script linting (`shellcheck`) early in the job. If lint failures are present, the CI will fail.
      - The CI also runs a secret-scan using `gitleaks` (redacted mode). This catches accidental secrets checked into the repo and surfaces them early.

- `.github/workflows/ci-smoke.yml` — fast PR smoke check
  - What it does:
    - Runs on pull requests to `main`/`master`.
    - Attempts to pull the cached `kivy-build-env:latest` from GHCR.
    - Builds the Docker image (using the cache when available) but does not push the PR image back to GHCR (it tags with a temporary PR tag).
    - Runs a quick container check that verifies Python `ctypes` is available (this is a small fast sanity test that often catches missing dev-libs before a long build runs).
  - Notes:
    - The smoke job is intended to be quick (<30 minutes) and to fail fast on obvious environment problems.
    - If the GHCR cached image is not available, the workflow builds the image using whatever cached layers it can (still faster than starting from scratch).
  - Linting and secret-scan (smoke job):
    - The smoke job executes a quick `flake8` run with relaxed limits (does not fail the job by default) and a `gitleaks` staged scan to catch obvious secrets in the PR.
    - This keeps the PR checks fast while still providing early feedback.

How caching works
- The main CI workflow uses `docker/build-push-action` with `cache-from`/`cache-to` pointing at `ghcr.io/<owner>/<repo>/kivy-build-env:latest`. When the image is pushed, the registry stores build cache metadata. Subsequent runs (including the smoke job) can pull that image and use it as a cache source so Docker reuses earlier layers.
- You need GitHub packages permissions enabled for the repository to allow the workflow to push to GHCR. The workflow uses `GITHUB_TOKEN` for authentication and will push images under `ghcr.io/<owner>/<repo>`.

Security and runner considerations
- GitHub-hosted runners have limited disk/CPU. Full NDK builds may still be slow or fail for resource reasons — for production CI you may want a self-hosted runner with more disk and CPUs.
- The workflows use `GITHUB_TOKEN` for GHCR pushes; if you prefer a separate PAT with restricted scope you can set `GHCR_PAT` in repository secrets and replace `secrets.GITHUB_TOKEN` in the workflow.


