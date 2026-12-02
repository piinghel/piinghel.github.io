---
layout: post
interactive_charts: true
title: "Managing Momentum Crashes: A Comparison of Different Approaches"
description: "Three ways to make a Ridge strategy's momentum exposure depend on market conditions: change the scores, let the regression learn, or cap the portfolio. Validation results and the 2022–May 2026 test period."
permalink: /quants/momentum-crashes-ridge.html
toc: true
date: 2026-09-30
last_modified_at: 2026-12-02
categories: ["Portfolio construction"]
article_label: Portfolio construction · Momentum crashes
github_repositories:
  - label: Research materials
    url: https://github.com/piinghel/momentum-crash-study
---

In the spring of 2009, the long side of a Russell 1000 momentum portfolio gained 13% from 9 March to 29 May, but the stocks sold short gained 134%, so the long–short portfolio lost 57%.

About fifteen of the [Ridge model’s 80 predictors]({% link _posts/2025-02-09-combining-predictors.md %}#the-predictors) measure price trends, so momentum is part of the forecast by design. On momentum’s 30 worst trading days from September 1998 through December 2021, Ridge lost a total of 15.5 points of capital. I wanted to know how much momentum exposure to keep when its risk rises, and how much return a smaller position would give up in other periods.

## The short side of a momentum crash

At each month end I rank Russell 1000 stocks by their return over the past year, skipping the most recent month, and equal-weight the top and bottom deciles. The long–short portfolio is winners minus losers (WML). [Figure 1](#figure-1) shows what each side did in that rebound. Both groups rose, and the losers rose far more, so a short seller was on the wrong side of that rally.

<div id="figure-1" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/momentum-crashes-ridge/rebound" mobile="/assets/momentum-crashes-ridge/rebound_mobile" alt="Spring 2009 gross returns. Winners gained 13%, losers gained 134%, and the long–short portfolio lost 57%." version="1" %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">The March–May 2009 rebound.</span> Each path starts at 100 at the 6 March close and compounds daily returns through 29 May. The losers line shows the stocks’ return before shorting.</p>

Daniel and Moskowitz found the same pattern in US data going back to the 1920s. Fourteen of the fifteen worst months for momentum followed a negative two-year market return, and in all fifteen the market rose.[^dm] One explanation is that after a long decline, equity in a distressed firm can behave like a call option on its assets, so a recovery that modestly improves the firm’s prospects can more than double the value left for shareholders. Those are precisely the stocks a momentum portfolio may have sold short.

## Sizing a standalone momentum portfolio

The winners and losers are fixed at each month-end, and I compare two ways of sizing them. *Portfolio scaling* starts with equal weights and adjusts the size of the whole long–short portfolio. *Stock sizing* starts with smaller allocations to more volatile names. Both rules then get the same 12% annual portfolio volatility target and the same exposure limits, so they differ only in the starting weights.

Let $$b_{i,t}$$ be stock $$i$$’s starting weight at month-end $$t$$, positive for longs and negative for shorts. With equal weights, each stock has absolute weight $$1/N_L$$, where $$N_L$$ is the number of stocks on its side. For stock sizing, I apply the [low-volatility study’s allocation rule]({% link _posts/2024-12-15-low-volatility-sizing.md %}#sizing-the-two-portfolios) to the names on each side:

$$
\begin{aligned}
a_{i,t}
  &= \min\!\left(0.04,\frac{0.20}{N_L\max(0.05,\widehat{\sigma}_{i,t})}\right),\\
|b_{i,t}|
  &= \frac{a_{i,t}}{\max\!\left(1,\sum_{j\in L}a_{j,t}\right)}.
\end{aligned}
$$

Here $$L$$ is the long or short leg and $$\widehat{\sigma}_{i,t}$$ is the standard deviation of the stock’s last 60 daily returns, annualized by $$\sqrt{252}$$. The 20% reference sets the starting weight, with a 5% floor on the stock’s volatility estimate. In a 100-stock leg, a stock at 40% volatility starts at 0.5% of capital before the leg limit and portfolio scaling.

For either rule, let $$r_d$$ be the return on day $$d$$ of the starting weights in effect that day. At each month-end $$t$$ I estimate the next month’s risk from the last 126 sessions, following Barroso and Santa-Clara ([Momentum Has Its Moments](https://doi.org/10.1016/j.jfineco.2014.11.010)). I then scale both legs by the same multiplier.

$$
\begin{aligned}
\widehat{\sigma}_t
  &= \sqrt{\frac{252}{126}\sum_{j=0}^{125}r_{t-j}^{\,2}},\\
\ell_t
  &= \min\!\left(\frac{0.12}{\widehat{\sigma}_t},
                 \frac{0.04}{M_t},\frac{1}{G_t}\right),\\
w_{i,t} &= \ell_t b_{i,t}.
\end{aligned}
$$

Here $$M_t$$ is the largest absolute starting weight and $$G_t$$ is the larger of the two legs’ gross starting weights. The multiplier $$\ell_t$$ aims for 12% annual volatility while keeping each stock within 4% of capital and each leg within 100%. At 24% ex ante volatility, it halves every position if neither limit requires a larger cut. The final weights $$w_{i,t}$$ apply to the following month’s daily returns.

This only works if the last six months’ volatility says something about the next month’s. And positions change once a month, so a volatility jump just after a month-end isn’t acted on until the next one.

[Figure 2](#figure-2) compares the two volatility-targeted rules with the original equal-weight portfolio at 100% exposure per side. These are gross factor backtests: each day applies the weights set at the prior month-end, missing stock returns count as zero, daily stock returns are clipped at −90% and +500%, and cash earns zero.

<div id="figure-2" class="research-figure responsive-figure">
  {% include blog-chart.html chart="crash" source="/assets/momentum-crashes-ridge/crash-2009.json?v=8" base="/assets/momentum-crashes-ridge/spread" mobile="/assets/momentum-crashes-ridge/spread_mobile" version="3" label="Gross growth and drawdown of equal-weight Russell 1000 momentum and two sizing rules with a common 12% volatility target, September 1998 to May 2026." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Growth and drawdown of long–short momentum.</span> The vertical line marks January 2022. All paths are before trading costs. Both panels reset at the start of the selected period, so select the 2009 rebound to compare losses over the same dates. The winner and loser buttons show the returns from owning either decile.</p>

I’d keep the plain equal-weight portfolio only as a benchmark, since a 77.7% drawdown is too deep to hold at full size. Its two legs had the same dollars but not the same risk: the loser stocks ran at 33% annual volatility, against 25% for the winners.

The market betas differed too, 1.38 for the losers and 1.09 for the winners, from daily returns against the Russell 1000 over the full sample. So an equal-dollar portfolio was short more market exposure than it was long. Sizing the stocks on each side separately is a simple way to account for that imbalance, while Barroso and Santa-Clara’s approach tackles the risk of the long–short portfolio as a whole.

In spring 2009 the two rules cut the loss by about the same amount, from 57.3% at full exposure to 16.7% with portfolio scaling and 16.5% with stock sizing.

They got there with quite different positions. Portfolio scaling held about 22 cents per dollar on each side, while stock sizing held 74 cents long and 28 cents short on average.

Over September 1998–May 2026, realized volatility was 12.7% for portfolio scaling and 11.3% for stock sizing. The exposure limits bound more often for stock sizing: they kept ex ante volatility below target in 155 of 333 months, against 56 for portfolio scaling.

The full sample doesn’t rank the two rules. Stock sizing had the higher gross Sharpe, 0.58 versus 0.50, and the deeper maximum drawdown, 32.8% versus 29.2%. Equal weights compounded faster after 2021, at 16.1% a year against 10.1% and 10.7% for the two scaled rules.

## Scaling the whole Ridge portfolio

A standalone momentum strategy has only one trade to resize. In a portfolio that combines momentum with dozens of other predictors, cutting every position will also cut the other bets. [Moreira and Muir](https://www.nber.org/papers/w22208) studied sizing by inverse variance, which reduces exposure faster than volatility targeting. [Daniel and Moskowitz](https://doi.org/10.1016/j.jfineco.2015.12.002) also allowed the expected momentum premium to change with market conditions. Both ideas give a reason to vary exposure, but the choice of *which positions* to resize still matters for Ridge.

The [Ridge portfolio]({% link _posts/2026-08-29-joint-sizing.md %}) already has a 7% annual volatility budget at rebalance. I compared two additional rules that multiply the whole portfolio’s daily net return by a single weight. The first uses the portfolio’s own volatility:

$$
\ell_t=\min\!\left(1,\frac{M_{t-1}}{\widehat\sigma_{t-1}}\right).
$$

Here $$\widehat\sigma_{t-1}$$ is the annualized standard deviation of the portfolio’s previous 63 daily returns and $$M_{t-1}$$ is its expanding historical median. If volatility doubles relative to that median, the rule holds half the portfolio. Over 1998–2021 it cut realized volatility from 7.0% to 6.1%, and Sharpe was 1.37 against the baseline’s 1.32.

The second rule uses $$\ell_t=1/g_t^2$$, where $$g_t$$ measures the volatility of the long–short momentum portfolio relative to its history, as defined below. It cut realized volatility to 4.9%, with a Sharpe of 1.36. Both comparisons scale the baseline’s net daily returns and omit the additional trading costs of changing exposure. So both mostly cut risk; Sharpe is a few hundredths higher before those costs.

Scaling every position also cuts exposure to the other predictors in Ridge. That matters here because even on days when momentum volatility exceeded twice its historical median, the baseline portfolio still had a positive Sharpe of 0.69. So I tried something narrower: I kept the portfolio’s risk budget and changed how much past returns could influence its holdings.

## Three ways to reduce the momentum tilt

I rank stocks across the universe on their past return from 12 months ago to one month ago, on a scale from −1 to 1. For each stock I subtract its sector’s average rank to get $$m_{i,t}$$. The portfolio’s momentum tilt per dollar of gross exposure is

$$
T_t=\frac{\sum_i w_{i,t}\,m_{i,t}}{\sum_i |w_{i,t}|}.
$$

Here $$w_{i,t}$$ is the signed position in stock $$i$$ on day $$t$$. A long in a stock ranked above its sector average and a short in one ranked below it both add to the tilt. The baseline tilt averaged 0.33 in calm markets and reached 0.45 in the months after the March 2009 low. Between refits, Ridge gives each trend predictor a fixed coefficient, so nothing in the forecast reacts when momentum risk rises. [Table 1](#table-1) lists three places to add that response.

<table id="table-1" class="research-table settings-table approach-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Where each rule changes the portfolio.</span></caption>
  <thead><tr><th>Approach</th><th>What changes when risk rises</th></tr></thead>
  <tbody>
    <tr><th scope="row">Score overlay</th><td>Reduce the advantage a stock gets in the ranking from being a past winner. The optimizer then sizes the revised scores.</td></tr>
    <tr><th scope="row">Learned interactions</th><td>Let Ridge estimate a different sensitivity to each trend predictor as market conditions change. It can also increase momentum exposure in calm markets.</td></tr>
    <tr><th scope="row">Optimizer cap</th><td>Keep the stock scores and tighten the limit on the portfolio’s overall momentum tilt. The optimizer can still hold an individual winner if other positions offset its exposure.</td></tr>
  </tbody>
</table>

### Adjusting the scores

For the score adjustment, I compare the equal-weight momentum portfolio’s 126-session volatility $$\sigma_t$$ with its expanding median $$M_t^{\rm mom}$$. I smooth that comparison so that a single volatile session changes the adjustment gradually:

$$
\begin{aligned}
u_t&=\max(1,\sigma_t/M_t^{\rm mom}),\\
g_t&=\tfrac23 g_{t-1}+\tfrac13 u_{t-1}.
\end{aligned}
$$

The first line uses the annualized root mean square of daily long–short returns, as in the portfolio scaling rule above. The second is a five-session-span exponential average, and on day $$t$$ it uses returns only through the previous close.

If expected momentum returns stay constant, inverse-variance sizing keeps the fraction $$1/g_t^2$$ of the exposure, and I apply the same fraction to the part of the Ridge score that favours winners. That “if” matters: when momentum is volatile and still earning, the rule gives up return. And since $$u_t$$ is floored at one, it only ever cuts.

On each date I regress the Ridge scores $$y_i$$ on the sector-demeaned momentum ranks $$m_i$$ across stocks. The slope $$\beta_t$$ measures the score advantage associated with a higher momentum rank. The adjusted score is

$$
y'_i=y_i-\left(1-\frac{1}{g_t^2}\right)\max(\beta_t,0)\,(m_i-\bar m).
$$

The positive-part term preserves a ranking that already favours losers. At the end of 2008, $$g_t$$ was about four, so the rule would remove 94% of any positive linear momentum component. The removal is linear in one momentum rank, so whatever Ridge’s trend predictors contribute beyond that rank stays in the scores, and the optimizer can still choose past winners or losers for other reasons. [Removing Style Bets from a Ridge Forecast]({% link _posts/2026-10-26-ridge-style-removal.md %})

### Letting Ridge learn the adjustment

The second approach changes the forecasts themselves. I add one interaction for each of the fifteen trend predictors. If a predictor has coefficient $$\beta_k$$, its effective weight becomes $$\beta_k+\gamma_k(s_t-\bar s)$$. The new coefficient $$\gamma_k$$ tells us how the weight changes as conditions move away from the training-period average $$\bar s$$.

Ridge estimates $$\gamma_k$$ from the training window like any other coefficient, so the adjustment is whatever the stressed periods in that window support.

The interaction state combines market risk, momentum risk and a two-year market decline. Before lagging and smoothing, the three inputs have equal weight:

$$
a_t=\tfrac13\left[V(p_t^{\rm mkt})+V(p_t^{\rm mom})+D_t\right].
$$

The two $$p$$’s are the historical percentile ranks of 21-session market volatility and 126-session momentum volatility through day $$t$$. Each runs from zero to one. For either rank $$p$$, set $$x=\min(1,\max(0,(p-0.50)/0.40))$$ and $$V(p)=x^2(3-2x)$$. A volatility reading at the median contributes zero, one at the 70th percentile contributes 0.5, and one at or above the 90th contributes one. The indicator $$D_t$$ equals one if the market lost money over the past 504 sessions and zero otherwise.

I take the same lagged exponential average of $$a_t$$ to get $$s_t$$. Within each training window I centre the state and rescale each interaction to the dispersion of its base predictor so the Ridge penalty treats them comparably. I chose this combination on the validation results.

The interactions differ from the other two rules in more than one way: the state also uses market volatility and the two-year decline, it moves fifteen coefficients instead of one tilt, and it can add momentum as well as cut it. So a gap between them can’t be put down to any one of those.

### Limiting the tilt in the optimizer

The third approach uses the same volatility ratio as the score overlay, so it rests on the same assumption. I set the largest absolute tilt to $$0.45/g_t^2$$. The starting value of 0.45 comes from the baseline portfolio. In calm markets its tilt was within that limit on 90% of the validation observations, so the cap rarely binds until momentum volatility rises. At twice normal momentum volatility the limit tightens to about 0.11. An attractive stock can keep its score, but the optimizer may have to reduce its weight or offset it elsewhere in the portfolio. The overlay shrinks the momentum part of every score; the cap does nothing until the tilt would exceed the limit.

## Protection paid off mainly in two years

Each backtest holds 75 longs and 75 shorts, trades at the next close and charges 5 basis points per dollar traded. I keep the Ridge portfolio’s volatility budget, rank buffer and turnover penalty. At each historical refit, Ridge used only the information then available.

The Ridge portfolios rebalance every three weeks. Which week a rebalance happens to fall in shouldn’t decide the result, so I run three copies that start a week apart, compute each statistic on each copy and report the average of the three. Returns and drawdowns come from each copy’s compounded path, and Sharpe uses a zero cash return. Added P&L is the exception: it sums daily net return differences against the baseline in points of capital.

I chose the controls on September 1998–December 2021, including the definition of market conditions and how momentum is cut. The Sharpe differences in [Table 2](#table-2) are point estimates from that same history, so they partly reflect those choices.

<table id="table-2" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Validation-period performance.</span> September 1998–December 2021. Three-schedule means after 5 bp per dollar traded.</caption>
  <thead>
    <tr><th>Rule</th><th>Net Sharpe</th><th>Net return</th><th>Net vol.</th><th>Max drawdown</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">Baseline</th><td>1.32</td><td>9.4%</td><td>7.0%</td><td>−15.5%</td></tr>
    <tr><th scope="row">Score overlay</th><td>1.54</td><td>10.6%</td><td>6.7%</td><td>−11.9%</td></tr>
    <tr><th scope="row">Learned interactions</th><td>1.55</td><td>11.5%</td><td>7.2%</td><td>−13.3%</td></tr>
    <tr><th scope="row">Optimizer cap</th><td>1.47</td><td>10.1%</td><td>6.7%</td><td>−11.4%</td></tr>
  </tbody>
</table>

[Figure 3](#figure-3) first compares Ridge with the score overlay within each momentum-volatility group, and then all three controls across rebalance schedules. The overlay’s validation Sharpe was 1.54 against the baseline’s 1.32.

Most of that difference came when the long–short momentum portfolio was already volatile. In the highest-volatility group, about a quarter of trading days, Sharpe rose from 0.69 to 1.39. The baseline still earned money in this group, and excluding 2009 lifts its Sharpe to 0.93.

On the 30 worst momentum days, the overlay lost 1.9 points of capital against the baseline’s 15.5.

<div id="figure-3">
<div id="risk-buckets" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/momentum-crashes-ridge/sharpe-by-state" mobile="/assets/momentum-crashes-ridge/sharpe-by-state_mobile" alt="Baseline and score overlay net Sharpe ratios by momentum volatility. Calm, 1.52 and 1.51. Elevated, 1.63 and 1.74. High, 1.57 and 1.59. Extreme, 0.69 and 1.39." version="3" %}
</div>
<div class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/momentum-crashes-ridge/sharpe-by-rule" mobile="/assets/momentum-crashes-ridge/sharpe-by-rule_mobile" alt="Validation-period Sharpe ratio and maximum drawdown for the baseline, score overlay, learned interactions and optimizer cap, with ranges across schedules." version="4" %}
</div>
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Validation performance.</span> Above, Sharpe by lagged momentum volatility, with each group’s share of days. The open circle is the original portfolio and the diamond the score overlay, so a diamond farther right means a higher net Sharpe. Below, points show the three-schedule means and lines span the individual schedules. Drawdown is the magnitude of the peak-to-trough loss.</p>

The overlay added 24 points of capital in the validation period. About 15 came in 2009, and 2009 and 2020 together supplied 85% of the gain, so the validation result rests largely on two rebounds.

Cutting early also cost money before it paid off. In 2008 the rule gave up about 3.5 points while momentum was volatile and still earning, and in 2020 it again reduced exposure before the reversal arrived.

The learned interactions got to a Sharpe close to the overlay’s by a different route. They took more risk in calm markets, averaging a momentum tilt of 0.45 there against the baseline’s 0.33, and they earned more than the overlay with a deeper drawdown. The cap had the shallowest drawdown of the three, 11.4%, and the smallest validation Sharpe increase, from 1.32 to 1.47.

## The cost of protection after 2021

From January 2022 I kept the three control rules fixed. The portfolios carried their existing positions across the boundary, and Ridge continued to refit on schedule using data available at each date. [Figure 4](#figure-4) shows what each rule earned relative to baseline Ridge, starting with the first backtest trades in September 1998. A rising line means the adjusted portfolio earned more than baseline Ridge over that stretch.

<div id="figure-4" class="research-figure responsive-figure">
  {% include blog-chart.html chart="added" source="/assets/momentum-crashes-ridge/value-added.json?v=10" base="/assets/momentum-crashes-ridge/value-added" mobile="/assets/momentum-crashes-ridge/value-added_mobile" version="5" label="Cumulative net return differences against Ridge, September 1998 to May 2026. Shading marks the period with fixed crash-control rules." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Cumulative P&amp;L relative to Ridge.</span> Lines sum daily net return differences in points of capital, averaged across schedules. Shading begins when the crash-control rules were held fixed in January 2022. Select the later period to reset the difference to zero at the end of 2021 and see what each rule added from then on.</p>

<table id="table-3" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 3.</span> <span class="caption-title">Performance from January 2022 to May 2026.</span> Three-schedule means after 5 bp per dollar traded.</caption>
  <thead><tr><th>Rule</th><th>Net Sharpe</th><th>Net return</th><th>Max drawdown</th><th>Added P&amp;L</th></tr></thead>
  <tbody>
    <tr><th scope="row">Baseline</th><td>0.87</td><td>6.37%</td><td>−7.31%</td><td>0.00</td></tr>
    <tr><th scope="row">Score overlay</th><td>0.71</td><td>4.85%</td><td>−6.89%</td><td>−6.50</td></tr>
    <tr><th scope="row">Learned interactions</th><td>1.07</td><td>8.19%</td><td>−6.21%</td><td>+7.42</td></tr>
    <tr><th scope="row">Optimizer cap</th><td>0.71</td><td>4.86%</td><td>−6.30%</td><td>−6.40</td></tr>
  </tbody>
</table>

Once the rules were fixed, the two that can only cut the tilt cost money. Both the overlay and the cap gave up about 6.5 points of capital relative to Ridge, although both had shallower drawdowns. The equal-weight momentum portfolio earned 16.1% a year before costs in this later period, which is probably why cutting exposure was expensive.

The learned interactions went the other way and added 7.42 points, of which 6.67 came in 2023 alone. The three schedules share that same market history, so this is mostly one year’s result.

## What the protection bought

The score overlay reduced Ridge’s losses during the 2009 and 2020 rebounds. From January 2022 through May 2026 it cost 6.5 points of capital relative to the original portfolio. In effect it works like insurance: it paid off in two rebounds and costs return in between. It triggers on elevated volatility, which can show up months before a reversal, while the trend is still paying.

The learned interactions also increased momentum exposure in calm markets. Their gains after 2021 show how they performed when momentum earned high returns, and that period provides little evidence about their protection in a crash. The whole-portfolio rules remain a useful benchmark here: their validation results show how much risk a simpler position cut removed, although the later comparison covers only the three targeted rules.

## References

Kent Daniel and Tobias J. Moskowitz,
[*Momentum Crashes*](https://doi.org/10.1016/j.jfineco.2015.12.002),
*Journal of Financial Economics* 122, 2016, 221–247.

Pedro Barroso and Pedro Santa-Clara,
[*Momentum Has Its Moments*](https://doi.org/10.1016/j.jfineco.2014.11.010),
*Journal of Financial Economics* 116, 2015, 111–120.

Alan Moreira and Tyler Muir,
[*Volatility-Managed Portfolios*](https://www.nber.org/papers/w22208),
*Journal of Finance* 72, 2017, 1611–1644.

[^dm]: Daniel and Moskowitz (2016), Tables 1–2 and Section 2.3; value-weighted CRSP deciles, 1927–2013.
