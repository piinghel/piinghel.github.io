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

The shorts lost money over the full calibrated Ridge backtest. To see when the shorts cushioned losses on the longs, I use the same positions and trading fees as [Part 1]({% link _posts/2026-09-09-portfolio-attribution.md %}) and look first at market sell-offs and rallies, then at the portfolio's two deepest drawdowns.

## When the shorts cushion the longs
{: #market-regimes }

I classify declines and strong rallies after observing the Russell 1000 path. Declines run from the session after a local peak to the trough of a fall greater than 15%, before a 15% recovery from the trough. Strong rallies merge overlapping 63-session windows where the index gained more than 13%. When a session qualifies for both, I count it in the decline.

For a set of sessions $$S$$, the annual P&L in points is $$25200\,\lvert S\rvert^{-1}\sum_{t\in S}C_t$$, with $$C_t$$ the leg or factor’s daily P&L per dollar of fixed capital. An episode is a loss if the book’s net P&L sums to a negative number over its assigned sessions.

<div class="research-table-scroll" markdown="0">
<table id="table-1" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">P&amp;L in declines and strong rallies.</span> Annualized points of capital. Legs are before fees. The book is after fees.</caption>
  <thead><tr><th scope="col">Regime</th><th scope="col">Sessions</th><th scope="col">Long</th><th scope="col">Short</th><th scope="col">Net book</th><th scope="col">Losing episodes</th></tr></thead>
  <tbody>
    <tr><th scope="row">Decline</th><td>1,284</td><td>−48.14</td><td>+55.70</td><td>+6.03</td><td>3 of 15</td></tr>
    <tr><th scope="row">Strong rally</th><td>1,419</td><td>+47.48</td><td>−38.00</td><td>+8.07</td><td>5 of 16</td></tr>
  </tbody>
</table>
</div>

On average the shorts more than covered long losses in declines, and the longs did the same for the shorts in rallies. The combined book still lost in three declines and five rallies. To see why the offset was uneven, I break out the market and stock-risk contributions.

## Market and stock-risk effects offset

Figure 1 compares what each factor contributed on market declines and strong rallies. Read a negative contribution as a loss on that exposure in the selected market conditions. The book total includes trading fees. The [market and risk styles subtotal]({% link _posts/2026-09-09-portfolio-attribution.md %}#market-beta-style-and-residual-volatility) shows how the two legs offset. Net long dollars tend to lose when the market falls. Beta style and residual volatility can cushion that loss when higher-risk stocks underperform.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="regimes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-regimes" mobile="/assets/portfolio-attribution/calibrated/theme-regimes_mobile" version="1" label="Factor P&L in market declines and strong rallies, with market, beta style and residual volatility available separately." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Factor P&amp;L in declines and strong rallies.</span> Factor contributions are gross. The book observation includes trading fees.</p>

In declines, beta style and residual volatility earned 10.38 and 6.86 annualized points, absorbing most of the 19.75-point market loss. The subtotal was −2.50 points. In rallies the market earned 15.25 points, while the two styles cost 8.12 and 4.72, leaving +2.41. Momentum helped in declines, earning 5.75 points. Reversal helped in rallies, earning 4.69.

## Momentum and stock-risk tilts account for different drawdowns
{: #two-drawdowns-with-different-causes }

Figure 2 compares the portfolio’s two deepest drawdowns. In each episode a point is the factor’s cumulative contribution from the portfolio peak to its trough. Reading across the same factor in both episodes shows whether the losses came from similar exposures. I sum daily net P&L into $$P_t=100\sum_{s=1}^{t}R_s^{\rm net}$$ from $$P_0=0$$. Drawdown is $$P_t-\max_{0\le u\le t}P_u$$, the loss from the prior P&L peak in points of fixed capital. From a peak at $$p$$ to a trough at $$q$$, factor $$j$$ contributes $$100\sum_{t=p+1}^{q}C^B_{j,t}$$ points to the combined book. I also sum daily index returns over each window for the market comparison.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="drawdowns" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-drawdowns" mobile="/assets/portfolio-attribution/calibrated/theme-drawdowns_mobile" version="1" label="Cumulative factor P&L in the two deepest Ridge drawdowns, compared with the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross factor P&amp;L from peak to trough.</span> Each point is measured relative to fixed portfolio capital.</p>

From July 2008 to September 2009 the book lost 13.11 net points and the index lost 7.51 points on the same fixed-capital basis. The shorts lost 10.75 gross points and the longs lost 1.17. Momentum cost 11.72 points, split almost evenly across the legs. Buying past winners and shorting past losers had concentrated both legs in the same spread.

From February 2020 to January 2021 the book lost 11.34 net points while the index gained 18.70 points. The market contribution was +1.47 points, against −3.59 from beta style and −4.90 from residual volatility, for a subtotal of −7.02. The longs lost 9.69 gross points and the shorts lost 1.02. That small total loss on the short leg hides how much it lost specifically on residual volatility.

Together the episodes show how a book that hedges market declines can still lose when a shared style reverses. In [*Managing Momentum Crashes*]({% link _posts/2026-09-30-momentum-crashes-ridge.md %}), I test what happens when I reduce one of those exposures as its risk rises.
