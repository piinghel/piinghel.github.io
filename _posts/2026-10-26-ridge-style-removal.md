---
layout: post
interactive_charts: true
title: "Removing Style Bets from a Ridge Forecast"
description: "Where to deal with style exposure, and what happens when part of it is removed from a Ridge forecast."
permalink: /quants/ridge-style-removal.html
toc: true
date: 2026-10-26
last_modified_at: 2026-12-02
categories: ["Portfolio construction"]
article_label: Portfolio construction · Style removal
---

About half of the [Ridge forecast]({% link _posts/2025-02-09-combining-predictors.md %})
is explained by six styles: beta, residual volatility, momentum, size, liquidity
and short-term reversal. So a large part of the ranking is a bet on things many
stocks share. I wanted to see what happens to the portfolio's volatility and net Sharpe
ratio when I take some of that out, and whether the effect held up over time.

In [*What the Portfolio Is Paid For*]({% link _posts/2026-09-09-portfolio-attribution.md %}),
style exposures accounted for a good part of the Ridge portfolio's return.
I also tested ways to [cut momentum exposure as its risk rose]({% link _posts/2026-09-30-momentum-crashes-ridge.md %}).
Here I subtract a fixed share of the six-style component from the Ridge
scores in a separate backtest, then compare the result with the unadjusted
scores in the same optimizer.

