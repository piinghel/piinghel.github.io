---
layout: post
interactive_charts: true
title: "Combining Multiple Predictors: The Linear Case"
description: "How 80 overlapping stock predictors relate, and whether learning their weights with OLS or Ridge beats equal weights."
date: 2025-02-09
last_modified_at: 2026-12-02
categories: ["Signals"]
article_label: Signals · Linear and Ridge regression
permalink: /quants/combining-predictors.html
github_repositories:
  - label: Research materials
    url: https://github.com/piinghel/systematic-equity-research
---

<link rel="stylesheet" href="/assets/css/combining-predictors.css?v=12">

With one characteristic, I just rank stocks on it. With several, I
need weights, and the predictors overlap. The same price move can lift both
a six-month and a twelve-month momentum score. Fitting the weights together
lets each estimate account for the information in the other predictors. This is
the signal-combination problem.

In [*Sizing a Low-Volatility Portfolio*]({% link _posts/2024-12-15-low-volatility-sizing.md %}),
I kept the ranking fixed and varied the position sizes. Here I change
how the stocks are ranked. Volatility is one input alongside momentum,
liquidity, size and short interest, among other characteristics.

Before fitting anything, I want to get to know the predictors: what they
measure, how much they overlap and whether their usefulness is stable. Then I
compare weights learned by ordinary least squares (OLS) or Ridge with simply
giving everything the same weight, and judge them by the Sharpe ratio of the
same long–short portfolio.

I use September 1998–December 2021 as the validation period and report January
2022–May 2026 separately. The validation returns come from walk-forward
predictions, so each model is fitted only on earlier observations. Still, I
used those returns to choose predictors and settings, so the reported results
also reflect those choices. Holding out the later years helps only until I use them to revise
the design, and these years have already been looked at in related
research. The real check is new data, over enough time to see different
markets.

