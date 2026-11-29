# Build, run and deploy

This guide covers desktop development, automated checks and Android packaging for Pocket Tasks.

## Desktop development

The project targets Python 3.13 and Kivy 2.3.1 or newer. Create a virtual environment and install the dependencies:

    python3.13 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e .
    python -m app.main

Kivy opens a desktop window. On systems without a graphical display, run the unit tests instead; the core task and persistence modules do not import or initialise Kivy.

## Automated tests and lint

    python -m pip install -r requirements-dev.txt
    python -m pytest tests --cov=app.models --cov=app.services --cov=app.storage --cov-report=term-missing
    python -m flake8 app tests

The CI - Tests and lint workflow runs these checks on pushes and pull requests. It also compiles the Python modules and scans the repository for accidentally committed secrets.

## Android debug build

Buildozer uses the repository root as its source directory. The root-level main.py delegates to the app package, allowing desktop and Android to share the same application modules. Tests, docs, scripts and workflow files are excluded from the packaged app.

The Android package is configured in buildozer.spec and packages Kivy 2.3.1. The Dockerfile provides the host-side Buildozer toolchain and Android SDK/NDK dependencies; the Kivy version installed in that container is a host-side package and is separate from the Kivy recipe packaged into the Android application.

Build the toolchain image and create a debug APK:

    make build-image
    make build-log

The Makefile mounts the project into the container. Build artifacts are written to bin/ and logs to logs/. To inspect the latest log:

    make last-log
    ./scripts/summarize-log.sh ./logs/build-YYYYMMDD-HHMMSS.log

You can also open an interactive container shell with make shell and run buildozer android debug inside it.

## GitHub Actions

- ci-smoke.yml runs the fast Python test, coverage, compile and lint checks.
- ci-build.yml builds the Docker toolchain and Android debug APK on pull requests to master, pushes to master, or manual dispatch. It does not publish a Docker image to GHCR. The build log and APK are uploaded as workflow artifacts.

Android builds can take a long time on GitHub-hosted runners because the SDK, NDK and Python-for-Android toolchain must be provisioned. A failed Android build should be diagnosed from the uploaded log; a passing unit-test workflow alone does not prove that the APK builds or launches correctly.

## Application data

At runtime, task data is stored in App.user_data_dir/tasks.json. This is a private, writable application directory on Android and a per-user application directory on desktop. Back up this file before manual edits. Invalid JSON is reported rather than automatically replaced, to avoid destroying user data.

## Troubleshooting

- Kivy cannot open a window: verify that the desktop has a supported graphics backend and SDL dependencies. On a headless runner, run unit tests instead of starting the UI.
- Android build fails: inspect logs/android-build.log in CI or the timestamped local log. Confirm that the installed SDK/NDK versions match buildozer.spec and that the runner has enough disk space.
- Task data cannot be loaded: preserve a copy of tasks.json before attempting repair. The application intentionally avoids replacing malformed data with an empty list.
