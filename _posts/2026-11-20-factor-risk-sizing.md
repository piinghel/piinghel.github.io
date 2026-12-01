---
layout: post
interactive_charts: true
toc: false
title: "Factor Risk Models, Part 1: An Introduction"
description: "How factor exposures become portfolio risk, and what changes in hedges and position sizing when the Ridge forecasts stay fixed."
date: 2026-11-20
last_modified_at: 2026-12-01
categories: ["Portfolio construction"]
article_label: Factor risk · Part 1 of 2
series_id: factor-risk
series_order: 1
permalink: /quants/factor-risk-sizing.html
---

Every day we get a new return for each stock. Some days almost everything moves with the market. Other days the shared move is more specific: oil stocks rally together, or recent winners all give back some of their gains. The idea is to describe a whole day of stock returns with just a few numbers.

A linear factor model gives that a try. Take the day’s market, sector and style moves and add up the parts each stock is exposed to. The difference between that sum and the stock’s actual return is the residual. With three stocks and two factors we can do the whole fit by hand, then put on a long and a short and see which moves cancel and which ones still matter.

I want to know whether a factor covariance estimate gives me better hedges. I start with the same stocks and compare how each estimate sizes the spread. Then I let the optimizer choose its holdings with the same Ridge forecasts, and that second test shows how much of the difference comes from the level of the risk estimate.

## From stock exposures to portfolio risk

### A three-stock example

Take three stocks, A, B and C. Give each one a market exposure of 1. That means a 1% market move contributes one percentage point to each stock’s return. Now give the recent winner, A, a momentum exposure of +1 and the recent loser, B, an exposure of −1. Give C a zero. Put those six numbers in a matrix called $$B$$, with one stock per row and one factor per column.

{% assign example = site.data.factor_risk_example %}
<div class="matrix-calculation" role="group" aria-label="Market and momentum exposures for stocks A, B and C">
  {% include worked-matrix.html matrix=example.exposures symbol="B" label="Stock exposures" tone="factor" mark_column="Momentum" %}
</div>

Read down the momentum column. If momentum rises 1%, it adds one point to A, takes one point off B, and does nothing to C. A and B can therefore have the same market exposure and respond in opposite ways to a momentum move.

After day $$t$$, I have the stock returns $$r_t$$ and can use the previous close’s exposures $$B_{t-1}$$ to fit that day’s factor returns $$f_t$$. The residuals, one per stock, go into $$\epsilon_t$$.

$$
r_t = B_{t-1} f_t + \epsilon_t.
$$

### One day gives one set of factor returns

Say A falls 4.5%, B falls 0.5%, and C falls 4%. These are the three observations in the regression. I fit two coefficients, one for each factor, by minimizing the sum of squared residuals. The market exposure is one for every stock, so its coefficient is the intercept. The momentum exposures average to zero, so the intercept is just the average stock return, −3%.

To fit momentum, subtract that market move from each stock’s return. A is 1.5 percentage points below the market at exposure +1. B is 2.5 points above the market at exposure −1. The least-squares slope multiplies each difference by its exposure, adds the products, and divides by the sum of squared exposures. C has exposure zero and contributes zero to both sums.

$$
\frac{1(-1.5)+(-1)(2.5)}{1^2+(-1)^2}=-2.
$$

The estimated momentum return is −2 percentage points per unit of exposure, and Figure 1 works through the rest of the calculation for the three stocks. The fitted return for A is $$-3\%+1(-2\%)=-5\%$$. It actually fell 4.5%, so its residual is +0.5 percentage points. B’s fitted return is −1% and its residual is also +0.5 points. C’s fitted return is −3% and its residual is −1 point.

