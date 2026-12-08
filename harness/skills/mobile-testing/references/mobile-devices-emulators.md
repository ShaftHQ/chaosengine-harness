# Mobile Emulators & Simulators (Android AVD & iOS `simctl`)

Load when auditing, creating, or booting Android emulators (`avdmanager`/`emulator`/`adb`) or iOS simulators (`xcrun simctl`) locally or in CI.

## 1. Iron Law 7 Approval & Doctor First

Run `python3 .chaos-engine/scripts/ci/env_doctor.py` before suggesting any SDK download, image pull, AVD creation, or boot. Obtain explicit owner approval first (`fixNext` hints are advisory, not approval).

## 2. Android AVD (Headed Local vs Headless CI)

- Check hardware acceleration (`KVM` on Linux, `HVF` on macOS, `WHPX` on Windows) via `emulator -accel-check`.
- Pick matching ABI (`x86_64` on Intel/AMD hosts; `arm64-v8a` on Apple Silicon / arm64 Linux).
- **Headless CI boot flags** (deterministic, zero GPU/audio hang):

```bash
emulator -avd ci -no-window -gpu swiftshader_indirect -no-audio -no-boot-anim -no-snapshot-save &
adb wait-for-device
until [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = "1" ]; do sleep 2; done
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
```

- Clean teardown after suite: `adb emu kill`. Never clear or kill personal/shared devices.

## 3. iOS Simulator (`xcrun simctl`, macOS Only)

- Requires full Xcode (`xcode-select -p` -> `/Applications/Xcode.app/Contents/Developer`), not Command Line Tools alone.
- Headless CI vs headed local:

```bash
xcrun simctl list devices available
xcrun simctl boot "<UDID>"
xcrun simctl bootstatus "<UDID>" -b
# Optional headed UI: open -a Simulator --args -CurrentDeviceUDID "<UDID>"
xcrun simctl shutdown "<UDID>"
```

## Linked Skills

- [appium-server-drivers.md](appium-server-drivers.md) | [mobile-automation-patterns.md](mobile-automation-patterns.md) | [env-matrix.md](../../test-env-setup/references/env-matrix.md)
