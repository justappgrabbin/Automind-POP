# AutoMind Operator r1.2 — Verification

## Completed build

AutoMind Operator r1.2 is a real Android debug build of the native companion, generated on 2026-12-06 with Android Gradle Plugin 8.7.3, Kotlin 2.0.21, Gradle 8.10.2, JDK 17, and Android SDK 35. The final APK is version code 12, version name 1.2.0. Existing observation, approval, device-action, and settings behavior was preserved; no feature was intentionally removed.

## Deliverables

- `AutoMind-Operator-r1.2-debug.apk`
  - Size: 107,610,083 bytes (102.62 MiB)
  - SHA-256: `62dcda36ec787d4aa6f0151255ea21cb8aad6fcf7d79a43f1a5b96bfb397d8c0`
- `AutoMind-Operator-r1.2-source.zip`
  - Size: 67,756 bytes
  - SHA-256: `6b56c4b6645f37618f8e8cdb6ea77e6f67d1137eb463d52da3fd0813118cff66`
  - Contains 26 source/build-configuration files under `AutoMind-Operator-r1.2/`.
- `AutoMind-Operator-r1.2-Verification.md`

## Changes completed

- Corrected `ObservationBus.kt` to call `SettingsStore.updateStatus()` with its actual `packageName` and `event` parameters.
- Corrected `ScreenCaptureService.kt` to derive bitmap row padding from `Image.Plane.rowStride` and `pixelStride` rather than referring to a nonexistent `rowPadding` property.
- Added the generated Gradle 8.10.2 wrapper to the source release.
- Kept observation pause, application exclusions, encrypted settings, adaptive capture, OCR, and suggestion broadcasts intact.

## Implemented functions carried forward

These capabilities are present in the compiled source, but compilation alone does not establish their behavior on a phone:

- Linux-operator pairing with a configurable server URL and agent token.
- Observation paused by default, with per-application exclusions.
- Accessibility context collection with password-field redaction.
- Notification context through Android's notification-listener permission.
- Adaptive MediaProjection screen capture and ML Kit OCR after a fresh user consent.
- Optional floating controls and approved device interactions.
- Explicit foreground clipboard sharing; unrestricted background clipboard reading is not claimed.
- Download monitoring only after the corresponding storage authorization.
- Debug builds use application ID `ai.automind.operator.debug`.

## Setup

1. Install the debug APK manually on a device running Android 10 (API 29) or later. This is a debug-signed build, not a production-signed release.
2. Start the AutoMind Linux operator separately, then enter its reachable URL and the agent token in the companion. Saving a connection does not by itself prove that every later mission or device action will succeed.
3. On a physical phone, replace the emulator-oriented default `http://10.0.2.2:3000` with the actual Linux-server address. The manifest permits cleartext HTTP for the configurable local-server connection; use HTTPS when crossing an untrusted network.
4. Grant accessibility, notification, screen-capture, overlay, notification-posting, and storage permissions separately as needed. Device interaction still requires an approved Linux mission action and local one-time confirmation.
5. To rebuild, use JDK 17 and Android SDK 35, then run `./gradlew :app:assembleDebug` from the extracted source directory. Provide the SDK through `ANDROID_HOME` or a local `local.properties` file. The APK will be written under `app/build/outputs/apk/debug/`.

## Verification performed

- Real `:app:assembleDebug` execution: **passed**, 35 tasks executed; Gradle reported `BUILD SUCCESSFUL` in 5 minutes 49 seconds.
- Separate Gradle wrapper generation: **passed**.
- Wrapper execution with `gradlew --version`: **passed**, reporting Gradle 8.10.2 and JVM 17.0.20.
- Wrapper JAR ZIP integrity: **passed**.
- Final persistent APK compared byte-for-byte with the successfully built local APK: **passed**.
- APK ZIP integrity over all entries: **passed**.
- APK signature verification with `apksigner verify --verbose --print-certs`: **passed**.
  - APK Signature Scheme v2: verified.
  - One signer: `C=US, O=Android, CN=Android Debug`.
  - Certificate SHA-256: `7e2156415c9f349c98c9d0b7b0cb67f803af1452f46a57563e128e93195fbfc5`.
- APK metadata inspected with `aapt dump badging`:
  - Package: `ai.automind.operator.debug`.
  - Version code/name: `12` / `1.2.0`.
  - Minimum SDK: `29`; target SDK: `35`; compile SDK: `35`.
  - Application label: `AutoMind Operator`.
  - Launcher: `ai.automind.operator.MainActivity`.
- Merged permissions include Internet, notifications, foreground services, media projection, special-use foreground service, overlay, boot completion, package-install requests, limited legacy external-storage read, all-files access, wake lock, and network-state access.
- Source archive ZIP integrity: **passed**.
- Source archive excludes `.gradle`, build outputs/intermediates, `local.properties`, databases, IDE state, and signing keys.
- Source archive credential/local-workspace-path scan: **passed**.
- Archived `gradlew` retains executable permissions.
- No GitHub write or release was performed.

## Not verified / known limits

- No physical-device or emulator installation was performed.
- No Android UI control was clicked on a device or emulator.
- Accessibility gestures, MediaProjection consent and capture, ML Kit OCR, notification listening, download monitoring, floating controls, clipboard sharing, boot restoration, server pairing, and background execution were not device-verified.
- No live end-to-end mission was run between this APK and the Linux operator.
- No live external provider call or live GitHub push was performed in this build verification.
- The build retains one Kotlin warning: the `getParcelableExtra` call in `ScreenCaptureService.kt` uses a deprecated Android API. It compiled successfully; runtime behavior remains device-unverified.
- Android reported that `libandroidx.graphics.path.so` and `libmlkit_google_ocr_pipeline.so` could not be stripped and were packaged as-is. This is a packaging warning, not a test of OCR behavior.
- The debug certificate is suitable for testing, not for a trusted production distribution.
- Requested permissions are broad and security-sensitive, especially all-files access, accessibility, screen capture, overlays, and package-install requests. They should be granted individually and only for the intended Linux operator pairing.
