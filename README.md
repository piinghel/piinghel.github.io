# Pieter-Jan Inghelbrecht

Source for [piinghel.github.io](https://piinghel.github.io/), a Jekyll site for
research notes on systematic strategies, machine learning, and portfolio
construction.

Layouts, includes and styles are maintained directly in this repository.
The Gemfile declares Jekyll and the feed/SEO plugins; no theme gem is needed.

## Local preview

```bash
bundle install
bundle exec jekyll serve
```

## Equations

Use paired `$$` around inline TeX. For display math put each delimiter
on its own line. In raw HTML tables use `\(…\)` for inline math.
Single dollar signs remain available for prices.

After adding or changing equations, run `python3 scripts/render_equations.py`
and commit `_data/equations.json` with the post. The generator uses Python
Playwright, Chrome and a pinned MathJax script from jsDelivr. The normal
Jekyll build embeds the resulting SVG and MathML directly in each article.
Readers need no math script or math fonts. Run `python3 scripts/build_site.py`
to check for leftover TeX before pushing.

## Visitor analytics

Visitor statistics are available at [GoatCounter](https://piinghel.goatcounter.com/)
after signing in. The account name is configured as `goatcounter` in `_config.yml`;
the shared head loads its script only when `JEKYLL_ENV=production`, as on GitHub
Pages. Ordinary local previews do not send pageviews. Analytics start when the
tracker is published and do not recover earlier visits.

To exclude your own visits, follow GoatCounter's
[browser exclusion instructions](https://www.goatcounter.com/help/skip-dev).

## Article URLs

Every article lives at `/quants/<slug>.html`, where the slug matches the title and the
post file name. Keep only canonical URLs: retired article and asset URLs return
404. Do not add redirects, compatibility aliases or legacy stubs. Asset folders
use the article slug, and exporters and reproduction commands use the same path.

## Article reading order

`_data/reading_order.yml` is the authoritative sequence used by Previous/Next links.
Entries are source post paths, so permalink changes do not change membership.
The homepage lists posts newest first, with explicit `home_after` source paths
placing continuations beside their prerequisite, and the publication date and topic on
every entry; posts published on the same day list the latest part first (Part 2,
then 1). Resources (`navigation: false`) stays in the header rather than the list.
Previous/Next links follow the sequence from
its beginning. Place new articles beside their prerequisites and follow-ups;
keep numbered series consecutive, in part order. Publication dates and RSS
remain chronological.
The validator rejects missing or repeated sequence entries;
assign their editorial position before publishing. The post layout uses
`_includes/ordered-posts.html`; the homepage sorts by publication date. The attribution parts stay together
in `_data/reading_order.yml`; `series_id` and `series_order` identify the series
without changing publication dates.

## Checks and drafts

The normal build excludes drafts. Use `--drafts --unpublished` for a local preview.

```bash
python3 -m pip install -r requirements-checks.txt
python3 scripts/build_site.py
python3 -m unittest discover -s tests
node --test tests/blog_charts.test.cjs
git diff --check
```

The checker validates local links and fragments, SVG XML references, matching
theme dimensions, image descriptions, and exclusion of development
files. It also checks post slugs, URL collisions, obsolete output, navigation and
homepage membership, series order and source references in this guide and AGENTS.
The build wrapper checks source metadata before Jekyll writes output, then checks
the rendered pages. GitHub Pages uses a branch build; its plugin whitelist
does not run this Python validator. Run the full local checks before pushing.
The Validate site workflow repeats them on pushes and pull requests. It reports
failures independently of Pages; branch-build deployment is not gated by it.
After regenerating figures, run
`python3 scripts/check_site.py --update-dimensions` to refresh their intrinsic
sizes before rebuilding the site.

Jekyll remains deliberate: the site needs static articles, equations, SVGs,
stable permalinks, and RSS. The local build already serves those requirements;
a framework migration would not strengthen the research.

## Figure sources

### Interactive chart standard

Use the shared `scripts/blog_charts.py` exporter, `assets/js/blog-charts.js`
renderer and `blog-chart.html` include for finalized figures. The
low-volatility article is the reference for the approved interaction design.
Keep article prose, results and conclusions unchanged during chart conversions.
Do not convert evidence still being rerun. Export only allowlisted, neutrally
named portfolio aggregates, never raw inputs or their metadata.

Add `interactive_charts: true` to the post front matter. A minimal export:

```python
from pathlib import Path
from scripts.blog_charts import series, write_chart

write_chart(Path("assets/example/performance.json"),
    ["2025-01-02", "2025-01-03", "2025-01-06"],
    [series("strategy", "Strategy", "strategy", [0.0, 0.01, -0.005], additive=True)],
    {"performance": {"kind": "performance", "series": ["strategy"],
                     "additive": True, "drawdown": True}})
```

Embed with a retained static fallback:

```liquid
{% raw %}{% include blog-chart.html chart="performance"
   source="/assets/example/performance.json"
   base="/assets/example/performance" label="Cumulative P&L and drawdown" %}{% endraw %}
```

Use `role` for shared colours; `episodes` are `[label, start, end]` triples.
An `index` role supplies market context (`benchmark: true` defaults it on).
Open on the full history and show the named subperiods above the chart. Use
“Full episode” for a bounded case study and “Both periods” for two published
calendar estimates. Put custom dates and optional series under Explore. Show subtotals with nested
components rather than additive peers. Extend the helper for new chart families.
The default view must show the comparison supporting its caption. Optional detail
should answer a specific follow-up question, with units and period labels that
remain accurate after selection. Attribution `focus` can open one subtotal and
its components, with the other themes available under Explore.
Selectable coefficient matrices ship all rows in magnitude order; `defaultCount`
keeps the initial view small and enables search, row selection and a reset. Keep
the colour scale fixed when selecting predictors.

Performance paths begin at the selected opening close. Fixed-capital paths
start at zero and sum subsequent daily P&L in points of capital. A study that
assumes reinvestment can index wealth to 100 or one dollar. Prepend a zero-return
capital anchor to retain the first daily observation in the full history.
Bar windows include both endpoints. Use 252 sessions per year for sample
volatility and arithmetic zero-cash Sharpe.
Long displays sample weekly endpoints and extremes, but statistics retain every
daily observation. The pinned Plotly bundle loads once; SVGs are fallbacks.
Chart data and rendering wait until the figure approaches the viewport. Opening
a predictor list also loads its definitions immediately. This keeps the article
opening light without dropping observations or changing the figures.

Attribution uses additive P&L and drawdown in points, with arithmetic
annual P&L. The earlier joint-sizing study reports its original mean of
separately compounded schedule paths. Its window statistics describe that
path. Theme contributions use P&L and variance shares. Regime selections
intersect the original episode classifications.
Long/short theme detail loads on demand. Correlation periods use the retained
annual matrices, weighted by their observation counts. Keep configuration and
calculation checks out of the article; state only the conventions a reader needs.
IC zooms recompute the cumulative sum and mean of the sampled observations in
that window; they leave the explicitly labelled annual correlation window intact.

The exporters consume completed aggregate outputs; they never run backtests:

```bash
python3 scripts/export_predictor_data.py --evidence /path/to/regression/evidence
python3 scripts/export_combining_predictors_charts.py --article /path/to/regression/article
python3 scripts/export_joint_sizing_charts.py --inputs /path/to/optimizer/figure_inputs
python3 scripts/export_calibrated_attribution.py /path/to/daily.parquet /path/to/factors.parquet /path/to/episodes.csv assets/portfolio-attribution/calibrated /path/to/summary.json --fit-intervals /path/to/calibrated_ridge_fit_intervals.json
```

The attribution exporter computes date-block bounds from the plotted daily
series. The Ridge study’s fit interval evidence is checked against the exact
portfolio and leg ledgers before its aggregate bounds are included.

Regenerate the reference with:

```bash
python3 scripts/export_low_volatility_sizing_charts.py --baseline /path/to/completed/run --hedge /path/to/completed/hedge
python3 -m unittest discover -s tests
node --test tests/blog_charts.test.cjs
```

Before committing, reconcile full-window values, inspect desktop/phone and both
themes, test ranges and legends, and run the site checks. Scan the diff, exports
and built site for confidential source identifiers. Keep checks, mismatches and
page-weight comparisons in the private review, not in article prose.

Static fallbacks have light/dark SVG variants, with phone layouts where needed, drawn
from one composition per viewport. Renderers in `scripts/` read only the aggregate
JSON or CSV beside the figures; an `--outputs`, `--sweep` or `--geometry` option
first refreshes that aggregate from the research project's saved results. Install
`requirements-figures.txt` (Matplotlib 3.10.8 reproduces the committed SVGs byte
for byte), run the renderer from this directory, then
`python3 scripts/check_site.py --update-dimensions`.

| Article | Figures | Source |
| --- | --- | --- |
| Low volatility | 1 and 2 | `python -m low_volatility_factor.hedge_figures` in [low-vol-to-portfolio](https://github.com/piinghel/low-vol-to-portfolio) |
| | Table 1 | HTML table in the article. Volatility and mean ex-ante beta come from the before-cost low- and high-volatility legs in `stage_metrics.csv`. |
| | Figure 3 | `python -m low_volatility_factor.article_figures` in the same repository |
| Regression | 1 (explorer), 3–6 | Shared chart helper and `assets/js/predictor-structure.js`; data from `scripts/export_predictor_data.py` and `scripts/export_combining_predictors_charts.py` |
| | 1 (no-JavaScript fallback) | `scripts/render_predictor_structure.py` |
| | 2 | `scripts/render_predictor_training_design.py` |
| | 3 (no-JavaScript fallback) | `scripts/render_predictor_deciles.py` from the published `deciles.json` |
| | 6 (no-JavaScript fallback) | `scripts/render_panel_fallbacks.py` |
| Joint sizing | all | `scripts/export_joint_sizing_charts.py` and the shared helper; Figure 1 fallback from `scripts/render_panel_fallbacks.py`, other fallbacks from the private portfolio-optimization project |
| Attribution Part 1 | 1–3 | `scripts/export_calibrated_attribution.py` generates the chart data and fallbacks for the calibrated Ridge portfolio |
| Attribution Part 2 | 1–2 | Same exporter and calibrated Ridge portfolio |
| Rebalancing luck | 1 and 3 | `rebalance_tranching.ridge_figures` in [rebalance-tranching](https://github.com/piinghel/rebalance-tranching). Figure 2 is the HTML sleeve schedule in the article. |
| Momentum crashes | 1 and 3 | `scripts/render_momentum_figures.py` |
| | 2 and 4 | `scripts/export_momentum_charts.py`; SVG fallbacks from `scripts/render_momentum_figures.py` |
| Style removal | all | `scripts/export_style_removal_charts.py` from the `projects/ridge_style_removal` evidence |
| Factor risk | Part 1 Figures 3–5, Part 2 residual figure | `scripts/export_factor_risk_charts.py` (`--daily`, `--pair-history`, `--clusters`, `--fixed-book-forecasts`, `--output`) from the factor-risk-model study |
| Stock-ranking models | all | `scripts/export_equity_model_charts.py` (`--report`, `--profiles`, `--correlations`, `--books`, `--period`) |

The momentum figures use portfolio-level development evidence in
`projects/momentum_crashes_public/outputs/evidence` and the verified Ridge
continuation's daily momentum deciles and relative portfolio P&L in
`data/runs/momentum_crash_holdout_20261001`. The stock-sized momentum leg uses
`data/runs/momentum_article_sizing_20261128/results/stock_sizing_daily.parquet`.
Run both momentum scripts from the blog directory, then update figure dimensions.
The continuation chart preserves all first-trade P&L and the three-schedule
denominator; it includes only the three standalone approaches used in the article.

The regression evidence and its provenance are described in
[`assets/combining-predictors/evidence`](assets/combining-predictors/evidence/README.md).
Both attribution articles use the calibrated stock-shrinkage Ridge backtest
with dated long and short trading fees. The exporter reads the retained
daily account results, factor contributions and market episodes. The public
files contain portfolio aggregates only. The superseded attribution and style
budget exports and scripts remain in [the earlier site revision](https://github.com/piinghel/piinghel.github.io/tree/2fa37aee8a6192f24981b169fcc4b83e3d9c1295).

The tranching calculations and renderer live in rebalance-tranching. Export
the matched Ridge-80 figures and interactive data directly to this blog's
`assets/rebalancing-luck/` directory. From the research repository:

```bash
uv sync --locked
uv run python -m rebalance_tranching.ridge_figures \
  --input data/ridge80_calendar_daily.parquet \
  --output /path/to/piinghel.github.io/assets/rebalancing-luck \
  --blog /path/to/piinghel.github.io
```

The low-volatility figures are rendered from the retained September 2026 run
(`output/turnover-review-2026-09-05` and `output/point-in-time-beta-2026-09-14`
in that project). Copy the desktop, phone, light and dark versions of
`decile_profile`, `performance_and_drawdowns` and `regime_comparison` into
the blog. The other study figures are research diagnostics.

The optimizer figures were regenerated from the active main-worktree evidence
of the private portfolio-optimization project. Older experimental branches and their
reports are historical, not interchangeable with the current article's runs.

## Research repositories

| Material | Location | Reproduction scope |
| --- | --- | --- |
| Site and regression figure sources | This repository | Renderers and public aggregate JSON; the CSV inputs described in the evidence README remain in the private research checkout |
| Low-volatility sizing | [low-vol-to-portfolio](https://github.com/piinghel/low-vol-to-portfolio) | Independent sizing example; full runner needs its configured inputs and dependencies |
| Optimizer methods and evidence | [portfolio-optimization-study](https://github.com/piinghel/portfolio-optimization-study) | One-rebalance control example and figures from included portfolio results |
| Rebalance tranching | [rebalance-tranching](https://github.com/piinghel/rebalance-tranching) | Mixture calculations, examples and figures from included daily portfolios |
| Ridge estimator and research index | [systematic-equity-research](https://github.com/piinghel/systematic-equity-research) | Sample-scaled estimator and a runnable example |

Each study records its own evidence and reproduction scope. Returns from a
different portfolio specification cannot substitute for a matched model
comparison.

## Site maintenance

| Source | Owns |
| --- | --- |
| `_posts/` front matter | Article identity and public metadata |
| `_data/reading_order.yml` | Editorial Previous/Next sequence |
| `_layouts/` and `_includes/` | Page structure and shared components |
| `_sass/`, `assets/css/`, `assets/js/` | Shared presentation and browser behaviour |
| `scripts/` and `tests/` | Figure exports, reproducible renderers and validation |

Use Liquid source links between articles. Rename a source file, its asset folder
and all exporter/documentation callers together; remove retired URLs and names
instead of adding compatibility aliases. Inspect
callers before removing unused material, and preserve the documented evidence
bundle and `assets/css/style.scss` entry point. Read AGENTS before concurrent work.

The repository’s [Quant Blog Style skill](.agents/skills/quant-blog-style/SKILL.md) records the house conventions for
prose, figures, captions, tables and mobile presentation. Invoke it as
`$quant-blog-style` when preparing future posts.

`_sass/site.scss` owns layout, typography, tables, and theme tokens;
`_sass/_figures.scss` owns figure sizing. `.compact-table` is the narrow-table
style shared across articles. Dense figures and tables scroll within the
article on narrow screens. Keep one shared composition for both themes.
