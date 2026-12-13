# Verification

From the repository root with Python 3.12, cryptography 42+ and Node.js installed, run

```sh
python3 -m unittest discover -s verification
python3 verification/run_offline_checks.py
python3 verification/check_unity.py --inventory-only
```

All commands must exit zero. The last checks registration only. The standalone reference scripts compare synthetic output against committed JSON. They do not execute C#.

Follow [Unity preparation](docs/UNITY_BUILD_PREPARATION.md), [privacy checks](docs/PRIVACY_AND_DEPENDENCIES.md) and [device instructions](docs/QUEST_SETUP.md). Record commit, toolchain, package hashes, target, device and OS, expected and actual behavior, suite totals, unresolved failures and artifact SHA-256. Keep raw logs private. Test offline startup, denial, interruption, recovery, cancellation, process death, clean installation and upgrade using synthetic data. Reject missing or skipped results.
