[app]
title = Belka HD Helper
package.name = belkahelper
package.domain = org.belka.helper

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,txt

version = 0.1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.api = 33
android.minapi = 21
android.ndk_api = 21
android.archs = arm64-v8a
android.permissions =

android.accept_sdk_license = True
android.build_tools_version = 35.0.0

[buildozer]
log_level = 2
warn_on_root = 1

