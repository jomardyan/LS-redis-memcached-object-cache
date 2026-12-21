# Privacy review for LS Redis and Memcached Object Cache

Use this checklist to verify the current implementation before changing data flows. It describes review targets and does not assert that every field is collected or that a store complies with any law.

## Data to trace

Cache connection details, key prefixes, stored objects and diagnostics. Verify multisite isolation and controlled invalidation.

## Review each affected flow

1. Trace inputs from the form, API, hook or background job to each table, option, cache, file, log, backup or third-party destination. Record the purpose, minimum fields, access roles, destination, trigger and retention period. Document optional services and what happens when they are disabled.
2. Check capabilities and ownership for viewing, editing, export and deletion. Keep sensitive data out of URLs, error messages, analytics, screenshots and test fixtures. Protect credentials and restrict access to downloads. Inspect failure and retry paths for unintended copies.
3. Test export, erasure, scheduled cleanup and uninstall behavior where applicable. Include caches, attachments and remote copies. Preserve required business records and existing deletion choices. Document any deletion limits and responsible operator.
4. Use synthetic records to confirm exactly what is sent and retained. Update user-facing privacy guidance and applicable WordPress privacy hooks with behavior changes. Record the evidence in [QA](QA.md). Report accidental exposure through the [private reporting process](../SECURITY.md).
