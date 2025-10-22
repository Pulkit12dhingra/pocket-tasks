task_manager — Kivy app (Buildozer + Docker)

Quick start

This repository contains a Kivy app and a Docker-based environment to build Android packages (APK/AAB) reproducibly.

Primary docs
- Full build/run/deploy instructions: `docs/BUILD_RUN_DEPLOY.md`

Quick commands (macOS zsh)

- Build the Docker image:

```zsh
make build-image
```

- Run a non-interactive build and save logs:

```zsh
make build-log
```

- Open an interactive shell in the container:

```zsh
make shell
# then inside container:
# buildozer android debug
```

- Quick diagnostic check for ctypes support in container:

```zsh
make check-ctypes
```

Where to find artifacts and logs
- Artifacts (APK/AAB): `./bin/`
- Build logs (non-interactive): `./logs/build-<timestamp>.log`

Need help or want automation?
- I can add a GitHub Actions CI workflow to run `make build-log` and upload artifacts/logs. Ask me to add it and I'll create the workflow file.