## Setup
{: #what-i-ask-the-model-to-predict }

The universe is point-in-time Russell 1000 membership, excluding stocks below
five dollars, announced merger targets and duplicate share classes.

For each stock $$i$$ on date $$t$$, I calculate a forward Sharpe ratio $$u_{i,t}$$. Its rank among sector peers gives the prediction target $$y_{i,t}$$.

$$
\begin{aligned}
u_{i,t}&=\frac{252\,\bar r_{i,t}}{\min(10,\sqrt{252}\,\sigma_{i,t})},\\
y_{i,t}&=2\frac{R_{i,t}}{R_{\max,t}^{\,\mathrm{sector}(i)}}-1 .
\end{aligned}
$$

Here $$\bar r_{i,t}$$ and $$\sigma_{i,t}$$ are the mean and standard deviation of the next 20 daily stock returns. I annualize both and cap annual volatility at 10 in decimal units (1,000%). In the second line, $$R_{i,t}$$ is the stock’s ascending rank on that ratio and the denominator is the highest rank in its sector that day. Rank 75 out of 100 gives a target of 0.50.

I picked the 20-session horizon because it is close to the three-week
rebalance. Neighbouring days share most of their forward returns, so the daily rows
aren't independent. Ranking within sectors rewards picking stocks among peers, although the
portfolio can still take sector tilts when it selects across sectors.

I use return per unit of risk because positions are sized by inverse
volatility. The cost is that, for a given positive return, lower volatility
raises the target, so a score can do well partly by sorting on volatility. The fitted scores do strongly favour lower-volatility
stocks, as the decile portfolios below show.

Each predictor is ranked across the whole universe on each date and mapped in
the same way. Ranking puts different units on one bounded scale and limits the
influence of outliers, at the cost of discarding magnitudes.

Throughout, the information coefficient (IC) is the cross-sectional Spearman
rank correlation between a predictor, or a score, and the target on one date.

## The predictors
{: #the-predictors }

I use a pool of 80 well-known predictors, mostly built from prices and trading
activity, in seven themes. Each theme comes with an economic story for why it
might rank the target (references at the end); where the data here disagree
with the story, I say so.

<div class="theme-cards" markdown="0">
  <details class="theme-card">
    <summary>Medium- and long-term return <span>26 predictors</span></summary>
    <p class="theme-measures">Returns and risk-adjusted returns over 3–12 months, slower trend (moving-average differences, price against its 252-day average, how persistently it stayed above its 200-day average), distance from past highs and lows, earlier run-ups, changes in market value, and the share of losing days over three months to three years.</p>
    <p>Stocks that did well over the past year have tended to keep doing well for a while, which is usually read as investors underreacting to news. Momentum built from many small moves has persisted longer than momentum from a few jumps. A return measure counts as short-term when more than half of its variation across stocks comes from the last month's returns; the 10/21-session MACD sits on that boundary and stays here.</p>
      <details class="predictor-list" data-theme="0"><summary>Predictors</summary><ul></ul></details>
  </details>
  <details class="theme-card">
    <summary>Short-term return <span>16 predictors</span></summary>
    <p class="theme-measures">Returns over the last 1–21 sessions, price against its 10-, 21- and 63-day averages, position within Bollinger bands and against recent lows over 5–126 sessions, and the share of losing days over a month.</p>
    <p>Over days to a month, prices partly reverse. A common reading is compensation for providing liquidity: an investor who has to sell quickly pushes the price below fair value, and the buyer earns the recovery. Price against its 63-day average belongs here: about three quarters of its variation across stocks comes from the last month.</p>
      <details class="predictor-list" data-theme="1"><summary>Predictors</summary><ul></ul></details>
  </details>
  <details class="theme-card">
    <summary>Volatility <span>16 predictors</span></summary>
    <p class="theme-measures">Close-to-close, downside and upside volatility and average true range over 5–252 sessions, and the variability of log market capitalization over 21–504 sessions.</p>
    <p>Low-volatility stocks have earned about as much as volatile ones with far less risk. Investors who cannot or will not use leverage bid up high-beta stocks, and some pay for lottery-like payoffs. The variability of market value, the standard deviation of log market cap over a window, behaves like volatility, so it sits here.</p>
      <details class="predictor-list" data-theme="2"><summary>Predictors</summary><ul></ul></details>
  </details>
  <details class="theme-card">
    <summary>Size <span>5 predictors</span></summary>
    <p class="theme-measures">Log market capitalization, Amihud illiquidity (absolute return per dollar traded) and the variability of trading volume.</p>
    <p>The small-cap premium lives among much smaller firms and has been weak since the 1980s unless one controls for quality. Within the Russell 1000, size means large versus mega cap, and larger names rank higher on the Sharpe target because their volatility is lower. Illiquidity and volume variability mostly mark the smaller names, so they sit with size; that is why Amihud illiquidity points the opposite way to the usual illiquidity premium.</p>
      <details class="predictor-list" data-theme="3"><summary>Predictors</summary><ul></ul></details>
  </details>
  <details class="theme-card">
    <summary>Trading activity <span>6 predictors</span></summary>
    <p class="theme-measures">Share turnover, volume relative to its recent maximum, and the correlation of daily returns with changes in turnover.</p>
    <p>Heavily traded stocks have tended to earn less than lightly traded ones.</p>
      <details class="predictor-list" data-theme="4"><summary>Predictors</summary><ul></ul></details>
  </details>
  <details class="theme-card">
    <summary>Market correlation <span>2 predictors</span></summary>
    <p class="theme-measures">Correlation of the stock's daily returns with the market over one and two years.</p>
    <p>Beta is correlation times relative volatility. Leverage-constrained investors bid up high-beta stocks for either reason, so high-correlation stocks should earn less even at the same volatility. The data here match this story only before 2009, and I have no convincing explanation for the reversal, which makes this the least well-founded theme.</p>
      <details class="predictor-list" data-theme="5"><summary>Predictors</summary><ul></ul></details>
  </details>
  <details class="theme-card">
    <summary>Short interest <span>9 predictors</span></summary>
    <p class="theme-measures">Short interest relative to trading volume and its averages, changes in short interest, and the variability of short interest relative to volume.</p>
    <p>Short sellers are often well informed, and heavily shorted stocks have tended to underperform. Short interest relative to average volume, the idea behind days to cover, also measures crowding: how long the shorts would need to buy back. Short interest is reported only about twice a month, so the variability measures mostly track the variability of daily volume.</p>
      <details class="predictor-list" data-theme="6"><summary>Predictors</summary><ul></ul></details>
  </details>
</div>

## How the predictors overlap
{: #correlation-structure }

On every fifth session from 1998 through April 2026, once every predictor has
enough history, I compute the rank correlation between every pair of
predictors and between each predictor and the target. First I flip the sign of
each predictor whose average IC over 1998–2021 is negative. Lower volatility
predicts a higher target, for example, so I use negative volatility. After the
flip, a positive correlation means two predictors favour the same stocks.

For a theme $$G$$, I add its predictors after aligning their signs:

$$
C_{i,G,t}=\sum_{j\in G} d_j\,z_{i,j,t}.
$$

Here $$z_{i,j,t}$$ is stock $$i$$’s rank on predictor $$j$$, standardized across stocks on date $$t$$. The sign $$d_j$$ is negative for predictors with negative average validation IC and positive for the others. Every predictor in the theme gets the same absolute weight.

Figure 1 has the pairwise correlations on top, for all 80 predictors or the
seven theme composites, and each composite's cumulative IC below.
The predictors are ordered by a dendrogram, which joins the most similar
predictors first using average linkage on 1 − |ρ|. I fitted the signs and the
dendrogram on 1998–2021 and reused them unchanged for 2022–2026, so the later
years show how relationships fixed in the validation period held up. In the lower panel
a steadily rising line is a theme that kept ranking stocks well.

{% include predictor-structure-explorer.html id="figure-1" %}

<noscript markdown="0">
  <div class="research-figure responsive-figure">
    {% include theme-svg-figure.html base="/assets/combining-predictors/predictor-correlation" mobile="/assets/combining-predictors/predictor-correlation_mobile" alt="Heatmap of average rank correlations between the 80 predictors, grouped into seven theme blocks." version="6" %}
  </div>
  <div class="research-figure responsive-figure">
    {% include theme-svg-figure.html base="/assets/combining-predictors/theme-ic-by-year" mobile="/assets/combining-predictors/theme-ic-by-year_mobile" alt="Heatmap of each theme composite's mean IC by year from 1998 to 2026." version="6" %}
  </div>
</noscript>

<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Predictor agreement and rank IC.</span> Blue indicates agreement after aligning predictors by their 1998–2021 IC. Both periods use the same signs and clustering. The lower panel tracks cumulative rank IC, sampled every fifth session. Pick a period and switch between all predictors and the seven theme composites; the colour strip identifies each theme. For one theme, thin lines are its predictors and the heavy line is their composite, and hovering names a line.</p>

The themes differ in how closely their own predictors agree. Over
1998–2021, apart from market correlation, whose two predictors agree most,
size and volatility are the most coherent themes: their predictors correlate 0.67 and 0.65 on
average. Trading activity and short interest are the least coherent, at 0.19.

The two return themes sit in between, and the medium- and long-term theme
pulls in two directions. It averages 0.33, and 15% of its signed
pairs are negatively correlated: after the flip, a market value far above its
six-month low counts against a stock, while a price far above its one-year low
counts for it. Short-term return averages 0.43.

Although there are 80 predictors, ten principal components carry nearly three
quarters of their variance.

Between themes, the composites overlap more than their individual predictors
do, because averaging removes each predictor's idiosyncratic part. Some of
those relationships are stable: size and short interest correlate 0.47 on
average, and between 0.39 and 0.53 in every calendar year through 2021.

Others move a lot from year to year. Medium- and long-term return and
volatility average 0.27, but range from −0.04 to 0.61. Market correlation and
volatility even change sign, ranging from −0.51 to 0.40 across years.

Every theme ranks the target on average, but not in every period. Medium- and
long-term return has an IC of 0.021 in 1998–2008 and 0.030 in 2009–2021,
despite a year of −0.102 in 2009. Short-term return fades from 0.027 to 0.012
across the same split.

Volatility and size go the other way. Volatility strengthens from 0.020 to
0.052, which makes it the strongest theme after 2009, and size from about zero
to 0.027. Market correlation has a negative IC in 7 of the 11 years through
2008 and in only one year after.

With the signs still those of 1998–2021, six of the seven composites keep a
positive IC from 2022 through April 2026. Medium- and long-term return, at
0.047, and short interest, at 0.034, rank the target best, and volatility
falls to 0.024 with a negative 2025.

Short-term return is the exception. Its IC turns negative, at −0.016, and is
negative in every year from 2022.

That's the catch for any learned combination: it has to carry weights fitted
in one decade into the next.

## Three ways to combine them
{: #combining-them }

For the equal-weight benchmark, I fit just the direction of each predictor. Within one training fit, the score for stock $$i$$ is

$$
s_{i,t}^{\rm EW}=\frac{1}{80}\sum_{j=1}^{80}d_j^{\rm fit}\,x_{i,j,t}.
$$

Here $$x_{i,j,t}$$ is the predictor rank mapped to the bounded scale above. The sign $$d_j^{\rm fit}$$ comes from that predictor’s correlation with the target over the training observations for this fit. A volatility rank of +0.80 with a negative training correlation subtracts 0.01 from the score. Medium- and long-term return accounts for 26 of the 80 weights because it has the most predictors.

So equal weights treat every predictor as equally informative, and two
neighbouring momentum horizons count as two votes. There's only a sign per
predictor to overfit, but a near-duplicate can't be downweighted.

The regressions learn the weights instead. Fitted jointly, each weight is
conditional. The coefficient on the 12-month return measures its relationship
with the target with the other inputs held fixed, neighbouring momentum
horizons included, and its sign can differ from the 12-month return's own IC.
That is useful when two predictors differ in a meaningful way. For example,
$2x_1-1.8x_2=0.2x_1+1.8(x_1-x_2)$ combines a small common exposure with a
large weight on the difference between two signals. But if the two move
closely together, the sample contains little variation in their difference,
and OLS can assign large, opposing coefficients that mostly fit noise.

Both regressions are linear in the predictor ranks, with one set of weights
for every stock and date in the training window. The theme ICs above show the
weak spot: a pooled fit averages over a relationship that changed. The squared
error also counts every stock equally, while the portfolio only holds the top
and bottom of the ranking.

Ridge adds a penalty on the size of the coefficients:

$$
\min_{a,\,\boldsymbol\beta}\;\frac1n\sum_{i,t}\bigl(y_{i,t}-a-\mathbf x_{i,t}^\top\boldsymbol\beta\bigr)^2+c\lVert\boldsymbol\beta\rVert_2^2 ,
$$

The fitted score is $$a+\mathbf x_{i,t}^{\top}\boldsymbol\beta$$. The vector $$\mathbf x_{i,t}$$ contains the same 80 bounded predictor ranks, $$\boldsymbol\beta$$ gives their fitted weights, and $$n$$ counts the stock-date observations. The intercept $$a$$ is unpenalized. Setting $$c=0$$ gives OLS. Ridge shrinks most along directions in which the predictors barely
vary, such as the difference between two nearly identical momentum horizons
([Hastie](https://arxiv.org/abs/2006.00371) explains this view well). As $c$ grows, each coefficient becomes proportional
to its predictor's covariance with the target, so a heavily penalized Ridge
weights each predictor by its own correlation, close to the
equal-weight score.

The price is that the penalty can't tell a real difference between two
similar predictors from a spurious one, so it shrinks both.

## Fitting through time
{: #from-predictions-to-portfolios }

Each row of Figure 2 is one fit. The estimation window always starts in January 1995 and ends before a short gap, and the block after the gap is where I use those weights to forecast. Because the start is fixed, each fit has more history than the one before.

I chose the expanding window because accumulating data stabilizes the weights
between refits. A shorter rolling window would give recent changes more
influence over each fit.[^fitting]

<div id="figure-2" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/combining-predictors/expanding-walk-forward" mobile="/assets/combining-predictors/expanding-walk-forward_mobile" alt="Twelve refits on a 1995–2026 time axis. Every training window starts in January 1995 and grows with each refit; each prediction block runs until the next refit. Predictions from 2022 onward fall in the shaded later period." version="10" %}
</div>

<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Expanding walk-forward refits.</span> Each row trains from January 1995 and predicts until the next refit, with a one-month gap before predictions begin. Shading starts in January 2022.</p>

The blue blocks are out of sample relative to each fit, in both reporting
periods. Refitting continues after 2021, and observations from the later
period enter subsequent training windows once their outcomes are known.
What stays fixed is the specification. The later period is short, about 54
non-overlapping 20-session windows, which limits how much confidence I can place in a difference between models.

Every score goes through the same volatility-scaled rule (Table 1): the low-volatility article's inverse-volatility sizing, applied to 75 names per side. Because
volatility scaling lets each score take its own level of risk, I compare
scores on Sharpe rather than return. Portfolio construction itself is the
subject of the [optimizer
article]({% link _posts/2026-08-29-joint-sizing.md %}), where a portfolio built on the same Ridge
scores reaches a Sharpe of 1.32 through 2021 and 0.87 after.

<table class="research-table settings-table" id="portfolio-construction">
  <caption id="table-1"><span class="caption-number">Table 1.</span> <span class="caption-title">Portfolio construction for all scores.</span></caption>
  <tbody>
    <tr><th scope="row">Holdings</th><td>Long the top 75 stocks, short the bottom 75</td></tr>
    <tr><th scope="row">Position size</th><td>20% divided by the stock's past 60-session volatility (floored at 5%); at most 4% per stock and 100% of capital per side</td></tr>
    <tr><th scope="row">Rebalancing</th><td>Every three weeks at the next close, on three schedules that start one week apart</td></tr>
    <tr><th scope="row">Costs</th><td>5 bp per dollar traded</td></tr>
  </tbody>
</table>

The portfolios rebalance every three weeks. Which week a rebalance happens to
fall in shouldn't decide the result, and it can move it a fair amount: through
2021 Ridge's Sharpe ranges from 0.89 to 1.16 depending on the starting week
(Table 4). So I run three copies of each portfolio on schedules that start a
week apart, compute each statistic on each schedule and report the average of
the three. That takes out some of the luck of which weeks happen to trade.
Returns are compounded annually, Sharpe uses a zero cash rate, and two-way
turnover annualizes mean daily traded notional using 252 sessions. The growth
paths in Figure 4 and the bootstrap intervals use the combined path instead: the
mean daily return of the three schedules.

## Choosing the penalty
{: #choosing-the-penalty }

The penalty should damp large weights on small differences between
similar predictors while preserving the ranking. I compare penalties
on validation data using mean IC for the ranking and net Sharpe for
the portfolio built from it.

Up to $c=0.1$, validation IC and Sharpe barely move (Table 2), even though
the coefficients shrink to less than half their OLS size. From $c=1$, Ridge
drifts toward the equal-weight score, its volatility rising toward 9% and its
Sharpe falling.

<table id="table-2" class="research-table comparison-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Ridge penalty on validation data.</span> September 1998–December 2021, after costs, averaged across three schedules. Coefficient length is relative to OLS (c = 0). IC IR is unannualized.</caption>
  <thead>
    <tr><th>Penalty $c$</th><th>Coefficient size</th><th>Mean daily IC</th><th>IC IR</th><th>Volatility</th><th>Sharpe</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">0</th><td>100%</td><td>0.0466</td><td>0.558</td><td>7.37%</td><td>0.99</td></tr>
    <tr><th scope="row">0.01</th><td>82%</td><td>0.0472</td><td>0.557</td><td>7.50%</td><td>0.99</td></tr>
    <tr class="selected-rule"><th scope="row">0.1</th><td>43%</td><td>0.0481</td><td>0.534</td><td>8.05%</td><td>0.98</td></tr>
    <tr><th scope="row">1</th><td>16%</td><td>0.0473</td><td>0.483</td><td>8.78%</td><td>0.91</td></tr>
    <tr><th scope="row">10</th><td>4%</td><td>0.0466</td><td>0.455</td><td>9.23%</td><td>0.82</td></tr>
    <tr><th scope="row">100</th><td>0.5%</td><td>0.0465</td><td>0.448</td><td>9.37%</td><td>0.78</td></tr>
  </tbody>
</table>

I use $c=0.1$, which has the highest validation IC, the most direct measure
of how well a score ranks the target; its Sharpe is within 0.01 of the best.
It's a choice among near-equals, though: the three lightest penalties differ
in the third decimal of IC, and OLS has the higher IC IR and the lower
volatility. I was a bit surprised that OLS does as well as Ridge here. I'd
still keep a little shrinkage, though that's me being careful more than
something these numbers show.

## Results
{: #prediction-quality-and-portfolio-results }

<table id="table-3" class="research-table comparison-table ic-summary-table">
  <caption><span class="caption-number">Table 3.</span> <span class="caption-title">Cross-sectional ranking quality.</span> Daily rank IC and its unannualized mean-to-standard-deviation ratio. Twenty-session outcomes overlap. The last complete target date is 28 April 2026.</caption>
  <thead>
    <tr><th>Score</th><th>Mean daily IC</th><th>IC SD</th><th>IC IR</th></tr>
  </thead>
  <tbody>
    <tr class="period-heading"><th colspan="4">Validation · September 1998–December 2021</th></tr>
    <tr><th scope="row">Equal-weight</th><td>0.0467</td><td>0.1049</td><td>0.445</td></tr>
    <tr><th scope="row">OLS</th><td>0.0466</td><td>0.0834</td><td>0.558</td></tr>
    <tr><th scope="row">Ridge</th><td>0.0481</td><td>0.0900</td><td>0.534</td></tr>
    <tr class="period-heading"><th colspan="4">Later · January 2022–April 2026</th></tr>
    <tr><th scope="row">Equal-weight</th><td>0.0384</td><td>0.1337</td><td>0.287</td></tr>
    <tr><th scope="row">OLS</th><td>0.0412</td><td>0.1087</td><td>0.379</td></tr>
    <tr><th scope="row">Ridge</th><td>0.0422</td><td>0.1218</td><td>0.346</td></tr>
  </tbody>
</table>

The regressions rank stocks about as well as equal weights on average, and
more steadily from day to day (Table 3). Through 2021 Ridge's mean IC, 0.048,
is close to the equal-weight score's 0.047, but its day-to-day variation is
smaller, so the IC IR is 0.53 against 0.45. After 2021 the gap in mean IC is a
little wider, 0.042 against 0.038.

Figure 3 shows annual return and volatility, before costs, for equal-weighted deciles of each model’s score. If the ranking works, returns should climb from left to right.

{% include blog-chart.html id="figure-3" chart="deciles" source="/assets/combining-predictors/deciles.json?v=2" base="/assets/combining-predictors/decile-returns" mobile="/assets/combining-predictors/decile-returns_mobile" version="1" label="Ridge and equal-weight score decile returns are broadly increasing through 2021. After 2021 the bottom deciles lag, while return ordering largely disappears above decile 3." %}

<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Returns by score decile.</span> Decile 10 holds the highest scores. Portfolios are equally weighted and trade at the next close. Results average three schedules before costs.</p>

Through 2021 returns rise with the score: Ridge's deciles go from about 3% a year to 16%, and the top decile's Sharpe ratio is 0.90
against 0.26 at the bottom. Equal weights reach almost the same top-decile
Sharpe, 0.89, with less return and less volatility.

The same deciles sort volatility more cleanly than return. For both scores
volatility falls steadily from around 30% in decile 1 to 16–18% in decile 10.
So, just as the target hinted, much of what these scores learn is a volatility
sort.

After 2021 the return ordering almost disappears above decile 3, and most of
the spread comes from the bottom decile, while the volatility sort remains.
The portfolio returns tell the same story: Ridge's daily returns correlate 0.62
with the volatility-scaled portfolio from the [low-volatility article]({% link _posts/2024-12-15-low-volatility-sizing.md %})
through 2021 and 0.78 after.

<table id="table-4" class="research-table comparison-table">
  <caption><span class="caption-number">Table 4.</span> <span class="caption-title">Net performance and trading.</span> Three-schedule means after 5 bp per dollar traded. Parentheses show the schedule range of Sharpe. Beta is relative to the Russell 1000.</caption>
  <thead>
    <tr><th>Score</th><th>Net return</th><th>Volatility</th><th>Sharpe</th><th>Max drawdown</th><th>Market beta</th><th>Gross exposure</th><th>Two-way turnover / year</th></tr>
  </thead>
  <tbody>
    <tr class="period-heading"><th colspan="8">Validation · September 1998–December 2021</th></tr>
    <tr><th scope="row">Equal-weight</th><td>7.35%</td><td>9.20%</td><td>0.82<br><small>(0.74–0.93)</small></td><td>−24.9%</td><td>0.11</td><td>134%</td><td>25.9×</td></tr>
    <tr><th scope="row">OLS</th><td>7.29%</td><td>7.37%</td><td>0.99<br><small>(0.90–1.05)</small></td><td>−18.7%</td><td>0.09</td><td>139%</td><td>29.0×</td></tr>
    <tr><th scope="row">Ridge</th><td>7.88%</td><td>8.05%</td><td>0.98<br><small>(0.89–1.16)</small></td><td>−19.8%</td><td>0.10</td><td>138%</td><td>28.4×</td></tr>
    <tr class="period-heading"><th colspan="8">Later · January 2022–May 2026</th></tr>
    <tr><th scope="row">Equal-weight</th><td>5.50%</td><td>11.44%</td><td>0.52<br><small>(0.45–0.61)</small></td><td>−10.7%</td><td>0.07</td><td>131%</td><td>21.4×</td></tr>
    <tr><th scope="row">OLS</th><td>6.13%</td><td>9.18%</td><td>0.69<br><small>(0.67–0.73)</small></td><td>−8.5%</td><td>0.06</td><td>134%</td><td>25.9×</td></tr>
    <tr><th scope="row">Ridge</th><td>7.12%</td><td>10.16%</td><td>0.73<br><small>(0.67–0.83)</small></td><td>−9.4%</td><td>0.07</td><td>132%</td><td>24.4×</td></tr>
  </tbody>
</table>

Through 2021 the learned weights have the higher Sharpe (Table 4). Ridge's is
0.98 against 0.82 for equal weights, with a higher return, lower volatility
and a shallower drawdown, and OLS does about as well.

After 2021 both Sharpe ratios fall and the gap is of similar size: Ridge's
Sharpe is 0.73 against 0.52, with a higher return and lower volatility.
Ridge's return falls from 7.9% to 7.1% a year and its volatility rises from 8%
to 10%.

A block bootstrap of the combined daily returns puts Ridge's Sharpe
advantage at about 0.2 in both periods, with 95% intervals from roughly zero
to 0.4, so I wouldn't lean on its size.

Trading costs would have to be several times what I charge to close the gap.
The learned scores trade a little more, 28× a year against 26×, and Ridge
stays ahead of equal weights up to costs of about 28 bp per dollar traded
(43 bp after 2021), against the 5 bp charged here.

Figure 4 shows the Ridge and equal-weight paths and their drawdowns.

{% include blog-chart.html id="figure-4" chart="performance" source="/assets/combining-predictors/performance.json" label="Ridge and equal-weight growth and drawdowns" %}

<p class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Equal-weight and Ridge portfolio paths.</span> Growth compounds the mean daily net P&amp;L across three schedules. The dotted line marks January 2022. Table 4 compares risk-adjusted performance.</p>

Both portfolios are net long in dollars, by 35–50% of capital through 2021,
because volatility scaling gives the lower-volatility long side larger
positions. Market beta still stays near 0.1.

Both scores also lean toward larger stocks, because within the Russell 1000 larger
mostly means lower volatility. Through 2021 the stocks Ridge selects for the
long side sit on average at the 62nd market-cap percentile and its shorts at
the 31st; equal weights lean further, to the 68th and 31st, and both tilts
widen after 2021. The tilt is common to both scores, so it is unlikely to explain Ridge's advantage.
Whether to keep it is a portfolio-construction question.

## What Ridge learned
{: #reading-the-predictors }

Figure 5 shows the Ridge weights at each refit, starting with the ten
predictors that have the largest mean absolute weight. A positive weight
raises a stock's score as its rank on that predictor rises, holding the other
ranks fixed.

{% include blog-chart.html id="figure-5" chart="coefficients" refit_split=2022 source="/assets/combining-predictors/coefficients.json" label="Ridge coefficients by refit, with selectable predictors" %}

<p class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Ridge coefficients across refits.</span> The ten largest mean absolute coefficients appear first; Explore lets you choose from all 80. Each column averages three training fits and is dated by the start of its prediction block.</p>

The largest coefficient in absolute value is negative, and it belongs to a
predictor whose own IC is close to zero. That's the 10/21-day MACD, a trend
measure whose information is split between the last month and the two before.
Positive weights on the 126-day Sharpe ratio and the 12-month return favour
long, steady trends, so together these weights lean against the most recent move,
the same contrast between short and long horizons that Figure 1 shows between
the two return themes.

Elsewhere the weights mostly follow the predictors' own ICs. Short interest
relative to the day's volume, Amihud illiquidity and 5-day average true range
get negative weights, as their own ICs suggest. Share turnover and two-year
market-cap variability are the exceptions. They get positive weights although
their own ICs are negative: holding correlated neighbours fixed, their
conditional effect differs from their effect alone.

Ridge shifts a little weight between the return themes. Medium- and long-term
return takes about 36% of the absolute weight, a little more than its 33%
under equal weights; short-term return takes 16%, against 20%.

Ridge's score also changes faster. Its rank correlation with itself 15
sessions later is 0.67 through 2021, against 0.76 for equal weights, which
is why it trades more.

## The weights settle as the history grows
{: #coefficient-stability }

A weight that changes sign between refits is hard to read as something the
model learned about its predictor, so I also look at how much the whole fit
moves. Figure 6 compares the 80 coefficients at each refit with those at the
refit before, using the cosine similarity of the two coefficient vectors: 1
means the same relative weights, whatever their size. The second panel tracks
that size, the length of the coefficient vector.

{% include blog-chart.html id="figure-6" chart="stability" refit_split=2022 source="/assets/combining-predictors/coefficients.json" base="/assets/combining-predictors/refit-stability" mobile="/assets/combining-predictors/refit-stability_mobile" version="1" label="Similarity of the Ridge coefficients to the previous refit, and the size of the coefficient vector, by refit" %}

<p class="figure-caption"><span class="caption-number">Figure 6.</span> <span class="caption-title">Stability of the Ridge coefficients.</span> Cosine similarity compares each refit to the previous one. Vector length is relative to the first refit.</p>

The mix of weights settles quickly. The second refit has a similarity of 0.85
with the first, and each refit from 2012 on has a similarity of 0.98–0.99 with
its predecessor. The one step back is the 2010 refit, at 0.93: it is the first
whose training window contains the 2008 crisis and the 2009 reversal in
medium- and long-term return.

Small steps still add up. Measured against the last refit, the first has a
similarity of 0.71 and the 2010 refit 0.92, so the weights of the early 2000s
were a visibly different mix from the later ones.

The signs are steadier than that drift suggests. Of the 80 coefficients, 52
keep their sign at all twelve refits, and they carry about four fifths of the
absolute weight. The 28 that change sign at least once are about half the
size of the others, and from the 2010 refit on about 95% of the signs match
the last refit's.

The coefficients also shrink: the vector at the last refit is about half as
long as at the first. The 12-month return's weight falls from 0.015 to 0.003
and Amihud illiquidity's from −0.022 to −0.008. The penalty is fixed relative
to the sample size, so the shrinkage comes from the data: most likely a
relationship that held in part of the history is averaged with the years in
which it was weaker.

The composition moves the way Figure 1 would suggest. Volatility's share of
the absolute weight rises from 16% at the first refit to 25% at the last, and
short-term return's falls from 19% to 14%.

Much of this stability is built into the expanding window. The second
training window is two thirds longer than the first, while the last refit adds
less than a tenth to its history, so late refits could not move far even if a
relationship changed. That is the trade-off I accepted in Figure 2: weights
that move slowly and are easy to read, and that would be slow to follow a
relationship that changed.

## What learning the weights buys

I got more from estimating the weights jointly than from tuning the penalty.
At the light end the penalty hardly mattered. Still, I wouldn't oversell the joint estimation,
since the interval for its lead over equal weights starts near zero in
both periods.
The lightly penalized Ridge and OLS rankings had similar Sharpe ratios, and
a heavy penalty moved the Ridge score back toward equal weights.

The rankings also tell me what the Sharpe target is picking up. Both favoured
larger, lower-volatility stocks, and their deciles sorted volatility more
clearly than return. I use Ridge as the linear reference when I test
[other ways to rank stocks with the same inputs]({% link _posts/2026-11-21-equity-model-comparison.md %}).

## References

- Medium- and long-term return (momentum): Jegadeesh and Titman (1993), *Returns to Buying Winners and Selling Losers*; Da, Gurun and Warachka (2014), *Frog in the Pan*.
- Short-term return (reversal): Jegadeesh (1990), *Evidence of Predictable Behavior of Security Returns*; Lehmann (1990), *Fads, Martingales, and Market Efficiency*.
- Volatility: Ang, Hodrick, Xing and Zhang (2006), *The Cross-Section of Volatility and Expected Returns*; Baker, Bradley and Wurgler (2011), *Benchmarks as Limits to Arbitrage*; Bali, Cakici and Whitelaw (2011), *Maxing Out*.
- Size: Banz (1981), *The Relationship Between Return and Market Value of Common Stocks*; Asness et al. (2018), *Size Matters, If You Control Your Junk*; Amihud (2002), *Illiquidity and Stock Returns*.
- Trading activity: Lee and Swaminathan (2000), *Price Momentum and Trading Volume*.
- Market correlation: Frazzini and Pedersen (2014), *Betting Against Beta*; Asness et al. (2020), *Betting Against Correlation*.
- Short interest: Boehmer, Jones and Zhang (2008), *Which Shorts Are Informed?*; Hong et al. (2015), *Days to Cover and Stock Returns*.

[^fitting]: I refit about every two and a half years, starting from three and a half years of history, with a one-month gap before each prediction block. Each fit averages three models trained on interleaved dates, and a missing predictor value takes its date-and-sector mean.
