# Privacy and dependency review for v0.9.3

Initial source review against c91d75c07d54915a9fc3d421d49e2ab3d85d6bb7. No live accounts, network probes, patient data or signed player were used. This review covers selected provider code and packaging inputs. Release approval remains blocked.

## Provider boundaries

| Area | Source observations | Verification still required |
| --- | --- | --- |
| [ChatGPT account](../UnityStarter/Assets/VITQRA/Android/VitqraChatAccount.java) | System browser authorization and loopback callback. HTTPS account and resource requests disable redirects and caching. The app seals the account record using Android Keystore and writes it to private preferences. Host identity and usage counters share the preference file. Sign-out retains registration and subject, clears local credentials on success and attempts remote revocation. | Test cancellation, process death, unreadable keys, failed writes, revocation failure, logs and restore on a disposable device. Treat local sign-out and remote revocation as separate outcomes. |
| [Educational requests](CHATGPT_RESEARCH.md) | Explicit session consent for predefined exercises. Catalog refresh and a user-triggered connection test are separate paths. Plan usage can consume allowances. | Check the actual request bodies, cancellation, limits, sign-out and provider changes before any live testing with authorization. |
| [Ollama](../UnityStarter/Assets/VITQRA/Scripts/XR/VitqraOllama.cs) | Configured HTTPS server, tags and chat paths, redirects disabled. | Confirm certificate trust, model provenance and disabled cloud fallback on the user-controlled server. |
| [Startup](AI_CATALOG_LIFECYCLE.md) | Catalog refresh can run for configured providers independently of selection. Public guidance and discovery have separate network paths. | Record destinations and timing on a test build, including offline startup. Do not retain tokens or request bodies in logs. |

## Android backup packaging

The files under [packaging/android/res/xml](../packaging/android/res/xml) are templates outside the Unity overlay. They have no effect until integrated. In the exported application module, merge their rules into the appropriate resources under `src/main/res/xml`. Preserve existing exclusions. Reference both resources from the application element, using the Android namespace.

```xml
android:fullBackupContent="@xml/vitqra_backup"
android:dataExtractionRules="@xml/vitqra_extraction"
```

Check the actual merged application manifest and corresponding merged text resource tree before resource compilation. Use a compile SDK supporting dataExtractionRules. Follow the [Android backup documentation](https://developer.android.com/identity/data/autobackup). The check expects these exact resource names, the default XML files and explicit preference exclusions in legacy, cloud and device transfer rules. It also checks matching qualified variants and any explicit cross-platform transfer section. Custom backup agents require manual review.

```sh
python3 verification/audit_project.py --manifest "/path/to/merged/AndroidManifest.xml" --res "/path/to/merged/res"
```

The check only inspects the supplied text files. It cannot verify the APK, system behavior, other app files, exports or user-generated documents. Check final resources and exercise backup, restore and device migration using synthetic data on supported platforms.

## Unity dependency inventory

After Unity resolves packages, run the following command on the staged project.

```sh
python3 verification/audit_project.py --project "/path/to/VITQRA-Unity"
python3 -m unittest discover -s verification
```

The read-only command lists direct and transitive lock entries, dependency links, source categories and metadata hashes. It checks missing links and direct registry or built-in version discrepancies. Review discrepancies manually. Git URLs, local paths and raw non-registry version strings are omitted. Package names can still be private. Keep reports local pending review. Hashes identify metadata only. The tool does not verify installed binaries, check advisories or determine licenses. Every license remains pending and release_approved stays false.

| Component | Evidence to collect before distribution |
| --- | --- |
| Unity, OpenXR, Meta, XR Interaction Toolkit and AR Foundation | Actual resolved versions, transitive notices and scope of accepted platform exceptions. Template versions are documented in [build preparation](UNITY_BUILD_PREPARATION.md). |
| Optional OpenWebView | Match source to commit 9b7aa413bce9e186fd9277e8bcf193ae48fcf665, inspect local modifications and native artifacts, preserve MIT attribution. |
| Optional llama.cpp and sherpa-onnx | Record exact source revisions, build inputs, binary hashes and notices. Review model and voice licenses separately. |

No resolved Unity package lock or merged Android output was available for this review. Nine offline audit tests use temporary fixtures and repository XML, including a check against the actual Java preference name. See [third-party notices](../THIRD_PARTY_NOTICES.md) and [release gates](INTEGRATION_AND_RELEASE_GATES.md).

## Install in a disposable Gradle export

After exporting the Unity Android project and before running Gradle, run this from the repository root on every fresh export.

```sh
python3 verification/install_backup.py "/path/to/gradle-export"
```

The installer targets launcher/src/main, adds missing references and XML, and checks all supplied variants. It preserves compatible policies, refuses conflicting references or custom agents, and rolls back newly created files on validation failure. Review conflicts manually and preserve existing exclusions. Repeat the merged manifest check above after Gradle processes resources. A direct Unity APK build bypasses this step.
