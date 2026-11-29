# Project intelligence view — initial offline prototype

Tracking #40; CHAD distribution standard Neguchads/chad-recomp#9. This is an additive candidate on a focused branch from development, not a replacement for the private Control Center or existing Homepage renderer.

The closed data contract and component catalog live in navi_core/contracts/project-view.*. Only explicitly allowlisted repositories and fixed aggregate metrics are accepted. Counts are nullable, observed metadata with source type and revision where applicable, not evidence of release readiness. The allowlist is a required caller-provided approval input, not proof of visibility; an owner must verify public status and export rights before publishing. Never feed private portfolio records into this renderer. The synthetic fixture does not link to a real repo.

Run offline: create a JSON allowlist ["example/demo-recomp"] outside Git, then run:

    python -m navi_core.project_view tests/fixtures/project-view.synthetic.json --allowlist /path/to/allowlist.json --html /path/to/new-preview.html

HTML has accessible native details, deterministic cards, no script, no network calls and a restrictive CSP. It never overwrites an existing output. It is not a complete generative engine; real source adapters, freshness policy and approved public publishing remain separate work. No data is fetched or published.

## Adoption map

| Surface | Next increment |
| --- | --- |
| GitHub Profile | Reuse existing single publisher and SVGs; link approved detailed snapshots. |
| NAVI GitHomepage | Reuse current card/Universe renderers, add versioned snapshot adapter and accessible filters. |
| CDOS | Read-only approved main feature inventory and launcher audit; no game changes or legacy branch merge. |
| CSOTN | Resolve named-input migration and setup evidence via its own tracker. |
| CCOD | Inspect only publish/public-safe; avoid unreviewed branches. |
| Editors | Map schema-based indices, relationship graph and diff; no game asset redistribution. |
| NAVI local | Extend Control Center separately, retaining private state locally. Add registered component selection, dependency/impact views and HTML export after adapter review. |

CHAD owns feature/review/distribution requirements; NAVI owns read-only normalization and display. Upstream RecompLauncher schema remains authoritative. Do not infer runtime verification from manifest presence, feature counts or CI. No React/browser dependency in native games. Evaluate JSON Render/A2UI, React Flow, ECharts and other OSS only against actual requirements; no mandatory AI provider or generated code execution.

Existing PRs #33/#37 must be reviewed before live adapter integration. Native CI, real public-source validation, renderer integration, privacy review and owner approval remain acceptance items. No automatic publishing or merging.
