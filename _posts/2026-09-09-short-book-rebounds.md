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

[Part 1]({% link _posts/2026-09-09-portfolio-attribution.md %}) found that the calibrated Ridge portfolio made most of its money on the long side. The shorts still matter if they cushion the book in a sell-off. They can also become a source of losses if the stocks they hold rebound faster than the longs. I use the same daily P&L, factor definitions and dated trading fees to see when each happened.

## When the shorts cushion the longs
{: #market-regimes }

I group sessions by what the Russell 1000 did. A decline starts after a local peak and runs to the trough of a fall greater than 15%, before a 15% recovery from that trough. A strong rally merges overlapping 63-session windows with index gains above 13%. Volatility spikes use trailing 21-session index volatility above its 90th percentile. I assign sessions to declines first, then rallies, then volatility spikes. The remaining sessions form the base row.

For a set of sessions $$S$$, I annualize the mean daily P&L of each leg or factor $$j$$ as $$252\,|S|^{-1}\sum_{t\in S}C_{j,t}$$. The episode loss count uses the sum of the book’s net P&L over the sessions assigned to that episode.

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

The shorts more than covered the long leg’s losses on average in declines. The direction reverses in strong rallies and the longs more than cover the short leg. The combined book stays profitable in both regime averages. It still loses money in individual episodes, so I want to know which positions provide the offset and when it breaks down.

## Market and stock-risk effects offset

I start with the market and low-risk subtotal from [Part 1]({% link _posts/2026-09-09-portfolio-attribution.md %}#factor-definitions). Net long dollars tend to lose when the market falls. At the same time, a preference for lower-beta longs and higher-beta shorts can pay if the riskier stocks fall further. The attribution lets me see those forces separately.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="regimes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-regimes" mobile="/assets/portfolio-attribution/calibrated/theme-regimes_mobile" version="1" label="Factor P&L in market declines and strong rallies, with market, beta style and residual volatility available separately." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Factor P&amp;L in declines and strong rallies.</span> Factor contributions are gross. The book observation includes trading fees.</p>

In declines, the market component cost 19.75 annualized points. Beta style and residual volatility earned 10.38 and 6.86 points, leaving the subtotal at −2.50. In rallies, the market earned 15.25 points, while beta style and residual volatility cost 8.12 and 4.72. The subtotal was +2.41. Across these averages, net market exposure and the stock-risk tilts absorbed much of each other’s P&L.

Other styles made the combined book more resilient. Momentum earned 5.75 annualized points in declines and lost 0.22 in strong rallies. Short-term reversal earned 4.69 points in rallies and was close to flat in declines. The book could make money in both regimes through different holdings.

## Two drawdowns with different causes

A regime average mixes many episodes. I take the two deepest drawdowns of the combined net book and ask which positions lost money in each. If $$W_t$$ is compounded net wealth, drawdown is $$W_t/\max_{u\le t}W_u-1$$. Within a drawdown, I add each factor’s daily P&L from the session after the peak through the trough. Those contributions are points of fixed capital, while the depth is a compounded percentage loss.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="drawdowns" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-drawdowns" mobile="/assets/portfolio-attribution/calibrated/theme-drawdowns_mobile" version="1" label="Cumulative factor P&L in the two deepest Ridge drawdowns, compared with the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross factor P&amp;L from peak to trough.</span> Each point is measured relative to fixed portfolio capital.</p>

**July 2008 to September 2009.** The book fell 12.56% while the index fell 16.53% over the same peak-to-trough window. The short leg lost 10.75 points and the long leg lost 1.17. Momentum cost 11.72 points. A book that buys past winners and shorts past losers is vulnerable to a rebound in the losers. Short interest cost another 4.42 points, while short-term reversal earned 4.34.

**February 2020 to January 2021.** The book fell 11.10% while the index rose 13.48% over the same window. This time the long leg lost 9.69 points and the short leg lost 1.02. The market component earned 1.47 points, but beta style and residual volatility cost 3.59 and 4.90, bringing the subtotal to −7.02. Momentum was close to flat. The losses instead centered on the book’s preference for lower-risk stocks, alongside losses from short interest and the unexplained remainder.

The two windows point to different questions for portfolio construction. The first puts the focus on concentration in momentum. The second puts it on the combination of market, beta and residual volatility. [Factor Risk Models]({% link _posts/2026-11-20-factor-risk-sizing.md %}#how-much-of-the-risk-came-from-momentum) runs the sizing test for momentum and measures how much return the book gave up to reduce it.
