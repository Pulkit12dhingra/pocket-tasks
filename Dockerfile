FROM --platform=linux/amd64 ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive
# Do not set PIP_USER: python-for-android creates isolated virtualenvs and
# pip must use the venv site-packages, not attempt a --user installation.
# Ignore host/system pip configuration that may force user installs.
ENV PIP_CONFIG_FILE=/dev/null
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="$JAVA_HOME/bin:/usr/local/bin:$PATH"

# Copy and set up entrypoint script
COPY docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# Install required packages and dependencies
RUN dpkg --add-architecture i386 && \
    apt-get update && apt-get install -y \
    python3.8 \
    python3.8-dev \
    python3-pip \
    build-essential \
    git \
    wget \
    unzip \
    zip \
    openjdk-17-jdk \
    autoconf \
    libtool \
    pkg-config \
    zlib1g-dev \
    libncurses5-dev \
    cmake \
    libc6:i386 \
    libncurses5:i386 \
    libstdc++6:i386 \
    lib32z1 \
    zlib1g:i386 \
    curl \
    libffi-dev \
    libssl-dev \
    libbz2-dev \
    libreadline-dev \
    libsqlite3-dev \
    libgdbm-dev \
    tk-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Android commandline tools and basic SDK packages (platform-tools, platforms;android-33, build-tools)
ENV ANDROID_SDK_ROOT=/opt/android-sdk
ENV PATH="$PATH:$ANDROID_SDK_ROOT/cmdline-tools/latest/bin:$ANDROID_SDK_ROOT/platform-tools"
ENV ANDROIDSDK=/opt/android-sdk
ENV ANDROID_HOME=/opt/android-sdk
ENV ANDROIDAPI=33
ENV ANDROIDMINAPI=21
# Make Buildozer's default SDK path point to our preinstalled SDK
RUN mkdir -p /root/.buildozer/android/platform && \
    ln -s /opt/android-sdk /root/.buildozer/android/platform/android-sdk || true
RUN mkdir -p ${ANDROID_SDK_ROOT} && \
    cd /tmp && \
    wget -q https://dl.google.com/android/repository/commandlinetools-linux-6514223_latest.zip -O commandlinetools.zip && \
    unzip -q commandlinetools.zip -d cmdline-tools-temp && \
    mkdir -p ${ANDROID_SDK_ROOT}/cmdline-tools && \
    mv cmdline-tools-temp/* ${ANDROID_SDK_ROOT}/cmdline-tools/latest && \
    rm -rf commandlinetools.zip cmdline-tools-temp && \
    yes | ${ANDROID_SDK_ROOT}/cmdline-tools/latest/bin/sdkmanager --sdk_root=${ANDROID_SDK_ROOT} --licenses >/dev/null || true && \
    ${ANDROID_SDK_ROOT}/cmdline-tools/latest/bin/sdkmanager --sdk_root=${ANDROID_SDK_ROOT} "platform-tools" "platforms;android-33" "build-tools;33.0.2" && \
    mkdir -p ${ANDROID_SDK_ROOT}/tools/bin && \
    printf '#!/bin/sh\\nexec ${ANDROID_SDK_ROOT}/cmdline-tools/latest/bin/sdkmanager "$@"\\n' > ${ANDROID_SDK_ROOT}/tools/bin/sdkmanager && \
    chmod +x ${ANDROID_SDK_ROOT}/tools/bin/sdkmanager

# Install uv package manager using pip first
RUN python3 -m pip install uv

# Install Python packages globally using uv
RUN uv pip install --system "Cython<3.0.0" && \
    uv pip install --system "kivy<2.3.0" && \
    uv pip install --system appdirs colorama jinja2 sh build toml packaging && \
    uv pip install --system buildozer

# Create and setup workspace
RUN mkdir -p /app && \
    chmod 777 /app

WORKDIR /app
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