<figure id="figure-1" class="research-figure factor-return-figure">
  <svg viewBox="0 0 420 157" role="img" aria-labelledby="factor-return-title factor-return-description">
    <title id="factor-return-title">Three stock returns, one day</title>
    <desc id="factor-return-description">The market contributes minus 3 percent to each stock. Momentum contributes minus 2 percent to A, plus 2 percent to B and zero to C. Residuals of plus 0.5, plus 0.5 and minus 1 percentage points bring their observed returns to minus 4.5, minus 0.5 and minus 4 percent.</desc>
    <g class="factor-return-terms">
      <path d="M38 34 Q72 33 108 35 L108 148 Q72 151 37 148 Z" />
      <path d="M136 35 Q170 33 206 34 L207 148 Q173 150 136 148 Z" />
    </g>
    <path class="factor-return-residual" d="M234 34 Q268 35 304 33 L305 148 Q268 150 234 148 Z" />
    <path class="factor-return-observed" d="M331 34 Q372 32 413 34 L412 148 Q372 150 332 148 Z" />
    <path class="factor-return-dividers" d="M38 72 H108 M38 110 H108 M136 72 H207 M136 110 H207 M234 72 H305 M234 110 H305 M332 72 H412 M332 110 H412" />
    <g class="factor-return-headings">
      <text x="73" y="20">Market</text>
      <text x="171" y="20">Momentum</text>
      <text x="269" y="20">Residual</text>
      <text x="372" y="20">Stock return</text>
    </g>
    <text y="59">
      <tspan x="19">A</tspan><tspan x="73">−3%</tspan><tspan x="122">+</tspan><tspan x="171">−2%</tspan>
      <tspan x="220">+</tspan><tspan x="269">0.5%</tspan><tspan x="318">=</tspan><tspan x="372">−4.5%</tspan>
    </text>
    <text y="97">
      <tspan x="19">B</tspan><tspan x="73">−3%</tspan><tspan x="122">+</tspan><tspan x="171">2%</tspan>
      <tspan x="220">+</tspan><tspan x="269">0.5%</tspan><tspan x="318">=</tspan><tspan x="372">−0.5%</tspan>
    </text>
    <text y="135">
      <tspan x="19">C</tspan><tspan x="73">−3%</tspan><tspan x="122">+</tspan><tspan x="171">0%</tspan>
      <tspan x="220">+</tspan><tspan x="269">−1%</tspan><tspan x="318">=</tspan><tspan x="372">−4%</tspan>
    </text>
  </svg>
  <figcaption class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Three stock returns, one day.</span> Read across a row. The first two columns show what each stock picks up from the factors. Add its residual and you get back the return you observed.</figcaption>
</figure>

I run that regression across stocks each day to build a time series for each factor and each stock residual. In the Russell 1000 fit I weight the squared residuals by the square root of prior market cap, so larger companies count for more in the factor returns. I give all stocks a market exposure of one and constrain the sector returns to have a weighted mean of zero. That pins down the split between market and sectors. Without the constraint, I could add a constant to every sector return and subtract it from the market return and get the same fitted stock returns.

### A long and a short can cancel one exposure

Put 50% of capital long A and 50% short B. The market exposure cancels, $$0.5(1)-0.5(1)=0$$. Momentum adds up, $$0.5(1)-0.5(-1)=1$$. Shorting a recent loser adds to the momentum exposure of buying a recent winner. With weights $$w=(0.5,-0.5,0)^\top$$ and portfolio exposures $$b=B^\top w$$, the spread return is

$$
w^\top r_t = b^\top f_t + w^\top\epsilon_t.
$$

On the day above, the factors contribute $$0(-3\%)+1(-2\%)=-2\%$$. The weighted residuals sum to $$0.5(0.5\%)-0.5(0.5\%)=0$$. You get the same −2% directly from the two stock returns. In this particular fit the residuals of A and B coincide because they have opposite momentum exposures and C has zero. Across a larger universe, the two residuals can differ and the spread can move even when momentum is flat.

### A history of daily moves gives a risk estimate

That −2% tells us what happened on one day. Suppose we keep today’s exposures and want to know how much the spread might move tomorrow. We can fit the stock returns every day and use the resulting history to estimate how much the factors vary together.

Call the covariance matrix of factor returns $$F$$ and that of stock residuals $$\Omega$$. The market and momentum variances sit on the diagonal of $$F$$. The off-diagonal entry captures whether those two factors tend to move together.

With factor returns and stock residuals assumed uncorrelated, the variance of the spread is the sum of its factor and residual variances. The factor term uses exposures $$b$$ as weights and the residual term uses stock positions $$w$$. With $$\Sigma$$ the stock return covariance, the two calculations agree.

$$
w^\top\Sigma w = b^\top F b + w^\top\Omega w.
$$

Give the market a daily volatility of 2% and momentum a daily volatility of 1%. Their variances are 4 and 1 in squared percentage points. The portfolio’s market exposure is zero, so its factor variance is $$b^\top F b=0^2(4)+1^2(1)=1$$. A portfolio exposed to both factors would also pick up twice their covariance times the product of the two exposures. I set the market–momentum covariance to zero in this example so we can work through the stock covariance matrix by hand.

For the residual calculation, think of A, B and C as three stocks in a larger fit, with residual volatilities of 2%, 2% and 1%. Assume the stock residuals are uncorrelated with one another, so $$\Omega$$ is diagonal. Each position contributes its squared weight times its residual variance. For A and B that’s $$0.5^2(2^2)+(-0.5)^2(2^2)=2$$ in total. C contributes zero at zero weight. Add the factor variance of 1 to the residual variance of 2, then take the square root. The spread’s daily volatility is $$\sqrt{3}\approx1.73\%$$.

### The factors imply a covariance for each stock pair

The model also says how any two stocks move together. Take A and B. The market contributes $$1\times4\times1=4$$ to their covariance. Momentum contributes $$1\times1\times(-1)=-1$$. The two stocks tend to move together because the shared market move outweighs the opposing momentum move. Their covariance from the factors is $$4-1=3$$.

To do this for every pair, start with the exposure matrix $$B$$ and multiply by $$F$$. The example has zero covariance between the factors, so this just multiplies the market column by 4 and the momentum column by 1. Follow A’s row from $$(1,1)$$ to $$(4,1)$$.

