# Known issues and release blockers

- The repository contains a Unity overlay. This environment lacks Unity 6000.3.29f1, its MR template, Android build support and a connected Quest 3. Compilation and player behavior are unknown.
- Backup installer requires a real export and final merged-resource inspection. Runtime data removal, provider limits, consent and restore need device tests. Never use real patient information.
- Native speech, llama.cpp, models and optional OpenWebView need provenance, license and build review. The dependency inventory alone cannot grant approval.
- The procedural avatar, simulated meetings, diary, validation and recognition are prototypes. Real clinical intake, certification and live transmission remain disabled. Translation quality, font coverage and XR interactions need review.
- No verified signed APK, upgrade evidence or release approval. See [release gates](docs/INTEGRATION_AND_RELEASE_GATES.md).
- Optional OpenWebView pins SDK 36 and Build Tools 36.0.0. Verify compatibility separately from the SDK 35 reader baseline. Keep the optional symbol disabled until then.
