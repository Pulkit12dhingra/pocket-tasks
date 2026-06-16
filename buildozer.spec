# App metadata and Android packaging configuration.
[app]

title = Task Manager
package.name = taskmanager
package.domain = org.taskmanager
source.dir = .
source.include_exts = py,kv,png,jpg,txt,ttf,json
source.exclude_dirs = tests,docs,scripts,.github,.venv,bin,logs,.buildozer,venv
version = 0.2.0

# Kivy is packaged for Android by python-for-android. Cython is a build-tool
# dependency and is managed by the host build environment, not the app.
requirements = python3,kivy==2.3.1

android.accept_sdk_license = True
android.allow_fix_missing_dependencies = True
android.api = 33
android.minapi = 21
android.sdk = 33
android.ndk = 25b
android.ndk_api = 21
android.release_artifact = apk
android.debug_artifact = apk
orientation = portrait
fullscreen = 0

# Buildozer defaults and optional settings are documented at:
# https://buildozer.readthedocs.io/
