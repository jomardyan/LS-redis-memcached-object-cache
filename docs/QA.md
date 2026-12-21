# Quality checks for LS Redis and Memcached Object Cache

Every feature needs automated coverage and hands-on QA. For a fix, add a regression case that fails before the fix and passes afterward. A documentation-only change needs link and content review. Test changes to tooling with valid and invalid fixtures.

## Automated checks

Use a clean checkout and the test dependencies in the [project instructions](../AGENTS.md) and [README](../README.md). Run existing workflows and these checks from the repository root in an isolated environment. Use Python 3.11 or later, Git and PHP CLI. Set BASE_SHA to the commit immediately before the work.

```sh
python3 -B .github/lolisoft/test_verify.py
python3 -B .github/lolisoft/verify.py --lint --base "${BASE_SHA:?Set BASE_SHA to the base commit}"
```

Start with the following project checks. Run any additional suites required by the affected modules.

```sh
make lint
make test
```

Add unit tests for business rules, integration tests for persistence and hooks, and browser coverage for changed user journeys. Cover success, malformed input, denied access, timeouts and repeat requests as applicable. Run configured coding standards, static analysis and frontend checks. Review failures, skipped tests and test counts.

## Hands-on verification

- Exercise cache hits, misses and backend failure on a disposable site. Test site isolation and ensure removal preserves a third-party drop-in.
- Test the changed path on a disposable installation with synthetic data. Use the lowest supported stack and a current supported stack where possible. Record exact PHP, WordPress, database and applicable WooCommerce versions. Check dependency removal, upgrade from the previous release, reactivation and retained data.
- For order changes, exercise supported HPOS and legacy modes, classic checkout and blocks as applicable. Compare totals, permissions and repeated events. For UI changes, test keyboard navigation, narrow layouts, translation and visible errors. Review browser, PHP and WordPress logs.
- Verify the [release package](RELEASE.md) before distribution. Document unsupported and untested combinations. Never infer compatibility from syntax checks alone.

## Evidence per change

Record the commit, acceptance criterion, fixture, environment, commands, test counts, expected and actual results, reviewer and open issues. Attach sanitized evidence to the change or release record. Link only genuine screenshots taken after implementation. Repeat failed checks after fixes and rerun the affected suite on the final revision.
