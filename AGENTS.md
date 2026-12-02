# Website contribution guide

## Project

This is a Jekyll site for concise, technically serious research articles. Keep prose natural and direct: explain the research decision and evidence clearly, without marketing language or unnecessary abstraction.

## Editing rules

- Frame the blog as personal research and exploration. Never describe the
  author's models as production models, live strategies, deployed systems or
  models used at work. Avoid related wording that implies actual trading,
  funded portfolios or operational use. Describe tests, backtests and research
  preferences naturally, as research judgments, preserving the author's
  curiosity and opinions. Apply this quietly: do not add disclaimers, explain
  what cannot be mentioned, or announce the framing in the prose.
- Give every article the same structure: header, the small Contents list, an
  introduction that opens with the concrete problem, the analysis sections, a
  closing section with the judgment, then references if any. Never add a
  summary in any form (summary box, key takeaways, TL;DR), at the top or
  anywhere else. The homepage is newest first with explicit `home_after`
  continuations; Previous/Next follows `_data/reading_order.yml`. RSS remains
  chronological. Never show unpublished or unfinished articles on the site.
- The author's requested article order takes precedence over publication dates.
  Adjust dates when needed to support that order; date changes alone do not
  require further approval. Keep homepage placement and Previous/Next consistent
  with the requested sequence.
- Use short labels for method headings and statements for result headings when
  the evidence supports them. Ask a question only when the next paragraphs work
  it out. End with a calm first-person judgment, what it rests on and where it is
  limited. Don't tell the reader which method to choose. When a result motivates
  it, one paragraph on what to try next and why is fine.
- Don't state how many variants, trials or portfolios were run. Keep the
  consequence: say the settings were chosen on the same history and that the
  interval doesn't allow for that choice.
- Treat factor models as the default way of managing risk in equity market
  neutral. Say which of their jobs a test covers, and don't turn a covariance
  test into a verdict on factor models.
- State a method directly and cite its source once. Avoid "X says", "X asks" and
  "X finds".
- Define every quantity where it first appears, with its formula and how it is
  computed. Give the reason before the formula. Skip what a quant already knows.
- Use the industry terms and introduce each one once: loading for a stock and
  exposure for a portfolio, idiosyncratic, ex ante and realized, factor return,
  factor-mimicking portfolio, turnover penalty, tranching.
- Stay balanced and critical: give the strongest reason a result might not hold
  and what a method gives up. Follow “Balanced and critical” in the skill's
  `references/voice.md`.
- Keep footnotes to one or two short sentences: a source or one clarification.
  Settings lists and caveat chains go into a small table or are cut.
- Don't hedge with "noise" ("within noise", "can't distinguish from noise"). State
  uncertainty once, as an interval or a plain judgment.
- Write as a quant explaining a result (what was compared, what happened, why,
  what it means), not as a lab log of implementation steps and settings.
- Recover the article's practical research question before rewriting. Keep
  follow-up questions when a result motivates the next decision within that
  same argument. Delete unsupported branches rather than filling an appendix.
- Preserve figures that substantiate a central claim or connect steps in the
  story. Mentioning their endpoint values in prose does not replace showing
  the comparison. In the low-volatility article, retain the decile bar plot
  beside the discussion of return, volatility and Sharpe across deciles.
- Open conversationally with the concrete problem and what the article will
  try to resolve.
- Explain the evaluation design once, in the modelling article: development
  returns can be walk-forward out of sample relative to each fit, while
  repeated research choices still adapt to that history. A separate later test
  evaluates fixed specifications; scheduled refits may incorporate earlier
  observations from that period once their outcomes are known. Elsewhere, give
  the study's context in a sentence. Add no recurring disclaimers about having
  inspected or reused the later/test period, in prose, captions or footnotes,
  and don't reintroduce them through synonyms such as "both periods shaped the
  strategy." Preserve reporting dates and calculation conventions, and check the
  actual study's history before describing any evidence as independent or
  untouched. Descriptive attribution and full-history sizing examples need
  their own framing, not an invented training/test split.
- Describe implementation only when it changes the research design, evidence
  or interpretation. Keep material limitations once, where they matter.
