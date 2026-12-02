# Website contribution guide

A Jekyll site of concise, technically serious research notes. Apply the
`quant-blog-style` skill (`.agents/skills/quant-blog-style/`) when writing or
editing; its `references/voice.md` and `references/displays.md` hold the writing
and display rules. This file holds the site's own rules.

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
- Portfolios that rebuild a published baseline are checked with
  `tools/book_parity.py` before they're written up. A portfolio at a different
  risk level says so once, as realized volatility.
- Preserve an article's framing and quantitative claims unless the evidence is
  checked first. Keep Resources mostly links.
- Low-volatility article: keep the decile bar plot beside the decile
  discussion; no neutrality or mandate framing; its performance figure combines
  performance and drawdown; its rally figure is 2 by 2 (dot-com left, April
  2025–May 2026 right; indexed growth above linked gross contributions), with no
  AI or growth-factor cause without holdings-level attribution.
- Article order follows the author's request; adjust dates to fit it. Keep the
  homepage (newest first, `home_after`) and Previous/Next
  (`_data/reading_order.yml`) consistent. Never show unfinished articles. Add
  `last_modified_at` when content changes.

## Figures

- Introduce each figure by number just before it. Captions below figures and
  above tables carry the interpretation; no titles inside images.
- Keep figures minimal: short horizontal panel headings, units kept, direct
  labels beside lines instead of legends, labels clear of data.
- Use the shared interactive chart helper with reproducible light and dark SVG
  fallbacks from one composition per viewport. Stack panels on phones when
  needed; keep scales, definitions and table structure the same at every width.
- Regenerate figures from their sources; never hand-edit generated SVGs.

## Site structure and concurrent work

- Front matter owns title, description, category and permalink. Link articles
  with `{% link _posts/<file>.md %}`. Keep permalink and asset slugs aligned with
  post filenames, and rename exporters, callers and tests in the same change.
  Preserve SVG hash salts.
- Layouts own page structure, includes shared components, Sass shared styling;
  article CSS only what is specific to the article. Keep classic Sass `@import`.
- Check git status first. Never stage, revert or overwrite another agent's
  uncommitted work, and never touch `.DS_Store`. Keep edits narrowly scoped; no
  scratch scripts or caches in the repository. Ask before deleting tracked files
  or changing site settings. Remove retired code at its source, without aliases
  or redirects, and preserve evidence bundles and reproducible inputs.

## Verification and delivery

Run `python3 scripts/build_site.py`, `python3 -m unittest discover -s tests`,
`node --test tests/blog_charts.test.cjs` and `git diff --check`; after changing
vector exports, run `python3 scripts/check_site.py --update-dimensions` and
review the diff. Then commit and push `main` and check the live page.

Node comes from the conda env `blog-node`, linked into `~/.local/bin`. If `node`
is missing, restore the links to `~/anaconda3/envs/blog-node/bin/{node,npm,npx}`.
