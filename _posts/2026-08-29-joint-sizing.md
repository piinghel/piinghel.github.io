---
layout: post
interactive_charts: true
title: "From Volatility Scaling to Joint Sizing"
description: "An optimizer can spot a hedge I’d miss by sizing each stock on its own. Without some restraint it also trades a lot."
date: 2026-08-29
last_modified_at: 2026-12-12
categories: ["Portfolio construction"]
article_label: Portfolio construction · Joint sizing
permalink: /quants/joint-sizing.html
github_repositories:
  - label: Research materials
    url: https://github.com/piinghel/portfolio-optimization-study
---

Suppose I’m long an oil stock and I want to add a short. I can short
another oil stock or a bank. If the two are equally volatile, volatility
scaling gives me the same position size either way. How well each one
hedges the long depends on a correlation I’ve left out of the calculation.

In [*Sizing a Low-Volatility Portfolio*]({% link _posts/2024-12-15-low-volatility-sizing.md %})
and [*Combining Multiple Predictors: The Linear Case*]({% link _posts/2025-02-09-combining-predictors.md %}),
I sized each stock using its own volatility and a cap. Here I let the
optimizer take the correlations into account as well. I wanted to see
whether that extra work was worth it after trading costs.

Joint sizing comes with two well-known headaches. The optimizer can lean on combinations
that look safer than they are, and it can trade a lot in response to small
changes in its inputs. I use correlation shrinkage for the first and a rank
buffer plus a turnover penalty for the second.