<div class="matrix-calculation" role="group" aria-label="Stock exposures multiplied by factor covariance gives scaled exposures">
  <div class="matrix-product matrix-product--wide">
    {% include worked-matrix.html matrix=example.exposures symbol="B" label="Stock exposures" tone="factor" mark_row="A" %}
    <span class="matrix-operator" aria-hidden="true">×</span>
    {% include worked-matrix.html matrix=example.factor_covariance symbol="F" label="Factor covariance" tone="factor" %}
  </div>
  <div>
    <span class="matrix-operator" aria-hidden="true">=</span>
    {% include worked-matrix.html matrix=example.scaled_exposures symbol="BF" label="Scaled exposures" tone="factor" mark_row="A" %}
  </div>
</div>

For the A–B entry of $$BFB^\top$$, take A’s row from $$BF$$ and stock B’s column from $$B^\top$$. Their dot product is $$4(1)+1(-1)=3$$. The same calculation gives the covariance from factors for every pair of stocks.

<div class="matrix-calculation" role="group" aria-label="Scaled exposures times transposed exposures equals stock covariance from factors">
  <div class="matrix-product matrix-product--wide">
    {% include worked-matrix.html matrix=example.scaled_exposures symbol="BF" label="Scaled exposures" tone="factor" mark_row="A" %}
    <span class="matrix-operator" aria-hidden="true">×</span>
    {% include worked-matrix.html matrix=example.transposed_exposures symbol="Bᵀ" label="Transposed exposures" tone="factor" mark_column="B" %}
  </div>
  <div>
    <span class="matrix-operator" aria-hidden="true">=</span>
    {% include worked-matrix.html matrix=example.factor_stock_covariance symbol="BFBᵀ" label="Stock covariance from factors" tone="factor" mark_row="A" mark_column="B" %}
  </div>
</div>

The covariance of the fitted stock returns is $$BFB^\top$$. Adding the residual covariance gives the stock return covariance.

$$
\Sigma=BFB^\top+\Omega.
$$

Look at A’s diagonal entry. The factors give it variance 5. Its 2% residual volatility adds $$2^2=4$$, bringing the stock variance to 9. The residual matrix has zeros between stocks, so the A–B entry stays at 3.

<div class="matrix-calculation" role="group" aria-label="Total stock covariance with a diagonal residual model">
  <div class="matrix-product">
    {% include worked-matrix.html matrix=example.factor_stock_covariance symbol="BFBᵀ" label="Factor piece" tone="factor" mark_row="A" mark_column="A" %}
    <span class="matrix-operator" aria-hidden="true">+</span>
    {% include worked-matrix.html matrix=example.diagonal_residual_covariance symbol="Ω" label="Residual piece" tone="residual" mark_row="A" mark_column="A" %}
  </div>
  <div>
    <span class="matrix-operator" aria-hidden="true">=</span>
    {% include worked-matrix.html matrix=example.total_stock_covariance symbol="Σ" label="Stock covariance" mark_row="A" mark_column="A" %}
  </div>
</div>

We can check the answer using A’s and B’s stock returns directly. Each has variance 9 and their covariance is 3. In $$w^\top\Sigma w$$ the variances are multiplied by the squared positions. The covariance appears twice, once as the A–B entry and once as the B–A entry, and both are multiplied by $$0.5(-0.5)$$. That negative term is the reduction in variance from going long one stock and short the other when they tend to move together.

$$
\begin{aligned}
w^\top\Sigma w &= (0.5)^2(9)+(-0.5)^2(9) \\
&\quad +2(0.5)(-0.5)(3) = 3.
\end{aligned}
$$

