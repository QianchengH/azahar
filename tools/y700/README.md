# Azahar Graphite .7

Graphite is an unofficial Android fork of [Azahar 2126.2](https://github.com/azahar-emu/azahar/releases/tag/2126.2), built for the Lenovo Legion Y700 TB320FC. The controls and both displays are arranged for a 1600 × 2560 portrait surface.

In the in-game menu select **Portrait Screen Layout → Y700 Graphite**. Start a game from your own game dump. Graphite uses the package ID `org.azahar_emu.graphite` and can be installed alongside official Azahar. This release targets ARM64 Android.

## What's in .7

- Graphite keypad with drawn press states, shoulder buttons reaching the sides, and a recessed lower display.
- Pause and resume, save state slots, turbo, and game menu shortcuts below the lower display.
- The public preview has original geometric screen artwork. The APK displays live game output through the two apertures.

## Build the APK

In a Git clone, begin with `git submodule update --init --recursive`. The unified source archive includes pinned submodules. Set `JAVA_HOME` to JDK 17 or 21 and `ANDROID_HOME` to the Android SDK. Install these SDK components:

```sh
sdkmanager 'platforms;android-35' 'build-tools;35.0.0' \
  'ndk;27.3.13750724' 'cmake;3.30.3'
./tools/y700/build-android.sh
```

Gradle downloads its dependencies on the first build. The APK is under `src/android/app/build/outputs/apk/vanilla/release/` or `build/intermediates/apk/vanilla/release/` within the app module. The default Gradle debug key works for a local build. To use your own release key, supply `ANDROID_KEYSTORE_FILE`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEYSTORE_PASS` in the environment.

Install the Release APK from Android's file manager, or run `adb install -r path/to/azahar-graphite.apk`. For an in-place update, Android requires the APK to match the installed app's signing certificate.

## Regenerate artwork

The checkout includes the generated Android art. To regenerate from its Python and HTML sources, install Python 3 with NumPy and Pillow 10.1 or later, and point `CHROME` at Chrome or Chromium:

```sh
scratch="$(mktemp -d)"
python3 tools/y700/build.py "$scratch/graphite-preview.html"
python3 tools/y700/export_xl.py "$scratch/graphite-preview.html" "$scratch" prepare
for part in shell atlas; do
  "$CHROME" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --default-background-color=00000000 --virtual-time-budget=1500 \
    --window-size=1600,2560 --screenshot="$scratch/$part.png" "file://$scratch/$part.html"
done
python3 tools/y700/export_xl.py "$scratch/graphite-preview.html" "$scratch" apply
```

## Credits and license

Graphite follows Azahar's GPL-2.0-or-later license. See [license.txt](../../license.txt) and the original notices in the source tree. The bundled dependencies retain their respective licenses.

The keypad geometry was informed by the layout of New Nintendo 3DS XL hardware. Visual and interaction inspiration came from [Ant's Ultimate 3DS for Manic](https://deltastyles.com/skins/600-ultimate-3ds-for-manic) and [ClearCaseStudio's Crystal Shell](https://deltastyles.com/skins/819-crystal-shell-n3ds-for-iphone-duo-atomic-purple). Graphite draws its own artwork and touch feedback.
