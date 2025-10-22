# Makefile for building and testing the Kivy/Buildozer Docker environment

IMAGE_NAME := kivy-build-env
PROJECT_DIR := $(shell pwd)
DOCKER_RUN := docker run --rm -it -v "$(PROJECT_DIR)":/app -w /app $(IMAGE_NAME)
LOG_DIR := $(PROJECT_DIR)/logs
LOGFILE := $(LOG_DIR)/build-$(shell date +%Y%m%d-%H%M%S).log

.PHONY: help build-image shell clean-buildozer check-ctypes android-debug build-and-run push

help:
	@echo "Available targets:"
	@echo "  build-image     Build the Docker image (tags $(IMAGE_NAME))"
	@echo "  shell           Open an interactive shell inside the image (mounts project)"
	@echo "  clean-buildozer Remove /app/.buildozer inside container (forces rebuild)"
	@echo "  check-ctypes    Non-interactive check that python3 inside image can import ctypes"
	@echo "  android-debug   Run 'buildozer android debug' inside the container (interactive)"
	@echo "  build-and-run   Build image and run android-debug"
	@echo "  push            Stage, commit and push changes (usage: make push MESSAGE='commit msg' [NO_VERIFY=1])"

build-image:
	docker build -t $(IMAGE_NAME) .

shell:
	@echo "Starting interactive shell in image '$(IMAGE_NAME)'. Use exit to leave."
	docker run --rm -it -v "$(PROJECT_DIR)":/app -w /app --entrypoint /bin/bash $(IMAGE_NAME)

clean-buildozer:
	@echo "Removing /app/.buildozer inside a temporary container..."
	docker run --rm -v "$(PROJECT_DIR)":/app -w /app --entrypoint /bin/bash $(IMAGE_NAME) -c "rm -rf /app/.buildozer && echo cleaned"

check-ctypes:
	@echo "Checking ctypes in image '$(IMAGE_NAME)' (non-interactive)..."
	docker run --rm -v "$(PROJECT_DIR)":/app -w /app --entrypoint /bin/bash $(IMAGE_NAME) -c "python3 -c \"import ctypes; print('ctypes OK' if hasattr(ctypes, '__name__') else 'ctypes MISSING')\""

android-debug:
	@echo "Running buildozer android debug inside container (interactive)..."
	$(DOCKER_RUN) /bin/bash -lc "buildozer -v android debug"

build-and-run: build-image android-debug

# Non-interactive build that writes a timestamped log file under ./logs
.PHONY: build-log last-log tail-log grep-errors collect-artifacts

build-log: build-image | $(LOG_DIR)
	@echo "Starting non-interactive build; logging to $(LOGFILE)"
	docker run --rm -v "$(PROJECT_DIR)":/app -w /app --entrypoint /bin/bash $(IMAGE_NAME) -c "yes | buildozer -v android debug" > $(LOGFILE) 2>&1 || (echo "Build failed — see $(LOGFILE)"; exit 1)
	@echo "Build finished. Log: $(LOGFILE)"

$(LOG_DIR):
	mkdir -p $(LOG_DIR)

last-log:
	@ls -1t $(LOG_DIR) | head -n1 | xargs -I{} echo "$(LOG_DIR)/{}"

tail-log:
	@f=$$(ls -1t $(LOG_DIR) | head -n1); if [ -n "$$f" ]; then tail -n 200 -f "$(LOG_DIR)/$$f"; else echo "no logs"; fi

grep-errors:
	@f=$$(ls -1t $(LOG_DIR) | head -n1); if [ -n "$$f" ]; then echo "Searching errors in $(LOG_DIR)/$$f"; grep -nEH "Traceback|ERROR|Exception|ModuleNotFoundError" "$(LOG_DIR)/$$f" || echo "no matches"; else echo "no logs"; fi

collect-artifacts:
	@f=$$(ls -1t $(LOG_DIR) | head -n1); if [ -z "$$f" ]; then echo "no logs to collect"; exit 1; fi; \
	mkdir -p $(LOG_DIR)/artifacts; \
	tar -czf $(LOG_DIR)/artifacts/buildozer-dot-buildozer-$$f.tar.gz .buildozer || echo "no .buildozer dir to archive"; \
	cp "$(LOG_DIR)/$$f" $(LOG_DIR)/artifacts/

# Push helper: stage all changes, commit (requires MESSAGE), pull with rebase to handle conflicts, then push.
# Usage: make push MESSAGE="my commit message" [NO_VERIFY=1]
.PHONY: push
push:
	@# Require a commit message
	@if [ -z "$(MESSAGE)" ]; then \
		echo "Usage: make push MESSAGE='commit message' [NO_VERIFY=1]"; exit 1; \
	fi
	@# Ensure we're inside a git repository
	@if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then \
		echo "Not a git repository. Initialize one with 'git init' and add a remote."; exit 1; \
	fi
	@echo "Staging all changes..."
	@git add -A
	@# If there are staged changes, commit them. Otherwise note there is nothing to commit.
	@if git diff --cached --quiet; then \
		echo "No changes to commit"; \
	else \
		echo "Committing: $(MESSAGE)"; \
		if [ "$(NO_VERIFY)" = "1" ]; then \
			git commit -m "$(MESSAGE)" --no-verify; \
		else \
			git commit -m "$(MESSAGE)"; \
		fi; \
	fi
	@BRANCH=$$(git rev-parse --abbrev-ref HEAD); \
	echo "Current branch: $$BRANCH";
	@# Fetch and attempt to rebase onto remote to handle fast-forward conflicts
	@echo "Fetching origin/..."; git fetch origin $$BRANCH || git fetch --all
	@if git ls-remote --exit-code --heads origin $$BRANCH >/dev/null 2>&1; then \
		echo "Remote branch origin/$$BRANCH exists — attempting 'git pull --rebase --autostash origin $$BRANCH'"; \
		git pull --rebase --autostash origin $$BRANCH || (echo "Rebase failed — aborting and showing status"; git rebase --abort || true; git status; exit 1); \
	else \
		echo "Remote branch origin/$$BRANCH does not exist — will push new branch"; \
	fi
	@echo "Pushing to origin/$$BRANCH..."; git push origin $$BRANCH
