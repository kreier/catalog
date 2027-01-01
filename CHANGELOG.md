# Changelog

## [1.1.2] - 2027-01-01

### Added

- Automatically scanned pre-account-creation GitHub contribution years back to `2008` in `scripts/build_catalog.py` (`discover_earliest_contribution_year`), picking up imported SourceForge contributions (e.g., `kreier`'s 9 contributions in `2011`, spanning `2011–2027`).
- Added bar total labels on non-zero bars in the stacked **Contributions across all accounts** chart.
- Added a **Licenses (all public repos)** donut chart beside **Catalog API v1 adoption** and **Release / tag coverage** in a balanced 3-column row.
- Added a unit test for pre-creation year detection in `tests/test_build_catalog.py`.

### Changed

- Widened the **Most-used languages (@kreier)** legend column gap (`2.5rem`) and grouped each language/percentage pair in a subtle pill card so labels never appear attached to the neighboring column.
- Widened the **Contributions across all accounts** SVG (`viewBox="0 0 920 232"`) for 17 continuous years (`2011–2027`) and snapped the y-axis ticks to clean multiples of `1,000` (`0`, `1,000`, `2,000`, `3,000`, `4,000`).

## [1.1.1] - 2027-01-01

### Added

- Added a **`By LOC` / `By KB`** toggle to the **Most-used languages (@kreier)** card (matching `kreier/status-api`).
- Expanded `top_languages` and `top_languages_including_forks` collection from top 10 to top 25 in `scripts/build_catalog.py` and displayed up to **15 languages + Other** in a compact legend grid.

### Fixed

- Added `{ cache: "no-cache" }` to all `fetch("api/v1/...")` requests in `index.html` so browsers revalidate ETags immediately after deploys instead of mixing new HTML with stale cached JSON.

## [1.1.0] - 2027-01-01

### Added

- Automatically excluded forked repositories (such as `jetson_nano_overclock` and `MeshCommander`) and optional `data/language_excludes.txt` entries from `summary.top_languages`, while retaining `summary.top_languages_including_forks` and `summary.language_excluded_forks_count`.
- Added `/api/v1/history.json` (`HistoryResponse`) to track monthly ecosystem growth snapshots.
- Added combined multi-account yearly contribution rollup (`contributions_by_year`), per-account `yearly_contributions`, `endpoints` compliance status, `version_coverage`, and optional `status_url` / `languages` fields on `AccountRepositorySummary`.
- Added inline SVG visualizations to `index.html`: Languages donut/bars with **Original only / All public** toggle, stacked multi-account contributions bar chart, catalog adoption & version coverage donuts, and monthly growth trend card.
- Added an `Auto` / `Light` / `Dark` color theme switch (persisted in `localStorage`) and a header release version badge (populated dynamically from `/api/v1/status.json` with `v1.1.0` fallback).
- Added `@kreier` / `All accounts` scope toggle to search and sort all repositories across every monitored account, plus endpoint compliance badges in the linked accounts table.
- Added stdlib unit tests in `tests/test_build_catalog.py` and ran them in CI.

### Changed

- Parallelized linked-account collection in `scripts/build_catalog.py` (`ThreadPoolExecutor(max_workers=4)`).
- Pinned `kreier/status-api/.github/actions/generate-status` to an immutable commit SHA and added `paths-ignore` for docs-only commits.
- Updated `api/v1/openapi.yaml` `info.version` to `1.1.0` (all additions remain backwards-compatible under `/api/v1/`).

## [1.0.1] - 2027-01-01

### Fixed

- Moved the monthly hub cron from `27 4 1 * *` to `27 4 2 * *` (2nd of each month at `04:27 UTC`) so delayed 1st-of-month sibling workflows finish before aggregation.
- Resolved and populated `contributions_api_url` in `accounts.json` independently of whether `summary.contributions_all_years` is already set in a sibling `catalog.json`.
- Replaced `flynn0`'s noreply email example in `api/v1/openapi.yaml` with a neutral example (`12345678+octocat@users.noreply.github.com`).
- Updated `data/accounts.json` to register all 10 live `catalog_api_v1` repositories (plus `freetranslate/catalog` scaffold) and their `contributions_api_url` endpoints.
- Added `enrich_account_repos_metadata` to the partial-REST `legacy_repositories_json` fallback branch in `scripts/build_catalog.py`.
- Removed stale migration wording in `docs/ADOPTION.md`.

## [1.0.0] - 2027-01-01

### Added

- Defined the canonical **Catalog API v1** OpenAPI 3.1.0 specification (`api/v1/openapi.yaml` and generated `openapi.json`) covering `/api/v1/catalog.json`, `/api/v1/contributions.json`, `/api/v1/accounts.json`, and `/api/v1/status.json`.
- Added `scripts/build_catalog.py` to generate public repository catalogs enriched with `kreier/status-api` data, all-years GitHub GraphQL contribution history, and monthly multi-account rollups.
- Added `scripts/validate_api.py` to validate generated JSON payloads against the OpenAPI 3.1.0 / JSON Schema Draft 2020-12 definitions in CI.
- Added `data/accounts.json` registry for `kreier` and 12 monitored GitHub accounts with `active_since` dates (no email addresses stored for linked accounts), registering `flynn0/catalog`, `aisvn-data/catalog`, `offspring26/catalog`, and `kreiersync/catalog`.
- Added automatic version lookup fallback via per-repo `/api/v1/status.json` and GitHub `/releases/latest` / `/tags` so repositories without `kreier/status-api` cache entries still report their latest version.
- Updated `index.html` with KPI summary cards, all-years contribution breakdown alongside `lowlighter/metrics` calendars, searchable/sortable repository table, collapsible per-account repository lists, and API links.
- Added `docs/ADOPTION.md` guiding `flynn0/catalog` and future `<account>/catalog` repositories.

### Changed

- Upgraded `.github/workflows/contributions-page.yml` to `actions/checkout@v7` (`fetch-depth: 0`), `configure-pages@v6`, `upload-pages-artifact@v5`, `deploy-pages@v5`, and `lowlighter/metrics@v3.34` with `METRICS_TOKEN || GITHUB_TOKEN` fallback.
- Changed deployment schedule to monthly (`27 4 1 * *`), running after sibling catalogs such as `flynn0/catalog` (`14 3 1 * *`).
- Integrated `kreier/status-api/.github/actions/generate-status@main` to emit `/api/v1/status.json`.