## Factor risk and idiosyncratic risk behave differently
{: #style-bets-and-stock-specific-bets-behave-differently }

A stock-ranking forecast mixes two kinds of bets. Some are on characteristics
that many stocks share: low volatility, momentum, size. Others are
idiosyncratic, specific to a company. Both can pay, but they behave differently in a
portfolio. When momentum turns, stocks with similar momentum exposure can move
together, so adding more stocks with the same exposure may offer little
protection against that shared move.
Idiosyncratic bets can diversify, but 150 positions do not guarantee it:
their returns can still be correlated, including through exposures the factor
model misses. And a shared style bet can earn enough to justify its risk.

One way to understand and adjust those exposures is to separate the style part
of the forecast. Giuseppe Paleologo's
*Advanced Portfolio Management* regresses a fundamental investor's alphas on
factor loadings and sizes positions from the residual.[^book] This is usually called factor neutralization; here I only do part of it. Numerai does something similar with machine-learning predictions, subtracting
part of the predictions' fitted feature exposure, and a forum study shows the
trade-off: more bias, less variance.[^numerai]
MSCI evaluates published equity signals after neutralizing them to eight style
factors, and the average signal's information ratio rises from 0.17 to 0.28.[^msci]

There are a few places to make that choice. I could remove style from the
predictors or the training target, adjust the forecast after fitting, or limit
exposures when building the portfolio. Each changes a different part of the
problem: cleaning the target changes what the model learns; adjusting the
forecast can change which stocks are selected; portfolio limits control the
resulting portfolio but can restrict sizing. A factor risk model can keep the
forecast intact and account for estimated style risk in the optimizer. Here I
adjust the forecast after fitting.

Figure 1 follows one score from the fitted model to the optimizer. I estimate how much of the score comes from common style exposures, subtract a fraction $$\lambda$$ of that component and pass the rest on. I vary $$\lambda$$, the removal strength, to measure what happens to portfolio risk, net return and turnover.

<div id="figure-1" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/ridge-style-removal/removal-diagram" mobile="/assets/ridge-style-removal/removal-diagram_mobile" alt="A fraction of the fitted style contribution is subtracted from the Ridge score before the optimizer sizes the portfolio." version="4" %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Where style removal enters the portfolio.</span> The optimizer receives the Ridge score after subtracting a fraction λ of its fitted style component.</p>

## A fundamental factor model splits the forecast into style and the rest

I use the cross-sectional regression from a fundamental risk model and
put the Ridge forecasts on the left-hand side. On each date I build a
loadings matrix $$B$$ for the
roughly 1,000 stocks in the universe: eleven sector loadings, 1 for the stock's
sector and 0 otherwise, and six
style loadings (Table 1). Then I regress the forecast on it:

$$
y = Bx + \epsilon .
$$

This is Paleologo's Procedure 6.3 with the forecast in place of the alpha
vector. $$x$$ holds the fitted coefficient for each sector and style that day,
and $$\epsilon$$ is the part these loadings don't explain. In other words, $$Bx$$ is the part
of the alpha spanned by the factors and $$\epsilon$$ the part orthogonal to them. A risk model runs the same
regression with returns on the left, and then $$x$$ is the day's factor returns;
the attribution articles do exactly that for the portfolio's P&L.

A style loading measures how far a stock sits from the market on one characteristic. I start with the raw values in Table 1 as of that day’s close and clip outliers at five scaled median absolute deviations from the median, using 1.4826 as the scale. For beta, residual volatility, momentum, size and liquidity, I fill missing values with the capitalization-weighted mean of the available stocks. For reversal I use stocks with an observed value.

Let $$v_i$$ be that prepared value for stock $$i$$ and $$c_i$$ its market capitalization. The standardized loading is

$$
\begin{aligned}
\bar v_{\rm cap}&=\frac{\sum_j c_j v_j}{\sum_j c_j},\\
B_i&=\frac{v_i-\bar v_{\rm cap}}{\operatorname{sd}_{\rm EW}(v)}.
\end{aligned}
$$

The numerator centres the cap-weighted market at zero, and the denominator is the equal-weighted cross-sectional standard deviation. So a loading of +1 puts the stock one standard deviation above the cap-weighted mean.

Residual volatility gets one more step: it is regressed on beta and size and only
the residual is kept, because volatile stocks also tend to be small and high-beta,
and without this it would partly duplicate those two.

<table id="table-1" class="research-table settings-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">The six style loadings.</span> Characteristics are measured per stock and date, before standardization.</caption>
  <thead><tr><th>Style</th><th>Raw characteristic</th><th>Window</th></tr></thead>
  <tbody>
    <tr><th scope="row">Beta</th><td>Slope of the stock's daily returns on the Russell 1000, shrunk toward 1 in proportion to its sampling variance (prior variance 0.25), clipped at ±4</td><td>252 sessions, at least 126</td></tr>
    <tr><th scope="row">Residual volatility</th><td>Log standard deviation of that regression's residuals</td><td>252 sessions</td></tr>
    <tr><th scope="row">Momentum</th><td>Sum of daily log returns, leaving out the latest 21 sessions</td><td>252 sessions</td></tr>
    <tr><th scope="row">Size</th><td>Log market capitalization</td><td>That day</td></tr>
    <tr><th scope="row">Liquidity</th><td>Log of the median daily dollar volume divided by market capitalization</td><td>63 sessions</td></tr>
    <tr><th scope="row">Short-term reversal</th><td>Minus the stock's return</td><td>21 sessions</td></tr>
  </tbody>
</table>

To fit the daily score $$y_i$$ on the row of sector and style loadings $$B_i$$, I choose the coefficient vector $$x$$ that minimizes

$$
\sum_i \sqrt{c_i}\,(y_i-B_ix)^2 .
$$

Square-root capitalization is a common proxy for return precision in risk models,[^wls] and a stock with four times the market cap gets twice the weight in the fit. Here the response is a forecast, so the weights decide whose scores the fit tracks most closely: the larger stocks'. The same coefficients then apply to every stock, small ones included. Every stock belongs to one sector, and the sector columns supply the intercept.

Removal subtracts a share $$\lambda$$ of the fitted style part and keeps the
sector part and the residual:

$$
y'_i=y_i-\lambda\sum_{k\in\text{styles}}B_{ik}\,\hat x_k .
$$

### What the removal assumes

Style here is only what the six loadings in Table 1 pick up. Anything else
stocks share stays in the orthogonal part and passes through to the optimizer as
if it were idiosyncratic. The coefficients are refit every day, so
the removal follows the forecast's style tilt on that date.

The same $$\lambda$$ applies to all six styles and to every date. I
tried $$\lambda$$ = 25%, 50%, 75% and 100%. That gives me one setting to vary,
but I can't tell which style does the work.
Momentum gives one check, and it matters here: leaving it out of the 50%
removal lowers Sharpe by 0.10 and adds half a point of
volatility.

The adjusted forecasts go into the optimizer as they are, without re-ranking,
so removal shrinks the spread of the scores as well as changing their order.
At 25%, the forecast's variance falls by about a fifth.

## Styles explain half of the Ridge forecast's variance

Before the optimizer sizes any positions, I want to see how much of the
ranking moves with the fitted styles. On each date, let $$s$$ and $$a$$ be the
fitted style and sector components of the score $$y$$. I use the same
square-root capitalization weights $$w$$ as in the regression. Figure 2 shows, year by year, how much of the scores' cross-sectional variance comes from styles, sectors and the residual, using the style share $$h_s$$ and a sector share $$h_a$$ that includes the sector–style covariance.

$$
\begin{aligned}
h_s&=\frac{\operatorname{Var}_w(s)}{\operatorname{Var}_w(y)},\\
h_a&=\frac{\operatorname{Var}_w(a)+2\operatorname{Cov}_w(a,s)}{\operatorname{Var}_w(y)}.
\end{aligned}
$$

The six styles account for about half of that variance: averaging
the daily ratios, 50% across the full period and
58% from 2019 onward. The residual is orthogonal to both fitted components
under those weights, so the three shares add to one. One possible reason for the
large style share is the forward Sharpe target, which ranks the less volatile of
two stocks with the same positive return higher.

<div id="figure-2" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/ridge-style-removal/forecast-style-share" mobile="/assets/ridge-style-removal/forecast-style-share_mobile" alt="The style share ranges from 40% to 65% of forecast variance. The part orthogonal to styles and sectors accounts for most of the remainder." version="5" %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Components of Ridge forecast variance.</span> Annual averages of daily cross-sectional variance shares.</p>

## The optimizer stays the same at every strength
{: #the-optimizer-uses-stock-correlation-shrinkage }

Only the scores change between removal strengths. The
optimizer starts from 75 long and 75 short candidates with a 7%
ex ante volatility limit and the same position, sector and beta constraints.
The risk forecast is the one from the
[rebalancing study]({% link _posts/2026-09-05-rebalancing-luck.md %}), and
the reference portfolio realizes about 8.9% volatility against its 7% forecast limit. Learning the volatility multiplier from realized daily returns closes most of that gap, as I describe in [*From Volatility Scaling to Joint Sizing*]({% link _posts/2026-08-29-joint-sizing.md %}#learned-risk-scale).

The optimizer sizes every portfolio with the same stock-return covariance estimator.

$$
\Sigma = D\,C\,D,\qquad C=\tfrac{1}{2}\hat R+\tfrac{1}{2}I .
$$

The diagonal of $$D$$ contains each stock's volatility, estimated from its last
21 daily returns and scaled by the reference portfolio’s fixed risk adjustment.
$$\hat R$$ is the correlation matrix of
volatility-standardized daily returns over the last 756 sessions, with at least
252 observations per pair, daily returns capped at ±30% and negative eigenvalues
set to zero. Shrinking it halfway to the identity, as in the
[joint-sizing article]({% link _posts/2026-08-29-joint-sizing.md %}#covariance-and-risk-forecasts),
reduces the optimizer's reliance on individual correlation estimates, at the
cost of pulling potentially useful correlations toward zero.

Unlike a factor risk model, this estimator doesn't separate factor from
idiosyncratic risk. Shrinking stock correlations toward zero can make shared exposures look
cheaper on one side of the portfolio and reduce the hedging credit between
the two sides. The effect on forecast risk depends on the holdings.
The [factor-risk study]({% link _posts/2026-11-20-factor-risk-sizing.md %})
holds the Ridge forecast fixed and changes the covariance estimate directly.

The portfolios don't all end up at the same realized risk, so I compare net Sharpe
ratios: a lower return can be acceptable if volatility falls enough too.

As in the rebalancing study, the portfolios rebalance every three weeks.
Which week a rebalance happens to fall in shouldn't decide the result, so I
run three copies that start a week apart, compute each statistic (Sharpe,
volatility, turnover) on each copy and report the average of the three.
Results are after 5 bp per dollar traded, from January 1999 to April 2026,
and the intervals are paired 120-session block-bootstrap 95% intervals
against no removal.

## Lower volatility, less certain Sharpe gains

Figure 3 shows realized volatility and net Sharpe from no removal to full removal. I look at both because lower volatility alone says little about how much return the adjustment gave up. Volatility falls at every step, from 8.9% with no removal to 7.3% with full removal. Up to 75% the
return doesn't fall with it, so the Sharpe ratio rises, from 1.20 to 1.38 at 50%
and 1.41 at 75%. At full removal the return gives way and the Sharpe ratio is back
at 1.20.

<div id="figure-3" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/ridge-style-removal/risk-return" mobile="/assets/ridge-style-removal/risk-return_mobile" alt="Volatility and net Sharpe ratio for each variant: volatility falls with every step of style removal, and the Sharpe ratio rises to 1.38 at 50% and 1.41 at 75% before falling back to 1.20 at full removal." version="4" %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Portfolio volatility and net Sharpe by removal strength.</span> Three-schedule means, January 1999–April 2026. The dotted line marks the unadjusted portfolio.</p>

<table id="table-2" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Net Sharpe by removal strength and period.</span> Differences are relative to the unadjusted portfolio, averaged across three schedules. The full-period interval is 95%. The final five years begin in May 2021.</caption>
  <thead>
    <tr><th>Removal</th><th>Net Sharpe</th><th>Δ full [95%]</th><th>Δ 1999–2018</th><th>Δ 2019–2026</th><th>Δ last five years</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">No removal</th><td>1.20</td><td>—</td><td>—</td><td>—</td><td>—</td></tr>
    <tr><th scope="row">Style 25%</th><td>1.27</td><td>+0.07 [−0.01, +0.16]</td><td>+0.12</td><td>−0.02</td><td>−0.02</td></tr>
    <tr><th scope="row">Style 50%</th><td>1.38</td><td>+0.19 [+0.03, +0.34]</td><td>+0.32</td><td>−0.11</td><td>−0.22</td></tr>
    <tr><th scope="row">Style 75%</th><td>1.41</td><td>+0.22 [−0.04, +0.49]</td><td>+0.39</td><td>−0.18</td><td>−0.35</td></tr>
    <tr><th scope="row">Style 100%</th><td>1.20</td><td>0.00 [−0.39, +0.40]</td><td>+0.21</td><td>−0.54</td><td>−0.88</td></tr>
    <tr><th scope="row">PCA 25%</th><td>1.19</td><td>−0.01 [−0.10, +0.06]</td><td>−0.01</td><td>−0.01</td><td>+0.03</td></tr>
    <tr><th scope="row">PCA 50%</th><td>1.23</td><td>+0.04 [−0.13, +0.18]</td><td>0.00</td><td>+0.09</td><td>+0.13</td></tr>
  </tbody>
</table>

Only the 50% gain has an interval clear of zero. I picked the settings on this same
history, so the interval doesn't allow for that choice and none of them has an
independent test.

Removal also trades more. Turnover rises from 24.7 to 27.2 times capital
a year at 50%, and the net figures already pay 5 bp per dollar traded for it.

### Exposures or names

Removing style gives up something that paid: in the unadjusted portfolio the style
P&L has a Sharpe ratio of 0.93, against 0.49 for the idiosyncratic P&L.

To see whether the gain came from the style exposures or the stocks,
I kept the unadjusted portfolio's names and gave them the 50%-removal portfolio's
style exposures. That would have earned a Sharpe ratio of 1.19, against
1.20 with no removal. The actual 50% portfolio earned 1.38, with about
a third of its weight in different names. The choice of stocks seems to
matter in this comparison.

## The Sharpe gain came mostly from the earlier years

Figure 4 splits the net Sharpe difference into two periods, for the six named styles and for the statistical directions derived by principal component analysis. Before 2019 the gains at 25% to 75% style removal were positive. Since 2019 the estimates are close to zero or negative, and every
interval spans zero, so the later years alone don't settle whether removal helps. The difference
between the two periods is clear at 50% and above.

<div id="figure-4" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/ridge-style-removal/delta-sharpe" mobile="/assets/ridge-style-removal/delta-sharpe_mobile" alt="Net Sharpe difference against no removal by strength with 95% intervals: positive for 25 to 75 percent before 2019, and intervals spanning zero from 2019." version="5" %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Net Sharpe difference before and after 2019.</span> Zero means the adjusted and unadjusted portfolios had the same net Sharpe. Each mark is one removal strength. Circles mark the six styles, diamonds PCA. Lines give paired 95% block-bootstrap intervals against the unadjusted portfolio.</p>

The most recent years are the weakest. Over the last five years every
strength above 25% trails no removal, and 25%
is about level (Table 2). The weak stretch is mostly
2021 and 2024–2025; 2019–2023 on its own is about flat. The boundary is soft,
though: I picked 2019 as the
split after looking at the data, and with a split at 2016 the later period is
slightly positive.

Figure 5 follows the same comparison through time, with each variant put at the full-period volatility of the unadjusted portfolio. The 50% removal was 54 points ahead at the end of 2018 and finished 45 ahead; 25% gained
less and kept most of it.

<div id="figure-5" class="research-figure responsive-figure">
  {% include blog-chart.html chart="gap" source="/assets/ridge-style-removal/equal-vol-gap.json?v=5" base="/assets/ridge-style-removal/equal-vol-gap" mobile="/assets/ridge-style-removal/equal-vol-gap_mobile" version="4" label="Cumulative net return against no removal at equal volatility for style 25% and 50% and PCA 50%, 1999 to April 2026, with 2019 onward shaded." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Cumulative net return difference at equal volatility.</span> Each strategy is retrospectively scaled to the unadjusted portfolio’s full-period volatility. Net differences are summed in points of capital. A rising line means the adjustment earned more at that common risk level. Shading starts in 2019.</p>

One possibility is that the
trade-off changed: since 2019 the portfolio's
idiosyncratic P&L has paid much less (a Sharpe ratio of 0.10, against 0.63
before) while the style P&L kept paying. That fits the fade, but I can't tell how much of the fade it explains.
The optimizer may be part of it too: a plain
score-weighted portfolio of the adjusted forecast, with no optimizer, still
improves on its unadjusted version at every strength after 2019, though the two portfolios differ
in other ways as well.

## Short interest is a separate trade-off

Heavily shorted stocks can share crowding risk, so I also tried short interest
as an extra style. I measure it as the value of shares sold short relative to market
capitalization, with a one-month lag as a proxy for availability.
I compared 25% removal of the six styles with 25% removal of
those styles and short interest together, for Ridge and LightGBM,
using both the original forecasts and forecasts trained with a style-exposure
penalty. The paired comparison covers 1999–2021.

<table id="table-3" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 3.</span> <span class="caption-title">Adding short interest to 25% style removal.</span> Net Sharpe averaged across three schedules. Differences compare seven styles with six. The full-period 95% interval uses 120-session bootstrap blocks.</caption>
  <thead><tr><th>Forecast</th><th>Six styles</th><th>Six + short interest</th><th>Δ 1999–2021 [95%]</th><th>Δ 2017–2021</th></tr></thead>
  <tbody>
    <tr><th scope="row">LightGBM, original</th><td>2.321</td><td>2.300</td><td>−0.021 [−0.067, +0.019]</td><td>+0.024</td></tr>
    <tr><th scope="row">LightGBM, penalized</th><td>2.443</td><td>2.409</td><td>−0.033 [−0.086, +0.015]</td><td>+0.032</td></tr>
    <tr><th scope="row">Ridge, original</th><td>1.356</td><td>1.305</td><td>−0.052 [−0.117, +0.010]</td><td>+0.053</td></tr>
    <tr><th scope="row">Ridge, penalized</th><td>1.493</td><td>1.428</td><td>−0.065 [−0.141, +0.005]</td><td>+0.010</td></tr>
  </tbody>
</table>

Adding short interest lowered the forecasts' measured exposure to the included
factors but made the information coefficient more volatile. The full-period
Sharpe differences are negative in all four comparisons, though their intervals
include zero. The last five years are mildly positive. Short interest may be
useful to control a particular exposure, but I don't see a clear gain in return or signal stability in this test.

## PCA and portfolio limits did less over the full period

Replacing the styles with the first 10 principal components of trailing returns
lowers volatility about as much but adds little Sharpe (+0.04 at 50%, with an
interval that includes zero). Its point estimates are below style removal
before 2019 and a bit above since. The components
start only in 2002, so I read it as a cross-check.

Capping the portfolio's style exposure instead came in 0.13 Sharpe below 25% forecast
removal, and that's before charging for the extra trades the cap needs. A cap works on the
optimizer’s existing candidate list. Removing style from the forecasts can
change which stocks make the list in the first place.

## Style removal changed the mix of risk
{: #what-i-take-from-this }

Removing part of the six-style component brought realized volatility closer to
the 7% target in this portfolio. The full-period Sharpe gain was uncertain, with the strengths chosen on the
same history, and the improvement was concentrated before 2019.

Changing the rankings changes which bets reach the portfolio. Taking out common
exposures can lower volatility, give up returns from styles that pay, and leave
stocks that still move together. I trust the lower volatility more
than the Sharpe gain, which depends on the years you look at.

## References

Giuseppe A. Paleologo, *Advanced Portfolio Management: A Quant's Guide for
Fundamental Investors*, Wiley, 2021, Chapters 6 and 8.

by256,
[*Feature Neutralization Increases Bias and Reduces Variance*](https://forum.numer.ai/t/feature-neutralization-increases-bias-and-reduces-variance/7486),
Numerai Forum, 4 June 2024.

Mark Horvath, Dominik Zvara and Mihaly Berndt,
[*Constructing Portfolios from Published Equity Research*](https://www.msci.com/research-and-insights/blog-post/constructing-portfolios-from-published-equity-research),
MSCI Research, 7 October 2026.

[^book]: Paleologo (2021), Chapter 6, Procedure 6.3; Chapter 8 uses the same factor decomposition to separate style from idiosyncratic P&L.
[^numerai]: See also Numerai's [feature-neutral correlation](https://docs.numer.ai/numerai-tournament/scoring/feature-neutral-correlation).
[^msci]: Mean post-publication information ratio across the signals; these are neutralized signals, not a model's forecast.
[^wls]: Paleologo (2021), Appendix 11.1.2; he averages market cap over about 21 days, here it is the day's value.
