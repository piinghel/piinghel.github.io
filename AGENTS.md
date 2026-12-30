# Research blog

Start with `git status --short --branch`. Never stage, revert or overwrite
someone else’s work. Preserve evidence bundles and reproducible inputs.
Keep scratch files and caches out of Git. Leave
`.DS_Store` alone. Ask before deleting tracked files or changing site settings
unless the user already authorized that work.

- [README](README.md) covers previews, article order, chart sources and checks.
- [Quant blog style](.agents/skills/quant-blog-style/SKILL.md) covers writing,
  figures and tables. Use it for article and presentation edits.
- Keep unfinished posts unpublished. A push to `main` triggers GitHub Pages.
  Review the complete outgoing diff and keep previews and private material
  out of public commits.

## Content

- Frame the blog as personal research. Never describe models as production,
  live, deployed or used at work, or imply real trading or funded portfolios.
  Apply this quietly, without disclaimers.
- Every article: header, Contents, an introduction that opens with a concrete
  problem (link earlier articles in the second paragraph), analysis sections, a
  closing judgment, references. No summary in any form.
- Explain the evaluation design once, in the modelling article: walk-forward
  predictions, settings chosen on September 1998–December 2021 (the **validation
  period**), and January 2022–May 2026 reported separately (the **test period**
  or "after 2021"). Never call a period "development". Elsewhere give the
  context in a sentence. No recurring disclaimers about reusing the test period,
  and don't call evidence independent or untouched unless the study history
  shows it. Descriptive attribution and full-history sizing examples need their
  own framing, not an invented split.
- Don't state how many variants were run; say the settings were chosen on the
  same history and that the interval doesn't allow for that.
- State the cost model once (fees per dollar traded, turnover penalty). Don't
  add remarks that borrow, financing, slippage or market impact are excluded.
- Treat factor models as the default for equity market-neutral risk. Say which
  of their jobs a test covers; a covariance test is not a verdict on them.
- Terms: loading for a stock, exposure for a portfolio; idiosyncratic; ex ante
  and realized; factor return; factor-mimicking portfolio; turnover penalty;
  tranching; two-way turnover and traded notional (define once). Say
  "portfolio", never "book", and "backtest", never "replay". No possessive
  labels such as "my strategy"; first person is for choices and observations.
  State a method directly and cite it once, without "X says/finds". Avoid
  formulaic process language and the word "fresh".
- Define each quantity where it first appears, with its formula and units.
  Write objectives and constraints symbolically, then the settings from the
  cited backtest. Worked examples should expose the article's mechanism.
- Fixed capital by default: sum daily P&L for the path, annualize the daily
  mean, measure drawdown from the running peak in points of capital, and use
  the same basis in prose, tables and charts. State reinvestment where a study
  compounds. Say whether a result averages across schedules or describes the
  combined path. Show gross factor contributions and costs on separate lines.
- Keep facts shared across articles identical (80 ranking predictors, sample
  periods, cost and turnover conventions, headline returns), taken from saved
  output. When one changes, rerun, `grep` every post, chart source and caption,
  and update them in the same commit.
- Keep internal workflow, revision logs, hashes, renderer details, dataset
  provenance and sector-classification caveats out of articles. Resolve
  defects before publishing results. No sell-side reports, proprietary
  identifiers or licensed data.
- Check rebuilt baselines with `tools/book_parity.py` in the parent research
  workspace. Report a different risk level once, as realized volatility.
- Preserve an article's framing and quantitative claims unless the evidence is
  checked first. Keep Resources mostly links.
- Low-volatility article: keep the decile bar plot beside the decile
  discussion; no neutrality or mandate framing; its performance figure combines
  performance and drawdown; its rally figure is 2 by 2 (dot-com left, April
  2025–May 2026 right; indexed growth above linked gross contributions), with no
  AI or growth-factor cause without holdings-level attribution.
- Respect the requested article order and dates. Use `home_after` for homepage
  continuations and `_data/reading_order.yml` for Previous/Next. Update
  `last_modified_at` when content changes.

## Site changes

- Keep filenames, permalinks, assets, exporters and tests in sync. Link posts
  with `{% link _posts/<file>.md %}`. Retire obsolete paths without redirects
  or aliases.
- Keep page structure in layouts, shared components in includes and shared
  styles in Sass. Keep classic Sass `@import`.
- Introduce figures by number just before they appear. Put captions below
  figures and above tables. Keep units and labels visible at phone width.
  Regenerate themed SVGs from source, preserve hash salts and review the
  dimensions file after changing vector exports.

## Verification and delivery

On the author’s Mac, `~/.local/bin` links Node, npm and npx to the `blog-node`
Conda environment. Keep `sqlite` and `libsqlite` on matching conda-forge
builds. Verify SQLite opens from Node and Python after environment changes.

Run the [site checks](README.md#checks-and-drafts) before committing.
For a release, push the reviewed changes to `main`. Check the Pages run for
that commit and verify the affected public URLs. Report validation, deployment
and the live result separately if they disagree.
