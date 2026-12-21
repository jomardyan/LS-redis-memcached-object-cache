# Changelog

Record each new feature under `Unreleased` in the same change that implements it. Use `Added`, `Changed` and `Fixed` as appropriate. At release, move the entries under the version and release date and start a fresh unreleased section.

## Unreleased

- Fixed admin keyboard focus on primary actions, disabled button styling and link contrast on dark headings with the RaisingStars admin stylesheet (31be35b). Refresh cached CSS after updating. No settings or data migration is required.

- Rename the plugin display name to **LS Redis and Memcached Object Cache** across current source, UI, documentation and packaging metadata.
- Preserve existing installed-plugin identifiers, settings, update URLs and legacy administration screen hooks. Proposed GitHub repository naming is documented in [BRANDING.md](BRANDING.md).

## 1.2.2 — 2026-11-09

- Synchronize the owned object-cache drop-in version and upgrade notice with 1.2.2. The complete make ci target passed, including all cache/admin/release regressions and byte-for-byte ZIP/source validation.
- Refresh release documentation and record verified WordPress/PHP compatibility, dependency checks and coverage limits.
