---
layout: post
interactive_charts: true
toc: false
title: "Factor Risk Models, Part 1: An Introduction"
description: "How factor exposures become portfolio risk, and what changes in hedges and position sizing when the Ridge forecasts stay fixed."
date: 2026-11-20
last_modified_at: 2026-11-28
categories: ["Portfolio construction"]
article_label: Factor risk · Part 1 of 2
series_id: factor-risk
series_order: 1
permalink: /quants/factor-risk-sizing.html
---

Every day we get a new return for each stock. Some days almost everything moves with the market. Other days the shared move is more specific. Oil stocks rally together, or recent winners all give back some of their gains. Could we describe a whole day of stock returns with just a few numbers?

A linear factor model gives that a try. Take the day’s market, sector and style moves and add up the parts each stock is exposed to. The difference between that sum and the stock’s actual return is the residual. With three stocks and two factors, we can do the whole fit by hand. Then we can put on a long and a short and see which moves cancel and which ones still matter.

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

That gives a momentum return of −2 percentage points per unit of exposure. The fitted return for A is $$-3\%+1(-2\%)=-5\%$$. It actually fell 4.5%, so its residual is +0.5 percentage points. B’s fitted return is −1% and its residual is also +0.5 points. C’s fitted return is −3% and its residual is −1 point.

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
  <figcaption class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Three stock returns, one day.</span> The first two columns show what each stock picks up from the factors. Add its residual and you get back the return you observed.</figcaption>
</figure>

I run that regression across stocks each day to build a time series for each factor and each stock residual. In the Russell 1000 fit I weight the squared residuals by the square root of prior market cap. I give all stocks a market exposure of one and constrain the sector returns to have a weighted mean of zero. That pins down the split between market and sectors. Without the constraint, I could add a constant to every sector return and subtract it from the market return and get the same fitted stock returns.

### A long and a short can cancel one exposure

Put 50% of capital long A and 50% short B. The market exposure cancels, $$0.5(1)-0.5(1)=0$$. Momentum adds up, $$0.5(1)-0.5(-1)=1$$. Shorting a recent loser adds to the momentum exposure of buying a recent winner. With weights $$w=(0.5,-0.5,0)^\top$$ and portfolio exposures $$b=B^\top w$$, the spread return is

$$
w^\top r_t = b^\top f_t + w^\top\epsilon_t.
$$

On the day above, the factors contribute $$0(-3\%)+1(-2\%)=-2\%$$. The weighted residuals sum to $$0.5(0.5\%)-0.5(0.5\%)=0$$. You get the same −2% directly from the two stock returns. In this particular fit the residuals of A and B coincide because they have opposite momentum exposures and C has zero. Across a larger universe, the two residuals can differ and the spread can move even when momentum is flat.

### A history of daily moves gives a risk estimate

That −2% tells us what happened on one day. Suppose we keep today’s exposures and want to know how much the spread might move tomorrow. We can fit the stock returns every day and use the resulting history to estimate how much the factors vary together.

Call the covariance matrix of factor returns $$F$$ and that of stock residuals $$\Omega$$. The market and momentum variances sit on the diagonal of $$F$$. The off-diagonal entry captures whether those two factors tend to move together. A spread with exposure to both can pick up that co-movement even if the volatility of each factor stays the same.

Taking the variance of $$b^\top f_t+w^\top\epsilon_t$$ gives the variance of each term plus twice their covariance. The model assumes factor returns are uncorrelated with stock residuals, so that last term is zero. The variance of the factor return uses the portfolio’s factor exposures $$b$$ as weights. The variance of the residual return uses the stock positions $$w$$. If $$\Sigma$$ denotes the covariance matrix of stock returns, we can write the portfolio variance either directly from the stocks or as those two pieces.

$$
w^\top\Sigma w = b^\top F b + w^\top\Omega w.
$$

Give the market a daily volatility of 2% and momentum a daily volatility of 1%. Their variances are 4 and 1 in squared percentage points. The portfolio’s market exposure is zero, so its factor variance is $$b^\top F b=0^2(4)+1^2(1)=1$$. A portfolio exposed to both factors would also pick up twice their covariance times the product of the two exposures. I set the market–momentum covariance to zero in this example so we can work through the stock covariance matrix by hand.

For the residual calculation, think of A, B and C as three stocks in a larger fit, with residual volatilities of 2%, 2% and 1%. Assume the stock residuals are uncorrelated with one another, so $$\Omega$$ is diagonal. Each position contributes its squared weight times its residual variance. For A and B that’s $$0.5^2(2^2)+(-0.5)^2(2^2)=2$$ in total. C contributes zero at zero weight. Add the factor variance of 1 to the residual variance of 2, then take the square root. The spread’s daily volatility is $$\sqrt{3}\approx1.73\%$$.

### The factors imply a covariance for each stock pair

So far we’ve gone from two factor exposures to the variance of a spread. We can also ask what the model says about any two stocks. Take A and B. The market contributes $$1\times4\times1=4$$ to their covariance. Momentum contributes $$1\times1\times(-1)=-1$$. The two stocks tend to move together because the shared market move outweighs the opposing momentum move. Their covariance from the factors is $$4-1=3$$.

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

