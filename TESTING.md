# Verification

From the repository root with Python 3.12, cryptography 42+ and Node.js installed, run

```sh
python3 -m unittest discover -s verification
python3 verification/run_offline_checks.py
python3 verification/check_unity.py --inventory-only
```

All commands must exit zero. The last checks registration only. The standalone reference scripts compare synthetic output against committed JSON. They do not execute C#.

Follow [Unity preparation](docs/UNITY_BUILD_PREPARATION.md), [privacy checks](docs/PRIVACY_AND_DEPENDENCIES.md) and [device instructions](docs/QUEST_SETUP.md). Record commit, toolchain, package hashes, target, device and OS, expected and actual behavior, suite totals, unresolved failures and artifact SHA-256. Keep raw logs private. Test offline startup, denial, interruption, recovery, cancellation, process death, clean installation and upgrade using synthetic data. Reject missing or skipped results.

## Quest build and artifact checks

Use a fresh Gradle export from a verified XR scene, ARM64 only, IL2CPP, Android SDK 35, APK output with splits and app bundle disabled. Run the [backup installer](docs/PRIVACY_AND_DEPENDENCIES.md) before building. Review the exported wrapper and dependency sources. With approved dependencies cached, use the exported wrapper from the export root, for example on Windows:

```powershell
.\gradlew.bat --offline :launcher:assembleRelease
```

Check the merged manifest and XML as documented. Use authorized local signing only. Keep keys outside the project. From the repository root, use SDK Build Tools and the SHA-256 certificate fingerprint from an independent trusted record.

```sh
python3 verification/check_apk.py PATH_TO_SIGNED_APK --apksigner PATH_TO_APKSIGNER --aapt PATH_TO_AAPT --certificate EXPECTED_CERTIFICATE_SHA256
```

This checks signer identity, application ID, debug/split indicators, archive integrity and ARM64 library headers including Unity and IL2CPP. The report includes the artifact hash. The unit tests mock SDK output and use invented headers. Neither check verifies passthrough, permissions, native runtime behavior or distribution readiness.

## Native host checks

The Actions native job fetches the two pinned source revisions, compiles both adapters with warnings as errors, and links a CPU-only Linux debug library. The model-free test checks ABI version, null job rejection, allocation, cancellation and output clearing. A local equivalent after building with the CMake project under NativeAI is

```sh
python3 verification/native_smoke.py /absolute/path/to/libvitqra_llm.so
```

The speech object still requires a matching shared library. Host tests do not exercise inference, transcription, Android loading or headset resource limits. The workflow uses network access to prepare dependencies only. No account, external model or provider request is needed.

The browser-source job fetches the exact upstream revision and checks installation, ignored-file exclusion, license preservation, patch marker and overwrite refusal in a temporary project. It does not execute the browser or compile the Android module.
