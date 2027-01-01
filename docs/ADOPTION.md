# Adopting Catalog API v1

This guide explains how `flynn0/catalog` and future `<account>/catalog` repositories implement the shared **OpenAPI 3.1.0** contract hosted at:

- YAML: `https://kreier.github.io/catalog/api/v1/openapi.yaml`
- JSON: `https://kreier.github.io/catalog/api/v1/openapi.json`

Once a repository publishes `/api/v1/catalog.json` on GitHub Pages, `kreier/catalog`'s monthly aggregator automatically discovers it (`source_mode: "catalog_api_v1"`) with zero extra GitHub API quota.

## Endpoints

| Path | Required | Description |
| :--- | :--- | :--- |
| `/api/v1/catalog.json` | Yes | Public repository inventory and summary stats (`CatalogResponse`). |
| `/api/v1/status.json` | Recommended | Build metadata compatible with `kreier/status-api` v1 (`StatusResponse`). |
| `/api/v1/contributions.json` | Optional | Yearly/monthly contribution totals and streaks (`ContributionsResponse`). |
| `/api/v1/accounts.json` | Hub only | Multi-account rollup published by `kreier/catalog` (`AccountsOverviewResponse`). |
| `/api/v1/openapi.yaml` / `.json` | Reference | Published by `kreier/catalog`; sibling repos reference its URL in `api_spec`. |

## Migrating `flynn0/catalog` (and legacy `repositories.json` catalogs)

`flynn0/catalog` now serves as the first linked account implementing Catalog API v1 (`/api/v1/catalog.json`, `/api/v1/contributions.json`, and `/api/v1/status.json`) while keeping legacy `repositories.json` for backwards compatibility.

For any future account migrating from a `repositories.json` format like:

```json
{
  "account": "flynn0",
  "generated_at": "2027-01-01T04:18:14.781453+00:00",
  "repositories": [
    {
      "name": "catalog",
      "html_url": "https://github.com/flynn0/catalog",
      "created_at": "2027-01-01T03:02:02Z",
      "size_kb": 24,
      "commit_count": 11
    }
  ]
}
```

Until `flynn0/catalog` adopts v1, `kreier/catalog` reads `repositories.json` as `legacy_repositories_json`. To upgrade `flynn0/catalog` to native v1 while keeping `repositories.json` alive for backwards compatibility:

1. Generate `_site/api/v1/catalog.json` with `schema_version: 1`, `api_spec: "https://kreier.github.io/catalog/api/v1/openapi.yaml"`, UTC `YYYY-MM-DDTHH:MM:SSZ` timestamps, `account`, `schedule`, `links`, `summary`, and enriched `repositories`.
   - Map `account` string -> `account.login`.
   - Normalize `generated_at` to `YYYY-MM-DDTHH:MM:SSZ` (drop fractional seconds and use `Z`).
   - Add `full_name`, `default_branch`, `stars`, `forks`, `open_issues`, `archived`, `fork`, `has_pages`, and `data_source` to each repository entry.
2. Optionally keep writing `_site/repositories.json` during migration, and update `index.html` to read `api/v1/catalog.json`.
3. Add `kreier/status-api/.github/actions/generate-status@main` right before `actions/upload-pages-artifact@v5` to emit `_site/api/v1/status.json`.
4. Keep the monthly cron on the 1st of the month between `01:00–03:30 UTC` (e.g., `flynn0/catalog` already uses `14 3 1 * *`) so sibling catalogs finish before the `kreier/catalog` hub runs at `27 4 1 * *`.

## Minimal Workflow Snippet for New Account Catalogs

```yaml
- name: Build Catalog API v1
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  run: |
    mkdir -p _site
    cp index.html _site/
    python3 scripts/build_catalog.py \
      --owner <account-login> \
      --output-dir _site \
      --skip-status-cache \
      --skip-accounts

- name: Generate /api/v1/status.json
  uses: kreier/status-api/.github/actions/generate-status@main
  with:
    site_dir: ./_site
    build_type: static
    source_path: .
```

You can validate your generated `_site/api/v1/catalog.json` directly against `https://kreier.github.io/catalog/api/v1/openapi.json` using any OpenAPI 3.1 / JSON Schema Draft 2020-12 validator.

## Privacy Rules

- Never include private repository names, URLs, commit counts, or metadata in any endpoint or tracked file.
- `account.noreply_email` and `account.name` are optional; omit them if you prefer not to publish them.
- Check `contributions.json` `has_restricted_contributions` before publishing if using a personal `METRICS_TOKEN` with private repository access.
