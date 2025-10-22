# Makefile for building and testing the Kivy/Buildozer Docker environment

IMAGE_NAME := kivy-build-env
PROJECT_DIR := $(shell pwd)
DOCKER_RUN := docker run --rm -it -v "$(PROJECT_DIR)":/app -w /app $(IMAGE_NAME)
LOG_DIR := $(PROJECT_DIR)/logs
LOGFILE := $(LOG_DIR)/build-$(shell date +%Y%m%d-%H%M%S).log

.PHONY: help build-image shell clean-buildozer check-ctypes android-debug build-and-run

help:
	@echo "Available targets:"
	@echo "  build-image     Build the Docker image (tags $(IMAGE_NAME))"
	@echo "  shell           Open an interactive shell inside the image (mounts project)"
	@echo "  clean-buildozer Remove /app/.buildozer inside container (forces rebuild)"
	@echo "  check-ctypes    Non-interactive check that python3 inside image can import ctypes"
	@echo "  android-debug   Run 'buildozer android debug' inside the container (interactive)"
	@echo "  build-and-run   Build image and run android-debug"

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
