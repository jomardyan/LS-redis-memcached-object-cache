# Release verification for LS Redis and Memcached Object Cache

## Prepare the candidate

Use a clean checkout of the reviewed commit. Finish [QA](QA.md) and review dependency changes, migrations, compatibility and recovery steps. Keep all existing distribution and publishing workflows. Review Dependabot proposals against lockfiles, runtime requirements and test results. Never merge them automatically.

Update the [changelog](../CHANGELOG.md) under `Unreleased` with each feature, behavior change or fix. On release move those bullets to a dated heading such as `## 1.2.3 - 2026-01-15` and keep an empty `## Unreleased`. Preserve past entries. Synchronize plugin headers, constants, readme stable tags, translations and applicable release metadata through the existing version process.

## Build and inspect

Build the following distribution from the repository root with the documented prerequisites. Use a fresh checkout after tests that install development dependencies. These commands do not publish or increment versions.

```sh
python3 tools/package-wordpress.py
python3 -B .github/lolisoft/verify.py --archives
```

- `smart-hybrid-cache/smart-hybrid-cache.php` produces `release/smart-hybrid-cache-{version}.zip`.

Replace `{version}` with the plugin header version when locating the file. For an actual release run `python3 -B .github/lolisoft/verify.py --archives --tag vX.Y.Z` with the intended version. To inspect a specific candidate use `--zip path/to/file.zip` instead of `--archives`. Check the recorded SHA-256 against the delivered ZIP. Inspect the file list, production dependencies, required assets and licensing. Keep customer data, development files and credentials out. Review any other edition with its own packaging rules.

## Verify and recover

- Run WordPress Plugin Check against the extracted directory edition when applicable. Install the exact ZIP on a fresh disposable site and upgrade a copy of the previous release. Verify activation, a key workflow, data retention, deactivation and opt-in cleanup. Check logs before signing off.
- Save the reviewed commit, versions, checksum, QA results, upgrade notes and previous known-good ZIP. Back up files and data. Rehearse restoring a compatible plugin and database together if a migration cannot be reversed. Reconcile queued work before resuming it.
- The LoliSoft workflow checks PHP syntax, metadata, its own tests and changed runtime paths on pull requests and pushes to main. It checks archives on manual runs and release tags and requires matching dated notes for `vX.Y.Z` tags. Run it manually before tagging. These independent checks do not change branch protection or block separate publishing workflows.
