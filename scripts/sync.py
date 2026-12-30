#!/usr/bin/env python3
"""
Sync public external open-source PRs for anisur2805 via GitHub GraphQL API.

Generates:
  - data/contributions.json
  - data/contributions.csv
  - docs/contributions.json
  - README.md
  - CONTRIBUTIONS.md

Hand-curated notes in data/notes.json are preserved across syncs.
Only public repositories outside the author's own namespace are included.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"
NOTES_PATH = DATA_DIR / "notes.json"

GRAPHQL_QUERY = """
query($searchQuery: String!, $cursor: String) {
  search(query: $searchQuery, type: ISSUE, first: 50, after: $cursor) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes {
      ... on PullRequest {
        number
        title
        url
        state
        isDraft
        createdAt
        mergedAt
        closedAt
        additions
        deletions
        changedFiles
        repository {
          nameWithOwner
          isPrivate
          stargazerCount
          description
        }
        closingIssuesReferences(first: 5) {
          nodes { number title url }
        }
        labels(first: 8) {
          nodes { name }
        }
        reviewDecision
        mergedBy { login }
        comments { totalCount }
        body
      }
    }
  }
}
"""


def run_graphql(search_query: str, cursor: str | None = None) -> dict[str, Any]:
    cmd = [
        "gh",
        "api",
        "graphql",
        "-f",
        f"query={GRAPHQL_QUERY}",
        "-f",
        f"searchQuery={search_query}",
    ]
    if cursor:
        cmd += ["-f", f"cursor={cursor}"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    payload = json.loads(res.stdout)
    if "errors" in payload:
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")
    return payload["data"]["search"]


def fetch_all_prs(username: str) -> list[dict[str, Any]]:
    search_query = f"is:pr author:{username} is:public"
    cursor = None
    nodes: list[dict[str, Any]] = []
    while True:
        page = run_graphql(search_query, cursor)
        nodes.extend(n for n in page["nodes"] if n)
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    return nodes


def clean_markdown_line(text: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\(\s*(?:https?://\S+|review suggestion in https?://\S+)\s*\)", "", text, flags=re.I)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"^\s*[#>]+\s*", "", text)
    text = re.sub(r"^\s*\d+\.\s+", "", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"(?<!\w)__([^_]+)__(?!\w)", r"\1", text)
    text = re.sub(r"(?<!\w)\*([^*]+)\*(?!\w)", r"\1", text)
    # Remove inline "Closes #123." / "Fixes #123." / "Resolves #123." fragments
    text = re.sub(r"\s*(?:fixes|closes|resolves)\s+(?:#\d+|https?://\S+)\.?", "", text, flags=re.I)
    # Clean dangling punctuation/parens left after stripping URLs/refs (preserve fn() calls)
    text = re.sub(r"\s+([,.;:])", r"\1", text)
    text = re.sub(r"(?<!\w)\(\s*\)", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_boilerplate_line(line: str) -> bool:
    patterns = (
        r"^i have (?:followed|checked|reviewed|assessed|read|tested|verified|added|updated)\b",
        r"^following the above guidelines\b",
        r"^by submitting this (?:pr|pull request)\b",
        r"^this pr (?:is|was) ai[- ]assisted\b",
        r"^ai[- ]assisted\s*:",
        r"^not run\s*:",
        r"^issue no\b",
        r"^follow-up to #\d+",
        r"^@\w+\s+please review",
        r"^(?:fixes|closes|resolves|refs?|related to|part of)\s+(?:#\d+|https?://\S+)",
        r"^[-*]\s*\[[ xX]\]",
        r"^[-*]\s*i have (?:followed|checked|reviewed|assessed|read)\b",
    )
    return any(re.match(p, line.strip(), re.I) for p in patterns)


def truncate_clean(summary: str, limit: int = 220) -> str:
    summary = summary.strip()
    if not summary:
        return ""
    if summary.endswith(":"):
        summary = summary[:-1].rstrip() + "."
    if len(summary) <= limit:
        return summary
    # Prefer ending on a sentence boundary within [90, limit]
    window = summary[:limit]
    m = list(re.finditer(r"[.!?](?:\s|$)", window))
    if m and m[-1].end() >= 90:
        return window[: m[-1].end()].strip()
    cut = window.rsplit(" ", 1)[0].rstrip(",;:(")
    return cut + "…"


def extract_approach_from_body(body: str | None) -> str:
    if not body:
        return ""
    text = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    lines = [ln.strip() for ln in text.splitlines()]
    collected: list[str] = []
    skip_heading = re.compile(
        r"^(?:#{1,4}\s*)?(?:submission review guidelines|review guidelines|contributing guidelines|checklist|testing|test plan|how to test|screenshots?|screencasts?|related|before|after|type of change|changelog|notes? for reviewers|ai disclosure|ai-assisted|how to reproduce|verification|issue no\b|does this pull request change|proposed testing)\b",
        re.I,
    )
    useful_heading = re.compile(
        r"^(?:#{1,4}\s*)?(?:what(?:\s+it\s+does)?\??|why\??|summary|description|root cause|approach|fix|solution|changes?(?:\s+proposed)?|proposed changes|implementation|rationale|how\??|context)\b",
        re.I,
    )
    in_skip = False
    in_code = False
    for ln in lines:
        if ln.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if not ln:
            if collected and len(" ".join(collected)) > 150:
                break
            continue
        if ln.startswith("#"):
            if skip_heading.match(ln):
                in_skip = True
            elif useful_heading.match(ln):
                in_skip = False
            else:
                in_skip = True
            continue
        if in_skip:
            continue
        if ln.startswith("|") or ln.startswith("!"):
            continue
        if is_boilerplate_line(ln):
            continue
        stripped_bullet = re.sub(r"^[-*]\s+", "", ln)
        if is_boilerplate_line(stripped_bullet):
            continue
        cleaned = clean_markdown_line(stripped_bullet)
        if not cleaned or len(cleaned) <= 15:
            continue
        # Skip heading-like intro lines ending in ":" when we already have content or it introduces a list/snippet
        if cleaned.endswith(":") and not collected:
            # Keep meaningful lead sentence minus the colon only if no better line follows
            cleaned = cleaned[:-1].rstrip() + "."
        elif cleaned.endswith(":"):
            continue
        collected.append(cleaned)
        if len(" ".join(collected)) >= 200:
            break
    return truncate_clean(" ".join(collected), 220)


def format_review_state(item: dict[str, Any]) -> str:
    if item["state"] != "OPEN":
        return ""
    if item.get("is_draft"):
        return "Draft"
    rd = item.get("review_decision")
    return {
        "APPROVED": "Approved",
        "CHANGES_REQUESTED": "Changes Requested",
        "REVIEW_REQUIRED": "Review Required",
    }.get(rd or "", "Awaiting Review")


def infer_category(title: str, labels: list[str]) -> str:
    t = title.lower()
    lbl = " ".join(labels).lower()
    if t.startswith("docs:") or "documentation" in lbl or "docs" in t.split():
        return "Docs"
    if any(k in t for k in ("cache", "async", "perf", "unload", "pagehide", "defer", "unmount", "flush")):
        return "Performance"
    if any(k in t for k in ("security", "sanitize", "escaping", "xss", "wp_kses", "leak", "logged error", "restricted meta")):
        return "Security"
    if any(k in t for k in ("a11y", "accessibility", "focus", "tab ", "keyboard", "aria")):
        return "Accessibility"
    if any(k in t for k in ("test", "ci:", "workflow", "build:")):
        return "Testing / Tooling"
    if t.startswith("fix") or "bug" in lbl or any(k in t for k in ("prevent", "avoid", "guard", "do not", "don't", "missing", "broken", "fatal", "warning", "error")):
        return "Bug Fix"
    if any(k in t for k in ("add ", "support", "feature", "collapse", "show ", "allow ")):
        return "Feature / Enhancement"
    return "Enhancement"


def md_escape(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def normalize_prs(
    raw_prs: list[dict[str, Any]],
    username: str,
    notes_map: dict[str, dict[str, Any]],
    featured_ids: list[str],
) -> list[dict[str, Any]]:
    prefix = f"{username.lower()}/"
    featured_set = set(featured_ids)
    items: list[dict[str, Any]] = []
    for p in raw_prs:
        repo_info = p["repository"]
        if repo_info["isPrivate"]:
            continue
        repo = repo_info["nameWithOwner"]
        if repo.lower().startswith(prefix):
            continue
        pr_id = f"{repo}#{p['number']}"
        labels = [l["name"] for l in (p.get("labels") or {}).get("nodes", [])]
        note = notes_map.get(pr_id, {})
        issues = [
            {"number": i["number"], "title": i["title"], "url": i["url"]}
            for i in (p.get("closingIssuesReferences") or {}).get("nodes", [])
        ]
        if not issues and p.get("body"):
            seen = set()
            for m in re.finditer(r"(?:fixes|closes|resolves)\s+#(\d+)", p["body"], re.I):
                num = int(m.group(1))
                if num not in seen:
                    seen.add(num)
                    issues.append(
                        {
                            "number": num,
                            "title": f"Issue #{num}",
                            "url": f"https://github.com/{repo}/issues/{num}",
                        }
                    )
        approach = note.get("approach") or extract_approach_from_body(p.get("body"))
        category = note.get("category") or infer_category(p["title"], labels)
        items.append(
            {
                "id": pr_id,
                "repo": repo,
                "repo_stars": repo_info["stargazerCount"],
                "repo_description": repo_info.get("description") or "",
                "number": p["number"],
                "title": p["title"].strip(),
                "url": p["url"],
                "state": p["state"],
                "is_draft": bool(p.get("isDraft")),
                "created_at": (p.get("createdAt") or "")[:10],
                "merged_at": (p.get("mergedAt") or "")[:10] or None,
                "closed_at": (p.get("closedAt") or "")[:10] or None,
                "additions": int(p.get("additions") or 0),
                "deletions": int(p.get("deletions") or 0),
                "changed_files": int(p.get("changedFiles") or 0),
                "merged_by": (p.get("mergedBy") or {}).get("login"),
                "review_decision": p.get("reviewDecision"),
                "comments_count": int((p.get("comments") or {}).get("totalCount") or 0),
                "labels": labels,
                "issues": issues,
                "category": category,
                "approach": approach,
                "impact": note.get("impact"),
                "outcome": note.get("outcome"),
                "outcome_note": note.get("outcome_note"),
                "featured": pr_id in featured_set,
            }
        )
    items.sort(key=lambda x: (x["merged_at"] or x["closed_at"] or x["created_at"], x["repo"], x["number"]), reverse=True)
    return items


def build_summary(items: list[dict[str, Any]]) -> dict[str, Any]:
    merged = [x for x in items if x["state"] == "MERGED"]
    opened = [x for x in items if x["state"] == "OPEN"]
    closed = [x for x in items if x["state"] == "CLOSED"]
    by_repo: dict[str, dict[str, Any]] = {}
    for x in items:
        r = by_repo.setdefault(
            x["repo"],
            {"repo": x["repo"], "stars": x["repo_stars"], "total": 0, "merged": 0, "open": 0, "closed": 0},
        )
        r["total"] += 1
        r[x["state"].lower()] += 1
    repos_sorted = sorted(by_repo.values(), key=lambda r: (-r["merged"], -r["stars"], -r["total"], r["repo"]))
    by_category: dict[str, int] = defaultdict(int)
    for x in items:
        by_category[x["category"]] += 1
    outcome_counts: dict[str, int] = defaultdict(int)
    for x in closed:
        outcome_counts[x["outcome"] or "Closed"] += 1
    review_counts: dict[str, int] = defaultdict(int)
    for x in opened:
        review_counts[format_review_state(x)] += 1
    return {
        "total": len(items),
        "merged": len(merged),
        "open": len(opened),
        "closed": len(closed),
        "repositories": len(by_repo),
        "additions": sum(x["additions"] for x in items),
        "deletions": sum(x["deletions"] for x in items),
        "merged_additions": sum(x["additions"] for x in merged),
        "merged_deletions": sum(x["deletions"] for x in merged),
        "by_repo": repos_sorted,
        "by_category": dict(sorted(by_category.items(), key=lambda kv: -kv[1])),
        "open_review_states": dict(sorted(review_counts.items(), key=lambda kv: -kv[1])),
        "closed_outcomes": dict(sorted(outcome_counts.items(), key=lambda kv: -kv[1])),
    }


def fmt_issues(issues: list[dict[str, Any]]) -> str:
    if not issues:
        return "—"
    return ", ".join(f"[#{i['number']}]({i['url']})" for i in issues)


def fmt_diff(item: dict[str, Any]) -> str:
    return f"`+{item['additions']}/-{item['deletions']}`"


def render_readme(author: dict[str, Any], summary: dict[str, Any], items: list[dict[str, Any]], featured_ids: list[str], updated: str) -> str:
    merged = [x for x in items if x["state"] == "MERGED"]
    opened = [x for x in items if x["state"] == "OPEN"]
    closed = [x for x in items if x["state"] == "CLOSED"]
    by_id = {x["id"]: x for x in items}
    featured = [by_id[fid] for fid in featured_ids if fid in by_id]

    repo_url = f"https://github.com/{author['github']}/oss-contributions"
    pages_url = f"https://{author['github']}.github.io/oss-contributions/"

    wporg_link = f" · [WordPress.org]({author['wordpress_profile']})" if author.get("wordpress_profile") else ""
    lines = [
        "# Open Source Contributions",
        "",
        f"Curated, auto-synced engineering log of public open-source pull requests by **{author['name']}** ([Portfolio]({author['portfolio']}) · [GitHub](https://github.com/{author['github']}){wporg_link} · [Interactive Dashboard]({pages_url})).",
        "",
        f"![Merged PRs](https://img.shields.io/badge/Merged-{summary['merged']}-2da44e?style=flat-square) "
        f"![Open PRs](https://img.shields.io/badge/Open-{summary['open']}-d29922?style=flat-square) "
        f"![Closed PRs](https://img.shields.io/badge/Closed-{summary['closed']}-6e7781?style=flat-square) "
        f"![Repositories](https://img.shields.io/badge/Repos-{summary['repositories']}-0969da?style=flat-square) "
        f"![Last Synced](https://img.shields.io/badge/Synced-{updated}-57606a?style=flat-square)",
        "",
        "> **Scope & Transparency:** Only **public external repositories** are counted. Personal repos (`" + author["github"] + "/*`) and private repositories are excluded. Every PR status, diff stat, and issue link is synced directly from the GitHub GraphQL API. See [`APPROACH.md`](APPROACH.md) for engineering methodology and [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) for the complete ledger.",
        "",
        "## Snapshot",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Total External Public PRs | **{summary['total']}** |",
        f"| Merged | **{summary['merged']}** |",
        f"| Open (Pending Review) | **{summary['open']}** |",
        f"| Closed (Not Merged) | **{summary['closed']}** |",
        f"| Repositories Contributed To | **{summary['repositories']}** |",
        f"| Lines Changed (Merged) | `+{summary['merged_additions']} / -{summary['merged_deletions']}` |",
        "",
        "## Highlighted Work",
        "",
    ]

    for item in featured:
        badge = "✅ Merged" if item["state"] == "MERGED" else ("🟡 Open" if item["state"] == "OPEN" else "⚪ Closed")
        date_str = item["merged_at"] or item["closed_at"] or item["created_at"]
        lines.append(f"### [{item['repo']}#{item['number']}]({item['url']}) — {item['title']}")
        meta = [badge]
        review_state = format_review_state(item)
        if review_state:
            meta.append(review_state)
        meta.extend([item["category"], fmt_diff(item), date_str])
        if item["issues"]:
            meta.append("Issue: " + fmt_issues(item["issues"]))
        if item.get("merged_by"):
            meta.append(f"Merged by @{item['merged_by']}")
        lines.append(" · ".join(meta))
        lines.append("")
        if item.get("approach"):
            lines.append(f"- **Approach:** {item['approach']}")
        if item.get("impact"):
            lines.append(f"- **Impact:** {item['impact']}")
        if item.get("outcome_note"):
            lines.append(f"- **Outcome ({item.get('outcome') or 'Closed'}):** {item['outcome_note']}")
        lines.append("")

    lines += [
        f"## Merged Pull Requests ({len(merged)})",
        "",
        "| Repository | PR | Issue | Category | Diff | Merged | Approach |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for x in merged:
        approach = md_escape(x.get("approach") or "—")
        lines.append(
            f"| [{x['repo']}](https://github.com/{x['repo']}) "
            f"| [#{x['number']}]({x['url']}) {md_escape(x['title'])} "
            f"| {fmt_issues(x['issues'])} "
            f"| {x['category']} "
            f"| {fmt_diff(x)} "
            f"| {x['merged_at'] or '—'} "
            f"| {approach} |"
        )

    lines += [
        "",
        "## Ecosystem Footprint",
        "",
        "| Repository | Stars | Total | Merged | Open | Closed |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in summary["by_repo"][:20]:
        lines.append(
            f"| [{r['repo']}](https://github.com/{r['repo']}) | {r['stars']:,} | {r['total']} | {r['merged']} | {r['open']} | {r['closed']} |"
        )
    if len(summary["by_repo"]) > 20:
        lines.append(f"\n*Showing top 20 of {len(summary['by_repo'])} repositories. Full breakdown in [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) and [`data/contributions.json`](data/contributions.json).*")

    lines += [
        "",
        f"## Open / Pending Review ({len(opened)})",
        "",
        f"Currently **{len(opened)}** open PRs across major WordPress & WooCommerce ecosystem repositories (including `WordPress/gutenberg`, `woocommerce/woocommerce`, `elementor/elementor`, `Automattic/jetpack`, `Yoast/wordpress-seo`, `johnbillion/query-monitor`, `johngodley/redirection`, `Automattic/wp-super-cache`, and more).",
        "",
        "| Review / Draft State | Count |",
        "| --- | ---: |",
    ]
    for k, v in summary["open_review_states"].items():
        lines.append(f"| {k} | {v} |")
    lines += [
        "",
        "→ Browse the full list with linked issues, diffs, review state, and approaches in **[`CONTRIBUTIONS.md`](CONTRIBUTIONS.md#open--pending-review)** or the **[interactive dashboard](" + pages_url + ")**.",
        "",
        f"## Closed / Not Merged ({len(closed)})",
        "",
        "Closed PRs are tracked transparently instead of hidden. Most were superseded by earlier/more complete PRs, addressed upstream, or closed as intentional behavior:",
        "",
        "| Outcome | Count |",
        "| --- | ---: |",
    ]
    for k, v in summary["closed_outcomes"].items():
        lines.append(f"| {k} | {v} |")

    lines += [
        "",
        "→ See every closed PR and its exact outcome note in **[`CONTRIBUTIONS.md`](CONTRIBUTIONS.md#closed--not-merged)**.",
        "",
        "## Structure & Automation",
        "",
        "- [`APPROACH.md`](APPROACH.md) — Issue selection, root-cause workflow, minimal diffs, testing, and review etiquette",
        "- [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) — Complete auto-generated PR ledger (Merged, Open, Closed)",
        "- [`data/contributions.json`](data/contributions.json) / [`data/contributions.csv`](data/contributions.csv) — Structured exports for portfolio integrations",
        "- [`data/notes.json`](data/notes.json) — Hand-curated engineering notes preserved across syncs",
        "- [`scripts/sync.py`](scripts/sync.py) + [`.github/workflows/sync-contributions.yml`](.github/workflows/sync-contributions.yml) — Daily automated sync",
        "- [`docs/index.html`](docs/index.html) — Filterable GitHub Pages dashboard",
        "",
        "---",
        f"*Last synced from GitHub API on **{updated}** · Source: [{repo_url}]({repo_url})*",
        "",
    ]
    return "\n".join(lines)


def render_contributions_md(author: dict[str, Any], summary: dict[str, Any], items: list[dict[str, Any]], updated: str) -> str:
    merged = [x for x in items if x["state"] == "MERGED"]
    opened = [x for x in items if x["state"] == "OPEN"]
    closed = [x for x in items if x["state"] == "CLOSED"]

    lines = [
        "# Complete Open Source Contributions Ledger",
        "",
        f"Auto-synced on **{updated}** for [`{author['github']}`](https://github.com/{author['github']}). Excludes personal and private repositories.",
        "",
        f"- **Merged:** {len(merged)} · **Open:** {len(opened)} · **Closed:** {len(closed)} · **Total:** {len(items)} across {summary['repositories']} repositories",
        "",
        f"## Merged ({len(merged)})",
        "",
        "| Date | Repository | PR | Issue | Category | Diff | Approach |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for x in merged:
        lines.append(
            f"| {x['merged_at'] or x['created_at']} "
            f"| [{x['repo']}](https://github.com/{x['repo']}) "
            f"| [#{x['number']}]({x['url']}) {md_escape(x['title'])} "
            f"| {fmt_issues(x['issues'])} "
            f"| {x['category']} "
            f"| {fmt_diff(x)} "
            f"| {md_escape(x.get('approach') or '—')} |"
        )

    lines += [
        "",
        "## Open / Pending Review",
        "",
        f"Total open: **{len(opened)}** (sorted by newest first).",
        "",
        "| Opened | Repository | PR | Review | Issue | Category | Diff | Approach |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for x in sorted(opened, key=lambda i: (i["created_at"], i["repo"], i["number"]), reverse=True):
        lines.append(
            f"| {x['created_at']} "
            f"| [{x['repo']}](https://github.com/{x['repo']}) "
            f"| [#{x['number']}]({x['url']}) {md_escape(x['title'])} "
            f"| {format_review_state(x)} "
            f"| {fmt_issues(x['issues'])} "
            f"| {x['category']} "
            f"| {fmt_diff(x)} "
            f"| {md_escape(x.get('approach') or '—')} |"
        )

    lines += [
        "",
        "## Closed / Not Merged",
        "",
        f"Total closed: **{len(closed)}**.",
        "",
        "| Closed | Repository | PR | Issue | Outcome | Notes |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for x in sorted(closed, key=lambda i: (i["closed_at"] or i["created_at"], i["repo"], i["number"]), reverse=True):
        note = x.get("outcome_note") or x.get("approach") or "—"
        lines.append(
            f"| {x['closed_at'] or x['created_at']} "
            f"| [{x['repo']}](https://github.com/{x['repo']}) "
            f"| [#{x['number']}]({x['url']}) {md_escape(x['title'])} "
            f"| {fmt_issues(x['issues'])} "
            f"| {md_escape(x.get('outcome') or 'Closed')} "
            f"| {md_escape(note)} |"
        )

    lines += ["", "*Back to [`README.md`](README.md) · Methodology in [`APPROACH.md`](APPROACH.md)*", ""]
    return "\n".join(lines)


def write_csv(path: Path, items: list[dict[str, Any]]) -> None:
    fields = [
        "id",
        "repo",
        "repo_stars",
        "number",
        "state",
        "category",
        "title",
        "url",
        "issues",
        "created_at",
        "merged_at",
        "closed_at",
        "additions",
        "deletions",
        "changed_files",
        "merged_by",
        "outcome",
        "outcome_note",
        "approach",
        "featured",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for x in items:
            row = {k: x.get(k) for k in fields}
            row["issues"] = " ".join(i["url"] for i in x["issues"])
            writer.writerow(row)


def main() -> int:
    notes_doc = json.loads(NOTES_PATH.read_text(encoding="utf-8"))
    author = notes_doc["author"]
    featured_ids = notes_doc.get("featured", [])
    notes_map = notes_doc.get("notes", {})

    raw_file = os.environ.get("RAW_PRS_JSON")
    if raw_file:
        raw_prs = json.loads(Path(raw_file).read_text(encoding="utf-8"))
    else:
        raw_prs = fetch_all_prs(author["github"])

    items = normalize_prs(raw_prs, author["github"], notes_map, featured_ids)
    summary = build_summary(items)
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "updated_date": updated,
        "author": author,
        "summary": summary,
        "featured_ids": featured_ids,
        "contributions": items,
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    existing_path = DATA_DIR / "contributions.json"
    if existing_path.exists():
        existing = json.loads(existing_path.read_text(encoding="utf-8"))
        strip_meta = lambda d: {k: v for k, v in d.items() if k not in ("generated_at", "updated_date")}
        if strip_meta(existing) == strip_meta(payload) and not os.environ.get("FORCE_REWRITE"):
            print(
                f"No changes in {summary['total']} external public PRs across {summary['repositories']} repos "
                f"(merged={summary['merged']}, open={summary['open']}, closed={summary['closed']})."
            )
            return 0

    json_text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    existing_path.write_text(json_text, encoding="utf-8")
    (DOCS_DIR / "contributions.json").write_text(json_text, encoding="utf-8")
    write_csv(DATA_DIR / "contributions.csv", items)
    (ROOT / "README.md").write_text(render_readme(author, summary, items, featured_ids, updated), encoding="utf-8")
    (ROOT / "CONTRIBUTIONS.md").write_text(render_contributions_md(author, summary, items, updated), encoding="utf-8")

    print(
        f"Synced {summary['total']} external public PRs across {summary['repositories']} repos "
        f"(merged={summary['merged']}, open={summary['open']}, closed={summary['closed']})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
