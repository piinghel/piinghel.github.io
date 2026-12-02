---
layout: post
interactive_charts: true
title: "Performance Attribution, Part 1: What the Portfolio Is Paid For"
description: "How stock characteristics and market exposure contribute to the portfolio's return and risk, and how that has changed since 1999."
permalink: /quants/portfolio-attribution.html
toc: true
date: 2026-09-09
last_modified_at: 2026-12-02
categories: ["Risk & attribution"]
article_label: Performance attribution · Part 1 of 2
series_id: performance-attribution
series_order: 1
---

<link rel="stylesheet" href="/assets/css/performance-attribution.css?v=8">

A long–short portfolio earns something from the market and something from the kinds of stocks it holds. From 26 January 1999 to 27 May 2026 the calibrated Ridge portfolio made 9.07 points of fixed capital a year after trading fees. I wanted to know how much of that came from the market and how much from the kinds of stocks it holds.

I use the [stock-shrinkage backtest]({% link _posts/2026-11-20-factor-risk-sizing.md %}#trading-with-a-calibrated-risk-budget) that targeted 7% annual volatility after calibrating the covariance estimates against recent realized risk, and use the seven-style factor model to attribute its P&L and its day-to-day swings.

## The longs carry the portfolio
{: #the-portfolio }

The longs made the money and the shorts gave some of it back. Figure 1 adds up each leg’s daily contributions in points of fixed capital. Over the full period the longs contributed 364.97 points and the shorts cost 73.80.

Trading fees took another 43.72, leaving 247.45 points net. The economic case for the shorts is that they can offset losses on the longs when the market falls, and [Part 2]({% link _posts/2026-09-09-short-book-rebounds.md %}) looks at whether they did.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="performance" source="/assets/portfolio-attribution/calibrated/performance.json" base="/assets/portfolio-attribution/calibrated/whole-history" mobile="/assets/portfolio-attribution/calibrated/whole-history_mobile" version="1" label="Cumulative long, short and net Ridge P&L over the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Cumulative P&amp;L by leg.</span> The legs are before trading fees. The net line combines them and deducts fees. A declining short line means the shorts lost money.</p>

### P&L conventions
{: #pnl-conventions }

The portfolio rebalances every three weeks. Which week a rebalance happens to fall in shouldn’t decide the result, so it runs as three schedules that start a week apart, each with a third of the capital. Here I attribute the combined portfolio: each day I average the three schedules’ P&L and exposures into one daily path, and every P&L figure, exposure and variance share in this article comes from that path.

One P&L point is 1% of fixed capital, and Figure 1 sums daily P&L in those units. With gross leg P&L $$R_t^L$$ and $$R_t^S$$ per dollar of fixed capital, fees per dollar traded $$k_t^\ell$$ and absolute traded notional per dollar of capital $$Q_t^\ell$$, daily net P&L per dollar is

$$
R_t^{\rm net}=R_t^L+R_t^S-k_t^L Q_t^L-k_t^S Q_t^S.
$$

The headline figure is mean daily net P&L times 252 sessions, times 100 for points per year. The long and short fee rates are 7.5 and 10 bp through 2010, then 5 and 7.5 bp from 2011.

## Long and short exposures in the calibrated Ridge portfolio

To see which stocks sit behind the leg P&L, I multiply each stock’s factor loading $$b_{ij,t-1}$$ by its absolute opening weight and sum within the leg $$\ell$$.

$$
E^\ell_{j,t-1} = \sum_{i\in\ell}|w_{i,t-1}|\,b_{ij,t-1},
\qquad \ell\in\{L,S\}.
$$

The sign describes the stocks on that side, so a negative size loading on the short leg means I short smaller stocks. The short position’s sign only enters the P&L calculation. Table 1 gives the averages for each leg.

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

## How I estimate what each factor earned
{: #factor-definitions }

The holdings tell me which characteristics the portfolio owns. To estimate what each characteristic earned on a given day, I run a cross-sectional regression of the day’s close-to-close stock returns on sector indicators and style loadings known at the previous close.

$$
r_{i,t}=m_t+d_{g(i),t}+b_{i,t-1}^{\top}f_t+e_{i,t}.
$$

Here $$m_t$$ is the common market move, $$d_{g(i),t}$$ the adjustment for stock $$i$$’s sector, and $$f_t$$ the seven style returns. The vector $$b_{i,t-1}$$ contains the stock’s clipped and standardized style loadings. I fit all factor returns together by minimizing $$\sum_i q_{i,t-1}e_{i,t}^2$$ over stocks with complete inputs, where $$q_{i,t-1}$$ is the square root of prior-close market capitalization. I constrain the weighted mean sector adjustment to zero so the market intercept and the sector effects are separately identified.

A style’s factor return $$f_{j,t}$$ is the return of its [factor-mimicking portfolio]({% link _posts/2026-11-20-factor-risk-sizing.md %}#estimating-the-factor-returns), with a loading of one on that style and zero on the other factors. Multiplying it by the leg’s opening exposure gives gross factor P&L per dollar of fixed capital:

$$
\begin{aligned}
C^L_{j,t}&=E^L_{j,t-1} f_{j,t},\\
C^S_{j,t}&=-E^S_{j,t-1} f_{j,t},\\
C^B_{j,t}&=C^L_{j,t}+C^S_{j,t},
\end{aligned}
$$

where $$B$$ denotes the combined portfolio. At the average momentum exposures in Table 1, a 1% momentum factor return contributes 0.44 points on the long side and $$-(-0.71)\times 1\%=0.71\%$$ on the short side. The short side earns here because its average momentum loading is negative. In Table 2, annual P&L uses the mean of each day’s contribution, $$252\times100\,\overline{C_j^v}$$, for view $$v\in\{L,S,B\}$$.

### Market, beta style and residual volatility

I estimate each stock’s market beta and residual volatility from the same trailing 252-session regression on the Russell 1000. For the beta style, I give less weight to a slope that was estimated imprecisely:

$$
\begin{aligned}
a_i &= \frac{0.25}{0.25+v_i},\\
\beta_i^* &= 1+a_i(\widehat\beta_i-1).
\end{aligned}
$$

Here $$\widehat\beta_i$$ is the fitted slope, $$v_i$$ its estimated sampling variance and 0.25 the prior variance. If $$v_i=0.25$$, the slope is pulled halfway to one, so a fitted beta of 1.6 becomes 1.3. I clip the result at ±4 before standardizing it across stocks.

- **Market** uses the fitted common return $$m_t$$. Each covered stock has a loading of one, so the market contribution is $$m_t$$ times the net weight in covered stocks.
- **Beta style** uses that standardized beta. The portfolio’s tilt toward lower-beta stocks earns when those stocks outperform higher-beta stocks after accounting for the other factors.
- **Residual volatility** uses the log of the root-mean-square residual before standardization. Its daily factor return captures how stocks with larger residual swings performed relative to stocks with smaller swings, conditional on the other factors.

I group these three because hedging beta with lower-beta longs can leave the portfolio net long in dollars. For example, a dollar of longs at beta 0.8 and 80 cents of shorts at beta 1.0 give estimated beta exposure $$1.00\times0.8-0.80\times1.0=0$$ and leave 20 cents net long. Ridge’s shorts also have higher residual volatility. The **Market + risk styles** subtotal shows what the net dollars and both relative stock-risk tilts earned together.

### What the split assumes

The fit treats market, sector and style effects as additive and holds the opening loadings fixed over the session. Anything else, say an effect that needs two characteristics together, ends up in the unexplained line: the idiosyncratic P&L plus whatever the factor coverage misses. By construction it closes the gap to daily gross P&L, including P&L where factor coverage is missing.

Each factor return is also conditional on the other inputs. The momentum factor return is what a unit of momentum earned once the market, the sectors and the other six styles have taken their part. So a different set of styles would split the same P&L differently.

## What the portfolio earns and where it takes risk
{: #where-the-return-comes-from }

To see which bets drove the portfolio’s swings, I use covariance so a factor gets credit for moving with the portfolio and for offsetting other bets. In view $$v$$, $$C^v_{j,t}$$ is the daily contribution of factor $$j$$ and $$R_t^{v,\rm gross}$$ is the corresponding gross P&L per dollar of fixed capital.

$$
\operatorname{Share}_{j}^{v}
  = \frac{\operatorname{Cov}_t(C^v_{j,t},R_t^{v,\rm gross})}
         {\operatorname{Var}_t(R_t^{v,\rm gross})}.
$$

The daily contributions, including the remainder, add to gross P&L, so their covariances with gross P&L add to gross variance. For the market + risk styles subtotal, I sum its three daily P&L series before calculating the share. A negative share means the component dampened realized fluctuations, and a share can exceed 100% when other components provide an offset. Table 2 puts annual gross P&L beside these shares for each leg and for the portfolio.

<div class="research-table-scroll" markdown="0">
<table id="table-2" class="research-table comparison-table compact-table attribution-summary">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Full-period gross P&amp;L and variance attribution.</span> P&amp;L is in annual points of capital. Each variance share uses the gross variance of its own leg or combined portfolio.</caption>
  <colgroup><col></colgroup><colgroup span="3"></colgroup><colgroup span="3"></colgroup>
  <thead>
    <tr><th scope="col" rowspan="2">Driver</th><th scope="colgroup" colspan="3">Gross P&amp;L</th><th scope="colgroup" colspan="3">Variance share</th></tr>
    <tr><th scope="col">Long</th><th scope="col">Short</th><th scope="col">Portfolio</th><th scope="col">Long</th><th scope="col">Short</th><th scope="col">Portfolio</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">Market</th><td>+8.63</td><td>−6.29</td><td>+2.35</td><td>101.5%</td><td>72.1%</td><td>14.5%</td></tr>
    <tr><th scope="row">Beta style</th><td>−0.23</td><td>−0.03</td><td>−0.25</td><td>−5.7%</td><td>7.1%</td><td>4.2%</td></tr>
    <tr><th scope="row">Residual volatility</th><td>+0.42</td><td>+0.11</td><td>+0.53</td><td>0.3%</td><td>5.4%</td><td>8.5%</td></tr>
    <tr class="attribution-subtotal"><th scope="row">Market + risk styles subtotal</th><td>+8.82</td><td>−6.20</td><td>+2.62</td><td>96.1%</td><td>84.6%</td><td>27.2%</td></tr>
    <tr><th scope="row">Momentum</th><td>+0.58</td><td>+1.64</td><td>+2.22</td><td>0.7%</td><td>2.9%</td><td>31.0%</td></tr>
    <tr><th scope="row">Short-term return</th><td>+1.23</td><td>+1.48</td><td>+2.72</td><td>1.2%</td><td>−0.1%</td><td>5.0%</td></tr>
    <tr><th scope="row">Short interest</th><td>−0.03</td><td>+1.55</td><td>+1.51</td><td>0.0%</td><td>2.4%</td><td>10.3%</td></tr>
    <tr><th scope="row">Size</th><td>+1.46</td><td>−1.57</td><td>−0.11</td><td>1.8%</td><td>3.5%</td><td>0.9%</td></tr>
    <tr><th scope="row">Liquidity</th><td>+0.72</td><td>−0.47</td><td>+0.24</td><td>1.0%</td><td>0.1%</td><td>1.1%</td></tr>
    <tr><th scope="row">Sectors</th><td>−0.02</td><td>−0.14</td><td>−0.16</td><td>1.1%</td><td>0.4%</td><td>5.5%</td></tr>
    <tr><th scope="row">Unexplained</th><td>+0.61</td><td>+1.01</td><td>+1.62</td><td>−1.8%</td><td>6.2%</td><td>19.1%</td></tr>
  </tbody>
  <tfoot><tr><th scope="row">Total gross</th><td>+13.38</td><td>−2.70</td><td>+10.67</td><td>100%</td><td>100%</td><td>100%</td></tr></tfoot>
</table>
</div>

The longs earned most of their P&L from the market. Their largest style gains came from buying smaller names and buying recent dips. The short side lost on the market and earned on three styles: recent bounces that faded, longer-term losers that kept lagging, and its tilt toward heavily shorted names. Together those three contributions recouped more than half the short leg’s market drag. The size contributions largely offset because both legs held smaller stocks.

The market dominates risk on each leg. Combining the legs offsets much of that market risk and reinforces the momentum bet, which accounts for nearly a third of combined variance. Reversal, the short-term return style, contributed far less variance.

In the combined portfolio the unexplained line accounts for 19.1% of variance, more than any line except momentum, and it earned 1.62 points a year. That could be idiosyncratic return or structure the seven styles miss, and the attribution can’t tell those apart.

### Uncertainty in P&L and risk shares

Momentum accounted for much more of the portfolio’s swings than reversal, yet their annual P&L was close. Before treating either result as a property of the strategy, I ask how precisely the daily regression splits the P&L and how sensitive the comparison is to the trading dates in the backtest.

#### Uncertainty in the daily factor fit

In §14.2 of *The Elements of Quantitative Investing*, Giuseppe Paleologo starts with a given set of stocks, factor loadings and realized returns. The fitted factor returns have estimation error. If the regression overstates a factor’s P&L by 20 basis points, the total assigned to the other pieces must fall by 20 basis points. With the other fitted factor returns held fixed, all 20 go to the residual. Reporting standard errors shows readers how precise the split is; see [The Elements of Quantitative Investing, §§14.2.2–14.2.3](https://www.wiley.com/en-nl/the-elements-of-quantitative-investing-p-9781394265459)

Paleologo derives the covariance of the factor-return errors for generalized least squares. Write $$X$$ for the full-rank matrix of stock loadings and $$\Omega$$ for the known covariance of the stock residuals. The covariance of the fitted factor-return error $$\widehat\theta_t-\theta_t$$ is $$(X^\top\Omega^{-1}X)^{-1}$$, and each day’s portfolio exposures turn it into a standard error for attributed P&L. I follow the same idea with the cap-based weights above. In place of a known $$\Omega$$ I estimate the covariance from each day’s fitted residuals using HC3, which allows stocks to have different residual variances and gives extra weight to residuals from stocks with high leverage in the regression.

For each day, let $$X_t$$ be the prior-close design in an identified basis, $$Q_t=\operatorname{diag}(q_{i,t-1})$$ the diagonal matrix of loss weights, and $$h_{i,t}$$ each stock’s leverage, the corresponding diagonal of the weighted hat matrix. With $$A_t=(X_t^\top Q_t X_t)^{-1}X_t^\top Q_t$$, the covariance estimate is

$$
\widehat V_t=A_t\,\operatorname{diag}\!\left(\frac{\widehat e_{i,t}^{\,2}}{(1-h_{i,t})^2}\right)A_t^\top.
$$

I express this covariance in the same market, sector and style coordinates as the attribution. For a style, the vector $$a_{j,t}$$ keeps its opening exposure on the long side, the negative of its opening exposure on the short side, or their sum for the portfolio, as in the P&L formula above. Other entries are zero. A group keeps all its exposures and their covariance terms. The remainder uses the negative of the full exposure vector, since gross P&L is fixed. The same factor return estimate applies to all three schedules, so I average their exposures before calculating the error. The daily estimated error variance is $$a_{j,t}^{\top}\widehat V_t a_{j,t}$$. For reversal minus momentum, I take the difference between their vectors before applying this formula.

I use the same idea for variance shares. Annual P&L and variance share are both weighted sums of the daily contributions when I hold the gross P&L series $$R_t$$ fixed. For $$T$$ sessions and the selected leg or portfolio, the weights and the resulting standard error are

$$
\begin{aligned}
u_t^{\rm P\&L}&=\frac{252\times100}{T},\\
u_t^{\rm share}&=\frac{100(R_t-\bar R)}{\sum_{s=1}^T(R_s-\bar R)^2},\\
\widehat{\rm SE}&=\sqrt{\sum_{t=1}^T u_t^2\,a_{j,t}^{\top}\widehat V_t a_{j,t}}.
\end{aligned}
$$

The **Factor-fit interval** shows the estimate plus or minus 1.96 standard errors. This calculation conditions on the chosen factors, exposures and realized gross P&L. It treats residual errors as independent across stocks for each fit and factor-return estimation errors as independent across days. Common omitted drivers or correlated stock residuals can make the intervals too narrow.

#### Uncertainty across trading dates

A factor return can be pinned down fairly precisely each day and still come from a stretch of history that favored one style. So I keep the fitted factor returns and daily holdings together and resample 21-session blocks. Each draw picks block starts uniformly from the observed sessions, wraps at the end of the sample, and stops when it has the original number of sessions. I use the same dates for both legs and all contributions so their co-movement survives the draw. I then recompute annual P&L and the covariance shares and take the 2.5th and 97.5th percentiles of 8,000 draws.

The calculation treats the observed blocks as representative of the selected period and preserves dependence within blocks, so anything that persists for longer than a block is broken up. It also takes the factor returns as fitted, which leaves out the regression error from the previous section. So each interval covers one source of error, not both.

Over the full history, the combined momentum variance share is 31.0%. The factor-fit interval is 30.3% to 31.7% and the date-block interval is 27.7% to 34.4%. Reversal accounts for 5.0%, with a date-block interval of 3.6% to 6.7%. To compare P&L directly, I subtract momentum from reversal inside each draw. Reversal’s observed edge over momentum is 0.50 points a year. The factor-fit interval for that difference is −0.25 to +1.25 points and the paired date-block interval is −1.9 to +3.1 points.

Figure 2 puts each factor’s contribution to gross P&L beside its share of portfolio variance. One measures what the exposure earned, the other how much it contributed to the portfolio’s day-to-day swings. Momentum was clearly the bigger source of the portfolio’s swings; which of the two styles paid more is open. Using 42- or 63-session blocks doesn’t change that reading.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="themes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-pnl" mobile="/assets/portfolio-attribution/calibrated/theme-pnl_mobile" version="2" label="Annual gross P&L and variance share by factor family, with 95% date-block or factor-fit intervals for preset periods." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross P&amp;L and share of gross variance.</span> Whiskers show pointwise 95% intervals. The full history and both preset periods offer date-block and factor-fit intervals for each leg and the combined portfolio. Other windows show point estimates.</p>

## Follow exposure and factor return together
{: #follow-exposure-and-payoff-together }

The full-period numbers hide changes in both the holdings and the factor returns. Figure 3 follows each factor’s exposure, P&L and variance share through time. Together they show whether a change in factor returns came with a change in the size of the bet.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-3" chart="family-history" source="/assets/portfolio-attribution/calibrated/style-history.json" base="/assets/portfolio-attribution/calibrated/style-history" mobile="/assets/portfolio-attribution/calibrated/style-history_mobile" version="1" label="Ridge factor exposure by leg, gross P&L and realized variance share by month over the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Factor exposures, P&amp;L and realized risk over time.</span> The date range selects month-end observations calculated over 21 sessions for exposure and 252 for P&amp;L and variance shares.</p>

For momentum the exposure and the factor return moved in opposite directions. From 2022 onward, both legs’ momentum loadings moved closer to zero. The fitted momentum factor return per unit rose from 0.68 to 4.32 annualized points, lifting its contribution to the portfolio from 1.83 to 4.23 points a year. With reversal close to flat in the later period, more of the portfolio’s earnings came from a higher factor return on a smaller momentum bet.

## Momentum was the largest single source of risk

Over the full history the longs earned more than the portfolio kept after fees, and most of it came from the market. The shorts lost money, but they took out most of the longs’ market risk. Momentum accounted for nearly a third of the combined variance, and the market and risk styles together for more than a quarter. Momentum’s P&L was too close to reversal’s for this backtest to separate them. After 2021 a smaller momentum bet paid more per unit, so the mix of what the portfolio is paid for also depends on the period.
