---
layout: post
interactive_charts: true
title: "Performance Attribution, Part 2: When the Portfolio Loses"
description: "How the calibrated Ridge portfolio behaves in market declines, rallies and its two deepest drawdowns."
permalink: /quants/short-book-rebounds.html
toc: true
date: 2026-09-09
last_modified_at: 2026-11-28
categories: ["Risk & attribution"]
article_label: Performance attribution · Part 2 of 2
series_id: performance-attribution
series_order: 2
---

<link rel="stylesheet" href="/assets/css/performance-attribution.css?v=5">

The short book lost money over the full calibrated Ridge replay. Its value depends partly on when it pays. I use the same positions and trading fees as [Part 1]({% link _posts/2026-09-09-portfolio-attribution.md %}) to see how much protection the shorts provided in sell-offs and where the combined book still lost money.

## When the shorts cushion the longs
{: #market-regimes }

I classify sessions using the Russell 1000. Declines run from the session after a local peak to the trough of a fall greater than 15%, before a 15% recovery from the trough. Strong rallies merge overlapping 63-session windows where the index gained more than 13%. Volatility spikes use trailing 21-session volatility above its sample 90th percentile. I assign sessions in that order, then put the rest in the base row.

For a set of sessions $$S$$, I annualize the mean daily P&L of each leg or factor $$j$$ as $$252\,\lvert S\rvert^{-1}\sum_{t\in S}C_{j,t}$$. The episode loss count uses the sum of the book’s net P&L over the sessions assigned to that episode.

<div class="research-table-scroll" markdown="0">
<table id="table-1" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">P&amp;L across market regimes.</span> Annualized points of capital. Legs are before fees. The book is after fees.</caption>
  <thead><tr><th scope="col">Regime</th><th scope="col">Sessions</th><th scope="col">Long</th><th scope="col">Short</th><th scope="col">Net book</th><th scope="col">Losing episodes</th></tr></thead>
  <tbody>
    <tr><th scope="row">Decline</th><td>1,284</td><td>−48.14</td><td>+55.70</td><td>+6.03</td><td>3 of 15</td></tr>
    <tr><th scope="row">Strong rally</th><td>1,419</td><td>+47.48</td><td>−38.00</td><td>+8.07</td><td>5 of 16</td></tr>
    <tr><th scope="row">Volatility spike</th><td>153</td><td>+76.11</td><td>−61.88</td><td>+13.12</td><td>4 of 12</td></tr>
    <tr><th scope="row">Base</th><td>4,020</td><td>+18.60</td><td>−6.65</td><td>+10.24</td><td>—</td></tr>
  </tbody>
</table>
</div>

On average the shorts more than covered long losses in declines, and the longs did the same for the shorts in rallies. The combined book still lost in three declines and five rallies. To see why the offset was uneven, I break out the market and stock-risk contributions.

## Market and stock-risk effects offset

The [market and low-risk subtotal]({% link _posts/2026-09-09-portfolio-attribution.md %}#factor-definitions) captures two forces. Net long dollars tend to lose when the market falls. Lower-beta longs and higher-beta shorts can cushion that loss if the riskier stocks fall further.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="regimes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-regimes" mobile="/assets/portfolio-attribution/calibrated/theme-regimes_mobile" version="1" label="Factor P&L in market declines and strong rallies, with market, beta style and residual volatility available separately." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Factor P&amp;L in declines and strong rallies.</span> Factor contributions are gross. The book observation includes trading fees.</p>

In declines, beta style and residual volatility earned 10.38 and 6.86 annualized points, absorbing most of the 19.75-point market loss. The subtotal was −2.50 points. In rallies the market earned 15.25 points, while the two styles cost 8.12 and 4.72, leaving +2.41. Momentum helped in declines, earning 5.75 points. Reversal helped in rallies, earning 4.69.

## Momentum and low-risk tilts account for different drawdowns
{: #two-drawdowns-with-different-causes }

The regime averages show what usually offset. The two deepest book drawdowns show how differently that can play out. I compound daily net returns into $$W_t=W_{t-1}(1+R_t^{\rm net})$$ from $$W_0=1$$ and measure drawdown as $$W_t/\max_{u\le t}W_u-1$$. For a peak at $$p$$ and trough at $$q$$, factor $$j$$ contributes $$100\sum_{t=p+1}^{q}C_{j,t}$$ points of fixed capital.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="drawdowns" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-drawdowns" mobile="/assets/portfolio-attribution/calibrated/theme-drawdowns_mobile" version="1" label="Cumulative factor P&L in the two deepest Ridge drawdowns, compared with the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross factor P&amp;L from peak to trough.</span> Each point is measured relative to fixed portfolio capital.</p>

From July 2008 to September 2009 the book fell 12.56% and the index fell 16.53%. The shorts lost 10.75 points and the longs lost 1.17. Momentum cost 11.72 points, split almost evenly across the legs. Buying past winners and shorting past losers had concentrated the portfolio in a single spread. Short interest cost another 4.42 points, mostly on the shorts, while reversal earned 4.34.

From February 2020 to January 2021 the book fell 11.10% while the index gained 13.48%. The longs lost 9.69 points and the shorts lost 1.02. The market contribution was +1.47 points, against −3.59 from beta style and −4.90 from residual volatility, for a subtotal of −7.02. Most of the residual-volatility loss came from the shorts even though the longs had the larger total loss. Looking only at leg P&L would miss the short book’s role in that style loss.

The cross-leg momentum loss shows the concentration addressed by the [style-budget test]({% link _posts/2026-11-20-factor-risk-sizing.md %}#how-much-of-the-risk-came-from-momentum), which measures how much return the book gave up to reduce it.
