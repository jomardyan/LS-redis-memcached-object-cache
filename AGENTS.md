# Repository instructions

## Changelog requirement

- Update [CHANGELOG.md](CHANGELOG.md) in the same change as every new plugin feature, behaviour change or bug fix. Add entries under `Unreleased`. Use `Added` for features, `Changed` for changes and `Fixed` for fixes.
- Describe the user impact and any required configuration, migration or compatibility changes. Verify that each change has an entry before marking it complete.
- At release, move the entries into a dated version section, preserve earlier history and start a fresh `Unreleased` section.

## Plugin maintenance and acceptance

These checks supplement the existing project and package instructions. Keep their scope, stricter requirements, build commands and release processes intact.

- Trace changes from `smart-hybrid-cache/smart-hybrid-cache.php` through affected hooks, storage, scheduled work, external services and uninstall paths. Preserve public APIs, plugin identity, text domains, stored data and upgrade paths. Use versioned, repeatable migrations and plan recovery before changing data.
- Follow WordPress coding standards. Validate and sanitize input, check capabilities and object ownership, verify nonces for browser mutations, authorize REST routes, prepare database queries and escape output for its context. Translate visible strings. Scope assets and use the existing design in `smart-hybrid-cache/assets/raisingstars-admin.css`. Keep controls keyboard accessible.
- For WooCommerce paths, use supported APIs and CRUD objects for order data. Verify HPOS, supported checkout modes, dependency failures and retry safety where relevant. Keep costly work bounded and avoid duplicate side effects.
- Require automated tests and hands-on QA for every feature and fix. Add regression coverage, fix failures and repeat [QA](docs/QA.md) until the requested scope passes. Record any unverified step as open.
- Maintain [README.md](README.md), the packaged readme and affected guides with the implementation. Capture real, sanitized screenshots of changed screens only after they work. Never use mock screenshots or placeholders.
- Apply [security reporting](SECURITY.md), [privacy checks](docs/PRIVACY.md) and [release verification](docs/RELEASE.md). Do not publish, deploy, bump versions or contact live customer services without a specific request.

Use [MASTER_PROMPT.md](MASTER_PROMPT.md) to start a maintenance task.