We now have $$BFB^\top$$, the covariance of the fitted stock returns. To get the covariance of the observed stock returns, $$\Sigma$$, add the matrix of residual covariances $$\Omega$$. The factor and residual returns are assumed to be uncorrelated, just as in the spread calculation.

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

There are 499,500 distinct pairs in a universe of 1,000 stocks. With diagonal residuals, the model estimates their co-movement through the much smaller factor covariance matrix. That simplification matters when the factors leave a shared move behind. If the model leaves some momentum effects in the residuals, a diagonal $$\Omega$$ omits the covariance they create between stocks. [Part 2]({% link _posts/2026-11-20-residual-risk.md %}) asks whether estimating some of that residual co-movement improves the hedge.
{: #the-average-residual-hides-groups}

### The factors in this study

The market intercept and sector indicators capture broad moves. The seven styles describe how stocks within and across sectors can still move together.

- Momentum and short-term return describe price behavior over different horizons. Momentum blends 12–1 return with a moving-average trend measure. Short-term return measures the last month.
- Beta and residual volatility separate sensitivity to the Russell 1000 from the volatility left after fitting that index alone. Residual volatility is a stock characteristic here. The specific variance in $$\Omega$$ comes from the full factor fit.
- Size, liquidity and short interest capture differences in market capitalization, trading volume relative to capitalization, and the share of stock sold short. They describe different ways stocks can react together when investors trade or unwind positions.

A characteristic can help explain co-movement even when the return forecast omits it.

## What goes into a position

So far I’ve held the weights fixed and estimated their risk. To choose new weights, I also need a score for each stock and limits on how much the portfolio can hold and trade.

The [Ridge model]({% link _posts/2025-02-09-combining-predictors.md %}#from-predictions-to-portfolios) predicts the stock’s rank within its sector on forward return per unit of risk. I turn each Ridge score $$s_i$$ into a sizing input $$\mu_i=s_i\widehat\sigma_i$$, using the stock’s trailing 21-session daily volatility $$\widehat\sigma_i$$. This is a return-like score for sizing. All three joint rules use the same scores, so the comparison varies how they estimate risk.

At rebalance, new longs come from the top 75 scores in the Russell 1000 universe and new shorts from the bottom 75. Existing positions can stay eligible beyond the entry cutoff, so a small rank change needn’t trigger a round trip.

To see what modeling co-movement adds, I compare a stock-by-stock sizing rule with three joint rules that use different covariance estimates.

- Volatility scaling starts with equal weights on each side and multiplies each by 20% divided by its trailing 60-session annualized volatility, with a 5% volatility floor. A 40%-volatility stock starts at half its equal weight. Each sleeve is capped at one dollar per dollar of capital.
- Stock shrinkage halves pairwise correlations estimated over 756 sessions. Stock volatilities use 21 sessions and the reference backtest’s fixed risk adjustment.
- Sector and style factors use $$\Sigma=BFB^\top+\Omega$$ with a diagonal $$\Omega$$.
- Factor target keeps the stock-shrinkage volatilities and averages the historical correlations with factor-based correlations that include shrunk residual co-movement.

Imagine the historical correlation for a pair is 0.40. How much of it should I count on? Both shrinkage rules move it halfway toward a target. Stock shrinkage aims at zero. The factor target aims at the correlation implied by the factor model, say 0.30 for this pair.

<div class="matrix-calculation" role="group" aria-label="Two ways to shrink a historical correlation halfway toward a target">
  {% include worked-matrix.html matrix=example.correlation_shrinkage label="Correlation for the same pair" mark_column="Used" %}
</div>

If I’m short both stocks, the higher correlation of 0.35 gives more weight to the risk that both rally together. If I’m long one and short the other, it gives the pair more credit as a hedge. It’s the same correlation. The sign of the positions changes what it does to variance.

Written as a correlation estimate, both methods take the weighted average

$$
\widehat R=(1-\lambda)R_{\rm sample}+\lambda R_{\rm target}.
$$

Here $$R_{\rm sample}$$ is the matrix of historical stock correlations and $$R_{\rm target}$$ is the matrix I shrink toward. For stock shrinkage the target is the identity matrix, with zeros for correlations between different stocks and ones on the diagonal. For factor-target shrinkage it is the factor model’s correlation matrix. I use $$\lambda=1/2$$ in both cases, so each estimated correlation sits halfway between the historical value and its target.

### The objective and constraints

At each rebalance the three joint optimizers maximize the portfolio’s sizing score after a turnover penalty. Each uses the same limits and prices portfolio risk with its own covariance estimate.

$$
\begin{aligned}
\max_w\quad & \mu^\top w - c\lVert w-w_{\rm prev}\rVert_1 \\
\text{subject to}\quad & A\,w^\top\Sigma w \le \sigma_{\rm target}^2 \\
& \lVert w\rVert_1 \le G_{\max},\quad |\mathbf{1}^\top w| \le N_{\max} \\
& |\beta^\top w| \le \beta_{\max} \\
& |w_i| \le w_{\max} \quad \text{for each stock }i \\
& |a_g^\top w| \le S_{\max} \quad \text{for each sector }g \\
& \lVert w_{g\cap\ell}\rVert_1 \le q_{\max}\lVert w_\ell\rVert_1
  \quad \text{for each sector }g\text{ and sleeve }\ell.
\end{aligned}
$$

Here $$w$$ gives the signed target weights and $$w_{\rm prev}$$ the weights held at rebalance. Eligible longs have nonnegative weights, eligible shorts have nonpositive weights, and other weights are zero. The term $$\mu^\top w$$ adds up each stock’s sizing score times its position. The penalty multiplies the sum of absolute weight changes, $$\lVert w-w_{\rm prev}\rVert_1$$, by $$c$$, the charge per unit of two-way turnover. Trading fees apply separately to fills.

The covariance estimate enters through the first constraint, which uses $$A=252$$ to annualize daily variance and caps it at $$\sigma_{\rm target}^2$$. The other limits apply to gross exposure, net exposure, market beta, single stocks and sectors. Here $$\beta$$ holds the stock betas, $$a_g$$ selects sector $$g$$, and $$w_{g\cap\ell}$$ holds the positions in that sector and the long or short sleeve $$\ell$$.

<table class="research-table constraint-settings" id="table-1">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Optimizer settings.</span></caption>
  <thead><tr><th scope="col">Parameter</th><th scope="col">Setting</th></tr></thead>
  <tbody>
    <tr><th scope="row">Sessions per year <var>A</var></th><td>252</td></tr>
    <tr><th scope="row">Annual forecast volatility <var>σ<sub>target</sub></var></th><td>7%</td></tr>
    <tr><th scope="row">Gross exposure, longs plus absolute shorts <var>G<sub>max</sub></var></th><td>200%</td></tr>
    <tr><th scope="row">Absolute net exposure <var>N<sub>max</sub></var></th><td>25%</td></tr>
    <tr><th scope="row">Absolute Russell 1000 beta <var>β<sub>max</sub></var></th><td>0.05</td></tr>
    <tr><th scope="row">Absolute target weight per stock <var>w<sub>max</sub></var></th><td>3.5%</td></tr>
    <tr><th scope="row">Absolute net exposure per sector <var>S<sub>max</sub></var></th><td>20%</td></tr>
    <tr><th scope="row">Share of either sleeve in one sector <var>q<sub>max</sub></var></th><td>30%</td></tr>
  </tbody>
</table>

These constraints address different risks. A 3% long with beta 1.4 and a 3% short with beta 0.8 add zero net exposure and 0.018 of market beta. The volatility constraint also captures how sector and style exposures combine. If two estimates price the same positions differently, the same volatility target can support different amounts of gross exposure.

For the replay, I stagger the starting week across three schedules to see how sensitive the results are to when the book trades. Each rebalances every three weeks against $5 million. All four rules trade from filled holdings, with next-close execution and a 10% cap on participation in average daily dollar volume for ordinary fills. From 2011 I charge 5 bp on long trades and 7.5 bp on short trades, with higher rates earlier.

The portfolio comparisons use 5,773 common sessions from 26 January 1999 through 31 December 2021 and 1,103 from 3 January 2022 through 27 May 2026. The later period includes history I had already seen in related research.

## Comparing the hedges on the same stocks

Start with the same stocks on each side and the same overall score. Can one covariance estimate put those stocks together in a way that gives a quieter spread? I compare stock shrinkage with two versions of the factor model, one with diagonal residuals and one with shrunk residual correlations.

Each estimate chooses weights to minimize variance $$w^\top\Sigma w$$. The score $$w^\top s$$ stays at the equal-weight spread’s Ridge score. The long and short sides each use 50% of capital, and each position stays between one-quarter and three times its side’s equal weight. If I double every entry of $$\Sigma$$, the forecast variance doubles for every set of weights. The lowest-risk weights stay the same. What matters here is which stocks the model sees as good hedges for one another.

I drew 32 groups per weekly decision at 75, 100 and 150 stocks in total and measured gross returns for the session after the next close. The stock draws vary the names on the same dates. Later 150-stock spreads fell from 3.69% to 3.53% annualized volatility when I added shrunk residual correlations to the factor model.

<div id="figure-2" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/stock-draws" mobile="/assets/factor-risk-sizing/stock-draws_mobile" version="1" alt="32 stock selections at each decision. Point estimates of spread volatility favor shrunk residuals at all three stock counts. The left panel compares with stock shrinkage. The right compares with diagonal residuals." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Realized volatility of matched spreads.</span> Negative values favour shrunk residual correlations. The paired 95% intervals account for six comparisons per period.</p>

I also compared one session with the three-week holding period used in the portfolio replay. For the same eight stock paths and 227 later starting dates, the test assumes full fills where the next close has a quote and leaves other allocations in cash. The returns are gross. At 150 stocks, adding shrunk residuals reduced annualized 15-session volatility from 3.35% to 3.22%, a 0.13-point reduction with a simultaneous 95% interval of 0.04 to 0.21 points. Against stock shrinkage the estimate also favored shrunk residuals, but all three stock counts had intervals that crossed zero at 15 sessions.

<table id="table-2" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Volatility saved by estimating residual correlations.</span> Percentage points relative to the same factor model with zero residual correlations, 2022–May 2026.</caption>
  <thead><tr><th>Total stocks</th><th>1 session</th><th>15 sessions</th></tr></thead>
  <tbody>
    <tr><th>75</th><td>0.12</td><td>0.08</td></tr>
    <tr><th>100</th><td>0.15</td><td>0.07</td></tr>
    <tr><th>150</th><td>0.16</td><td>0.13</td></tr>
  </tbody>
</table>

At three weeks the smaller spreads gave inconclusive results. The draws vary the stocks and share the same market dates.

## The same holdings reveal a gap in risk forecasts

A model can find a good hedge and still think it’s safer than it is. To check that, give both models the same positions. The forecasts can differ. The realized returns they’re trying to explain are the same.

I use QLIKE to score risk forecasts. Let $$x=u/v$$, where $$u$$ is the mean squared daily return and $$v$$ is the forecast daily variance. The loss $$x-\log x-1$$ is zero when the forecast matches. Forecast half the realized variance and you get a loss of about 0.31. Forecast twice the realized variance and you get about 0.19. Underestimating risk costs more for the same multiplicative error. On identical holdings, $$\log v+u/v$$ gives the same paired comparison.

For a check without Ridge scores, I assigned the longs and shorts at random and gave names equal weights on each side. On these identical holdings, the factor target’s raw forecasts had lower QLIKE than stock shrinkage at 75, 100 and 150 names in the later period. All three paired intervals favored it. At 150 names, stock shrinkage forecast 3.6% volatility and the factor target 3.4%, against 2.7% realized. Both estimates ran high.

On the filled stock-shrinkage book, the same models forecast 7% and about 10% across 227 later holding periods, against 9.6% realized gross risk. I rescaled each forecast using the mean ratio of realized to forecast variance over its last 52 completed periods. Both forecasts then came out near 9.7%. After calibration, stock shrinkage had lower QLIKE on its own holdings. On the other two books, the paired intervals for the difference included zero.

Calibration can help when a model consistently under- or overestimates risk on the holdings it will size. A uniform adjustment leaves the correlations intact. Here the direction of the error depended on the holdings. Stock shrinkage forecast too much risk on the random spreads and too little on the optimized book.

<div id="figure-3" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/fixed-book" mobile="/assets/factor-risk-sizing/fixed-book_mobile" version="2" alt="On the same stock-shrinkage holdings, the two models forecast 7% and about 10% in the later period. Calibration brings both close to the 9.6% realized gross risk." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Risk forecasts on identical holdings.</span> Circles show the original forecasts and diamonds the calibrated ones. For the dashed line, I average squared daily gross returns within each holding period, average across periods, then annualize the square root.</p>

## The portfolio comparison after fees
{: #how-the-risk-estimate-changes-the-portfolio}

I now let each risk estimate choose its own positions and compare the portfolios after trading fees. I calculate Table 3’s drawdown for each schedule before averaging. Figure 4 follows the portfolio that combines their daily returns.

<table id="table-3" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 3.</span> <span class="caption-title">Portfolio outcomes before and after fees.</span> Three-schedule means. Returns are compounded and annualized. Return and Sharpe are net above, gross below. Volatility and drawdown use net returns. Turnover is two-way, in multiples of capital per year.</caption>
  <thead><tr><th>Sizing rule</th><th>Return</th><th>Vol.</th><th>Sharpe</th><th>Drawdown</th><th>Turnover</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="6">January 1999 – December 2021</th></tr>
    <tr><th scope="row">Volatility scaling</th><td>7.11%<span class="secondary-metric">9.33%</span></td><td>8.08%</td><td>0.89<span class="secondary-metric">1.15</span></td><td>20.06%</td><td>28.48×</td></tr>
    <tr><th scope="row">Stock shrinkage</th><td>10.78%<span class="secondary-metric">12.92%</span></td><td>8.73%</td><td>1.22<span class="secondary-metric">1.44</span></td><td>18.34%</td><td>25.64×</td></tr>
    <tr><th scope="row">Sector and style factors</th><td>7.93%<span class="secondary-metric">10.07%</span></td><td>8.12%</td><td>0.98<span class="secondary-metric">1.22</span></td><td>19.30%</td><td>26.27×</td></tr>
    <tr><th scope="row">Factor target</th><td>9.39%<span class="secondary-metric">11.44%</span></td><td>7.43%</td><td>1.24<span class="secondary-metric">1.50</span></td><td>15.80%</td><td>25.05×</td></tr>
    <tr class="period-heading"><th colspan="6">January 2022 – May 2026</th></tr>
    <tr><th scope="row">Volatility scaling</th><td>6.96%<span class="secondary-metric">8.47%</span></td><td>10.16%</td><td>0.71<span class="secondary-metric">0.85</span></td><td>9.41%</td><td>24.35×</td></tr>
    <tr><th scope="row">Stock shrinkage</th><td>7.45%<span class="secondary-metric">8.68%</span></td><td>9.65%</td><td>0.79<span class="secondary-metric">0.91</span></td><td>9.88%</td><td>18.71×</td></tr>
    <tr><th scope="row">Sector and style factors</th><td>2.70%<span class="secondary-metric">3.85%</span></td><td>8.28%</td><td>0.36<span class="secondary-metric">0.50</span></td><td>10.44%</td><td>18.04×</td></tr>
    <tr><th scope="row">Factor target</th><td>4.64%<span class="secondary-metric">5.69%</span></td><td>7.25%</td><td>0.66<span class="secondary-metric">0.80</span></td><td>7.55%</td><td>16.46×</td></tr>
  </tbody>
</table>

<div id="figure-4" class="research-figure portfolio-path-figure responsive-figure">
  {% include blog-chart.html chart="performance" source="/assets/factor-risk-sizing/performance.json" initial_wealth=1 base="/assets/factor-risk-sizing/performance" mobile="/assets/factor-risk-sizing/performance_mobile" version="4" label="Growth of one dollar after fees and drawdown for the three Ridge portfolios. Choose the full history, development period, later period or custom dates." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Growth and drawdown after fees.</span> Each window starts at $1 and compounds the mean daily return across three schedules. Drawdown is measured from the peak within that window.</p>

From January 2022 through May 2026, the factor target realized 7.25% volatility, close to the 7% budget. Stock shrinkage realized 9.65% and earned more after fees. How much of that difference came from holding a bigger book?

## Why the same risk budget produced different volatility

Take one set of weights. One model calls it a 7%-volatility portfolio. The other calls it a 10%-volatility portfolio. With the second model I could multiply every weight by 0.7 to get back to 7%, because volatility scales in proportion to position size. An optimizer has another option. It can change which longs and shorts it pairs up. I wanted to see how much of the gap came from sizing the whole book bigger or smaller.

In the later period, gross exposure averaged 123% of capital for the factor target and 156% for stock shrinkage.

<div id="figure-5" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/realized-risk" mobile="/assets/factor-risk-sizing/realized-risk_mobile" version="2" alt="Trailing annualized volatility of the original sizing rules before the rolling calibration." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Realized volatility against the 7% forecast limit.</span> Monthly observations use 252 sessions of net returns, averaged across schedules.</p>

I use the stock-shrinkage positions held at each decision close as a reference, $$w_0$$. Let $$\Sigma_s$$ and $$\Sigma_f$$ be the stock-shrinkage and factor-target covariance estimates. To give the factor target the stock model’s risk level, I use

$$
\widetilde\Sigma_f =
\frac{w_0^\top\Sigma_s w_0}{w_0^\top\Sigma_f w_0}\,\Sigma_f.
$$

The fraction compares the two forecasts of **variance** on the reference holdings. With forecasts of 7% and 10% volatility, that means $$7^2/10^2=0.49$$. Here’s what changes for those same weights.

<div class="matrix-calculation" role="group" aria-label="Illustrative volatility forecasts before and after rescaling the factor target">
  {% include worked-matrix.html matrix=example.reference_risk_scale label="Forecast volatility on the same positions" mark_column="After (%)" %}
</div>

A common multiplier preserves every correlation and the relative volatilities of the stocks. I also do the reverse, putting stock shrinkage at the factor target’s level. Then each optimizer gets to choose its own holdings again.

<table id="table-4" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 4.</span> <span class="caption-title">Portfolio outcomes at a common risk scale.</span> Each cell gives annualized net compound return and realized volatility. Rows share the forecast scale named above their block.</caption>
  <thead><tr><th scope="col">Stock relationships</th><th scope="col">1999–2021</th><th scope="col">2022–26</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="3">Stock-shrinkage risk level</th></tr>
    <tr><th scope="row">Stock shrinkage</th><td>10.78% / 8.73%</td><td>7.45% / 9.65%</td></tr>
    <tr><th scope="row">Factor target</th><td>10.42% / 8.81%</td><td>6.06% / 9.69%</td></tr>
    <tr class="period-heading"><th colspan="3">Factor-target risk level</th></tr>
    <tr><th scope="row">Stock shrinkage</th><td>9.66% / 7.44%</td><td>5.91% / 7.28%</td></tr>
    <tr><th scope="row">Factor target</th><td>9.39% / 7.43%</td><td>4.64% / 7.25%</td></tr>
  </tbody>
</table>

In the later period, moving to the factor target’s forecast scale reduced realized volatility by about 2.4 percentage points for both covariance models. With the scale held fixed, changing the stock relationships moved volatility by less than 0.04 points in either comparison. The paired intervals for those changes included zero. The factor target earned less at both scales in this sample, with considerable uncertainty around the return difference.

## Trading with a calibrated risk budget

Matching two forecasts tells us what happens when they agree on the reference holdings. To size to a volatility target, I also want the forecast to agree with the risk those holdings tend to realize. For each of the last 52 completed holding periods, I divide the mean squared daily return $$u$$ by the forecast daily variance $$v$$. I take the average ratio as the multiplier $$k$$ for the next decision. An average ratio of 1.2 means I multiply the covariance estimate by 1.2 before choosing weights.

That choice minimizes mean QLIKE on the 52 completed periods. After replacing $$v$$ by $$kv$$, the terms involving $$k$$ are $$\log k+\overline{u/v}/k$$, minimized at $$k=\overline{u/v}$$.

A fixed adjustment estimated through 2021 also brought the stock-shrinkage book close to the budget later, at 7.5% realized volatility. The rolling adjustment brought it to 7.1%. Both replays point to the importance of the risk level, with less evidence for the value of updating the adjustment.

<table id="table-5" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 5.</span> <span class="caption-title">Portfolios after rolling risk calibration.</span> Return and Sharpe are net above, gross below. Gross exposure counts both longs and shorts at market value per dollar of capital.</caption>
  <thead><tr><th>Sizing rule</th><th>Return</th><th>Vol.</th><th>Sharpe</th><th>Gross exposure</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="5">January 1999 – December 2021</th></tr>
    <tr><th scope="row">Stock shrinkage</th><td>9.80%<span class="secondary-metric">11.74%</span></td><td>7.41%</td><td>1.30<span class="secondary-metric">1.54</span></td><td>1.64</td></tr>
    <tr><th scope="row">Sector and style factors</th><td>7.57%<span class="secondary-metric">9.55%</span></td><td>7.25%</td><td>1.04<span class="secondary-metric">1.29</span></td><td>1.44</td></tr>
    <tr><th scope="row">Factor target</th><td>9.34%<span class="secondary-metric">11.33%</span></td><td>7.11%</td><td>1.29<span class="secondary-metric">1.55</span></td><td>1.62</td></tr>
    <tr class="period-heading"><th colspan="5">January 2022 – May 2026</th></tr>
    <tr><th scope="row">Stock shrinkage</th><td>6.07%<span class="secondary-metric">6.97%</span></td><td>7.13%</td><td>0.86<span class="secondary-metric">0.98</span></td><td>1.19</td></tr>
    <tr><th scope="row">Sector and style factors</th><td>2.48%<span class="secondary-metric">3.44%</span></td><td>6.93%</td><td>0.39<span class="secondary-metric">0.52</span></td><td>0.96</td></tr>
    <tr><th scope="row">Factor target</th><td>4.52%<span class="secondary-metric">5.53%</span></td><td>7.00%</td><td>0.67<span class="secondary-metric">0.80</span></td><td>1.19</td></tr>
  </tbody>
</table>

With rolling calibration, stock shrinkage and the factor target both averaged $1.19 of gross exposure per dollar of capital and realized close to 7% volatility. Stock shrinkage still earned more in the later sample. The paired interval for the net Sharpe difference included zero.

The two books took different risks at that size. Using the same factor model on both portfolios’ opening holdings, a 1% rise in momentum at their average exposures would add 0.88% to stock shrinkage and 0.60% to the factor target. A 1% fall would reverse those contributions. Multiplying each day’s exposure by that day’s momentum return gives stock shrinkage a 1.65-point annual advantage from momentum, including 0.97 points from its shorts. Other contributions partly offset that gain. The overall gap before fees was 1.37 points a year on the same additive basis.

Similar overall volatility can come with different market exposure. The estimated beta limit applies at rebalance. Realized beta measures how the filled book moved with the Russell 1000. When measured over the same window, beta equals correlation with the index times the ratio of portfolio to index volatility, $$\beta_{p,m}=\rho_{p,m}\sigma_p/\sigma_m$$. At the same market correlation, a more volatile book has a larger beta in magnitude.

<div id="figure-6" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/market-exposure" mobile="/assets/factor-risk-sizing/market-exposure_mobile" version="3" alt="Rolling 63-session market beta and 252-session correlation with the Russell 1000 across the full backtest for the three calibrated portfolios." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 6.</span> <span class="caption-title">Market beta and correlation.</span> Monthly observations use 63 sessions for beta and 252 for correlation against the Russell 1000. Both average the three schedules’ net-return estimates.</p>

To understand what market exposure misses, I looked at the deepest drawdown of an equal mix of the calibrated stock-shrinkage and factor-target books. In that early-2023 window, each book lost about 8% while the Russell 1000 rose 11%. The losses came from the short side as its stocks rose.

## A wider candidate list changes both holdings and turnover

I used 75 entry candidates per side in the experiments above. I widened the list to 100 and 150 per side to see how much the results depend on that choice. A wider list gives the optimizer more potential hedges, including stocks with weaker forecasts. I kept the reference retention rule, which lets the joint optimizers keep holdings in the top or bottom 175 ranks. With that rule fixed, going from 75 to 150 leaves only 25 ranks of room at the entry boundary, down from 100.

At 150 per side, stock shrinkage held about 176 stocks and the factor target 123 in the later period. Net Sharpe fell for all three joint optimizers as the entry list widened. Stock shrinkage and the factor target also had lower gross Sharpe at 150 than at 75, so trading fees explain only part of the decline.

<table id="table-6" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 6.</span> <span class="caption-title">Portfolio outcomes by entry breadth.</span> Each column sets the candidate count per side. Annualized net return appears above net Sharpe, averaged across three schedules.</caption>
  <thead><tr><th>Sizing rule</th><th>75 per side</th><th>100 per side</th><th>150 per side</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="4">1999–2021</th></tr>
    <tr><th scope="row">Volatility scaling</th><td>7.11%<span class="secondary-metric">0.89</span></td><td>6.43%<span class="secondary-metric">0.85</span></td><td>5.75%<span class="secondary-metric">0.84</span></td></tr>
    <tr><th scope="row">Stock shrinkage</th><td>10.78%<span class="secondary-metric">1.22</span></td><td>10.35%<span class="secondary-metric">1.17</span></td><td>10.38%<span class="secondary-metric">1.17</span></td></tr>
    <tr><th scope="row">Sector and style factors</th><td>7.93%<span class="secondary-metric">0.98</span></td><td>7.69%<span class="secondary-metric">0.94</span></td><td>8.12%<span class="secondary-metric">0.97</span></td></tr>
    <tr><th scope="row">Factor target</th><td>9.39%<span class="secondary-metric">1.24</span></td><td>8.99%<span class="secondary-metric">1.19</span></td><td>9.30%<span class="secondary-metric">1.22</span></td></tr>
    <tr class="period-heading"><th colspan="4">2022–May 2026</th></tr>
    <tr><th scope="row">Volatility scaling</th><td>6.96%<span class="secondary-metric">0.71</span></td><td>6.76%<span class="secondary-metric">0.72</span></td><td>5.51%<span class="secondary-metric">0.65</span></td></tr>
    <tr><th scope="row">Stock shrinkage</th><td>7.45%<span class="secondary-metric">0.79</span></td><td>7.18%<span class="secondary-metric">0.76</span></td><td>6.67%<span class="secondary-metric">0.71</span></td></tr>
    <tr><th scope="row">Sector and style factors</th><td>2.70%<span class="secondary-metric">0.36</span></td><td>2.39%<span class="secondary-metric">0.32</span></td><td>2.12%<span class="secondary-metric">0.29</span></td></tr>
    <tr><th scope="row">Factor target</th><td>4.64%<span class="secondary-metric">0.66</span></td><td>4.46%<span class="secondary-metric">0.63</span></td><td>3.73%<span class="secondary-metric">0.53</span></td></tr>
  </tbody>
</table>

To isolate the retention rule, I kept entry at 150 and let positions remain eligible through rank 250. Later annual turnover fell from roughly 25× capital to 21× for stock shrinkage and 22× for the factor target. Net Sharpe rose from 0.71 to 0.79 and from 0.53 to 0.60, respectively. The paired Sharpe intervals for both changes included zero with 21-session blocks. The clearest effect of the wider retention band was less trading.

## How much of the risk came from momentum?

From January 2022 to May 2026, momentum accounted for 39.3% of the calibrated stock-shrinkage portfolio’s realized variance. It also earned 4.23 percentage points of gross return per year. Residual volatility accounted for another 11.9% of variance and lost 1.66 points a year. Seeing what each exposure earned changes how I read the concentration.

I kept the Ridge forecasts and stock-correlation shrinkage and added a soft budget for each of the seven styles. At each rebalance I multiplied the portfolio’s signed exposure to a style by its estimated annual volatility. For a portfolio with a 7% volatility budget, a 20% allocation of its variance budget gives one style a standalone volatility allowance of 7% × √0.20 = 3.13%. Above the allowance, a one-percentage-point excess costs 2.5 basis points in the optimizer’s objective. A two-point excess costs 10. The optimizer can still hold the position when the forecast justifies the charge. Actual trading fees enter the portfolio return separately.

The realized share answers a different question. I take each day’s signed exposure from the opening holdings, multiply it by that day’s fitted factor return, and measure how the resulting P&L moved with the gross portfolio. Its covariance with the portfolio divided by total portfolio variance gives the style’s share, including its co-movement with the other holdings. At each month end I average the three schedules’ trailing 252-session risk shares. The P&L view uses the same window and sums each family’s gross contribution in percentage points. Signed exposures are averaged over 21 sessions. Including market, sectors and the unexplained remainder accounts for the whole portfolio.

{% include blog-chart.html chart="family-history" source="/assets/factor-risk-sizing/family-history.json" base="/assets/factor-risk-sizing/family-history" mobile="/assets/factor-risk-sizing/family-history_mobile" version="1" label="Ridge risk and P&L over time by family. Choose realized risk share, gross P&L or signed exposure and a style budget." %}

<details markdown="1"><summary>Compare momentum across budgets</summary>

{% include blog-chart.html chart="momentum-risk-share" source="/assets/factor-risk-sizing/momentum-risk-share.json" base="/assets/factor-risk-sizing/momentum-risk-share" mobile="/assets/factor-risk-sizing/momentum-risk-share_mobile" version="1" label="Trailing one-year momentum share of gross Ridge portfolio variance under stock shrinkage and three soft style budgets." %}

{% include blog-chart.html chart="momentum-pnl" source="/assets/factor-risk-sizing/momentum-pnl.json" base="/assets/factor-risk-sizing/momentum-pnl" mobile="/assets/factor-risk-sizing/momentum-pnl_mobile" version="1" label="Trailing one-year gross momentum return contribution under stock shrinkage and three soft style budgets." %}

</details>

<div class="research-table-scroll" markdown="0">
<table id="table-7" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 7.</span> <span class="caption-title">Ridge portfolios under soft style budgets.</span> Each cell shows the full January 1999–May 2026 result followed by January 2022–May 2026. Returns are compounded annual rates. The largest style share is the average of the largest of the seven trailing variance shares on each day with a complete window.</caption>
  <thead><tr><th scope="col">Budget per style</th><th scope="col">Gross return</th><th scope="col">Net return</th><th scope="col">Net Sharpe</th><th scope="col">Largest style share</th></tr></thead>
  <tbody>
    <tr><th scope="row">Usual shrinkage</th><td>10.96% / 6.97%</td><td>9.20% / 6.07%</td><td>1.23 / 0.86</td><td>27.5% / 38.4%</td></tr>
    <tr><th scope="row">20%</th><td>9.84% / 4.98%</td><td>8.12% / 4.09%</td><td>1.17 / 0.67</td><td>16.9% / 23.6%</td></tr>
    <tr><th scope="row">20%, half charge</th><td>9.92% / 5.03%</td><td>8.19% / 4.15%</td><td>1.18 / 0.67</td><td>17.5% / 24.2%</td></tr>
    <tr><th scope="row">25%</th><td>10.11% / 5.35%</td><td>8.38% / 4.47%</td><td>1.19 / 0.71</td><td>18.7% / 26.1%</td></tr>
    <tr><th scope="row">30%</th><td>10.35% / 5.76%</td><td>8.61% / 4.87%</td><td>1.21 / 0.76</td><td>20.2% / 28.3%</td></tr>
  </tbody>
</table>
</div>

In the later period, the 20% rule cut average signed momentum exposure from 0.88 to 0.57 in standardized loading units. Momentum’s share of variance fell to 21.9% and its annual contribution fell to 2.59 points. The residual-volatility loss narrowed by 0.34 points, partly offsetting the lost momentum earnings. The portfolio also carried less gross exposure, 1.08 times capital against 1.19, while trading fees stayed near 0.84% of capital per year. The lower return came mainly from what the portfolio held.

Halving the charge at the same 20% allowance lifted later annual net return from 4.09% to 4.15%. Momentum’s annual contribution moved from 2.59 to 2.66 points, and its share of variance from 21.9% to 22.5%. Changing the width of the allowance had a larger effect than halving the price of a breach in this sample.

The 20% setting still finished above a 20% realized share for at least one style on 66% of later-period days. It bought a measurable reduction in concentration at a historical cost of 1.97 points of annual net return. The paired 95% interval for the later net Sharpe change ran from −0.46 to +0.06 using 21-session blocks. I would use the two paths together when deciding what that protection is worth.

## What changes when the risk model changes

The covariance estimate does two jobs. It tells the optimizer which positions offset one another, and it determines how much exposure fits inside the risk budget. A model can improve the first job for a broadly diversified spread while pushing the optimizer toward quite different positions once names can be dropped. In the Ridge replay, most of the gap in headline volatility came from how the models priced a dollar of exposure. Matching total volatility still left room for different market exposures and different stock weights.

## References

- Bloomberg. [*Portfolio & Risk Analytics*](https://professional.bloomberg.com/products/bloomberg-terminal/portfolio-analytics/).
- MSCI. [*Barra US Equity Model (USE4)*](https://www.msci.com/documents/10199/242721/Barra_US_Equity_Model_USE4.pdf).
- Paleologo, Giuseppe A. (2021). [*Advanced Portfolio Management: A Quant’s Guide for Fundamental Investors*](https://www.wiley.com/en-us/advanced-portfolio-management-a-quant%27s-guide-for-fundamental-investors-p-9781119789802). Wiley, §6.3.
- Paleologo, Giuseppe A. [“Linear Models of Asset Returns”](https://www.dropbox.com/scl/fi/1nqzz8zfikjace6g5fa5j/FINC_B8420_3_simple.pdf?rlkey=pj6boer325ci9e3bys5rt5vdz&dl=0). Columbia Quantitative Investing, Lecture 3.
- Pedersen, Lasse Heje, Abhilash Babu, and Ari Levine (2021). “[Enhanced Portfolio Optimization](https://doi.org/10.1080/0015198X.2020.1854543).” *Financial Analysts Journal*.
- Zhang, Ray (2023). “[Modeling Equities Returns: The Linear Case](https://www.hudsonrivertrading.com/hrtbeat/modeling-equities-returns/).” *The HRT Beat*, Hudson River Trading.
