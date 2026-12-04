[app]

# (str) Title of your application
title = Tunnel Tools

# (str) Package name
package.name = tunneltols

# (str) Package domain (needed for android/ios packaging)
package.domain = org.waledpro

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,txt,md

# (list) List of inclusions using pattern matching
#source.include_patterns = assets/*,images/*.png

# (list) Source files to exclude (let empty to not exclude anything)
#source.exclude_exts = spec

# (list) List of directory to exclude (let empty to not exclude anything)
source.exclude_dirs = tests, bin, venv, __pycache__, .git, .github, build, dist, outputs

# (list) List of inclusions using pattern matching
#source.exclude_patterns = license,images/*/*.jpg

# (str) Application versioning (method 1)
version = 1.0.0

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy,kivymd,pycryptodome,requests,urllib3,certifi,charset-normalizer,idna

# (str) Custom source folders for requirements
# Sets custom source for any requirements with recipes
# requirements.source = my_recipes

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/presplash.png

# (str) Icon of the application
icon.filename = %(source.dir)s/1796357229711.jpg

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) List of service to declare
#services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT2_TO_PY

#
# OSX Specific
#

#
# author = © Copyright Info

# (str) Copyright info for the app
# copyright = © 2024 waledpro

# (str) Icon for OSX
#icon.filename = %(source.dir)s/icon.icns

#
# Android specific
#

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (string) Presplash background color (for android toolchain)
# Supported formats are: #RRGGBB #AARRGGBB or one of the following names:
# red, blue, green, black, white, gray, cyan, magenta, yellow, lightgray,
# darkgray, grey, lightgrey, darkgrey, aqua, fuchsia, lime, maroon, navy,
# olive, purple, silver, teal.
#android.presplash_color = #FFFFFF

# (string) Presplash animation using Lottie format
#android.presplash_lottie = %(source.dir)s/presplash.json

# (list) Permissions
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,ACCESS_NETWORK_STATE

# (list) Features (adds uses-feature -tags to manifest)
#android.features = android.hardware.camera

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK / AAB will support.
android.minapi = 21

# (int) Android SDK version to use
#android.sdk = 20

# (str) Android NDK version to use
android.ndk = 25b

# (int) Android NDK API to use. This is the minimum API your app will support, it should usually match android.minapi.
#android.ndk_api = 21

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = True

# (str) Android NDK directory (if empty, it will be automatically downloaded.)
#android.ndk_path =

# (str) Android SDK directory (if empty, it will be automatically downloaded.)
#android.sdk_path =

# (str) ANT directory (if empty, it will be automatically downloaded.)
#android.ant_path =

# (bool) If True, then skip trying to update the Android sdk
# This can be useful to avoid any potential issues with the latest Android SDK
#android.skip_update = False

# (bool) If True, then automatically accept SDK licenses
#android.accept_sdk_license = False

# (str) Android entry point, default is ok for Kivy-based app
#android.entrypoint = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements Android Activity
# Use that parameter together with android.entrypoint to use custom Java class
#android.activity_class_name = org.kivy.android.PythonActivity

# (str) Extra xml to write directly inside the <manifest> element of AndroidManifest.xml
# Use that parameter to provide a filename from where to load your custom XML code
#android.extra_manifest_xml = %(source.dir)s/extra_manifest.xml

# (str) Extra xml to write directly inside the <manifest><application> tag of AndroidManifest.xml
#android.extra_application_xml = %(source.dir)s/extra_application.xml

# (str) Full name including package path of the Java class that implements Android Service
# Use that parameter together with android.service_entry_point
#android.service_class_name = org.kivy.android.PythonService

# (str) Android Service entry point, default is ok for Kivy-based app
#android.service_entry_point = org.kivy.android.PythonService

# (str) Python for android branch to use, if not master you can try: develop, 2023.07.04, etc.
#android.p4a_branch = master

# (str) OUYA Console category. Should be one of game or app
# If you don't specify, it will be set to app
#android.ouya_category = app

# (str) Filename of OUYA Console icon. It must be a 732x412 png image.
#android.ouya_icon.filename = %(source.dir)s/OUYA_icon.png

# (str) XML to include in the AndroidManifest.xml <application> tag
android.extra_application_xml = <meta-data android:name="android.max_aspect" android:value="2.1" />

