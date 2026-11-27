[app]
title = GREEN AI ASSISTANT
package.name = greenaiassistant
package.domain = org.greenai
source.dir = .
source.include_exts = py,png,jpg,kv
version = 3.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[app]
android.permissions = INTERNET
android.api = 35
android.minapi = 23
android.archs = arm64-v8a
