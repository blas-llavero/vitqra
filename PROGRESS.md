# Progress

2026-12-13 — main advanced from 616f2bc to 6f14293 through f60be8d, preserving both branches. v0.9.3 source preparation, v0.9.2 runtime checks open. Local baseline passed 12 reference checks and 17 Python tests. All 35 registrations checked separately. No workflow existed on the original main. Release evidence 2/10 gates. No APK or stable release.

2026-12-13 — Added the offline Actions workflow in 2c38e0e. No run returned at first poll. Added Gradle export backup installation. 22 Python tests passed, including five installer fixtures. Unity check stopped before import because the Editor is absent.

2026-12-13 — Actions runs 1 and 2 failed the system cryptography version check before running tests. Select runner Python and install a compatible binary wheel before verification.

2026-12-13 — [Actions run 3](https://github.com/blas-llavero/vitqra/actions/runs/49143908205) succeeded after the dependency fix. APK verifier added. Local 28 unit tests and 12 references passed. Android SDK tools and signed APK absent, so signer and badging output were simulated in tests.

2026-12-13 — [Actions run 4](https://github.com/blas-llavero/vitqra/actions/runs/49144046587) passed. Local GCC compiled the speech and llama adapters to Linux x86-64 objects against pinned sources. Replaced deprecated llama batches with explicit positions and output selection. Both compiled with warnings as errors. Added CI host linking and a model-free smoke test, pending run.

2026-12-13 — [Actions run 5](https://github.com/blas-llavero/vitqra/actions/runs/49144275846) passed both jobs including Linux linking and the model-free cancellation smoke test. Inspected three upstream source licenses. Tested the restricted browser installer against the pinned checkout, confirmed identical clean output, exclusion of an ignored file and refusal to overwrite. The optional module requires a different SDK configuration. Offline baseline remains 28/28 Python tests, 12/12 synthetic comparisons and 35 registrations. No Android or Unity execution. Release evidence remains 2/10.

2026-12-13 — [Actions run 6](https://github.com/blas-llavero/vitqra/actions/runs/49144441116) passed both jobs. Updated checkout to the pinned Node 24 revision after a runtime deprecation warning and added a separate browser installer job. Check the newest [workflow run](https://github.com/blas-llavero/vitqra/actions/workflows/offline.yml) for all three job results. Next runtime milestone requires the Unity MR environment described in TESTING.md.

2026-12-14 — Desktop preview notes (base 518fb62): show unsaved edits and current usage against the existing 10,000 UTF-16 unit limit. Offline unittest discovery: 29 passed, including label coverage across ten locales. No Unity or Quest runtime evidence. Pending in desktop preview with a blank sample note: type "Blue kite" (9 / 10000 and warning), save (warning gone), edit then load (saved text restored), delete (0 / 10000). Check glyphs and RTL separately.

2026-12-14 — Gate 3: Existing-project verification now rejects Editor results from any version other than the pinned Unity build. Based on 518fb62: nine Python verifier tests passed with simulated logs, including earlier, later and suffixed versions; 35 registrations checked. Unity, APK and headset validation remain open.
