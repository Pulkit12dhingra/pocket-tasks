# Pocket Tasks

A lightweight, offline-first task manager built with Python and Kivy for desktop and Android. Tasks are saved locally as JSON, so your list is restored when you reopen the app.

## Features

- Add and remove tasks with immediate list updates.
- Reject duplicate task names using Unicode-aware, case-insensitive comparison.
- Persist tasks locally with stable IDs and UTC creation timestamps.
- Write JSON snapshots atomically to reduce the risk of partial or corrupted saves.
- Keep task data in the platform-specific application data directory.
- Use the same task service on desktop and Android.
- Run the core test suite without launching a graphical window.

## Screenshots

| Task list | About |
|:---:|:---:|
| <img src="docs/screenshots/task-list.png" alt="Pocket Tasks screen showing a populated task list" width="300"> | <img src="docs/screenshots/about.png" alt="Pocket Tasks About screen" width="300"> |

The screenshots show the app running locally with sample tasks; task data is stored on the device.

## Project structure

    app/
      main.py                    Kivy application and UI adapter
      ui.kv                      Responsive dark interface
      models/task.py             Task data model
      services/task_service.py   Task validation and use-cases
      storage/json_repository.py Versioned JSON persistence
    tests/
      test_task_service.py
      test_json_repository.py
    docs/BUILD_RUN_DEPLOY.md     Desktop, Docker and Android instructions

## Requirements

- Python 3.13 (see .python-version).
- Kivy 2.3.1 or newer.
- For Android packaging: Docker and the Buildozer toolchain described in docs/BUILD_RUN_DEPLOY.md.

## Run on desktop

    python3.13 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e .
    python -m app.main

On Windows, activate the environment with .venv\\Scripts\\activate.

## Run tests

    python -m pip install -r requirements-dev.txt
    python -m pytest tests --cov=app.models --cov=app.services --cov=app.storage --cov-report=term-missing
    python -m flake8 app tests

The unit tests cover task validation, case-insensitive duplicate detection, stable-ID deletion, JSON round-trips, malformed data handling and storage failure behaviour. They do not require a display server.

## Data storage

The app writes tasks.json inside Kivy's App.user_data_dir, which resolves to an application-specific writable directory on each platform. The file uses a versioned structure:

    {
      "schema_version": 1,
      "tasks": [
        {
          "id": "unique-task-id",
          "text": "Plan the week",
          "created_at": "2026-11-28T10:30:00Z"
        }
      ]
    }

A missing file starts with an empty list. If the file is malformed or uses an unsupported schema, the app reports a storage error and does not silently overwrite the existing data. Back up the JSON file before manually editing it.

## Android build

The Android package uses the Kivy version declared in buildozer.spec. To build a debug APK with the repository's Docker setup:

    make build-image
    make build-log

The generated APK is placed in bin/. See docs/BUILD_RUN_DEPLOY.md for toolchain details and troubleshooting.

## Continuous integration

GitHub Actions runs unit tests, coverage checks, Python linting and secret scanning on pushes and pull requests. The Android workflow builds a debug APK in Docker and uploads the build log and APK as workflow artifacts.

## Known limitations

- This is a single-device, local task list; there is no account, cloud sync or multi-device collaboration.
- Tasks cannot currently be marked complete, reordered or assigned due dates.
- JSON persistence is intended for a small personal task list, not concurrent multi-process writes.
- The redesigned interface should be manually checked on representative desktop and Android screen sizes before release.

## License

No license file is currently provided. Unless a license is added, the repository's contents are not granted an open-source license by default.
