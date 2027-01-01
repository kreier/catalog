# Changelog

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
