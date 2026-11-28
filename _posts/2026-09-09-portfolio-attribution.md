---
layout: post
interactive_charts: true
title: "Performance Attribution, Part 1: What the Portfolio Is Paid For"
description: "How stock characteristics and market exposure contribute to the portfolio's return and risk, and how that has changed since 1999."
permalink: /quants/portfolio-attribution.html
toc: true
date: 2026-09-09
last_modified_at: 2026-11-28
categories: ["Risk & attribution"]
article_label: Performance attribution · Part 1 of 2
series_id: performance-attribution
series_order: 1
---

<link rel="stylesheet" href="/assets/css/performance-attribution.css?v=6">

The calibrated Ridge book compounded at 9.20% a year after trading fees from 26 January 1999 to 27 May 2026. Which positions earned that return, and which drove its volatility? I use the seven styles from [Factor Risk Models]({% link _posts/2026-11-20-factor-risk-sizing.md %}#trading-with-a-calibrated-risk-budget) to attribute the stock-shrinkage portfolio’s P&L.

The headline return, 7.36% volatility and 1.23 net Sharpe are averages of three rebalancing schedules’ own statistics. For attribution I give each schedule equal capital and start by averaging their daily P&L.

## The longs carry the book
{: #the-book }

Over the full period, the longs contributed 365.0 points of capital. The shorts cost 73.8 points and trading fees took 43.7, leaving 247.5 points net. The economic case for the shorts is that they can offset losses on the longs when the market falls. [Part 2]({% link _posts/2026-09-09-short-book-rebounds.md %}) shows when that offset held up.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="performance" source="/assets/portfolio-attribution/calibrated/performance.json" base="/assets/portfolio-attribution/calibrated/whole-history" mobile="/assets/portfolio-attribution/calibrated/whole-history_mobile" version="1" label="Cumulative long, short and net Ridge P&L over the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Cumulative P&amp;L by leg.</span> The legs are before trading fees. The net line includes fees.</p>

### P&L conventions
{: #pnl-conventions }

One P&L point is 1% of fixed capital. Figure 1 sums daily P&L. For annual attribution I multiply average daily P&L by 252. With gross leg returns $$R_t^L$$ and $$R_t^S$$, fees per dollar traded $$k_t^\ell$$ and absolute traded notional per dollar of capital $$Q_t^\ell$$, daily net P&L per dollar is

$$
R_t^{\rm net}=R_t^L+R_t^S-k_t^L Q_t^L-k_t^S Q_t^S.
$$

The long and short fee rates are 7.5 and 10 bp through 2010, then 5 and 7.5 bp from 2011. Fees took 1.60 points a year on average. The replay assumes stock is available to borrow and sets borrow and financing costs to zero. For the headline annual return I compound each schedule over its $$T$$ sessions as $$\left[\prod_{t=1}^T(1+R_t^{\rm net})\right]^{252/T}-1$$ before averaging.

## Long and short exposures in the calibrated Ridge book

To see which stocks sit behind the leg P&L, I multiply each stock’s factor loading $$b_{ij,t-1}$$ by its absolute opening weight and sum within the leg $$\ell$$.

$$
E^\ell_{j,t-1} = \sum_{i\in\ell}|w_{i,t-1}|\,b_{ij,t-1},
\qquad \ell\in\{L,S\}.
$$

These are loadings per dollar of portfolio capital. The sign describes the stocks on that side. A negative size loading on the short leg means I short smaller stocks. The effect of shorting enters when I calculate P&L.

<div class="research-table-scroll" markdown="0">
<table id="table-1" class="research-table comparison-table compact-table attribution-exposures">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Average style exposures by leg.</span> Loadings per dollar of portfolio capital.</caption>
  <thead><tr><th scope="col">Style</th><th scope="col">Long</th><th scope="col">Short</th><th scope="col">What Ridge held</th></tr></thead>
  <tbody>
    <tr><th scope="row">Size</th><td>−1.32</td><td>−1.54</td><td class="attribution-reading">Both legs tilted toward smaller stocks.</td></tr>
    <tr><th scope="row">Momentum</th><td>+0.44</td><td>−0.71</td><td class="attribution-reading">Bought longer-term winners and shorted longer-term losers.</td></tr>
    <tr><th scope="row">Short-term return</th><td>−0.29</td><td>+0.32</td><td class="attribution-reading">Bought recent dips and shorted recent bounces.</td></tr>
    <tr><th scope="row">Short interest</th><td>≈0.00</td><td>+0.94</td><td class="attribution-reading">The stocks sold short were already heavily shorted.</td></tr>
    <tr><th scope="row">Residual volatility</th><td>+0.09</td><td>+0.88</td><td class="attribution-reading">The shorts tilted toward stocks with larger swings after accounting for the index.</td></tr>
    <tr><th scope="row">Beta style</th><td>−0.15</td><td>+0.19</td><td class="attribution-reading">Bought lower-beta stocks and shorted higher-beta stocks.</td></tr>
    <tr><th scope="row">Liquidity</th><td>+0.37</td><td>+0.29</td><td class="attribution-reading">Both legs tilted toward stocks that traded more actively relative to their size.</td></tr>
  </tbody>
</table>
</div>

The signs tell me where to look for offsets. Both legs hold smaller stocks, so the size tilt largely cancels when one leg is sold short. Momentum and short-term reversal reinforce across the legs, each at its own horizon.

## What those exposures earn
{: #factor-definitions }

I use the daily payoffs from the [same cross-sectional factor model]({% link _posts/2026-11-20-factor-risk-sizing.md %}#one-day-gives-one-set-of-factor-returns). The payoff $$f_{j,t}$$ is the estimated return to one unit of factor $$j$$ that day, conditional on the other factors in the regression. For each style, daily gross P&L is

$$
C^L_{j,t}=E^L_{j,t-1}f_{j,t},\qquad
C^S_{j,t}=-E^S_{j,t-1}f_{j,t},\qquad
C_{j,t}=C^L_{j,t}+C^S_{j,t}.
$$

At the average momentum loadings in Table 1, a day when the momentum factor gains 1% would contribute 0.44 points on the long side and 0.71 points on the short side. Actual P&L uses each day’s own exposures and payoff. This is the same [long–short arithmetic as in the three-stock example]({% link _posts/2026-11-20-factor-risk-sizing.md %}#a-long-and-a-short-can-cancel-one-exposure).

### Market, beta style and residual volatility

- **Market** is the common return from the factor model. Every stock has a market loading of one, so the portfolio’s market P&L is the common return times net long dollars.
- **Beta style** is the cross-sectional payoff to estimated market sensitivity, holding the other modeled characteristics fixed. The book is positioned to gain when low-beta stocks outperform high-beta stocks on that basis.
- **Residual volatility** is a stock characteristic measured from the swings left after accounting for the index. Its payoff measures whether stocks with larger residual swings outperform stocks with smaller swings, conditional on the other factors. The short leg carries most of this tilt.

The **Market + risk styles** subtotal adds those three P&L lines. It shows how the net long dollars and the two stock-risk tilts pay together. The unexplained remainder is what is left after subtracting all fitted market, sector and style contributions from gross book P&L.

### What the book was paid for

The longs earned 13.38 gross points a year, including 8.63 from the market. The shorts lost 2.70 points, with a 6.29-point market drag. The other contributions earned 3.58 points on the short side and offset more than half that drag. Momentum, reversal and short interest did most of the work, while shorting smaller stocks cost 1.57 points.

In the combined book, the net market tilt earned 2.35 of the 10.67 gross points a year. Adding beta style and residual volatility brings the subtotal to 2.62. Momentum and reversal earned 4.94 points between them, and short interest added 1.51. After 1.60 points of fees, the book kept 9.07 points a year on this additive basis.

The residual-volatility style illustrates why the exposure and P&L views tell different parts of the story. The short side had the larger average loading. The long side earned 0.42 of the style’s 0.53 points, based on the exposure and payoff on each day.

## Momentum drives the largest share of combined risk
{: #where-the-return-comes-from }

The P&L tells me what each bet earned. To see what drove volatility, I calculate the covariance of each factor’s daily P&L with gross book P&L, using the same leg or combined book in both terms.

$$
\operatorname{Share}_{j}
  = \frac{\operatorname{Cov}(C_{j,t},R^{\mathrm{gross}}_t)}
         {\operatorname{Var}(R^{\mathrm{gross}}_t)}.
$$

The contributions add to 100% within each view. A negative share means the component dampened fluctuations. Use the breakdown control to replace the market and risk styles subtotal with its three components.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="themes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-pnl" mobile="/assets/portfolio-attribution/calibrated/theme-pnl_mobile" version="1" label="Annual gross P&L and variance share by factor family, with the market and low-risk components available separately." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross P&amp;L and share of gross variance.</span></p>

Market moves dominate each leg on its own. The market accounts for 101.5% of long-leg variance and 72.1% of short-leg variance. A component can exceed 100% when other positions dampen its moves. In the combined book, the two legs absorb much of each other’s market risk, leaving the market with 14.5% of gross variance. Adding beta style and residual volatility brings the subtotal to 27.2%.

Momentum accounts for less than 3% of variance on either leg alone and 31.0% of the combined book. The market moves on the two legs mostly offset, while their momentum P&L reinforces. Reversal earned more over the full period on just 5.0% of combined variance. That is the economic case for looking at a separate [momentum budget]({% link _posts/2026-11-20-factor-risk-sizing.md %}#how-much-of-the-risk-came-from-momentum). The unexplained remainder accounts for 19.1% of combined variance.

## Follow exposure and payoff together

From 2022 onward, momentum earned 2.40 points a year more than it did through 2021. Reversal earned 3.43 points less, falling from +3.27 to −0.16. The stronger momentum payoff replaced only part of what the book had earned from reversal.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-3" chart="family-history" source="/assets/portfolio-attribution/calibrated/style-history.json" base="/assets/portfolio-attribution/calibrated/style-history" mobile="/assets/portfolio-attribution/calibrated/style-history_mobile" version="1" label="Ridge factor exposure by leg, gross P&L and realized variance share by month over the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Factor exposures, P&amp;L and realized risk over time.</span> The date range selects month-end observations calculated over 21 sessions for exposure and 252 for P&amp;L and variance shares.</p>

[Part 2]({% link _posts/2026-09-09-short-book-rebounds.md %}#two-drawdowns-with-different-causes) follows the offsets between longs and shorts through the two deepest drawdowns.
