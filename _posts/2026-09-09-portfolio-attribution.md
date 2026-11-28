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

<link rel="stylesheet" href="/assets/css/performance-attribution.css?v=5">

The calibrated Ridge portfolio earned 9.20% a year after trading fees from 26 January 1999 to 27 May 2026. That tells me how the strategy did. To understand what I was paid to hold, I look at what the longs and shorts owned, how those positions earned money, and which bets drove the book’s volatility.

I use the stock-correlation shrinkage portfolio from [Factor Risk Models]({% link _posts/2026-11-20-factor-risk-sizing.md %}#trading-with-a-calibrated-risk-budget), with the Ridge ranking and the same seven risk-model styles throughout. The 9.20% return, 7.36% volatility and 1.23 net Sharpe are averages of the three schedules’ own statistics. For attribution I put equal capital in each schedule and average their daily P&L first.

## The longs carry the book
{: #the-book }

Across the full period, the stocks bought contributed 365.0 points of capital. The stocks sold short cost 73.8 points, and trading fees took another 43.7. That left 247.5 points net. A short book can still be valuable with a negative standalone P&L. Its job includes offsetting losses on the longs when the market falls. [Part 2]({% link _posts/2026-09-09-short-book-rebounds.md %}) tests how consistently it did that.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="performance" source="/assets/portfolio-attribution/calibrated/performance.json" base="/assets/portfolio-attribution/calibrated/whole-history" mobile="/assets/portfolio-attribution/calibrated/whole-history_mobile" version="1" label="Cumulative long, short and net Ridge P&L over the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Cumulative P&amp;L by leg.</span> The legs are before trading fees. The net line includes fees.</p>

### P&L conventions
{: #pnl-conventions }

One P&L point is 1% of fixed portfolio capital. I sum daily P&L over time and multiply mean daily P&L by 252 for annual attribution. Net daily P&L subtracts trading fees from gross P&L. Through 2010 the fees are 7.5 basis points per dollar traded on the long side and 10 on the short side. From 2011 they are 5 and 7.5 basis points, respectively. The replay assumes stock is available to borrow at zero borrow and financing cost. Dated trading fees averaged 1.60 points of capital per year.

## Long and short exposures in the calibrated Ridge book

The gap between long and short P&L leads to a more basic question. What kinds of stocks are on each side? I multiply each stock’s factor loading $$b_{ij,t-1}$$ by its absolute opening weight and sum within the leg $$\ell$$.

$$
E^\ell_{j,t-1} = \sum_{i\in\ell}|w_{i,t-1}|\,b_{ij,t-1},
\qquad \ell\in\{L,S\}.
$$

These are loadings per dollar of portfolio capital. The sign describes the stocks on that side. A negative size loading on the short leg means I short smaller stocks. The effect of shorting enters when I calculate P&L.

<div class="research-table-scroll" markdown="0">
<table id="table-1" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Average style exposures and annual gross P&amp;L by leg.</span> P&amp;L is in percentage points of capital.</caption>
  <thead><tr><th scope="col">Style</th><th scope="col">Long loading</th><th scope="col">Short loading</th><th scope="col">Long P&amp;L</th><th scope="col">Short P&amp;L</th></tr></thead>
  <tbody>
    <tr><th scope="row">Momentum</th><td>+0.44</td><td>−0.71</td><td>+0.58</td><td>+1.64</td></tr>
    <tr><th scope="row">Short-term return</th><td>−0.29</td><td>+0.32</td><td>+1.23</td><td>+1.48</td></tr>
    <tr><th scope="row">Short interest</th><td>≈0.00</td><td>+0.94</td><td>−0.03</td><td>+1.55</td></tr>
    <tr><th scope="row">Size</th><td>−1.32</td><td>−1.54</td><td>+1.46</td><td>−1.57</td></tr>
    <tr><th scope="row">Liquidity</th><td>+0.37</td><td>+0.29</td><td>+0.72</td><td>−0.47</td></tr>
    <tr><th scope="row">Beta style</th><td>−0.15</td><td>+0.19</td><td>−0.23</td><td>−0.03</td></tr>
    <tr><th scope="row">Residual volatility</th><td>+0.09</td><td>+0.88</td><td>+0.42</td><td>+0.12</td></tr>
  </tbody>
</table>
</div>

The book tends to select smaller stocks on both sides. When smaller stocks outperform, that tilt helps the longs and hurts the shorts. Size P&L largely offset over the full period. Momentum reinforces across the legs. The portfolio buys longer-term winners and shorts longer-term losers, so both sides benefit when the trend continues. At shorter horizons it does the opposite, buying recent losers and shorting recent winners. This is how one book can carry momentum and reversal at the same time. Short interest is mostly a short-side position. The return attribution gives that leg almost all of the short-interest P&L.

## What those exposures earn
{: #factor-definitions }

I use the daily payoffs from the [same cross-sectional factor model]({% link _posts/2026-11-20-factor-risk-sizing.md %}#one-day-gives-one-set-of-factor-returns). The payoff $$f_{j,t}$$ is the estimated return to one unit of factor $$j$$ that day, conditional on the other factors in the regression. For each style, daily gross P&L is

$$
C^L_{j,t}=E^L_{j,t-1}f_{j,t},\qquad
C^S_{j,t}=-E^S_{j,t-1}f_{j,t},\qquad
C_{j,t}=C^L_{j,t}+C^S_{j,t}.
$$

At the average momentum loadings in Table 1, a day when the momentum factor gains 1% would contribute 0.44 points on the long side and 0.71 points on the short side. Actual P&L uses each day’s own exposures and payoff. This is the same [long–short arithmetic as in the three-stock example]({% link _posts/2026-11-20-factor-risk-sizing.md %}#a-long-and-a-short-can-cancel-one-exposure).

The market and sectors capture broader moves. The unexplained remainder closes the daily gross P&L identity, including P&L outside factor coverage. I read market, beta style and residual volatility together because the book buys stocks with lower relative beta and shorts stocks with higher relative beta and residual volatility. The market return acts on the net dollars, while beta and residual volatility capture differences in the stocks those dollars finance. Their combined P&L is

$$
C_{\mathrm{group},t}
  = C_{\mathrm{market},t}+C_{\beta,t}+C_{\mathrm{resvol},t}.
$$

The long leg earned 8.63 points a year from the market component and the short leg gave up 6.29. That left 2.35 points from market exposure after rounding. Beta and residual volatility bring the three-part subtotal to 2.62 gross points a year. Part 2 shows how much those same pieces can offset as the market changes direction.

## Momentum drives the largest share of risk
{: #where-the-return-comes-from }

An exposure can earn money without driving much of the book’s day-to-day variation. I measure how much each factor’s P&L moves with the gross P&L of the book I am looking at, whether that is the long leg, the short leg or both combined.

$$
\operatorname{Share}_{j}
  = \frac{\operatorname{Cov}(C_{j,t},R^{\mathrm{gross}}_t)}
         {\operatorname{Var}(R^{\mathrm{gross}}_t)}.
$$

The non-overlapping components add to 100% within each view. A negative share means the component dampened fluctuations in that book. For the market and low-risk subtotal, I use its summed daily P&L in the numerator.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="themes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-pnl" mobile="/assets/portfolio-attribution/calibrated/theme-pnl_mobile" version="1" label="Annual gross P&L and variance share by factor family, with the market and low-risk components available separately." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross P&amp;L and share of gross variance.</span> The market and low-risk subtotal contains market, beta style and residual volatility.</p>

Market moves dominate each leg on its own. The market accounts for 101.5% of long-leg variance and 72.1% of short-leg variance. A component can exceed 100% when other positions dampen its moves. In the combined book, the two legs absorb much of each other’s market risk, leaving the market with 14.5% of gross variance. Adding beta style and residual volatility brings the subtotal to 27.2%.

Momentum accounted for 31.0% of combined gross variance and earned 2.22 points a year. Short-term return earned 2.72 points with 5.0% of variance. That makes momentum concentration a distinct sizing question even though other bets made comparable amounts of money.

## Follow exposure and payoff together

The full-period averages hide a change in what the book was paid for. Momentum earned 1.83 points a year through 2021 and 4.23 from 2022 onward. Short-term reversal went from +3.27 to −0.16 points. To examine changes like these, I compare the holdings with the P&L and risk they subsequently produced. A large loading says where the positions are. A rise in realized variance share says that bet started driving more of the book’s fluctuations.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-3" chart="family-history" source="/assets/portfolio-attribution/calibrated/style-history.json" base="/assets/portfolio-attribution/calibrated/style-history" mobile="/assets/portfolio-attribution/calibrated/style-history_mobile" version="1" label="Ridge factor exposure by leg, gross P&L and realized variance share by month over the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Factor exposures, P&amp;L and realized risk over time.</span> Month-end observations use a trailing 21 sessions for average exposure and 252 for cumulative gross P&amp;L and variance shares. Each leg’s variance share uses that leg’s own gross variance.</p>

[Factor Risk Models]({% link _posts/2026-11-20-factor-risk-sizing.md %}#how-much-of-the-risk-came-from-momentum) tests what it cost to cut momentum concentration before trading. [Part 2]({% link _posts/2026-09-09-short-book-rebounds.md %}) looks at where the same Ridge book lost money and whether the shorts cushioned those losses.
