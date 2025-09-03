[app]
# (str) Title of your application
title = Auto Label

# (str) Package name
package.name = autolabel

# (str) Package domain (reverse DNS)
package.domain = org.example

# (str) Source code where the main.py is located
source.dir = app

# (str) Application versioning (method 1)
version = 0.1.0

# (list) Application requirements
# python3 is implied. Order matters (kivy first is common).
# Include kivymd for Material UI.
requirements = python3,kivy,kivymd,pillow,numpy

# (str) Entry point, relative to source.dir
# Use main.py (classic) or switch to main_md.py for Material batch UI.
entrypoint = main_md.py

# (str) Application icon (add a 512x512 png to assets later if desired)
# icon.filename = assets/icon.png

# (list) Supported orientations
orientation = portrait

# (bool) Indicate if the application should fullscreen
fullscreen = 1

# (list) Permissions
# Add Android 13+ granular media permission plus legacy external storage.
android.permissions = READ_MEDIA_IMAGES,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,INTERNET

# (int) Target Android API (match installed SDK; 33 = Android 13)
android.api = 33

# (int) Minimum API your app will support
android.minapi = 23

# (int) NDK API
android.ndk_api = 23

# (str) Android NDK version (optional; auto if blank)
# android.ndk = 25b

# (str) Android SDK version (auto if blank)
# android.sdk = 26

# (list) Java compile options
android.jvm_args = -Xmx3g

# (str) Presplash of the application
# presplash.filename = assets/presplash.png

# (str) Theme used for presplash
presplash.color = #222222

# (list) Include patterns for source
source.include_exts = py,png,jpg,jpeg,kv

# (list) Exclude patterns
source.exclude_dirs = tests,build_instructions

# (str) Log level (1 = debug, 2 = info, 3 = warning, 4 = error, 5 = critical)
log_level = 2

# (bool) Keep build cache
android.keep_build_dir = False

# (bool) Enable AndroidX
android.enable_androidx = True

# (bool) Use legacy external storage flag (for broad file chooser access pre-SAF)
android.allow_backup = True

# (list) Architectures (add arm64-v8a if needed)
android.archs = armeabi-v7a,arm64-v8a

# (str) Packaging mode
android.packaging_mode = default

[buildozer]
log_level = 2
warn_on_root = 1

# (int) Number of concurrent jobs
build_jobs = 4

# (str) Command to run after successful build
# post_build = echo "Build finished"

[app:debug]

[app:release]
# (str) Keystore for release
# android.release_keystore = keystore.jks
# android.release_keyalias = autolabel
# android.release_keyalias_pass = <password>
# android.release_keystore_pass = <password>
