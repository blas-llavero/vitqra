# Release roadmap

The [historical roadmap](docs/ROADMAP.md) and linked feature specifications remain in scope. This checklist tracks evidence, with equal weight per gate. It measures verification coverage, not implementation effort.

- [x] 1. Reconcile main with the development and verification history, provide repeatable handoff files.
- [x] 2. Run all twelve synthetic baselines, verifier tests and check the 35 registrations locally.
- [ ] 3. v0.9.2 — resolve the pinned Unity template, record package lock, compile and pass all 35 Editor suites.
- [ ] 4. v0.9.3 — review package and native licenses, integrity, permissions, provider consent, sign-out, traffic, backup and restore on the actual build.
- [ ] 5. v0.9.4 — build a single Android ARM64 IL2CPP APK with OpenXR, validate manifest, plugins, signing and clean install.
- [ ] 6. Quest 3 — verify passthrough, controllers, clear center, left challenges/notes and right advice/settings, motion, resizing, reset, avatar visibility, accessibility, lifecycle and resource use.
- [ ] 7. Research — verify numbered areas, filters, navigation, restricted browser and reader, manual and automatic queue recovery, evidence provenance, limits, PDF/ZIP, review and reproducibility.
- [ ] 8. Assistant — verify offline AI, optional authorized account and Ollama, model refresh/selection, notes, advice, avatar dialogue, voice, subtitles, device language, override, ten locales and RTL.
- [ ] 9. Verify synthetic longitudinal, multimodal, community, previsit, aggregate, diary, quality, validation, trust, meeting, telepresence and recognition boundaries in Unity. Keep real clinical and capture paths disabled.
- [ ] 10. v1.0.0 — resolve critical issues, repeat regression and upgrade tests on final bits, record dependency notices, privacy disclosures, reproducible build instructions, signing identity, checksum and release approval.

Keep incomplete features visible in [known issues](KNOWN_ISSUES.md). Device tests and provider access require the corresponding environment. Never infer them from continuous integration.