# (list) List of Java .jar files to add to the libs so that pyjnius can access
# their classes. Don't add jars that you do not need, since extra jars can slow
# down the build process. Allows wildcards matching, e.g. OUYA-*.jar
#android.add_jars = foo.jar,bar.jar,path/to/more/*.jar

# (list) List of Java files to add to the project (must be under src/ or a subdir)
#android.add_src = src/com/example/MyActivity.java

# (list) Android AAR archives to add
#android.add_aars = com.example:my-library:1.0

# (list) Gradle dependencies to add
#android.gradle_dependencies = com.google.firebase:firebase-core:16.0.1

# (list) add java compile options
# e.g. android.add_compile_options = "sourceCompatibility = 1.8", "targetCompatibility = 1.8"
#android.add_compile_options =

# (list) Gradle repositories to add {mavenCentral(), mavenLocal(), google(), jcenter()}
#android.gradle_repositories = mavenCentral(), google()

# (bool) enable AndroidX support
android.enable_androidx = True

# (str) Android Arch to build for: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a, armeabi-v7a

# (bool) If True, build with verbose output
#android.verbose = False

# (str) Keystore file for signing the APK
#android.keystore = %(source.dir)s/release.keystore

# (str) Keystore password
#android.keystore_password =

# (str) Keystore alias
#android.keystore_alias =

# (str) Keystore alias password
#android.keystore_alias_password =

# (str) Path to a directory containing private key and certificate for signing
#android.private_key = %(source.dir)s/private_key.der
#android.certificate = %(source.dir)s/certificate.der

# (bool) Use proguard to shrink the APK
#android.proguard = False

# (bool) Include sqlite3 in the build
#android.include_sqlite3 = False

# (bool) Include openssl in the build
#android.include_openssl = True

# (list) Python modules to include (useful for modules with .so dependencies)
#android.python_modules =

# (list) Exclude these modules from the build
#android.exclude_modules =

# (list) Python packages to exclude from the build
#android.exclude_packages =

# (int) Launch timeout for buildozer
#android.launch_timeout = 30

# (int) Build timeout for buildozer
#android.build_timeout = 3600

#
# iOS specific
#

# (str) Path to a custom xcode project folder
#ios.xcode_dir =

# (str) Name of the certificate to use for signing the debug version
# Get a list of valid identities: buildozer ios list_identities
#ios.codesign.debug = "iPhone Developer"

# (str) Name of the certificate to use for signing the release version
#ios.codesign.release = "iPhone Distribution"

# (str) Path to the provisioning profile for the debug version
#ios.profile.debug =

# (str) Path to the provisioning profile for the release version
#ios.profile.release =

#
# Buildozer specific
#

# (int) Log level (0 = error only, 1 = warning, 2 = info, 3 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
#warn_on_root = 1

# (str) Path to build artifact storage, absolute or relative to spec file
#build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .aab, .ipa) storage
#bin_dir = ./bin

#    -----------------------------------------------------------------------------
#    List as sections
#
#    You can define all the "list" as [section:key].
#    Each line will be considered as a option to the list.
#    Let's take [app] / source.exclude_patterns.
#    Instead of doing:
#
#[app]
#source.exclude_patterns = license,data/audio/*.wav,data/images/original/*
#
#    This can be translated into:
#
#[app:source.exclude_patterns]
#license
#data/audio/*.wav
#data/images/original/*
#


#    -----------------------------------------------------------------------------
#    Profiles
#
#    You can extend section / key with a profile
#    For example, you want to deploy a demo version of your application without
#    HD content. You could do:
#
#[app@demo]
#title = My Application (demo)
#
#[app:source.exclude_patterns@demo]
#images/hd/*
#
#    Then, invoke the command line with the "demo" profile:
#
#buildozer --profile demo android debug


#    -----------------------------------------------------------------------------
#    Extra
#

# (list) Extra arguments to pass to p4a
#p4a.extra_args =

# (str) If set, override the default python-for-android template
#p4a.template =

# (str) Command to run when build is finished
#buildozer.post_build =

# (str) Path to the icon file (used for launcher)
#icon.filename = %(source.dir)s/icon.png