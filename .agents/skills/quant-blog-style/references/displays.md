# Display standard

Make the research comparison easy to understand at normal article width.
General figure principles, including the role of color, live in
`wilke-research-figures`; this file holds the site's own decisions.

Before every figure, introduce it by number in the article text. Say what is compared and, where it helps, what a useful result would look like. Explain study-specific terms before using them. Describe how to read a mark, panel, sign or reference line only when the display is unusual or the argument depends on it, then interpret the result. Keep the caption available for units, dates and conventions.

## Typography and color

Use one readable sans-serif font across research charts. DejaVu Sans is the
portable Matplotlib default for this site. The site uses serif headlines and
article prose, with sans-serif navigation, captions and controls. Set chart type sizes for the displayed size:
aim for roughly 12–14 CSS px ticks/legends and 14–16 px variable labels. Judge
the rendered result, not the export's nominal point size. Use modest semibold
panel labels; reserve larger type for article headings.

Put the y-axis measure and unit horizontally at the top left of the plotting
area. Use short panel and series labels where they help the reader. Keep
titles, subtitles, explanations and source notes in the caption or prose.
Keep labels and legends clear of data lines. On phones, allow text columns
to wrap so names never run into numeric columns.

Site palette: a white canvas with slate text in light mode and the site's dark
surface with light text in dark mode; the site's muted blue for longs and slate
for shorts. Dark variants need their own contrast checks, not automatic
inversion. Put a color scale once beside the whole comparison. Keep pale
horizontal grids and meaningful zero/starting-value references; remove
unrelated visual structure. For color roles, accents, diverging scales and
second cues, follow `wilke-research-figures`.

## Time paths and drawdowns

Prefer names directly beside time-series lines, usually at their endpoints,
so readers do not need to match colors to a separate legend. Leave room outside
the data, separate nearby labels and use short connectors if needed. Use a
compact legend only when direct labels would be harder to read.
For grouped panels, use one shared legend when the series are the same; do not
repeat it in each panel. Repeat direct labels only when they help identify lines
without searching elsewhere. Arrange panels around the relationship the reader
needs to compare, align shared dates, and keep colors and comparable scales
consistent. Remove repeated titles, units and annotations when shared context
already makes them clear. Judge the whole composition, not each panel alone.
Give comparable models similar prominence and keep reference lines readable.
Prefer solid lines. Use dashes selectively when close paths need a second cue.
Keep the time axis common across vertically aligned panels.

Check whether compared strategies take different amounts of risk. State that
growth paths retain their actual exposures/volatilities, and point to the
nearby volatility and risk-adjusted metrics. A higher endpoint alone does not
establish a better strategy. Do not silently rescale paths to equal volatility:
that changes the experiment and needs an explicit definition and authorization.
Keep this caution proportional to the actual difference, rather than adding a
generic warning to every chart.

Drawdowns normally use thin lines. If a fill helps, use a light gray reference
fill or one lightly filled primary series. Avoid several overlapping filled
areas. Include the initial index level in peak/drawdown calculations; changing
an existing calculation requires an explicit evidence reconciliation.

Keep the full economically meaningful range, including extreme losses. The
default in Pieter-Jan’s articles is fixed capital. Sum daily P&L per dollar
of fixed capital for cumulative P&L, annualize the daily mean, and measure
drawdown in points from the running cumulative peak. Use the same convention
for paths, tables and prose. Use a compounded wealth index and percentage
drawdown when a study has a specific reinvestment assumption, and state
that assumption. Label log scales explicitly.
Mark a development/later boundary with a quiet line and short label. Make
development-only scope visible in the caption or a compact scope label.

## Heatmaps and sensitivity panels

Signed coefficient heatmaps use one diverging scale centered on zero, symmetric
limits and a small color bar labeled “Coefficient.” Keep one common scale
across predictors; row normalization would conceal magnitude differences.
Retain descriptive labels, chronological refit years and a “Refit year” label.
Remove routine cell annotations; show selected values only when necessary for
the argument, and retain exact values separately when permitted.

For sensitivity panels, match scales across the same metric. Highlight the
chosen setting without implying a statistically identified optimum. State
exactly what points and whiskers mean, for example: “Points are schedule means;
Sharpe whiskers span observed schedules. Turnover panels show means only.”
Observed ranges are not confidence intervals.

For episode panels, try shared limits for corresponding variables first. If
they hide the smaller episode's mechanism, use separate limits and make that
exception prominent in the caption. Retain zero contribution references and
label cumulative contributions explicitly. Event markers name the actual event
or trough supported by the data.

## Tables

Use no vertical rules and no routine lines between data rows. Left-align text,
right-align numbers and align each header with its data. Preserve tabular
numerals. Group Development and Later periods using a clear spanning header
and whitespace; keep strategy order stable across tables and figures.

Use short labels explained once. Precision follows the question: normally one
decimal for turnover, two for Sharpe, and enough return or IC precision to
preserve the relevant comparison. Apply one precision within each column.
Do not discard an economically meaningful difference merely to fit a default.

Make annualization, costs and turnover units explicit locally. “Net return”
alone is insufficient when arithmetic and geometric returns both appear in
the series. “Turnover” states per rebalance, per year or traded-notional basis.
Keep gross return when the gross/net gap answers the question; otherwise it may
live in supporting results. Prioritize the columns that assess the claim.

Use subtle shading for a selected construction or combined rule, never a field
of winning cells. Use regular-weight column headings, a fine rule, and right-aligned comparable numbers. Let small tables take only the width they need. A caption
begins with the comparison and scope, followed by essential conventions.

## Mechanisms and mobile layout

For portfolios rebalancing in different weeks, three sleeve rows over six weeks can show
two rotations. Label each row “⅓ notional”; mark each rebalance with a symbol
as well as restrained color. Place the schedule before accounting detail.
Use the same sleeve identities in related performance displays.

Ordinary line charts should fit a phone. When a wide export would shrink labels
too far, generate a narrow layout from the same data and plotting functions.
For an episode, keep growth above contribution. For a small set of matrices
whose stock ordering is fixed, try one row on a phone so the reader can see
which blocks persist. Use the physical size and arrangement that keep the
important comparison visible. Keep genuinely comparable scales intact.

Dense heatmaps and genuinely wide tables may scroll locally. Make scrolling
discoverable with a brief visible hint when needed; check keyboard access,
both ends of the scroll region and absence of page-level horizontal overflow.
Do not impose a large global minimum width on every chart. Do not clip columns
or convert comparison tables into cards that obscure cross-row comparisons.

## Period controls

Date-selectable charts use the shared interactive chart helper with quiet
defaults. Open on the full sample with “Full history” and the named subperiods
as clickable buttons directly above the chart. Use “Full episode” for a bounded
case study. Mark the active period with ink text and an ink underline, not
color alone. Keep custom dates and other controls under Explore, keep
statistics collapsed and omit miniature range previews. For a rebased path,
label the period by the returns it includes and explain how drawdown resets.

## Export checks

Regenerate every variant from one composition with intentional margins. Check
all text bounding boxes and the actual page: a valid view box alone does not
prove readability. Verify no duplicate labels, clipped endpoints, cut legends,
missing glyphs or inconsistent theme variants. Keep one reproducible source
and preserve the previous version in Git before replacing an empirical asset.
