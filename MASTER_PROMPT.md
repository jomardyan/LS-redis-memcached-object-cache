# Maintain LS Redis and Memcached Object Cache

Work on the change requested in the current task. Preserve existing behavior outside that scope. If no change is specified, ask for the task before editing.

1. Read [AGENTS.md](AGENTS.md), applicable nested instructions, the [README](README.md), [changelog](CHANGELOG.md) and relevant specifications. Inspect the current diff and workflows. Preserve unrelated edits. Use the existing implementation as the starting point.
2. Trace the affected paths from `smart-hybrid-cache/smart-hybrid-cache.php`. State the acceptance criteria, risk to stored data, integrations and compatibility, and the safest way to verify and roll back. Reproduce a reported bug before fixing it when possible.
3. Implement the smallest complete change. Follow the local design, WordPress standards, applicable WooCommerce contracts, [security](SECURITY.md) and [privacy](docs/PRIVACY.md) rules. Keep tests isolated and use synthetic data.
4. Add automated coverage for each acceptance criterion and a regression test for each fix. Follow [docs/QA.md](docs/QA.md). Exercise the working plugin manually. Inspect logs, affected permissions, error recovery and adjacent workflows. Fix defects, add regression cases and rerun affected tests and the broader suite after the last edit.
5. Update the changelog with every feature, behavior change and fix. Update installation steps, examples, compatibility notes and real screenshots after implementation where applicable. Verify the exact installable ZIP using [docs/RELEASE.md](docs/RELEASE.md) for a release candidate.
6. Review the final diff against every criterion. Repeat implementation, testing, QA and documentation until the requested scope is complete and no known defects remain in the changed behavior. Do not start unrelated work. If an external dependency blocks verification, complete independent checks and report what is missing. Never represent a skipped or empty suite as passing.

Report changed behavior, files, test commands and results, manual QA evidence, documentation, upgrade and rollback impact, and remaining risks. Keep publication and deployments separate unless expressly requested.
