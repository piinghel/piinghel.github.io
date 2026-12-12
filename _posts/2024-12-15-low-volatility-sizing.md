---
layout: post
title: "Sizing a Low-Volatility Portfolio"
description: "A dollar long low-volatility stocks and a dollar short high-volatility stocks left the portfolio with a beta of −1.12. I tried sizing the two sides by risk."
date: 2024-12-15
last_modified_at: 2026-12-12
interactive_charts: true
categories: ["Signals"]
article_label: Signals · Low volatility
permalink: /quants/low-volatility-sizing.html
github_repositories:
  - label: Research materials
    url: https://github.com/piinghel/low-vol-to-portfolio
---

Low volatility is one of the better-documented equity anomalies: stocks with
lower past volatility have earned about as much as riskier stocks, and so more
per unit of risk. Blitz and van Vliet (2007) document it in [*The Volatility
Effect: Lower Risk Without Lower Return*](https://repub.eur.nl/pub/10460).
Frazzini and Pedersen offer one explanation: investors who cannot easily borrow
bid up stocks with more market exposure, lowering their expected returns.[^bab]

Here’s where I get stuck if I try to turn that into a portfolio.
For every dollar I put in the quiet stocks, how much of the volatile
ones should I short? A dollar sounds reasonable until I look at how
much of the risk I’ve put on the short side.

I tried equal weights and inverse-volatility sizing, then hedged both
portfolios to see how much of the difference came from market exposure.

## Returns and risk across volatility deciles
{: #what-the-ranking-selects }

I sort Russell 1000 stocks priced above $5 from the least to the most volatile. For stock $$i$$ at date $$t$$, the ranking score is

$$
v_{i,t}=\operatorname{clip}\!\left(
\frac{1}{|H|}\sum_{h\in H}\widehat\sigma_{i,t,h},\;0.05,\;2.00\right).
$$

Here $$H$$ contains the available windows of 21, 63 and 126 sessions. Each $$\widehat\sigma_{i,t,h}$$ is the standard deviation of daily stock returns over that window, multiplied by $$\sqrt{252}$$. I average the estimates and limit the score to the range from 5% to 200% annual volatility. Blending horizons gave a steadier ranking and less turnover than any single window. I use the index membership known at the time, re-form the deciles every three weeks and trade at the next close.

Each portfolio follows that one schedule, so every statistic comes from a single daily path. Annual returns and drawdowns compound the daily returns; volatility and Sharpe annualize them over 252 trading days, with a zero cash return.

I’d start with the first seven deciles in Figure 1. By the time I get
from decile 1 to decile 7 I’m taking almost twice the risk for about
the same return. All seven compounded at 10.5–11.6% a year before costs.

Further to the right, returns fall away. The hundred or so most volatile
stocks compounded at barely a third of a percent a year. The Sharpe
ratio fell from 0.90 in decile 1 to 0.20 in decile 10.

<div id="figure-1" class="research-figure decile-profile-figure responsive-figure">
  {% include blog-chart.html chart="deciles" source="/assets/low-volatility-sizing/deciles.json" base="/assets/low-volatility-sizing/decile_profile" mobile="/assets/low-volatility-sizing/decile_profile_mobile" label="Sharpe ratio, annual return and volatility across ten past-volatility deciles, from the least volatile stocks to the most volatile" version="18" %}
</div>

<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Returns across volatility deciles.</span> Each decile holds about 100 equally weighted stocks. Decile 1 has the lowest volatility. Returns are before costs, July 1995–May 2026.</p>

## Risk with equal capital on each side

The portfolio buys the lowest-volatility decile and shorts the highest, roughly
100 names each. I start with equal weights within each portfolio and 100% of capital
on each side, for 200% gross exposure.

As Table 1 shows,
the short portfolio has more than three times the long portfolio's standalone volatility
and almost three times its ex ante beta.[^windows] So the shorts carry more
market exposure than the longs, and the combined portfolio’s realized beta is −1.12.

<table id="table-1" class="research-table comparison-table leg-risk-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Risk on each side of the portfolio.</span> Beta is measured before applying the short sign, July 1995–May 2026.</caption>
  <thead><tr><th scope="col">Stock decile</th><th scope="col">Annual volatility</th><th scope="col">Mean ex ante beta</th></tr></thead>
  <tbody>
    <tr><th scope="row">Low volatility (long)</th><td>11.9%</td><td>0.55</td></tr>
    <tr><th scope="row">High volatility (short)</th><td>37.9%</td><td>1.63</td></tr>
  </tbody>
</table>

## Inverse-volatility sizing
{: #sizing-the-two-portfolios }

Within each portfolio, a stock at 20% annual volatility starts at its equal weight. A stock with twice that volatility starts at half the weight. I calculate the initial allocation $$a_i$$ and signed portfolio weight $$w_i$$ at each rebalance as

$$
\begin{aligned}
a_i &= \min\!\left(0.04,\frac{1}{N}
                 \frac{0.20}{\max(0.05,\widehat\sigma_i)}\right),\\
w_i &= \frac{d\,a_i}{\max(1,\sum_{j\in L}a_j)}.
\end{aligned}
$$

Here $$L$$ is one portfolio of $$N$$ stocks, $$d=+1$$ for longs and $$-1$$ for shorts, and $$\widehat\sigma_i$$ is annualized volatility over the past 60 sessions. With 100 stocks, a 40%-volatility name starts at 0.5% of capital. The 5% floor limits how much a low volatility estimate can raise a position, and no stock starts above 4%. The second line cuts the whole portfolio proportionally if its gross weight exceeds 100%, and it never scales a portfolio up.

Using the same 20% reference volatility on both sides also sets their relative sizes.
The longs come in at about 97% of capital, just under the limit, while the shorts shrink to 34%. Total gross falls from 200% to about
131%, and the portfolio is about 63% net long in dollars. Each portfolio's
standalone volatility is about 10%. Their daily P&L partly offsets, and the
combined portfolio's volatility is also about 10%.

I expected less sensitivity to the market. What surprised me was how close
realized beta came to zero with a rule that never looks at beta.
Looking back at Table 1, the short portfolio had roughly three times
the volatility of the long portfolio and almost three times its ex ante
beta. So when I cut the shorts to about a third of the longs, the two
market exposures almost cancelled.

## Comparing the portfolios with a beta hedge
{: #what-improves }

At each rebalance I add a Russell 1000 position to offset the stock portfolio’s estimated market beta. Its signed weight in units of portfolio capital is

$$
h_t=-\sum_i w_{i,t}\widehat\beta_{i,t}.
$$

Here $$w_{i,t}$$ is the signed stock weight and $$\widehat\beta_{i,t}$$ its trailing 252-session beta to the index.[^beta-check] A stock portfolio with estimated beta −0.40 needs a long index position worth 40% of capital. Table 2 compares all four portfolios. Before the hedge, two-way
stock turnover is about 19 times capital a year with equal weights and 12 times
with inverse volatility. The hedge adds 1.3 and 0.6 times capital, respectively.

<table id="table-2" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Sizing with and without a beta hedge.</span> July 1995–May 2026, after 5 bp per dollar traded. The index hedge has zero financing cost.</caption>
  <thead><tr><th>Rule</th><th>Annual return</th><th>Volatility</th><th>Sharpe</th><th>Max drawdown</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="5">Unhedged</th></tr>
    <tr><th scope="row">Equal-weight</th><td>−3.3%</td><td>33.4%</td><td>0.07</td><td>−87.8%</td></tr>
    <tr><th scope="row">Inverse-volatility</th><td>6.8%</td><td>9.8%</td><td>0.72</td><td>−38.0%</td></tr>
    <tr class="period-heading"><th colspan="5">Beta hedged at each rebalance</th></tr>
    <tr><th scope="row">Equal-weight</th><td>8.0%</td><td>24.5%</td><td>0.44</td><td>−68.2%</td></tr>
    <tr><th scope="row">Inverse-volatility</th><td>6.6%</td><td>9.8%</td><td>0.70</td><td>−36.8%</td></tr>
  </tbody>
</table>

The positive Sharpe in the first row is easy to miss next to that
−3.3% annual return. On fixed capital the daily returns added up
to a gain of 2.2 points a year on average. Compounding those same returns
gave me the loss in Table 2.

Hedging lifts equal weighting's Sharpe from 0.07 to 0.44, so its short market
exposure explains much of its weakness. Inverse volatility still reaches
0.70, with 40% of the volatility and about half the drawdown. The hedge
brings realized beta close to zero for both rules.

Hedged equal weighting compounds at 8.0% a year against 6.6% for inverse
volatility in the zero-funding case. That lead is sensitive to what I charge
for the large long index hedge. At a 3% annual funding rate, equal weighting
falls to 4.6%. Inverse volatility is much less sensitive because its hedge is small.

Figure 2 shows how much of the equal-weight portfolio’s drawdown remained even with the index hedge.

<div id="figure-2" class="research-figure performance-figure responsive-figure">
  {% include blog-chart.html chart="performance" source="/assets/low-volatility-sizing/performance.json" base="/assets/low-volatility-sizing/performance_and_drawdowns" mobile="/assets/low-volatility-sizing/performance_and_drawdowns_mobile" label="Growth and drawdowns for equal-weight, inverse-volatility and equal-weight with a point-in-time Russell 1000 beta hedge" version="21" %}
</div>

<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Growth and drawdown after trading costs.</span> The lower panel measures how far each portfolio has fallen from its own peak. The dashed line adds a Russell 1000 hedge to the equal-weighted portfolio. Table 2 gives the hedged inverse-volatility results.</p>

## Losses in strong rallies

The inverse-volatility portfolio’s deepest losses came in strong
market rallies. Figure 3 follows it through two of them, each from the portfolio’s peak just before the rally.
The first window, October
1998 to March 2000, is also its deepest drawdown: the portfolio lost about 38%
before costs while the market rose about 52%. In the second, April 2025 to May
2026, it lost about 12% while the market rose about 39%.

<div id="figure-3" class="research-figure regime-comparison-figure responsive-figure" data-shared-series>
  {% include blog-chart.html chart="rally-a" source="/assets/low-volatility-sizing/episodes.json" base="/assets/low-volatility-sizing/regime_comparison" mobile="/assets/low-volatility-sizing/regime_comparison_mobile" label="Panel A: dot-com rally and reversal, with linked portfolio contributions" version="23" %}
  <section class="blog-chart" data-source="{{ '/assets/low-volatility-sizing/episodes.json' | relative_url }}" data-chart="rally-b" aria-label="Panel B: April 2025–May 2026 rally, with linked portfolio contributions">
    <div class="blog-chart-ui" hidden></div>
    <p class="blog-chart-status" role="status"></p>
    <div class="blog-chart-fallback"></div>
  </section>
</div>

<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Long and short contributions during two rallies.</span> Within each episode, the upper panel puts the portfolio alongside the market and the lower panel splits its gain or loss into linked long and short contributions, in percentage points. A falling short line means the short positions cost money. Growth is compounded before costs. The first panel extends through the reversal in April 2001.</p>

The realized portfolio betas were −0.055 and −0.106, and net market beta
explains only 2 to 7 points of either loss, depending on how beta is
measured. So the beta hedge wouldn't have prevented them.

Gross contributions point at the short portfolio: roughly −27 points against −10
for the longs in the dot-com rally, and −16 against +4 in the later one. But
they include each side's market exposure, and a short portfolio loses on its
beta when the market rises.

After removing each portfolio's own beta,[^rally-beta] both sides did worse than
that beta implied in the dot-com rally: the longs by about 24 points and the
shorts by about 20. In the later rally the short portfolio did roughly what its
beta implied, and the shortfall of about 6 points came from the long portfolio.

The dot-com loss was temporary: by April 2001 the portfolio was back to roughly
where it started.

## How much would I short?
{: #from-individual-weights-to-joint-construction }

I started with a dollar long and a dollar short. With inverse-volatility sizing I ended up short about 35 cents for every dollar long. That’s quite a change for a rule that just looks at how much each stock moves.

Hedging the two portfolios left me with much the same reason to prefer inverse volatility. It had about half the drawdown of equal weighting, less than half the volatility and lower turnover. Its Sharpe was about 0.7 with or without the hedge, against 0.44 for hedged equal weighting.

Which one earned more? That depends on what I charge for financing the hedge. With free financing, hedged equal weighting compounded at 8.0% a year against 6.6% for inverse volatility. At a 3% funding rate the 8.0% fell to 4.6%.

What would still bother me is the dot-com rally. A beta of −0.055 went with a loss of about 38% before costs. In both rallies the longs did worse than their own beta suggested.

[^bab]: Andrea Frazzini and Lasse Heje Pedersen, *Betting Against Beta*, *Journal of Financial Economics*, 2014 ([author draft](https://w4.stern.nyu.edu/facdir/lpederse/papers/BettingAgainstBeta.pdf#page=2)). Their mechanism concerns market beta; this article ranks total volatility.

[^windows]: Ex ante beta is a stock's trailing 252-session beta; realized beta regresses daily portfolio returns on the Russell 1000.

[^beta-check]: The hedge trades with the stocks at the next close. Costs are 5 bp per dollar traded, and delisting returns are excluded.

[^rally-beta]: Summed daily before-cost P&L of each portfolio net of its in-window market beta, so not directly comparable with the linked contributions in Figure 3; ex ante betas give the same split.