- Whenever a post explains how a weight or score is calculated, give the
  formula and define each term where it first appears, including units where
  relevant. Add a short worked example if it helps the reader follow the
  calculation or interpret the result.
- Choose worked examples that expose the mechanism the article is about.
  Define symbols where they first enter and show the steps that connect the
  example to the general formula. Use portfolio results to explain mechanisms
  and trade-offs. Keep Python, code structure and routine engineering details
  in the research repository.
- Carry small numerical examples through the calculation and back to the
  portfolio decision. Explain what each estimate means, why a choice matters
  and how the next comparison tests it.
- Omit the sector and industry classification snapshot and historical
  reclassification caveat from all public posts. Keep dataset provenance in
  private research records.
- Write objectives and constraints symbolically, then define the symbols and
  give the numerical settings below. Use the settings from the cited backtest.
- Do not publish confidential sell-side reports, citations to them, proprietary
  source identifiers, or licensed source data. Keep private research inputs local.

- Let the first-person voice come from actual experiments and choices: what I
  tried, what I observed, and why I chose the next step. Use Max Halford and Rob
  Carver as broad references for conversational technical writing; avoid forced
  anecdotes, jokes, quips, and academic scaffolding. The model within the blog is
  `_posts/2026-10-26-ridge-style-removal.md`. Keep Resources mostly links.
- Start from a concrete case or fact, not from a general statement or an earlier
  article. Put the link to the earlier article in the second paragraph.
- Say "portfolio", not "book", in prose, headings, tables and chart labels
  (long and short portfolios, the combined portfolio).
- Avoid possessive model and portfolio labels such as "my Ridge strategy",
  "my strategy", "my portfolio", or "our model" across all articles. Use
  "the Ridge model", "the portfolio", or the specific method's name. Keep
  first person for research choices and observations, such as "I tested" or
  "I found"; refer to related articles by their title or topic.
- Write for a systematic-equity reader: use "two-way turnover", "traded
  notional", and other normal domain terms. Define the convention once.
- Call historical strategy simulations "backtests". Replace "replay" with
  "backtest" in article prose, headings, captions, and chart labels.
- Use short, natural headings and introduce each practical problem before its
  equation. Avoid formulaic process language and the word "fresh" in prose.
- Keep revision logs, archive searches, hashes, and renderer details in project
  documentation. Article source notes should be brief and useful to the reader.
- Keep internal workflow out of public articles, including captions, footnotes
  and collapsed details. Do not narrate simulation defects, saved-run handling,
  pending reruns, missing checks, repairs or bookkeeping. Manage these in the
  private research registry and engineering workflow, as do editing and
  deployment. Resolve defects that affect results before publishing those
  results; deleting a notice is not a correction. Keep reader-relevant assumptions and limitations as concise
  statements about the method or evidence, without a progress report or a
  promise of future work. Preserve useful failed research comparisons.
- Keep facts shared across articles identical everywhere: the predictor set
  (80 ranking predictors), sample periods, cost and turnover conventions, and
  headline returns. Take each from its configuration or saved output, never
  from memory or another article's prose. When a shared fact changes, rerun
  the analysis, then `grep` every post, chart source and caption for the old
  value and update them in the same commit. The attribution uses exactly the
  80 ranking predictors, set in `descriptors.json` of the attribution study.
- Use fixed capital by default. Sum daily P&L for the path, annualize the
  daily mean, and measure drawdown from the running peak in points of
  capital. Use the same basis in the prose, tables and charts. When a study
  assumes reinvestment, state that assumption beside its compounded results.
  Label whether a result averages statistics across schedules or describes
  their combined daily path. Show gross factor contributions and trading
  costs on their own lines.
- Portfolios that rebuild a published baseline are checked against it with
  `tools/book_parity.py` before their results are written up. A portfolio that runs
  at a different risk level says so once, in plain terms (realized volatility),
  without dwelling on configuration settings.
- Describe what measures show and which assumptions they use. Replace repeated
  negative contrasts with direct definitions, such as observed ranges across
  schedules. Preserve material limitations through concrete scope statements.

