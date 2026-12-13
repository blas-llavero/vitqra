# Resume here

1. Check main and Actions, repeat [offline checks](TESTING.md), fix failures first.
2. Run the pinned Unity import and integration command in [build preparation](docs/UNITY_BUILD_PREPARATION.md). Record the real summary and fix compilation or suite failures.
3. Run `python3 verification/install_backup.py EXPORT` on a fresh Gradle export, check merged resources and review resolved packages, native binaries and transitive licenses using THIRD_PARTY_NOTICES.md as the source baseline. Continue independent packaging checks when Unity is unavailable.
4. Run the signed APK checks in TESTING.md. Follow [Quest setup](docs/QUEST_SETUP.md) and complete each open [roadmap gate](ROADMAP.md). Update evidence before changing status.
