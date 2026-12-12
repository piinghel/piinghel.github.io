---
layout: post
interactive_charts: true
title: "Performance Attribution, Part 2: When the Portfolio Loses"
description: "The shorts helped in the average market decline. One of the portfolio’s worst drawdowns came while the market was rising."
permalink: /quants/short-book-rebounds.html
toc: true
date: 2026-09-09
last_modified_at: 2026-12-12
categories: ["Risk & attribution"]
article_label: Performance attribution · Part 2 of 2
series_id: performance-attribution
series_order: 2
---

<link rel="stylesheet" href="/assets/css/performance-attribution.css?v=8">

The shorts lost money over the full Ridge backtest. I’m more interested
in how much they made back when the market fell and the longs lost money.

I kept the positions and trading fees from [Part 1]({% link _posts/2026-09-09-portfolio-attribution.md %}).
I start with the market’s declines and rallies, then look at the two
deepest drawdowns in the portfolio itself. One of them came while the
market was rising.

As in Part 1, I combine the daily P&L of the three staggered schedules
before calculating any of the portfolio statistics. One point is 1% of
fixed capital. To annualize, I multiply the daily average by 252.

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

Across all the days in market declines, the shorts more than covered
the losses on the longs. In rallies the longs did the same for the shorts.
The averages hide a few painful exceptions, though. The portfolio lost
money in three of the 15 declines and five of the 16 rallies (Table 1).

## Market and stock-risk effects offset

I’m long more dollars than I’m short, so a falling market tends to cost
the portfolio money. But the stocks I short have higher betas and more
residual volatility than the ones I buy. When the riskier stocks fall
further, I make some of that money back.

That’s why I look at the market, beta style and residual volatility
together in Figure 1. They make up the [market and risk styles subtotal]({% link _posts/2026-09-09-portfolio-attribution.md %}#market-beta-style-and-residual-volatility)
in Part 1.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="regimes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-regimes" mobile="/assets/portfolio-attribution/calibrated/theme-regimes_mobile" version="1" label="Factor P&L in market declines and strong rallies, with market, beta style and residual volatility available separately." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Factor P&amp;L in declines and strong rallies.</span> Factor contributions are gross. A negative contribution is a loss on that exposure. The portfolio observation includes trading fees.</p>

It’s easy to miss how much is going on in that one row. Across the declines I lost 19.75 annualized points on the market. I got 10.38 back from beta style and another 6.86 from residual volatility, leaving a loss of 2.50 points after rounding.

Across the rallies it went the other way. Of the 15.25 points a year I made on the market, I gave back 8.12 on beta style and 4.72 on residual volatility. That left 2.41 points.

Momentum earned 5.75 points in declines, and reversal 4.69 in rallies.

## When the portfolio fell and the market went up
{: #two-drawdowns-with-different-causes }

If I’d only looked at market declines, I’d have missed one of the
portfolio’s two worst drawdowns. The index went *up* during it.

To pick the dates from the portfolio itself, I sum daily net P&L into $$P_t=100\sum_{s=1}^{t}R_s^{\rm net}$$ from $$P_0=0$$. Drawdown is $$P_t-\max_{0\le u\le t}P_u$$, the loss from the prior P&L peak in points of fixed capital. From a peak at $$p$$ to a trough at $$q$$, factor $$j$$ contributes $$100\sum_{t=p+1}^{q}C^B_{j,t}$$ points to the combined portfolio. I also sum daily index returns over each window for the market comparison. Figure 2 shows each factor’s cumulative contribution from peak to trough.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="drawdowns" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-drawdowns" mobile="/assets/portfolio-attribution/calibrated/theme-drawdowns_mobile" version="1" label="Cumulative factor P&L in the two deepest Ridge drawdowns, compared with the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross factor P&amp;L from peak to trough.</span> Each point is measured relative to fixed portfolio capital.</p>

The first drawdown was mostly a momentum loss. From July 2008 to September 2009 the portfolio lost 13.11 net points and the index lost 7.51 points on the same fixed-capital basis. Momentum cost 11.72 points, split almost evenly across the legs. Buying past winners and shorting past losers put both legs in the same momentum trade, so the shorts gave no offset on that loss. In total the shorts lost 10.75 gross points and the longs 1.17.

From February 2020 to January 2021 the portfolio lost 11.34 net points while the index gained 18.70 points. Beta style and residual volatility together cost 8.49 points, against 1.47 earned on the market.

Before fees, the longs lost 9.69 points and the shorts lost just 1.02. That last number looks small until I split it up. The market alone made the shorts 6.60 points, and residual volatility cost them 4.79.

I get a different answer depending on which losses I’m trying to hedge.
The shorts cushioned the average market decline. They did little for
the momentum loss in 2008–09, because shorting past losers added to the
bet I was already taking on the long side. In 2020–21 both sides lost
on the very risk styles that had helped in market declines.

In [*Managing Momentum Crashes*]({% link _posts/2026-09-30-momentum-crashes-ridge.md %}),
I test what happens when I cut the momentum exposure as its risk rises.