The factor structure saves a lot of estimation. There are 499,500 distinct pairs in a universe of 1,000 stocks, and with diagonal residuals the model estimates all of their co-movement through the much smaller factor covariance matrix.
{: #the-average-residual-hides-groups}

### The factors in this study

The market intercept and sector indicators capture broad moves. The seven styles describe how stocks within and across sectors can still move together.

- Momentum and short-term return describe price behavior over different horizons. Momentum blends 12–1 return with a moving-average trend measure. Short-term return measures the last month.
- Beta and residual volatility separate sensitivity to the Russell 1000 from the volatility left after fitting that index alone. Residual volatility is a stock characteristic here. The specific variance in $$\Omega$$ comes from the full factor fit.
- Size, liquidity and short interest capture differences in market capitalization, trading volume relative to capitalization, and the share of stock sold short. They describe different ways stocks can react together when investors trade or unwind positions.

### What the model assumes

The forecast $$b^\top Fb+w^\top\Omega w$$ assumes three things.

The first is that the factors capture what stocks share, so the residuals are uncorrelated with the factors and, with a diagonal $$\Omega$$, with one another. Suppose the model leaves some momentum effect in the residuals. The stocks that share it then look like independent bets, so the model understates the risk of holding them on the same side and gives no credit for holding one against the other. A long–short book leans hard on this. In the three-stock spread the market exposure cancelled and two-thirds of the forecast variance came from the residual term.

The second is that yesterday’s exposures say how a stock responds today, and linearly. The third is that $$F$$ and $$\Omega$$ estimated from history still apply tomorrow.

## What goes into a position

So far I’ve held the weights fixed and estimated their risk. To choose new weights, I also need a score for each stock and limits on how much the portfolio can hold and trade.

The [Ridge model]({% link _posts/2025-02-09-combining-predictors.md %}#from-predictions-to-portfolios) predicts the stock’s rank within its sector on forward return per unit of risk. I turn each Ridge score $$s_i$$ into a sizing input $$\mu_i=s_i\widehat\sigma_i$$, using the stock’s trailing 21-session daily volatility $$\widehat\sigma_i$$. The score is per unit of risk, so multiplying by volatility makes it return-like again. All three joint rules use the same scores, so the comparison varies how they estimate risk.

At rebalance, new longs come from the top 75 scores in the Russell 1000 universe and new shorts from the bottom 75. Existing positions can stay eligible beyond the entry cutoff, so a small rank change needn’t trigger a round trip.

To see what modeling co-movement adds, I compare a stock-by-stock sizing rule with three joint rules that use different covariance estimates.

- Volatility scaling gives stock $$i$$ an initial absolute weight $$a_i=N^{-1}\times0.20/\max(0.05,\widehat\sigma_i)$$, before position limits. Here $$N$$ is the number of names on its side and $$\widehat\sigma_i$$ is its trailing 60-session annualized volatility. A 40%-volatility stock starts at half its equal weight. Each side can hold up to one dollar per dollar of capital.
- Stock shrinkage halves pairwise correlations estimated over 756 sessions. Stock volatilities use 21 sessions and the reference backtest’s fixed risk adjustment.
- Sector and style factors use $$\Sigma=BFB^\top+\Omega$$ with a diagonal $$\Omega$$.
- Factor target keeps the stock-shrinkage volatilities and averages the historical correlations with factor-based correlations that include shrunk residual co-movement.

Suppose the historical correlation for a pair is 0.40 and the factor model gives 0.30. Stock shrinkage moves halfway toward zero, giving 0.20. The factor target moves halfway toward 0.30, giving 0.35.

<div class="matrix-calculation" role="group" aria-label="Two ways to shrink a historical correlation halfway toward a target">
  {% include worked-matrix.html matrix=example.correlation_shrinkage label="Correlation for the same pair" mark_column="Used" %}
</div>

At 0.35 the optimizer assigns more risk to shorting both stocks and more hedging value to going long one and short the other.

Written as a correlation estimate, both methods take the weighted average

$$
\widehat R=(1-\lambda)R_{\rm sample}+\lambda R_{\rm target}.
$$

Here $$R_{\rm sample}$$ is the historical correlation matrix and $$R_{\rm target}$$ is the identity for stock shrinkage or the factor correlation matrix for the factor target. I use $$\lambda=1/2$$ for both, so the target is the one thing that changes between them.

The four rules differ by more than one thing. Stock shrinkage and the factor target share their stock volatilities and differ only in the correlation target, so that’s the cleanest pair. Sector and style factors changes the whole covariance matrix. Volatility scaling changes the most: a longer volatility window, no correlations and no optimizer.

### The objective and constraints

At each rebalance the three joint optimizers maximize the portfolio’s sizing score after a turnover penalty. Each uses the same limits and prices portfolio risk with its own covariance estimate.

$$
\begin{aligned}
\max_w\quad & \mu^\top w - c\lVert w-w_{\rm prev}\rVert_1 \\
\text{subject to}\quad & A\,w^\top\Sigma w \le \sigma_{\rm target}^2 \\
& \lVert w\rVert_1 \le G_{\max},\quad |\mathbf{1}^\top w| \le N_{\max} \\
& |\beta^\top w| \le \beta_{\max} \\
& |w_i| \le w_{\max} \\
& |a_g^\top w| \le S_{\max} \\
& \lVert w_{g\cap\ell}\rVert_1 \le q_{\max}\lVert w_\ell\rVert_1 .
\end{aligned}
$$

Here $$w$$ gives the signed target weights and $$w_{\rm prev}$$ the weights held at rebalance. Eligible longs have nonnegative weights, eligible shorts have nonpositive weights, and other weights are zero. The term $$\mu^\top w$$ adds up each stock’s sizing score times its position. The penalty multiplies the sum of absolute weight changes, $$\lVert w-w_{\rm prev}\rVert_1$$, by $$c$$, the charge per unit of two-way turnover. Trading fees apply separately to fills.

The first constraint uses $$A=252$$ to annualize daily variance and caps it at $$\sigma_{\rm target}^2$$. The next limits cap gross exposure, net exposure and market beta using stock betas $$\beta$$. The last three apply to each stock $$i$$, each sector $$g$$ selected by $$a_g$$, and each sector’s share of gross exposure within the long or short sleeve $$\ell$$.

<table class="research-table constraint-settings" id="table-1">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Optimizer settings.</span></caption>
  <thead><tr><th scope="col">Parameter</th><th scope="col">Setting</th></tr></thead>
  <tbody>
    <tr><th scope="row">Sessions per year <var>A</var></th><td>252</td></tr>
    <tr><th scope="row">Annual forecast volatility <var>σ<sub>target</sub></var></th><td>7%</td></tr>
    <tr><th scope="row">Turnover penalty <var>c</var></th><td>2.5 bp per dollar traded</td></tr>
    <tr><th scope="row">Gross exposure, longs plus absolute shorts <var>G<sub>max</sub></var></th><td>200%</td></tr>
    <tr><th scope="row">Absolute net exposure <var>N<sub>max</sub></var></th><td>25%</td></tr>
    <tr><th scope="row">Absolute Russell 1000 beta <var>β<sub>max</sub></var></th><td>0.05</td></tr>
    <tr><th scope="row">Absolute target weight per stock <var>w<sub>max</sub></var></th><td>3.5%</td></tr>
    <tr><th scope="row">Absolute net exposure per sector <var>S<sub>max</sub></var></th><td>20%</td></tr>
    <tr><th scope="row">Share of either sleeve in one sector <var>q<sub>max</sub></var></th><td>30%</td></tr>
  </tbody>
</table>

These constraints address different risks. A 3% long with beta 1.4 and a 3% short with beta 0.8 add zero net exposure and 0.018 of market beta. The volatility constraint also captures how sector and style exposures combine.

The covariance estimate enters in one place, the volatility cap. The objective has no risk term of its own, so the optimizer takes as much score as the limits allow, and an estimate that prices the same positions as less risky lets the book grow. So the same volatility target can support different amounts of gross exposure.

I use the [staggered schedule]({% link _posts/2026-09-05-rebalancing-luck.md %}) here too. Each of the three sleeves rebalances every three weeks against $5 million. All four rules trade from filled holdings, with next-close execution and a 10% cap on participation in average daily dollar volume for ordinary fills. From 2011 I charge 5 bp on long trades and 7.5 bp on short trades, with higher rates earlier.

The portfolio comparisons use 5,773 common sessions from 26 January 1999 through 31 December 2021 and 1,103 from 3 January 2022 through 27 May 2026.

## Comparing the hedges on the same stocks

I start with the same stocks and overall score to see which covariance estimate builds a lower-volatility spread. I compare stock shrinkage with two versions of the factor model, using diagonal residuals or shrunk residual correlations.

I set this test up so that the level of the risk estimate can’t matter. Each estimate chooses weights to minimize variance $$w^\top\Sigma w$$, while the score $$w^\top s$$ stays at the equal-weight spread’s Ridge score. The long and short sides each use 50% of capital, and each position stays between one-quarter and three times its side’s equal weight. If I double every entry of $$\Sigma$$, the forecast variance doubles for every set of weights and the lowest-risk weights stay the same. So the test compares which stocks each model sees as good hedges for one another.

I repeat the comparison on matched draws of 75, 100 and 150 stocks. Every estimate gets the same draw, and I measure gross returns after the next close, so trading fees play no part. Figure 2 shows how much realized volatility changed when I used shrunk residual correlations for the same stock draw.

The point estimates favour the shrunk residual correlations at all three stock counts. In the later period, adding them to the factor model brought one-session annualized volatility from 3.69% to 3.53% in the 150-stock spreads.

<div id="figure-2" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/stock-draws" mobile="/assets/factor-risk-sizing/stock-draws_mobile" version="1" alt="32 stock selections at each decision. Point estimates of spread volatility favor shrunk residuals at all three stock counts. The left panel compares with stock shrinkage. The right compares with diagonal residuals." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Realized volatility of matched spreads.</span> The left panel compares with stock shrinkage, the right with diagonal residuals. Negative values favour shrunk residual correlations. The paired 95% intervals account for six comparisons per period.</p>

At the three-week holding period used in the backtest, shrinking residual correlations reduced annualized volatility by 0.13 points in the 150-stock spreads, with a simultaneous 95% interval of 0.04 to 0.21 points. Against stock shrinkage, all three stock counts had intervals that crossed zero at this horizon.

<table id="table-2" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Volatility saved by estimating residual correlations.</span> Percentage points relative to the same factor model with zero residual correlations, 2022–May 2026.</caption>
  <thead><tr><th>Total stocks</th><th>1 session</th><th>15 sessions</th></tr></thead>
  <tbody>
    <tr><th>75</th><td>0.12</td><td>0.08</td></tr>
    <tr><th>100</th><td>0.15</td><td>0.07</td></tr>
    <tr><th>150</th><td>0.16</td><td>0.13</td></tr>
  </tbody>
</table>

At the three-week horizon, the smaller spreads gave inconclusive results.

## The same holdings reveal a gap in risk forecasts

A model can find a good hedge and still misjudge its risk. I compare variance forecasts on identical holdings so both models face the same realized returns.

I score variance forecasts with QLIKE. With $$x=u/v$$, where $$u$$ is mean squared daily return and $$v$$ forecast daily variance, the loss is $$x-\log x-1$$. Halving the correct forecast costs about 0.31, while doubling it costs about 0.19, so larger forecast errors on the low side carry more weight.

The first check leaves the Ridge scores out. I assigned the longs and shorts at random and gave names equal weights on each side, so neither model had a hand in choosing the holdings. On these spreads the factor target’s raw forecasts had lower QLIKE than stock shrinkage at 75, 100 and 150 names in the later period, and all three paired intervals favored it.

Both estimates still ran high. At 150 names, stock shrinkage forecast 3.6% volatility and the factor target 3.4%, against 2.7% realized.

On a book the optimizer built, the errors looked different. Figure 3 takes the filled stock-shrinkage book, holds its stocks and weights fixed, and sets each model’s forecast beside realized volatility. Across 227 later holding periods, stock shrinkage forecast 7% and the factor target about 10%, against 9.6% realized gross risk, so stock shrinkage was well short on its own book.

I then rescaled each forecast using the mean ratio of realized to forecast variance over its last 52 completed periods, and both came out near 9.7%. After calibration, stock shrinkage had lower QLIKE on its own holdings. On the other two books, the paired intervals for the difference included zero.

<div id="figure-3" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/fixed-book" mobile="/assets/factor-risk-sizing/fixed-book_mobile" version="2" alt="On the same stock-shrinkage holdings, the two models forecast 7% and about 10% in the later period. Calibration brings both close to the 9.6% realized gross risk." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Risk forecasts on identical holdings.</span> Circles show the original forecasts and diamonds the calibrated ones. For the dashed line, I average squared daily gross returns within each holding period, average across periods, then annualize the square root.</p>

Calibration can help when a model consistently under- or overestimates risk on the holdings it will size, and a uniform adjustment leaves the correlations intact. The catch is that the direction of the error depended on the holdings: stock shrinkage forecast too much risk on the random spreads and too little on the optimized book. So the multiplier has to come from the holdings it will be applied to.

## The portfolio comparison after fees
{: #how-the-risk-estimate-changes-the-portfolio}

I now let each risk estimate choose its own positions and compare the books on fixed capital after trading fees. Now the holdings, the size of the book and the trading all move with the estimate, so a gap can’t be put down to hedging alone. If $R_t$ is daily P&L per dollar of capital, annual P&L is $25200\,\overline{R}$ points. The cumulative path is $P_t=100\sum_{s=1}^{t}R_s$ and drawdown is $P_t-\max_{0\le u\le t}P_u$. Table 3 averages the statistics of the three schedules, and Figure 4 shows the combined path with equal capital in each schedule.

<table id="table-3" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 3.</span> <span class="caption-title">Portfolio outcomes before and after fees.</span> Three-schedule means. Annual P&L and Sharpe are net above, gross below. Volatility and drawdown use net P&L. Turnover is two-way, in multiples of capital per year.</caption>
  <thead><tr><th>Sizing rule</th><th>P&amp;L (pts/yr)</th><th>Vol.</th><th>Sharpe</th><th>Drawdown (pts)</th><th>Turnover</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="6">January 1999 – December 2021</th></tr>
    <tr><th scope="row">Volatility scaling</th><td>7.19<span class="secondary-metric">9.24</span></td><td>8.08%</td><td>0.89<span class="secondary-metric">1.15</span></td><td>21.75</td><td>28.48×</td></tr>
    <tr><th scope="row">Stock shrinkage</th><td>10.62<span class="secondary-metric">12.53</span></td><td>8.73%</td><td>1.22<span class="secondary-metric">1.44</span></td><td>19.39</td><td>25.64×</td></tr>
    <tr><th scope="row">Sector and style factors</th><td>7.95<span class="secondary-metric">9.92</span></td><td>8.12%</td><td>0.98<span class="secondary-metric">1.22</span></td><td>20.65</td><td>26.27×</td></tr>
    <tr><th scope="row">Factor target</th><td>9.25<span class="secondary-metric">11.11</span></td><td>7.43%</td><td>1.24<span class="secondary-metric">1.50</span></td><td>16.82</td><td>25.05×</td></tr>
    <tr class="period-heading"><th colspan="6">January 2022 – May 2026</th></tr>
    <tr><th scope="row">Volatility scaling</th><td>7.25<span class="secondary-metric">8.65</span></td><td>10.16%</td><td>0.71<span class="secondary-metric">0.85</span></td><td>9.79</td><td>24.35×</td></tr>
    <tr><th scope="row">Stock shrinkage</th><td>7.64<span class="secondary-metric">8.78</span></td><td>9.65%</td><td>0.79<span class="secondary-metric">0.91</span></td><td>10.32</td><td>18.71×</td></tr>
    <tr><th scope="row">Sector and style factors</th><td>2.99<span class="secondary-metric">4.10</span></td><td>8.28%</td><td>0.36<span class="secondary-metric">0.50</span></td><td>10.83</td><td>18.04×</td></tr>
    <tr><th scope="row">Factor target</th><td>4.79<span class="secondary-metric">5.78</span></td><td>7.25%</td><td>0.66<span class="secondary-metric">0.80</span></td><td>7.80</td><td>16.46×</td></tr>
  </tbody>
</table>

<div id="figure-4" class="research-figure portfolio-path-figure responsive-figure">
  {% include blog-chart.html chart="performance" source="/assets/factor-risk-sizing/performance.json" base="/assets/factor-risk-sizing/performance" mobile="/assets/factor-risk-sizing/performance_mobile" version="5" label="Fixed-capital net P&L and drawdown for the Ridge portfolios over the selected dates." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Net cumulative P&amp;L and drawdown.</span> The upper panel accumulates the schedules’ mean daily net P&amp;L in points of capital. Each window starts at zero. Drawdown is the point loss from the peak within that window.</p>

The joint rules had the same volatility budget and still ran different amounts of risk. From January 2022 through May 2026, the factor target realized 7.25% volatility, close to the 7% budget, while stock shrinkage realized 9.65%.

That makes the returns hard to compare directly. Stock shrinkage earned more than the factor target after fees in both periods, but at higher volatility. It also held a bigger book, which gives me a way to test how much of the volatility gap came from sizing.

## Why the same risk budget produced different volatility

The same cap bought different amounts of exposure. In the later period gross exposure averaged 123% of capital for the factor target and 156% for stock shrinkage. Figure 5 shows the volatility the portfolios actually ran under their original sizing rules, measured each month over the preceding 252 sessions. Where a line is above the common 7% forecast budget, the book ran more risk than planned.

<div id="figure-5" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/realized-risk" mobile="/assets/factor-risk-sizing/realized-risk_mobile" version="2" alt="Trailing annualized volatility of the original sizing rules before the rolling calibration." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Realized volatility against the 7% forecast limit.</span> Monthly observations use 252 sessions of net returns, averaged across schedules.</p>

To isolate the effect of the forecast scale, I make the two models agree on a reference book while preserving the correlations each uses to choose its holdings. I use the stock-shrinkage positions held at each decision close as a reference, $$w_0$$. Let $$\Sigma_s$$ and $$\Sigma_f$$ be the stock-shrinkage and factor-target covariance estimates. To give the factor target the stock model’s risk level, I use

$$
\widetilde\Sigma_f =
\frac{w_0^\top\Sigma_s w_0}{w_0^\top\Sigma_f w_0}\,\Sigma_f.
$$

The fraction compares forecast variances. If the two forecasts are 7% and 10% volatility, multiplying the second covariance by $$7^2/10^2=0.49$$ brings its volatility forecast to 7%.

<div class="matrix-calculation" role="group" aria-label="Illustrative volatility forecasts before and after rescaling the factor target">
  {% include worked-matrix.html matrix=example.reference_risk_scale label="Forecast volatility on the same positions" mark_column="After (%)" %}
</div>

A common multiplier preserves every correlation and the relative volatilities of the stocks. I also do the reverse, putting stock shrinkage at the factor target’s level. Then each optimizer gets to choose its own holdings again.

The two forecasts agree on the reference book by construction. What can still differ is which positions look risky next to the others.

<table id="table-4" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 4.</span> <span class="caption-title">Portfolio outcomes at a common risk scale.</span> Each cell gives annual net P&amp;L in points and realized volatility in percent. Rows share the forecast scale named above their block.</caption>
  <thead><tr><th scope="col">Stock relationships</th><th scope="col">1999–2021</th><th scope="col">2022–26</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="3">Stock-shrinkage risk level</th></tr>
    <tr><th scope="row">Stock shrinkage</th><td>10.62 / 8.73%</td><td>7.64 / 9.65%</td></tr>
    <tr><th scope="row">Factor target</th><td>10.31 / 8.81%</td><td>6.34 / 9.69%</td></tr>
    <tr class="period-heading"><th colspan="3">Factor-target risk level</th></tr>
    <tr><th scope="row">Stock shrinkage</th><td>9.50 / 7.44%</td><td>6.00 / 7.28%</td></tr>
    <tr><th scope="row">Factor target</th><td>9.25 / 7.43%</td><td>4.79 / 7.25%</td></tr>
  </tbody>
</table>

Most of the volatility gap went with the scale. In the later period, moving to the factor target’s forecast scale reduced realized volatility by about 2.4 percentage points for both covariance models. With the scale held fixed, changing the stock relationships moved volatility by less than 0.04 points in either comparison, and the paired intervals for those changes included zero.

Returns are less settled. The factor target earned less at both scales in this sample, with considerable uncertainty around the return difference.

## Trading with a calibrated risk budget

Matching the two forecasts isolates scale. For portfolio sizing, I want the scale to reflect the risk the holdings tend to realize. Over the last 52 completed holding periods, let $$u_i$$ be mean squared daily return and $$v_i$$ forecast daily variance. The multiplier for the next decision is

$$
k=\frac{1}{52}\sum_{i=1}^{52}\frac{u_i}{v_i}.
$$

This minimizes the average QLIKE loss, $$\log(kv_i)+u_i/(kv_i)$$. If the average variance ratio is 1.2, I multiply the covariance matrix by 1.2 before choosing weights.

The multiplier assumes the recent ratio of realized to forecast variance carries over to the next period.

Adjusting at all did most of the work. Updating the adjustment added little. A fixed adjustment estimated through 2021 also brought the stock-shrinkage book close to the budget later, at 7.5% realized volatility, and the rolling adjustment brought it to 7.1%.

<table id="table-5" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 5.</span> <span class="caption-title">Portfolios after rolling risk calibration.</span> Annual P&amp;L and Sharpe are net above, gross below. Gross exposure counts both longs and shorts at market value per dollar of capital.</caption>
  <thead><tr><th>Sizing rule</th><th>P&amp;L (pts/yr)</th><th>Vol.</th><th>Sharpe</th><th>Gross exposure</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="5">January 1999 – December 2021</th></tr>
    <tr><th scope="row">Stock shrinkage</th><td>9.63<span class="secondary-metric">11.37</span></td><td>7.41%</td><td>1.30<span class="secondary-metric">1.54</span></td><td>1.64</td></tr>
    <tr><th scope="row">Sector and style factors</th><td>7.56<span class="secondary-metric">9.38</span></td><td>7.25%</td><td>1.04<span class="secondary-metric">1.29</span></td><td>1.44</td></tr>
    <tr><th scope="row">Factor target</th><td>9.18<span class="secondary-metric">10.99</span></td><td>7.11%</td><td>1.29<span class="secondary-metric">1.55</span></td><td>1.62</td></tr>
    <tr class="period-heading"><th colspan="5">January 2022 – May 2026</th></tr>
    <tr><th scope="row">Stock shrinkage</th><td>6.14<span class="secondary-metric">6.99</span></td><td>7.13%</td><td>0.86<span class="secondary-metric">0.98</span></td><td>1.19</td></tr>
    <tr><th scope="row">Sector and style factors</th><td>2.67<span class="secondary-metric">3.61</span></td><td>6.93%</td><td>0.39<span class="secondary-metric">0.52</span></td><td>0.96</td></tr>
    <tr><th scope="row">Factor target</th><td>4.66<span class="secondary-metric">5.61</span></td><td>7.00%</td><td>0.67<span class="secondary-metric">0.80</span></td><td>1.19</td></tr>
  </tbody>
</table>

With rolling calibration the two books ended up the same size in the later period. Stock shrinkage and the factor target both averaged $1.19 of gross exposure per dollar of capital and realized close to 7% volatility. Stock shrinkage still earned more in the later sample, but the paired interval for the net Sharpe difference included zero, and in the earlier period the two net Sharpes were hardly apart. The diagonal factor model had the lowest net Sharpe of the three in both periods and held the smallest book.

## What changes when the risk model changes

Adding shrunk residual correlations to the factor model lowered volatility in the 150-stock matched spreads. Against stock shrinkage, the three-week intervals included zero. Once the optimizer could choose its holdings, the level of the variance forecast explained most of the volatility gap. Calibration brought the books to similar total risk, with different bets underneath. I take a closer look at the covariance estimate in [Part 2]({% link _posts/2026-11-20-residual-risk.md %}), where I test which relationships left over after the factor fit persist into the next year.

## References

- Paleologo, Giuseppe A. (2021). [*Advanced Portfolio Management: A Quant’s Guide for Fundamental Investors*](https://www.wiley.com/en-us/advanced-portfolio-management-a-quant%27s-guide-for-fundamental-investors-p-9781119789802). Wiley, §6.3.
- Paleologo, Giuseppe A. [“Linear Models of Asset Returns”](https://www.dropbox.com/scl/fi/1nqzz8zfikjace6g5fa5j/FINC_B8420_3_simple.pdf?rlkey=pj6boer325ci9e3bys5rt5vdz&dl=0). Columbia Quantitative Investing, Lecture 3.
- Pedersen, Lasse Heje, Abhilash Babu, and Ari Levine (2021). “[Enhanced Portfolio Optimization](https://www.aqr.com/Insights/Research/White-Papers/Enhanced-Portfolio-Optimization).” *Financial Analysts Journal*.
- Zhang, Ray (2023). “[Modeling Equities Returns: The Linear Case](https://www.hudsonrivertrading.com/hrtbeat/modeling-equities-returns/).” *The HRT Beat*, Hudson River Trading.