The setup follows the [regression article]({% link _posts/2025-02-09-combining-predictors.md %}#portfolio-construction):
the same universe and Ridge ranking, 75 long and 75 short names,
and next-close execution, with 5 bp charged per dollar traded. I report September 1998–December 2021, the
validation period, and January 2022–May 2026, the later period, separately.

The Ridge scores are [walk-forward predictions]({% link _posts/2025-02-09-combining-predictors.md %}#from-predictions-to-portfolios),
but I chose the sizing and trading rules on the validation returns. The
later period shows how the same rules behave outside that history,
though four and a half years say little about how durable they are.

As in that article, each portfolio runs on three schedules that rebalance every
three weeks, a week apart, and the tables average each statistic over the three.
I compound each schedule’s daily returns and report annualized returns.
The bootstrap uses their combined daily returns. Turnover is two-way traded
notional per calendar year, as a multiple of capital.

## Sizing under a volatility budget

I want to use the risk budget where the ranking is strongest and give
stocks credit for hedging each other. The unconstrained Sharpe problem
shows how expected return and covariance determine the relative
position sizes. With expected excess returns
$$\alpha$$ and a positive-definite covariance matrix $$\Sigma$$,

$$
\max_{w\ne0}\frac{\alpha^\top w}{\sqrt{w^\top\Sigma w}},
\qquad w^\star\propto\Sigma^{-1}\alpha.
$$

Scaling all positions by a positive constant scales expected return and
volatility equally, so Sharpe fixes the relative weights and leaves the size
of the portfolio open. Portfolio limits break that separation: scaling from
5% to 7% ex ante (forecast) volatility turns a 4% position into 5.6% and breaches the
name cap. So I put the volatility budget inside the optimization.

I don't have calibrated expected returns. The Ridge
target is a sector-ranked forward Sharpe ratio, so I multiply each prediction
$$s_{i,t}$$ by the stock's estimated daily volatility
$$\widehat\sigma_{i,t}$$ to get an alpha up to scale, the *sizing score*
$$\mu_{i,t}=s_{i,t}\widehat\sigma_{i,t}$$. That treats the prediction as
proportional to an expected Sharpe ratio. It saves a separate return model,
but nothing ties the scale of a sector rank to returns. With signed weights $$w_t$$, I solve

$$
\begin{aligned}
\max_{w_t}\quad & \mu_t^\top w_t \\
\text{subject to}\quad
& w_t^\top\Sigma_t w_t\leq \sigma_{\mathrm{target}}^2,\\
& w_t\in\mathcal W_t,
\end{aligned}
$$

where $$\Sigma_t$$ is the annualized forecast covariance matrix,
$$\sigma_{\mathrm{target}}$$ is 7%, and $$\mathcal W_t$$ holds the portfolio
limits below.

## Covariance and correlation shrinkage
{: #covariance-and-risk-forecasts }

The optimizer's weights depend heavily on $$\Sigma_t$$. The default in equity market neutral
is a factor model, which I take up in [*Factor Risk Models*]({% link _posts/2026-11-20-factor-risk-sizing.md %}).
Here I start with something simpler. I let each stock's volatility
react faster than the correlations: 21-session volatility, 756-session
correlations of volatility-standardized returns.[^correlation-repair] I then
shrink the correlation estimate $$\widetilde R_t$$ toward the identity matrix:

$$
C_t(\rho)=(1-\rho)\widetilde R_t+\rho I.
$$

At $$\rho=0$$ I keep the estimated correlations; at $$\rho=1$$ I discard
them. I use $$\rho=0.5$$, which halves every off-diagonal correlation and
leaves each stock's own variance unchanged.

Pedersen, Babu and Levine's *Enhanced Portfolio Optimization* explains why this helps through principal components. Each
component weights the volatility-standardized returns by a unit-length
eigenvector $$q_j$$ and has estimated variance $$\lambda_j$$.
Shrinkage keeps the eigenvectors and gives

$$
\begin{aligned}
\lambda_j(\rho)&=(1-\rho)\lambda_j+\rho,\\
C(\rho)^{-1}q_j&=\frac{q_j}{\lambda_j(\rho)}.
\end{aligned}
$$

The inverse divides each component by its estimated variance, so the
optimizer puts its largest bets in the directions with the smallest estimated
variance, which is where an underestimate does the most damage. Shrinkage
pulls the eigenvalues toward their average of one, giving up some apparent
diversification for weights that are less sensitive to estimation error.

The covariance matrix and its inverse, the *precision matrix*, are

$$
\begin{aligned}
\Sigma_t&=D_tC_t(\rho)D_t,\\
\Sigma_t^{-1}&=D_t^{-1}C_t(\rho)^{-1}D_t^{-1},
\end{aligned}
$$

with $$D_t$$ the diagonal matrix of annualized volatility forecasts. At full
shrinkage, the sizing scores cancel one volatility factor and the weights
become proportional to $$s_{i,t}/\widehat\sigma_{i,t}$$: volatility scaling
again, apart from the portfolio limits. Joint sizing is the same idea with
correlations added back in.

An optimized portfolio tends to under-forecast its own risk, because the
optimizer seeks out the directions whose estimated risk is lowest. Halving
the correlations also halves their average, so the model understates common
risk as well. I correct both with a multiplier on the volatility forecasts in
$$D_t$$. Over holding periods $$j$$ with realized variance $$u_j$$ and forecast
variance $$v_j$$, *risk calibration* is

$$
\sqrt{\frac{\sum_j u_j}{\sum_j v_j}},
$$

and one means forecast and realized risk agree. I set the multiplier to 1.55, where validation
calibration is 1.01. That match holds by construction, so the real check is
the later period, where calibration is 1.06.

**Update, December 2026.** I picked 1.55 on the validation returns, and the level a portfolio needs drifts over time. With 1.18 instead, a backtest with the same ranking and limits ran at 9.7% volatility after 2021 against its 7% target. So I now let the backtest learn the multiplier as it goes.
{: #learned-risk-scale }

At each rebalance I look at the holding periods that have already finished and compare what the portfolio realized with what the model forecast. For a finished period $$k$$, $$D_k$$ is the sum of the portfolio's squared daily returns, using the positions held after trading, and $$F_k$$ is the forecast variance over the same days with the multiplier set to one. $$R_m$$ is $$\sum D_k/\sum F_k$$ over the last $$m$$ finished periods. With $$n$$ periods finished, the squared multiplier is

$$
\begin{aligned}
m&=\min(n,17),\\
\bar c_t^{\,2}&=\frac{4\cdot1.18^2+n\,R_n}{4+n},\\
c_t^2&=\frac{4\,\bar c_t^{\,2}+m\,R_m}{4+m}.
\end{aligned}
$$

Each of the three rebalance schedules learns only from its own finished periods, as it would in real time. The multiplier tracks roughly the last year (17 three-week periods), and the 4 in each fraction pulls it toward its long-run value while there's little history. Before any period has finished it starts at 1.18. It only moves at rebalances. I use daily returns rather than whole-period returns because a portfolio that earns money most periods would otherwise look riskier than it is: its average return would show up as variance.

I also raised the target to 8%, since with a calibrated forecast the target is close to the volatility I actually get. Realized volatility came in at 8.2% in both periods. Calibration was 1.10 in the validation period and 1.01 after 2021, and I never had to choose a multiplier on validation returns.

Sharpe was about the same, 0.05 higher in both periods than with a fixed 1.18; after 2021 the interval on that difference runs from −0.02 to +0.12. The price is a market correlation about 0.03 higher after 2021.

For the rest of the article I return to the original 7% target and fixed multiplier of 1.55. Figure 1 varies only the shrinkage across five validation backtests, from keeping the estimated correlations to setting them all to zero. The panels show what each setting does to risk calibration, market-beta forecast error, turnover and net Sharpe.

<div id="correlation-shrinkage" class="research-figure rho-ladder-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="shrinkage" source="/assets/joint-sizing/comparisons.json" base="/assets/joint-sizing/rho-ladder" mobile="/assets/joint-sizing/rho-ladder_mobile" label="Four panels showing risk calibration, beta bias, annual turnover and net Sharpe across correlation shrinkage for the optimizer with trading controls" version="19" %}
</div>

<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">How correlation shrinkage changes the portfolio.</span> The diamond marks the chosen shrinkage of 0.5. Beta bias is realized minus forecast beta over the next holding period.</p>

From 0.25 to 0.5, calibration stays close to one and Sharpe near 1.33.
Without shrinkage realized risk runs 11% above forecast and turnover rises
from 23× to 26×. With correlations removed entirely, realized risk runs 50%
above forecast and Sharpe falls to 1.05. Realized beta also runs about 0.06 above forecast at every
setting up to 0.75, a bias I come back to below.

## Portfolio limits

In the regression article, volatility scaling runs 35–50% net long through
2021 with market beta near 0.1, because the lower-volatility long portfolio gets larger
positions. The limits in $$\mathcal W_t$$ stop that and a few other failures:

- Gross exposure (200%) stops the optimizer from levering up low-risk
  combinations to reach the volatility target.
- Estimated beta (±0.05) limits market exposure at each rebalance. A stock's
  beta is $$\widehat\beta_i=\widehat\rho_{i,m}\,\widehat\sigma_i/\widehat\sigma_m$$,
  with $$\widehat\rho_{i,m}$$ its correlation with the market and the two
  volatilities over the windows in Table 1. Extreme values are clipped. Because
  the long portfolio has the lower beta, I limit beta rather than dollars and cap
  net exposure at ±25%.
- The name limit (4%) caps the damage from one bad forecast or one
  underestimated volatility.
- Sector limits (±20% net, 30% of either portfolio) matter because the Ridge
  target is ranked within sectors: a sector tilt would be a bet the ranking
  was never trained to make.

Long candidates take positive or zero weights and short candidates negative
or zero weights, so the optimizer sizes the selected names but cannot flip
their side.[^drift] Table 1 lists all settings.

<table id="table-1" class="research-table settings-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Allocation settings.</span></caption>
  <thead><tr><th>Component</th><th>Setting</th></tr></thead>
  <tbody>
    <tr><th scope="row">Selection</th><td>75 long + 75 short; with the buffer, existing holdings stay eligible through rank 175</td></tr>
    <tr><th scope="row">Volatility-scaled rules</th><td>Equal or logistic (slope 2) signal weights; 60-session volatility, 20% reference and 5% floor; 4% name cap; each portfolio scaled down above 100% gross</td></tr>
    <tr><th scope="row">Joint portfolio limits</th><td>7% ex ante volatility; 200% gross; 4% per name; ±25% net; ±0.05 estimated beta</td></tr>
    <tr><th scope="row">Sector limits</th><td>±20% net; 30% of either portfolio</td></tr>
    <tr><th scope="row">Covariance estimate</th><td>21-session volatility; 756-session correlations of volatility-standardized returns (252 observations minimum); 50% shrinkage toward identity; volatility multiplier 1.55, estimated on validation data</td></tr>
    <tr><th scope="row">Beta estimate</th><td>756-session correlation with the market (252 observations minimum) combined with 21-session stock and market volatility</td></tr>
    <tr><th scope="row">Turnover penalty</th><td><i>c</i> = 2.5 × 10<sup>−4</sup> on the absolute change from drifted pre-trade weights</td></tr>
  </tbody>
</table>

## From volatility scaling to joint sizing
{: #validation-results }

Table 2 compares four portfolio rules, from the regression article's rule to
joint sizing with trading controls. The Ridge ranking stays the same throughout.
The first two rules start with different weights inside each selected portfolio. Row 1 gives every stock the same share. Row 2 starts from the Ridge scores:

$$
\begin{aligned}
u_i&=\frac{1}{1+\exp(-2d z_i)},\\
p_i&=\min\!\left(0.10,\frac{u_i}{\sum_{j\in L}u_j}\right).
\end{aligned}
$$

Here $$L$$ is one selected portfolio and $$z_i$$ is the stock’s Ridge score in standard deviations from that portfolio’s mean. For longs $$d=+1$$. For shorts $$d=-1$$, so a lower score gets more weight. A long one standard deviation above average gets $$0.88/0.50\approx1.76$$ times the signal weight of an average long before the 10% cap. I then apply the volatility scaling and final position limits in Table 1 to these shares $$p_i$$.

Row 3 sizes the stocks jointly. Row 4 adds a rank buffer that keeps existing holdings eligible and a penalty on trading.

<table id="table-2" class="research-table comparison-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">From volatility scaling to joint sizing.</span> September 1998–December 2021. Three-schedule means after 5 bp per dollar traded. Parentheses give the lowest and highest schedule Sharpe.</caption>
  <thead>
    <tr><th>Portfolio rule</th><th>Gross return</th><th>Net return</th><th>Net vol.</th><th>Net Sharpe</th><th>Max drawdown</th><th>Two-way turnover</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">Volatility-scaled</th><td>9.42%</td><td>7.88%</td><td>8.05%</td><td>0.98<br><small>(0.89–1.16)</small></td><td>−19.8%</td><td>28.4×</td></tr>
    <tr><th scope="row">Volatility-scaled, score-weighted</th><td>10.58%</td><td>8.95%</td><td>8.68%</td><td>1.03<br><small>(0.96–1.17)</small></td><td>−21.6%</td><td>29.7×</td></tr>
    <tr><th scope="row">Optimizer</th><td>11.02%</td><td>9.03%</td><td>7.07%</td><td>1.26<br><small>(1.22–1.29)</small></td><td>−15.2%</td><td>36.1×</td></tr>
    <tr class="selected-rule"><th scope="row">Optimizer + trading controls</th><td>10.65%</td><td>9.40%</td><td>7.01%</td><td>1.32<br><small>(1.26–1.36)</small></td><td>−15.5%</td><td>22.6×</td></tr>
  </tbody>
</table>

Weighting by score changes little: Sharpe goes from 0.98 to 1.03, and the
schedule ranges of the two rules overlap.

Joint sizing adds less than half a point of gross return, but it does so at
7.1% volatility instead of 8.7%, which lifts Sharpe to 1.26. The maximum drawdown falls from about 22% to 15%,
partly because the portfolio runs smaller, and turnover rises from 30× to 36× a
year.

The trading controls keep almost all of the gross return and bring turnover
down to 23×, below either volatility-scaled rule, for a Sharpe of 1.32. The
lowest schedule Sharpe of either optimizer row is above the highest of either
volatility-scaled row.

I can’t give the correlations all the credit for that improvement. Going
from the second row to the third, I also shortened the volatility window
from 60 sessions to 21, changed the volatility multiplier, switched from
a logistic to a linear score and changed the risk target and limits.

The cleaner comparison is at the far right of Figure 1. I kept the
optimizer and both trading controls and set every off-diagonal correlation
to zero. Sharpe fell to 1.05, close to the score-weighted rule’s 1.03.
That’s why I think most of the gain came from the correlations.

Figure 2 shows the volatility-scaled portfolio and the optimizer with trading controls, with growth after costs on top and each portfolio’s loss from its own peak below.

<div id="figure-2" class="research-figure performance-figure responsive-figure">
  {% include blog-chart.html chart="performance" source="/assets/joint-sizing/performance.json" base="/assets/joint-sizing/performance-and-drawdowns" mobile="/assets/joint-sizing/performance-and-drawdowns_mobile" label="Validation-period net growth and drawdowns for volatility scaling and the optimizer with trading controls" version="18" %}
</div>

<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Growth and drawdown in the validation period.</span> Paths average the three separately compounded schedules after costs. Table 2 measures maximum drawdown within each schedule.</p>

The lead builds steadily: scaled to the same volatility, no single year
supplies more than about a sixth of it, and 1999–2000 together about a fifth.
The gap is widest in the two large drawdowns: about 13% against 18% in 2008–09 and
14% against 18% in 2020–21.

## Trading controls

Suppose I’m already long a stock and its rank slips from 60 to 110.
If I give the optimizer only the top 75 names, I’ve effectively told it
to sell the whole position. It never gets to weigh the improvement from
buying a replacement against the cost of making both trades.

With a *rank buffer*, I let the optimizer keep stocks I already hold
through rank 175. I do the same from the bottom of the ranking for
shorts. Beyond that cutoff I still close the position.

I also add a *turnover penalty* so the optimizer has to weigh the gain
from switching stocks against the penalty on both trades. If $$w_t^{\mathrm{pre}}$$
are the weights just before rebalancing and $$c$$ is the penalty per dollar
traded, the objective becomes

$$
\max_{w_t}\quad
\mu_t^\top w_t-c\lVert w_t-w_t^{\mathrm{pre}}\rVert_1,
$$

under the same constraints and risk budget. Ignoring risk and limits, moving
weight from an existing holding to a new name pays only if the new name's
sizing score beats the old one's by more than $$2c$$ per unit of weight
moved. The penalty is in score units, not a cost estimate; the 5 bp cost is
charged separately on executed trades.

<table id="table-3" class="research-table comparison-table control-table">
  <caption><span class="caption-number">Table 3.</span> <span class="caption-title">What each trading control contributes.</span> September 1998–December 2021, using the conventions in Table 2.</caption>
  <thead><tr><th>Trading rule</th><th>Gross return</th><th>Net return</th><th>Net Sharpe</th><th>Two-way turnover</th></tr></thead>
  <tbody>
    <tr><th scope="row">Optimizer, no controls</th><td>11.02%</td><td>9.03%</td><td>1.26</td><td>36.1×</td></tr>
    <tr><th scope="row">Rank buffer only</th><td>11.29%</td><td>9.48%</td><td>1.31</td><td>32.9×</td></tr>
    <tr><th scope="row">Turnover penalty only</th><td>10.80%</td><td>9.19%</td><td>1.30</td><td>29.4×</td></tr>
    <tr class="selected-rule"><th scope="row">Both (final rule)</th><td>10.65%</td><td>9.40%</td><td>1.32</td><td>22.6×</td></tr>
  </tbody>
</table>

The two controls do more together than apart. The buffer alone cuts
turnover by about 3× capital a year and the penalty alone by about 7×;
together they cut it by 13.5×, more than the sum of the two. The buffer
keeps more holdings eligible, and the penalty makes keeping them the default. The
penalty gives up some gross return; the buffer alone doesn't. Net
Sharpe stays within a few hundredths across the three controlled rows.

<p id="trading-control-sensitivity">Validation Sharpe hardly moves with either setting. I varied each control while holding the other at its chosen setting. Raising the penalty coefficient from 0 to 5&nbsp;×&nbsp;10<sup>−4</sup> cut annual turnover from 33× to 19× capital, while net Sharpe stayed between 1.29 and 1.33.</p>

<p>Widening the rank cutoff from 75 to 225 gave a similar result: turnover fell from 29× to 21×, with Sharpe between 1.30 and 1.32. So these settings mostly pick how much I trade. At the settings I use (2.5&nbsp;×&nbsp;10<sup>−4</sup> and rank 175), the individual schedules had net Sharpes from 1.26 to 1.36.</p>

## After 2021

Table 4 runs the same rules over January 2022–May 2026.

<table id="table-4" class="research-table comparison-table">
  <caption><span class="caption-number">Table 4.</span> <span class="caption-title">The same rules after 2021.</span> January 2022–May 2026, using the conventions in Table 2.</caption>
  <thead>
    <tr><th>Portfolio rule</th><th>Gross return</th><th>Net return</th><th>Net vol.</th><th>Net Sharpe</th><th>Max drawdown</th><th>Two-way turnover</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">Volatility-scaled</th><td>8.43%</td><td>7.12%</td><td>10.16%</td><td>0.73<br><small>(0.67–0.83)</small></td><td>−9.4%</td><td>24.3×</td></tr>
    <tr><th scope="row">Volatility-scaled, score-weighted</th><td>8.62%</td><td>7.19%</td><td>11.00%</td><td>0.69<br><small>(0.63–0.73)</small></td><td>−10.4%</td><td>26.4×</td></tr>
    <tr><th scope="row">Optimizer</th><td>6.55%</td><td>5.12%</td><td>7.44%</td><td>0.71<br><small>(0.44–0.84)</small></td><td>−8.0%</td><td>26.9×</td></tr>
    <tr class="selected-rule"><th scope="row">Optimizer + trading controls</th><td>7.16%</td><td>6.37%</td><td>7.46%</td><td>0.87<br><small>(0.68–0.96)</small></td><td>−7.3%</td><td>14.7×</td></tr>
  </tbody>
</table>

All four rules earned less in the later period than in the validation period, and the
optimizer without trading controls lost its lead: the Sharpe point estimates of the first
three rows are within a few hundredths of each other.

With the trading controls the optimizer has the higher Sharpe, 0.87 against
0.73 for volatility scaling. The Sharpe difference is uncertain: a paired block
bootstrap of the combined schedules puts its 95% interval at −0.34 to
+0.65,[^bootstrap] so I wouldn't call a winner.

The lead also depends on the schedule: net Sharpe is 0.96 against 0.68 and
0.96 against 0.83 on two of them, but 0.68 against 0.67 on the third.

The optimizer runs at 7.5% volatility instead
of 10.2%, so its net return is lower, 6.4% against 7.1%, and it has the
smaller drawdown and about 60% of the turnover. Its risk forecast came in a
little low: calibration after 2021 is 1.06, so the portfolio runs about 6%
above its forecast.

The optimizer's worst stretch after 2021 is the market rebound of December
2022–February 2023, a 7.5-point drawdown for the three schedules combined: the long portfolio made about 3.3%
of fixed capital and the short portfolio lost 10.8%.

## Ex ante and realized beta
{: #forecast-beta-versus-realized-beta }

The beta limit applies to an estimate at each rebalance. Figure 3 tracks
the beta of the portfolio's realized returns over a trailing year, which
reflects holdings and market moves throughout that year.

<div id="figure-3" class="research-figure risk-beta-figure responsive-figure">
  {% include blog-chart.html chart="beta" source="/assets/joint-sizing/beta.json" base="/assets/joint-sizing/risk-calibration-and-beta" mobile="/assets/joint-sizing/risk-calibration-and-beta_mobile" label="Trailing 252-session realized market beta for volatility scaling and the optimizer with trading controls, with the plus or minus 0.05 limit band" version="17" %}
</div>

<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Realized market beta.</span> Month-end estimates use 252 sessions and average three schedules. The band shows the ±0.05 limit on the beta forecast at rebalance. Where a line leaves the band, realized beta was outside the limit set when I chose the positions.</p>

Over the full validation period, realized beta is 0.10 for volatility
scaling and 0.08 for the optimizer with trading controls; after 2021 it is
0.07 and 0.02.

I’m less comfortable with what I see from one month to the next.
Through 2021 the optimizer’s trailing-year beta was above +0.05 at 77%
of month-ends. It peaked near 0.3. After 2021 it was still above +0.05
at 38% of month-ends. For much of the chart it tracks
volatility scaling closely, which has no beta limit at all.

This is the same bias as in Figure 1: the rebalance-time estimate understates the
portfolio's beta by about 0.06.

## Was the optimizer worth it?
{: #joint-sizing-lowered-risk-and-turnover-once-trading-was-controlled }

I’d keep the trading controls even if I changed my mind about the correlations. Without the controls the optimizer traded more than volatility scaling. At about 22 bp per dollar traded, that extra trading would have eaten up its advantage. With the controls it traded less, so raising the fee actually widened the gap in its favour.

What convinced me that the correlations helped through 2021 was switching them off. Net Sharpe fell from 1.32 to 1.05, close to the 0.98 I got with volatility scaling. With the correlations in, I ran less risk even though I held larger positions overall, about 160% gross against 138%.

After 2021 I still got lower volatility and turnover, but I earned less. Which rule had the better Sharpe depended on the rebalance schedule, and the paired interval included zero. I’d also want to get to the bottom of why realized beta spent so long above the estimate.

That still leaves me with a choice I’d rather avoid. If I rebalance
every three weeks, which week do I start on? In
[*Reducing Rebalancing Luck*]({% link _posts/2026-09-05-rebalancing-luck.md %})
I keep the sizing rule and try splitting the capital across all three.

## References

Lasse Heje Pedersen, Abhilash Babu and Ari Levine,
[*Enhanced Portfolio Optimization*](https://www.aqr.com/Insights/Research/White-Papers/Enhanced-Portfolio-Optimization),
*Financial Analysts Journal*, 2021, pp. 129–130.

Giuseppe Paleologo, [*Advanced Portfolio Management*](https://www.wiley-vch.de/en/areas-interest/finance-economics-law/advanced-portfolio-management-978-1-119-78979-6),
2021, Chapter 4 on multi-factor models, the standard route to a
covariance matrix in this setting.

Hudson River Trading, [*Modeling Equities Returns: The Linear Case*](https://www.hudsonrivertrading.com/hrtbeat/modeling-equities-returns/),
a clear introduction to factor risk models.

[^correlation-repair]: Before estimating correlations I cap daily returns at ±30% and set pairs with too little overlapping history to 0.50; negative eigenvalues of the result are clipped to zero.
[^drift]: All limits apply to target weights. After next-close execution and later price moves, holdings can drift outside them until the next rebalance; the turnover penalty measures changes from these drifted weights.
[^bootstrap]: I resample the daily net returns of each rule's three schedules combined, 5,000 times in 21-session blocks shared by both rules. The combined schedules differ in Sharpe by 0.15, against 0.14 for the schedule means in Table 4.
