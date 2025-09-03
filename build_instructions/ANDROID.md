# Android Build (Buildozer)

These steps assume a Linux or WSL2 environment.

## 1. Prerequisites
- Python 3.10+
- Install system deps (example Ubuntu):
  sudo apt update && sudo apt install -y python3-pip git zip unzip openjdk-17-jdk
  pip install --upgrade pip
  pip install buildozer cython==0.29.37

## 2. Initialize
buildozer init

Edit buildozer.spec:
requirements = python3,kivy,pillow,numpy
source.dir = app
source.include_exts = py,png,jpg,kv
log_level = 2

## 3. Build
buildozer -v android debug

APK appears in bin/ directory.

## 4. Install on device
adb install -r bin/*.apk

## 5. Release (later)
buildozer android release
