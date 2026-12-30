# Engineering Approach

This repository tracks my **public, external open-source contributions** (excluding personal repositories and private client work) with a focus on engineering quality, honest outcomes, and continuous improvement.

## 1. Issue Selection & Duplicate Checks

- Prioritize **reproducible bugs, security hardening, performance regressions, and correctness fixes** in widely used WordPress, WooCommerce, and CLI projects.
- Check linked timelines, **open PRs**, and maintainer consensus before writing code so effort doesn't duplicate active work.
  - *Lesson applied:* Early duplicate PRs (`woocommerce/action-scheduler#1453`, `WordPress/gutenberg#87966`) led to stricter search-by-symbol and open-PR checks prior to implementation.

## 2. Root-Cause First

- Read the failing code path and upstream history before proposing a patch.
- Prefer fixing the invariant at the source rather than adding defensive workarounds (for example, `wp-cli/wp-cli#6572` fixed the character-range bug directly in `Configurator::ALIAS_REGEX`; `woocommerce/woocommerce-google-analytics-integration#774` removed the blocking script dependency instead of injecting manual attributes).

## 3. Minimal, Idiomatic Diffs

- Keep PRs narrowly scoped to a single issue so maintainers can review them quickly.
- Match each repository's existing helpers, architecture, and coding standards (e.g., WPCS, PHPStan, ESLint, `wc_price()`, WordPress script loading strategies).

## 4. Verification

- Add focused regression tests where the repository has a test suite (e.g., PHPUnit test cases for valid and invalid inputs in `wp-cli/wp-cli#6572`).
- Run only the targeted checks that prove the changed behavior without introducing unrelated churn.
- Write concrete, reproducible testing instructions in PR descriptions.

## 5. Review Etiquette & Closed PRs

- A closed PR isn't a failure when it produces better upstream code or clearer design decisions.
- When another PR solves the problem more completely (`gutenberg#88217`, `#88307`, `#88481`, `elementor#38756`, `#38759`), I acknowledge the stronger approach and close promptly to keep maintainer queues clean.
- When reviewers ask for idiomatic changes (`bootscore#716` → `bootscore#718`), I follow through on the requested branch and helper APIs.

## 6. Data Integrity & Automation

- All counts, statuses, dates, linked issues, and diff stats are synced automatically from the public GitHub GraphQL API via [`.github/workflows/sync-contributions.yml`](.github/workflows/sync-contributions.yml).
- Personal repositories (`anisur2805/*`) and all private repositories are **explicitly excluded**.
- Hand-curated notes live separately in [`data/notes.json`](data/notes.json) so automated syncs never overwrite technical writeups or closed-PR context.
