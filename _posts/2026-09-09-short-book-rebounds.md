---
layout: post
interactive_charts: true
title: "Performance Attribution, Part 2: When the Portfolio Loses"
description: "How the calibrated Ridge portfolio behaves in market declines, rallies and its two deepest drawdowns."
permalink: /quants/short-book-rebounds.html
toc: true
date: 2026-09-09
last_modified_at: 2026-12-02
categories: ["Risk & attribution"]
article_label: Performance attribution · Part 2 of 2
series_id: performance-attribution
series_order: 2
---

<link rel="stylesheet" href="/assets/css/performance-attribution.css?v=8">

Over the full calibrated Ridge backtest the shorts lost money. They can still be useful if they cushion losses on the longs. I use the same positions and trading fees as [Part 1]({% link _posts/2026-09-09-portfolio-attribution.md %}) and look first at market sell-offs and rallies, then at the portfolio's two deepest drawdowns.

The portfolio rebalances every three weeks. So that the week a rebalance happens to fall in doesn’t decide the result, it runs on three schedules that start a week apart. As in Part 1, each schedule gets a third of the capital and I work with their combined daily P&L, so every portfolio number below describes that one path rather than an average of per-schedule statistics. P&L is in points of fixed capital (one point is 1% of capital), and annual figures multiply the mean daily P&L by 252 sessions.

## When the shorts cushion the longs
{: #market-regimes }

I label declines and strong rallies with hindsight, from the full Russell 1000 path. A decline is a fall of more than 15% from a local peak. It runs from the session after the peak to the trough, the low before the index recovers 15%. A strong rally merges overlapping 63-session windows in which the index gained more than 13%. When a session qualifies for both, I count it in the decline.

For a set of sessions $$S$$, the annual P&L in points is $$25200\,\lvert S\rvert^{-1}\sum_{t\in S}C_t$$, with $$C_t$$ the daily P&L of a leg or factor per dollar of fixed capital. A decline or rally counts as a losing episode if the portfolio’s net P&L over its sessions is negative.

<div class="research-table-scroll" markdown="0">
<table id="table-1" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">P&amp;L in declines and strong rallies.</span> Annualized points of capital. Legs are before fees. The portfolio is after fees.</caption>
  <thead><tr><th scope="col">Regime</th><th scope="col">Sessions</th><th scope="col">Long</th><th scope="col">Short</th><th scope="col">Net portfolio</th><th scope="col">Losing episodes</th></tr></thead>
  <tbody>
    <tr><th scope="row">Decline</th><td>1,284</td><td>−48.14</td><td>+55.70</td><td>+6.03</td><td>3 of 15</td></tr>
    <tr><th scope="row">Strong rally</th><td>1,419</td><td>+47.48</td><td>−38.00</td><td>+8.07</td><td>5 of 16</td></tr>
  </tbody>
</table>
</div>

On average the shorts more than covered long losses in declines, and the longs did the same for the shorts in rallies. The combined portfolio still lost in three declines and five rallies. To see why the offset was uneven, I break out the market and stock-risk contributions.

## Market and stock-risk effects offset

The offset shows up in three exposures, which Part 1 groups as the [market and risk styles subtotal]({% link _posts/2026-09-09-portfolio-attribution.md %}#market-beta-style-and-residual-volatility). The portfolio is net long in dollars, so it tends to lose on the market when the market falls. The shorts hold higher-beta stocks with larger residual swings than the longs, so beta style and residual volatility can cushion that loss when higher-risk stocks underperform (Figure 1).

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="regimes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-regimes" mobile="/assets/portfolio-attribution/calibrated/theme-regimes_mobile" version="1" label="Factor P&L in market declines and strong rallies, with market, beta style and residual volatility available separately." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Factor P&amp;L in declines and strong rallies.</span> Factor contributions are gross. A negative contribution is a loss on that exposure. The portfolio observation includes trading fees.</p>

In both regimes the three exposures roughly cancelled. In declines, beta style and residual volatility earned 10.38 and 6.86 annualized points, absorbing most of the 19.75-point market loss and leaving the subtotal at −2.50 points. In rallies the signs flip: the market earned 15.25 points while the two styles cost 8.12 and 4.72, leaving +2.41.

Momentum earned 5.75 points in declines, and reversal 4.69 in rallies.

## Momentum and stock-risk tilts account for different drawdowns
{: #two-drawdowns-with-different-causes }

Next I look at the two deepest drawdowns and what each factor contributed from peak to trough. I sum daily net P&L into $$P_t=100\sum_{s=1}^{t}R_s^{\rm net}$$ from $$P_0=0$$. Drawdown is $$P_t-\max_{0\le u\le t}P_u$$, the loss from the prior P&L peak in points of fixed capital. From a peak at $$p$$ to a trough at $$q$$, factor $$j$$ contributes $$100\sum_{t=p+1}^{q}C^B_{j,t}$$ points to the combined portfolio. I also sum daily index returns over each window for the market comparison. Figure 2 shows each factor’s cumulative contribution from peak to trough.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="drawdowns" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-drawdowns" mobile="/assets/portfolio-attribution/calibrated/theme-drawdowns_mobile" version="1" label="Cumulative factor P&L in the two deepest Ridge drawdowns, compared with the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross factor P&amp;L from peak to trough.</span> Each point is measured relative to fixed portfolio capital.</p>

The first drawdown was mostly a momentum loss. From July 2008 to September 2009 the portfolio lost 13.11 net points and the index lost 7.51 points on the same fixed-capital basis. Momentum cost 11.72 points, split almost evenly across the legs. Buying past winners and shorting past losers put both legs in the same momentum trade, so the shorts gave no offset on that loss. In total the shorts lost 10.75 gross points and the longs 1.17.

The second drawdown came while the index was rising, and most of it was the two risk styles. From February 2020 to January 2021 the portfolio lost 11.34 net points while the index gained 18.70 points. Beta style and residual volatility together cost 8.49 points, against 1.47 earned on the market. The longs took most of the gross loss, 9.69 points. The shorts lost only 1.02 in total, a net figure that hides a larger loss on residual volatility.

So the shorts help when the market falls, but not when a style both legs share turns: momentum in the 2008–09 drawdown, and in 2020–21 the same risk styles that cushion declines. In [*Managing Momentum Crashes*]({% link _posts/2026-09-30-momentum-crashes-ridge.md %}), I test what happens when I reduce one of those exposures as its risk rises.
