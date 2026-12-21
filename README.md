# LS Redis and Memcached Object Cache

Keep WordPress objects in Redis or Memcached between requests. The plugin installs a standalone `object-cache.php` drop-in, tests connections, shows backend statistics in WordPress and supports WP-CLI. It caches objects such as options and query results. Page caching is separate.

Version 1.2.2 requires WordPress 6.0+ and PHP 8.0+.

> **Licensing hold.** The plugin header and directory readme specify GPL-3.0-or-later, while [LICENSE](LICENSE) contains the GNU Affero GPL v3. The copyright owner must resolve the [discrepancy](WORDPRESS-DIRECTORY.md#licensing-hold) before distribution or WordPress.org submission.

[Review cache settings and requirements](https://lolisoft.eu/en/plugins/hybrid-cache/?utm_source=github&utm_medium=referral&utm_campaign=ls_plugins&utm_content=hybrid-cache_en) · [Opis wtyczki po polsku](https://lolisoft.eu/plugins/hybrid-cache/?utm_source=github&utm_medium=referral&utm_campaign=ls_plugins&utm_content=hybrid-cache_pl)

## Install and verify

1. Ask your host for a Redis server and `ext-redis`, or a Memcached server and `ext-memcached`. Check the PHP runtime serving WordPress. The CLI can load different extensions.
2. Copy `smart-hybrid-cache/` into `wp-content/plugins/`, or [build the ZIP](#build-and-verify) and upload `build/smart-hybrid-cache.zip` under **Plugins → Add New → Upload Plugin**. Keep the existing directory name when updating.
3. Activate the plugin and open **Settings → LS Redis and Memcached Object Cache**. On multisite, network activate it and configure it as a super administrator on the main site.
4. Choose an engine under **General**. Enter the connection details on the matching **Redis** or **Memcached** tab and save. Under **Actions**, run the corresponding connection test. It writes, reads and deletes a temporary key.
5. Under **Behavior**, check **Enable persistent object cache drop-in** and save. PHP needs write access to the local `wp-content` directory. Back up any existing third-party drop-in before considering replacement.
6. Reload the page. Confirm **Active engine** shows Redis or Memcached. If it shows **None**, check the connection test and the notices before retrying installation under **Actions**.

![WordPress cache settings showing Redis active and both PHP extensions available](docs/screenshots/cache-settings.png)

## Cache behavior

- **Auto** tries Redis first, then Memcached, when installing or updating the drop-in. If both connections fail, it reports an error and leaves the existing file unchanged. After recovery, use **Actions → Install object cache drop-in** to retry with the saved settings.
- The drop-in starts before the Options API is available. It uses its embedded configuration and falls back to request-local memory during outages. It keeps the same backend until reconfigured.
- A flush changes this installation's cache namespace. On multisite it affects **all sites in the network**, including global groups. Other applications sharing the server keep their keys. Old entries expire or are evicted normally.
- A positive per-item expiry overrides the default TTL of 3,600 seconds. Setting the default to zero allows entries without an explicit expiry to persist until invalidation or eviction. Use a suitable eviction policy.
- WordPress handles normal object invalidation. An optional full flush on post changes runs once at shutdown. It is off by default.
- Bulk operations return per-key results. Counters retain expiry using Redis transactions or Memcached compare-and-swap. Cached objects are cloned. Use WordPress's `$found` parameter to distinguish a stored `false` from a miss.

```php
wp_cache_set( 'in_stock', false, 'catalog', 300 );
$in_stock = wp_cache_get( 'in_stock', 'catalog', false, $found );
// On a cache hit, $found is true even though $in_stock is false.
```

Use a trusted server on a private network. WordPress objects are deserialized from the cache. Redis credentials live in the database and generated PHP file. The installer requests owner-only file permissions. Diagnostics redact the password but can include hostnames, file paths and server-wide counters. Review exports before sharing them.

The plugin supports one server per backend, Redis password authentication and Redis TLS. It does not support Redis ACL usernames, Cluster or Sentinel, or Memcached SASL or TLS. See the [directory readme](smart-hybrid-cache/readme.txt) for privacy, compatibility and storage details.

## WP-CLI

Run these commands from the WordPress installation. This example tests saved settings, enables Redis and checks the active backend in a new request. Substitute `memcached` to use Memcached.

```sh
wp smart-cache test redis
wp smart-cache enable redis
wp smart-cache status
wp smart-cache diagnostics --pretty
```

| Command | Effect |
| --- | --- |
| `wp smart-cache test auto` | Tests Redis first and tries Memcached if Redis fails. |
| `wp smart-cache install-dropin` | Writes the drop-in using saved settings. |
| `wp smart-cache flush` | Invalidates the active, plugin-managed cache. Returns a nonzero exit status on failure. |
| `wp smart-cache disable` | Selects Disabled and turns off persistence. |
| `wp smart-cache remove-dropin` | Removes the owned file and clears the enable setting. |

Only use `--force` with `install-dropin` or `remove-dropin` to explicitly replace or remove another provider's file. Symbolic links require manual handling.

## Recovery

If data changed during a backend outage, flush the cache after the server recovers. For an immediate runtime bypass, add `define( 'SMART_HYBRID_CACHE_DISABLED', true );` to `wp-config.php` before WordPress loads. If an older drop-in prevents startup, rename the owned `wp-content/object-cache.php` through your hosting file manager and reinstall it from **Actions**.

Deactivation removes the owned drop-in by default. If cleanup is disabled, it writes a disabled configuration instead. Uninstall deletes settings and logs across multisite and respects the drop-in cleanup preference. Correct any filesystem errors before retrying removal.

## Build and verify

From a Git checkout, use Make, Git, Python 3.9+ and PHP CLI with ZipArchive. The plugin has no Composer or Node runtime dependencies.

```sh
make check-deps
make ci
```

- `make ci` runs syntax, release, administration and cache tests, then builds and validates `build/smart-hybrid-cache.zip`.
- `make test` uses each installed native PHP extension against its corresponding local test server at `127.0.0.1:6379` or `127.0.0.1:11211`. Each missing extension gets a deterministic test double. Use disposable servers with default settings.
- `make build` builds the ZIP without running the behavior tests. `make release` also creates a versioned copy in `build/`. The packager writes a ZIP, SHA256 checksum and per-file manifest to `release/`. Rebuild from the current checkout to avoid older artifacts.
- `make dev WP_PATH=/path/to/wordpress PORT=8090` serves an existing local installation via WP-CLI. The [integration workflow](.github/workflows/tests.yml) demonstrates separate WordPress requests, native servers and multisite checks.

The [runtime allowlist](wordpress-package.json) excludes tests, development dependencies, screenshots and nested archives. Validation compares ZIP entries against source and checks metadata, license file consistency and the unconfigured drop-in template.

## Release maintenance and contributions

Prepare the changelog and upgrade notice for the target version before using `make set-version VERSION=X.Y.Z`. Run `make ci` and `make release` after updating the version. Review the [submission guide](docs/wordpress-org-submission.md), [branding and compatibility notes](BRANDING.md) and [maintenance audit for 1.2.2](AUDIT-2026-11-09.md). The installed plugin directory, hooks, options, text domain and drop-in ownership signature retain their existing identities.

Report reproducible, non-sensitive problems through [GitHub issues](https://github.com/jomardyan/LS-redis-memcached-object-cache/issues). See [SECURITY.md](SECURITY.md) for private reporting and [CONTRIBUTING.md](CONTRIBUTING.md) for development guidance.

Copyright (c) 2026 Hayk Jomardyan - Lolisoft. See [COPYRIGHT.md](COPYRIGHT.md) for existing licenses and third-party notices.

## Admin stylesheet maintenance

This plugin ships the [RaisingStars admin kit at 31be35b](https://github.com/jomardyan/RaisingStars/tree/31be35bb778d54ae14a08e75b2faab40781bcd3d/design-system) locally in [`smart-hybrid-cache/assets/raisingstars-admin.css`](smart-hybrid-cache/assets/raisingstars-admin.css). Keep `raisingstars-icon.svg` beside each stylesheet. The shared rules apply inside `.rsa-suite`. Keep plugin-specific styles separate.

Check the packaged CSS with `sha256sum` against `ab314dfff0c90585b082b6bea729785d3ffea367133e60f4c1109ecf60a31932`. After updating, refresh cached admin assets and check keyboard focus, disabled buttons, the active tab and long labels at 320px and desktop widths. If the previous styles persist, purge the asset cache and reload the page. To roll back, restore the stylesheet and corresponding local assets from `ed8840d03325`. No database changes are needed.