- Inspect the current article, assets, and git state before editing.
- Use `apply_patch` for source edits and keep changes narrowly scoped.
- Never stage, modify, revert, or delete `.DS_Store` files.
- Do not add temporary plotting scripts, scratch files, generated caches, or speculative refactors to the repository.
- Preserve existing article framing and quantitative claims unless the source evidence is checked first.
- Do not reintroduce dollar-neutrality, market-neutrality, mandate, or neutrality framing into the low-volatility article.
- Show the publication date on every post; add `last_modified_at` when an
  article's content changes so the header also shows "Updated".

## Figures

- Introduce each figure by number in the prose immediately before it. Say what
  it shows and, where it helps, what a useful result would look like. Add
  reading instructions only for an unusual display. Leave panels, axes and
  units to the labels and caption unless the argument needs them.
- Prefer short horizontal panel headings to rotated y-axis titles. Keep any
  remaining axis title very short; preserve units. Keep labels clear of lines
  and allow table text to wrap on phones without overlapping adjacent columns.
- Prefer series names directly beside time-series lines over a separate legend;
  separate close labels and keep them outside the data where possible.
- Use captions for interpretation; do not embed figure titles in images.
- Use captions above tables and below figures. Keep numeric columns aligned,
  define units and periods, and avoid repeating the same title inside an image.
- The low-volatility performance figure combines performance and drawdown.
- Its rally figure has a 2-by-2 composition: dot-com on the left and the
  April 2025–May 2026 rally on the right, indexed growth above linked gross
  portfolio contributions. Do not assign an AI or growth-factor cause without
  holdings-level attribution.
- Keep figures minimal: restrained grids, subtle reference lines, no unnecessary axis pins, and no duplicate legends.
- Use the shared interactive chart helper for finalized evidence, with quiet
  defaults; its period controls follow "Period controls" in the skill's
  `references/displays.md`. Retain reproducible light and dark SVG fallbacks
  from one shared composition per viewport. Stack episode groups and multi-panel charts
  on phones when needed for readable labels; preserve scales and definitions.
  Keep the same table structure at every viewport width.

## Site structure and concurrent work

- Apply the repository's `quant-blog-style` skill in
  `.agents/skills/quant-blog-style/` by default when preparing or launching an
  article. Preserve the original homepage list of titles, dates, topics and
  descriptions. All figures appear inside the articles.
- Post front matter owns title, description, category and canonical permalink.
  Use `{% link _posts/<file>.md %}` for article links, with anchors after the tag.
  Reading order, `home_after` and header links use source post paths, never URLs.
- Keep permalink and asset folder slugs aligned with post filenames. Shared
  assets can use their shared topic, such as performance attribution. Update
  exporters, callers, tests and documentation in the same change as a rename.
  Preserve SVG hash salts: they identify deterministic rendering, not articles.
- Layouts own page structure; includes own shared components; Sass owns shared
  styling; article CSS contains only styles specific to its content. Keep classic
  Sass `@import` while GitHub Pages uses its supported branch build.
- Before editing, inspect git status and coordinate ownership with active agents.
  Work in a separate worktree when another agent has uncommitted changes. Never
  stage, stash, revert or overwrite another agent's work. Integrate its committed
  changes before final verification and use a fast-forward merge.
- Trace callers and generated outputs before removing unused code. Preserve
  evidence bundles, reproducible inputs and stylesheet entry points. Avoid
  compatibility wrappers, redirects and aliases for retired names and URLs.
  Remove obsolete code and references at their source; preserve research evidence
  and Git history. Ask before deleting tracked files or changing site settings.

## Verification and delivery

Run `python3 scripts/build_site.py` after concrete article or asset changes; it
validates source metadata, builds Jekyll, then checks rendered references. Run
`python3 -m unittest discover -s tests` and the Node tests below. Check
`git diff --check`. Preserve any user-owned changes, especially `.DS_Store`,
then commit and push `main` so the live page can be checked.

Node comes from the conda env `blog-node`, linked into `~/.local/bin` (on
`PATH`), so `node --test tests/blog_charts.test.cjs` runs without activating
conda. `brew install node` fails on this Mac; if `node` is missing, restore
the links to `~/anaconda3/envs/blog-node/bin/{node,npm,npx}`.
