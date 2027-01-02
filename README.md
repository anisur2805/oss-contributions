# Open Source Contributions

Curated, auto-synced engineering log of public open-source pull requests by **Anisur Rahman** ([Portfolio](https://portfolio.clandevs.cc/) · [GitHub](https://github.com/anisur2805) · [WordPress.org](https://profiles.wordpress.org/anisur8294/) · [Interactive Dashboard](https://anisur2805.github.io/oss-contributions/)).

![Merged PRs](https://img.shields.io/badge/Merged-15-2da44e?style=flat-square) ![Open PRs](https://img.shields.io/badge/Open-107-d29922?style=flat-square) ![Closed PRs](https://img.shields.io/badge/Closed-23-6e7781?style=flat-square) ![Repositories](https://img.shields.io/badge/Repos-51-0969da?style=flat-square) ![Last Synced](https://img.shields.io/badge/Synced-2027-01-02-57606a?style=flat-square)

> **Scope & Transparency:** Only **public external repositories** are counted. Personal repos (`anisur2805/*`) and private repositories are excluded. Every PR status, diff stat, and issue link is synced directly from the GitHub GraphQL API. See [`APPROACH.md`](APPROACH.md) for engineering methodology and [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) for the complete ledger.

## Snapshot

| Metric | Value |
| --- | ---: |
| Total External Public PRs | **145** |
| Merged | **15** |
| Open (Pending Review) | **107** |
| Closed (Not Merged) | **23** |
| Repositories Contributed To | **51** |
| Lines Changed (Merged) | `+902 / -440` |

## Highlighted Work

### [wp-cli/wp-cli#6572](https://github.com/wp-cli/wp-cli/pull/6572) — Fix alias regex character range
✅ Merged · Bug Fix · `+30/-1` · 2026-12-28 · Issue: [#6570](https://github.com/wp-cli/wp-cli/issues/6570) · Merged by @swissspidy

- **Approach:** Root-caused an unescaped hyphen in `Configurator::ALIAS_REGEX` (`[A-Za-z0-9-_\.\-]`) where PCRE interpreted `9-_` as an ASCII range allowing invalid chars (`:`, `@`, `?`, `[`). Moved the hyphen to the end (`^@[A-Za-z0-9._-]+$`) and added focused unit tests (`ConfiguratorTest::testAliasRegex`).
- **Impact:** Hardens CLI alias validation against unintended ASCII characters; merged by @swissspidy.

### [woocommerce/woocommerce-google-analytics-integration#774](https://github.com/woocommerce/woocommerce-google-analytics-integration/pull/774) — Print gtag.js as async by not depending on it from main.js
✅ Merged · Performance · `+11/-8` · 2026-12-28 · Issue: [#771](https://github.com/woocommerce/woocommerce-google-analytics-integration/issues/771) · Merged by @triple0t

- **Approach:** Identified that `main.js` listed `google-tag-manager` (`gtag.js`) as a dependency without a loading strategy, causing WordPress to strip the `async` attribute and block rendering. Because the tracker only invokes the inline stub on `gtag_script_handle`, removed the hard dependency so `gtag.js` loads asynchronously.
- **Impact:** Restores non-blocking `async` loading for `gtag.js` on WooCommerce storefronts; merged by @triple0t.

### [bootscore/bootscore#703](https://github.com/bootscore/bootscore/pull/703) — WC Ajax Mini Cart Quantity Buttons
✅ Merged · Feature · `+489/-158` · 2024-02-29 · Issue: [#631](https://github.com/bootscore/bootscore/issues/631) · Merged by @crftwrk

- **Approach:** Implemented AJAX quantity increment/decrement controls for the WooCommerce mini-cart sidebar without full page reloads, updating cart fragments cleanly.
- **Impact:** Shipped requested mini-cart UX improvement in bootScore.

### [WordPress/gutenberg#88476](https://github.com/WordPress/gutenberg/pull/88476) — Block Supports: Allow CSS math functions in block gap values
🟡 Open · Changes Requested · Bug Fix · `+132/-19` · 2026-12-11 · Issue: [#88467](https://github.com/WordPress/gutenberg/issues/88467)

- **Approach:** Replaced strip-then-check sanitization in `gutenberg_sanitize_block_gap_value()` with whole-value validation (`^[\w\s.,%+*/(),-]+$`, no `/*`, balanced parentheses, allowlisted `calc`/`clamp`/`min`/`max`/`var` functions), plus quote-injection and Grid `fallback_gap_value` tests.
- **Impact:** Allows CSS math functions in block gap and `theme.json` Grid column math while preventing CSS injection; all CI checks passing.

### [Yoast/wordpress-seo#23935](https://github.com/Yoast/wordpress-seo/pull/23935) — fix: hide restricted meta from autosave REST responses
🟡 Open · Awaiting Review · Security · `+7/-1` · 2026-12-11 · Issue: [#23930](https://github.com/Yoast/wordpress-seo/issues/23930)

- **Approach:** `hide_meta_from_unauthorized_rest_response()` only hooked `rest_prepare_{post_type}`, missing `rest_prepare_autosave`. Authors without `wpseo_edit_advanced_metadata` received restricted fields in autosave payloads, causing subsequent saves to fail with `403 rest_cannot_update`.
- **Impact:** Prevents leaking restricted SEO meta in REST autosave responses and stops spurious 403 save errors.

### [woocommerce/woocommerce#72756](https://github.com/woocommerce/woocommerce/pull/72756) — Bound FilterData product IDs object cache and hit empty results
🟡 Open · Awaiting Review · Performance · `+816/-16` · 2026-12-29 · Issue: [#72697](https://github.com/woocommerce/woocommerce/issues/72697)

- **Approach:** Changed `FilterData::get_cached_product_ids()` to check `false !== $cache` so empty-string results hit the object cache, added `DAY_IN_SECONDS` TTLs, and capped cache entries via `woocommerce_product_filter_cache_max_entries` with unit tests.
- **Impact:** Eliminates repeated empty-result DB queries and prevents unbounded object cache growth.

### [johnbillion/query-monitor#1216](https://github.com/johnbillion/query-monitor/pull/1216) — Don't suppress doing_it_wrong errors on REST, JSON and AJAX requests
🟡 Open · Awaiting Review · Bug Fix · `+28/-1` · 2026-12-09 · Issue: [#1079](https://github.com/johnbillion/query-monitor/issues/1079)

- **Approach:** `QM_Collector_Doing_It_Wrong::maybe_prevent_error()` suppressed `*_trigger_error` hooks for users with `view_query_monitor` even on REST, JSON, and AJAX requests where QM cannot render. Scoped suppression to HTML requests where QM displays output.
- **Impact:** Stops silently swallowing `doing_it_wrong` warnings in API/AJAX debug logs.

### [Automattic/jetpack#56645](https://github.com/Automattic/jetpack/pull/56645) — Code Block: Prevent shortcodes in code examples from running
🟡 Open · Changes Requested · Bug Fix · `+54/-1` · 2026-12-29 · Issue: [#56636](https://github.com/Automattic/jetpack/issues/56636)

- **Approach:** Encoded `[` as `&#091;` in rendered Code block content after normalization (matching Core saved HTML) and in the copy button's `data-copy-text` attribute, plus added a regression test and changelog entry.
- **Impact:** Prevents shortcodes inside code examples from executing on published pages.

## Merged Pull Requests (15)

| Repository | PR | Issue | Category | Diff | Merged | Approach |
| --- | --- | --- | --- | --- | --- | --- |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | [#27](https://github.com/WordPress/agent-guide/pull/27) Add page caching must-haves and cached-site WP-Cron note | [#8](https://github.com/WordPress/agent-guide/issues/8) | Performance | `+10/-10` | 2027-01-01 | guide/intents.md: Add page caching must-haves and a “page cache” search term, and point to Tools → Site Health for detection. |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | [#26](https://github.com/WordPress/agent-guide/pull/26) Drop 404 logs and news sitemaps from plugin must-haves | [#6](https://github.com/WordPress/agent-guide/issues/6) | Enhancement | `+17/-17` | 2027-01-01 | guide/intents.md: Remove the 404 log from the redirects answer and mention the old sitemap, server logs, Search Console and 404 logs as ways to find old URLs. |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | [#25](https://github.com/WordPress/agent-guide/pull/25) Update Playground CLI Node.js requirement to 24.18+ | [#24](https://github.com/WordPress/agent-guide/issues/24) | Enhancement | `+18/-18` | 2027-01-01 | Update the Playground CLI Node.js requirement from 20.18+ to 24.18+ in guide/skill.md, guide/core/testing.md, and guide/sites/index.md, plus MAINTAINING.md and README.md. |
| [woocommerce/woocommerce-gateway-stripe](https://github.com/woocommerce/woocommerce-gateway-stripe) | [#6368](https://github.com/woocommerce/woocommerce-gateway-stripe/pull/6368) Use currency decimal places for Stripe Dashboard refund amounts | [#6366](https://github.com/woocommerce/woocommerce-gateway-stripe/issues/6366) | Enhancement | `+108/-27` | 2026-12-31 | WC_Stripe_Webhook_Handler divided refund amounts by 100 for every currency that is not zero-decimal. Three-decimal currencies (BHD, JOD, KWD, OMR, TND) use 1000 minor units, so a KWD refund of 5.000 was recorded as 50. |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | [#23](https://github.com/WordPress/agent-guide/pull/23) Correct outdated schema claims in site profiles | [#7](https://github.com/WordPress/agent-guide/issues/7) | Enhancement | `+42/-42` | 2026-12-31 | guide/sites/recipes.md: Recipe schema makes the site eligible for rich search results. It does not guarantee them, and Google says its AI features do not require structured data. |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | [#22](https://github.com/WordPress/agent-guide/pull/22) Intents: add privacy requests and point to core export and erase tools | [#5](https://github.com/WordPress/agent-guide/issues/5) | Feature / Enhancement | `+66/-58` | 2026-12-31 | Adds a "Handle privacy requests" entry under Site essentials in guide/intents.md. It names the core privacy policy page and the export and erase tools, asks the agent to check that plugins add their data to them, and… |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | [#21](https://github.com/WordPress/agent-guide/pull/21) Troubleshooting: Playground allows alert, confirm and prompt | [#3](https://github.com/WordPress/agent-guide/issues/3) | Enhancement | `+24/-24` | 2026-12-31 | WordPress Playground includes allow-modals in its WordPress iframe, so it does not block alert(), confirm() or prompt(). Habit 1 now says some sandboxed frames block them unless they set allow-modals. |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | [#20](https://github.com/WordPress/agent-guide/pull/20) Performance and PWA: update Core Web Vitals, Lighthouse and Performance Lab facts | [#9](https://github.com/WordPress/agent-guide/issues/9) | Performance | `+18/-18` | 2026-12-31 | guide/core/performance.md: block styles load on demand in classic themes since WordPress 6.9; PageSpeed Insights shows real-user data and Lighthouse does not measure INP; Performance Lab features are separate plugins. |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | [#19](https://github.com/WordPress/agent-guide/pull/19) Security: say wp_kses_post filters HTML and does not escape it | [#4](https://github.com/WordPress/agent-guide/issues/4) | Security | `+56/-54` | 2026-12-31 | Rule 4 in guide/core/security.md listed wp_kses_post() next to the escaping functions. It keeps HTML, including id, class, style and data-*, so it is not safe for text from visitors or customers. |
| [wp-cli/wp-cli](https://github.com/wp-cli/wp-cli) | [#6572](https://github.com/wp-cli/wp-cli/pull/6572) Fix alias regex character range | [#6570](https://github.com/wp-cli/wp-cli/issues/6570) | Bug Fix | `+30/-1` | 2026-12-28 | Root-caused an unescaped hyphen in `Configurator::ALIAS_REGEX` (`[A-Za-z0-9-_\.\-]`) where PCRE interpreted `9-_` as an ASCII range allowing invalid chars (`:`, `@`, `?`, `[`). Moved the hyphen to the end (`^@[A-Za-z0-9._-]+$`) and added focused unit tests (`ConfiguratorTest::testAliasRegex`). |
| [woocommerce/woocommerce-google-analytics-integration](https://github.com/woocommerce/woocommerce-google-analytics-integration) | [#774](https://github.com/woocommerce/woocommerce-google-analytics-integration/pull/774) Print gtag.js as async by not depending on it from main.js | [#771](https://github.com/woocommerce/woocommerce-google-analytics-integration/issues/771) | Performance | `+11/-8` | 2026-12-28 | Identified that `main.js` listed `google-tag-manager` (`gtag.js`) as a dependency without a loading strategy, causing WordPress to strip the `async` attribute and block rendering. Because the tracker only invokes the inline stub on `gtag_script_handle`, removed the hard dependency so `gtag.js` loads asynchronously. |
| [bootscore/bootscore](https://github.com/bootscore/bootscore) | [#737](https://github.com/bootscore/bootscore/pull/737) Fix: Tax include and exclude subtotal in WC Mini Cart. | — | Bug Fix | `+9/-2` | 2024-03-22 | Fixed tax-inclusive vs tax-exclusive subtotal display inside the WooCommerce mini-cart to respect store tax settings. |
| [bootscore/bootscore](https://github.com/bootscore/bootscore) | [#718](https://github.com/bootscore/bootscore/pull/718) Fix dynamic currency position | — | Bug Fix | `+2/-2` | 2024-03-05 | Followed up on review feedback from #716 (which used manual symbol assembly) and updated dynamic WooCommerce currency position handling on the correct `v6.0.0-beta1` base branch. |
| [bootscore/bootscore](https://github.com/bootscore/bootscore) | [#711](https://github.com/bootscore/bootscore/pull/711) Update Ajax Path Globally | — | Bug Fix | `+2/-1` | 2024-03-01 | Standardized the AJAX endpoint path globally so storefront cart requests resolve consistently across subdirectory and custom permalink setups. |
| [bootscore/bootscore](https://github.com/bootscore/bootscore) | [#703](https://github.com/bootscore/bootscore/pull/703) WC Ajax Mini Cart Quantity Buttons | [#631](https://github.com/bootscore/bootscore/issues/631) | Feature | `+489/-158` | 2024-02-29 | Implemented AJAX quantity increment/decrement controls for the WooCommerce mini-cart sidebar without full page reloads, updating cart fragments cleanly. |

## Ecosystem Footprint

| Repository | Stars | Total | Merged | Open | Closed |
| --- | ---: | ---: | ---: | ---: | ---: |
| [WordPress/agent-guide](https://github.com/WordPress/agent-guide) | 10 | 8 | 8 | 0 | 0 |
| [bootscore/bootscore](https://github.com/bootscore/bootscore) | 382 | 6 | 4 | 0 | 2 |
| [wp-cli/wp-cli](https://github.com/wp-cli/wp-cli) | 5,195 | 1 | 1 | 0 | 0 |
| [woocommerce/woocommerce-gateway-stripe](https://github.com/woocommerce/woocommerce-gateway-stripe) | 294 | 4 | 1 | 3 | 0 |
| [woocommerce/woocommerce-google-analytics-integration](https://github.com/woocommerce/woocommerce-google-analytics-integration) | 177 | 1 | 1 | 0 | 0 |
| [WordPress/gutenberg](https://github.com/WordPress/gutenberg) | 11,814 | 14 | 0 | 6 | 8 |
| [woocommerce/woocommerce](https://github.com/woocommerce/woocommerce) | 10,659 | 4 | 0 | 3 | 1 |
| [elementor/elementor](https://github.com/elementor/elementor) | 7,142 | 10 | 0 | 7 | 3 |
| [WordPress/wordpress-develop](https://github.com/WordPress/wordpress-develop) | 3,545 | 1 | 0 | 0 | 1 |
| [Yoast/wordpress-seo](https://github.com/Yoast/wordpress-seo) | 2,042 | 2 | 0 | 2 | 0 |
| [Automattic/jetpack](https://github.com/Automattic/jetpack) | 1,867 | 1 | 0 | 1 | 0 |
| [johnbillion/query-monitor](https://github.com/johnbillion/query-monitor) | 1,785 | 1 | 0 | 1 | 0 |
| [AdvancedCustomFields/acf](https://github.com/AdvancedCustomFields/acf) | 950 | 2 | 0 | 2 | 0 |
| [awesomemotive/easy-digital-downloads](https://github.com/awesomemotive/easy-digital-downloads) | 892 | 3 | 0 | 3 | 0 |
| [WordPress/two-factor](https://github.com/WordPress/two-factor) | 833 | 1 | 0 | 1 | 0 |
| [woocommerce/action-scheduler](https://github.com/woocommerce/action-scheduler) | 729 | 1 | 0 | 0 | 1 |
| [johngodley/redirection](https://github.com/johngodley/redirection) | 644 | 1 | 0 | 0 | 1 |
| [WebDevStudios/custom-post-type-ui](https://github.com/WebDevStudios/custom-post-type-ui) | 640 | 3 | 0 | 3 | 0 |
| [siteorigin/siteorigin-panels](https://github.com/siteorigin/siteorigin-panels) | 619 | 3 | 0 | 3 | 0 |
| [Automattic/wp-super-cache](https://github.com/Automattic/wp-super-cache) | 436 | 3 | 0 | 3 | 0 |

*Showing top 20 of 51 repositories. Full breakdown in [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) and [`data/contributions.json`](data/contributions.json).*

## Open / Pending Review (107)

Currently **107** open PRs across major WordPress & WooCommerce ecosystem repositories (including `WordPress/gutenberg`, `woocommerce/woocommerce`, `elementor/elementor`, `Automattic/jetpack`, `Yoast/wordpress-seo`, `johnbillion/query-monitor`, `johngodley/redirection`, `Automattic/wp-super-cache`, and more).

| Review / Draft State | Count |
| --- | ---: |
| Awaiting Review | 67 |
| Review Required | 36 |
| Approved | 2 |
| Changes Requested | 2 |

→ Browse the full list with linked issues, diffs, review state, and approaches in **[`CONTRIBUTIONS.md`](CONTRIBUTIONS.md#open--pending-review)** or the **[interactive dashboard](https://anisur2805.github.io/oss-contributions/)**.

## Closed / Not Merged (23)

Closed PRs are tracked transparently instead of hidden. Most were superseded by earlier/more complete PRs, addressed upstream, or closed as intentional behavior:

| Outcome | Count |
| --- | ---: |
| Superseded | 8 |
| Closed | 4 |
| Intentional / Won't Fix | 2 |
| Closed Without Merge | 2 |
| Stale / Closed | 2 |
| Repo Disabled PRs | 1 |
| Needs Repro / Existing PR | 1 |
| Fixed Upstream | 1 |
| Superseded by Own PR | 1 |
| Wrong Base Branch | 1 |

→ See every closed PR and its exact outcome note in **[`CONTRIBUTIONS.md`](CONTRIBUTIONS.md#closed--not-merged)**.

## Structure & Automation

- [`APPROACH.md`](APPROACH.md) — Issue selection, root-cause workflow, minimal diffs, testing, and review etiquette
- [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) — Complete auto-generated PR ledger (Merged, Open, Closed)
- [`data/contributions.json`](data/contributions.json) / [`data/contributions.csv`](data/contributions.csv) — Structured exports for portfolio integrations
- [`data/notes.json`](data/notes.json) — Hand-curated engineering notes preserved across syncs
- [`scripts/sync.py`](scripts/sync.py) + [`.github/workflows/sync-contributions.yml`](.github/workflows/sync-contributions.yml) — Daily automated sync
- [`docs/index.html`](docs/index.html) — Filterable GitHub Pages dashboard

---
*Last synced from GitHub API on **2027-01-02** · Source: [https://github.com/anisur2805/oss-contributions](https://github.com/anisur2805/oss-contributions)*
