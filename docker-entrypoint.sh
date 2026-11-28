#!/bin/bash
set -e

# Add binary paths
export PATH="/root/.cargo/bin:/usr/local/bin:$PATH"

# Buildozer's legacy Android target invokes sdkmanager from the old
# <sdk-root>/tools/bin location. The Docker image installs modern command-line
# tools under cmdline-tools/latest, so recreate the compatibility entry point
# at runtime (after Buildozer has prepared its SDK directory).
SDKMANAGER="${ANDROID_SDK_ROOT:-/opt/android-sdk}/cmdline-tools/latest/bin/sdkmanager"
BUILDOZER_SDKMANAGER="/root/.buildozer/android/platform/android-sdk/tools/bin/sdkmanager"

if [ -x "$SDKMANAGER" ]; then
    mkdir -p "$(dirname "$BUILDOZER_SDKMANAGER")"
    ln -sf "$SDKMANAGER" "$BUILDOZER_SDKMANAGER"
fi

# Execute buildozer with the original arguments
exec buildozer "$@"