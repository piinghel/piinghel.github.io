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

<link rel="stylesheet" href="/assets/css/performance-attribution.css?v=7">

The calibrated Ridge book earned 9.07 points of fixed capital per year after trading fees from 26 January 1999 to 27 May 2026. I wanted to see how much of that came from the market and how much from the kinds of stocks the book held.

I use the [stock-shrinkage replay]({% link _posts/2026-11-20-factor-risk-sizing.md %}#trading-with-a-calibrated-risk-budget) that targeted 7% annual volatility after calibrating the covariance estimates against recent realized risk. I give each of the three rebalancing schedules equal capital and use the seven-style factor model to trace the combined payoffs and day-to-day swings.

## The longs carry the book
{: #the-book }

Over the full period, the longs contributed 364.97 points of capital. The shorts cost 73.80 points and trading fees took 43.72, leaving 247.45 points net. The economic case for the shorts is that they can offset losses on the longs when the market falls.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-1" chart="performance" source="/assets/portfolio-attribution/calibrated/performance.json" base="/assets/portfolio-attribution/calibrated/whole-history" mobile="/assets/portfolio-attribution/calibrated/whole-history_mobile" version="1" label="Cumulative long, short and net Ridge P&L over the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Cumulative P&amp;L by leg.</span> The legs are before trading fees. The net line includes fees.</p>

### P&L conventions
{: #pnl-conventions }

One P&L point is 1% of fixed capital. Figure 1 sums daily P&L in those units. With gross leg P&L $$R_t^L$$ and $$R_t^S$$ per dollar of fixed capital, fees per dollar traded $$k_t^\ell$$ and absolute traded notional per dollar of capital $$Q_t^\ell$$, daily net P&L per dollar is

$$
R_t^{\rm net}=R_t^L+R_t^S-k_t^L Q_t^L-k_t^S Q_t^S.
$$

The headline averages daily net P&L and multiplies by 252 sessions and by 100 to express it in points per year. The long and short fee rates are 7.5 and 10 bp through 2010, then 5 and 7.5 bp from 2011. The replay assumes stock is available to borrow and sets borrow and financing costs to zero.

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

## How I estimate what each factor earned
{: #factor-definitions }

The holdings tell me which characteristics the book owns. To estimate what each characteristic earned on a given day, I regress the day’s close-to-close stock returns on sector indicators and style loadings available at the previous close.

$$
r_{i,t}=m_t+d_{g(i),t}+b_{i,t-1}^{\top}f_t+e_{i,t}.
$$

Here $$m_t$$ is the common market move, $$d_{g(i),t}$$ the adjustment for stock $$i$$’s sector, and $$f_t$$ the seven style payoffs. The vector $$b_{i,t-1}$$ contains the stock’s clipped and standardized style loadings. I fit all payoffs together by minimizing $$\sum_i q_{i,t-1}e_{i,t}^2$$ over stocks with complete inputs, where $$q_{i,t-1}$$ is the square root of prior-close market capitalization. I constrain the weighted mean sector adjustment to zero so the market intercept and the sector effects are separately identified.

The fit treats market, sector and style effects as additive and holds the opening loadings fixed over the session. A style payoff $$f_{j,t}$$ is the fitted return to one unit of that style conditional on the other inputs. It varies by date. Gross factor P&L per dollar of fixed capital is

$$
C^L_{j,t}=E^L_{j,t-1}f_{j,t},\qquad
C^S_{j,t}=-E^S_{j,t-1}f_{j,t},\qquad
C^B_{j,t}=C^L_{j,t}+C^S_{j,t},
$$

where $$B$$ denotes the combined book. At the average momentum loadings in Table 1, a 1% momentum payoff contributes 0.44 points on the long side and $$-(-0.71)\times 1\%=0.71\%$$ on the short side. The short side earns here because its average momentum loading is negative. In Table 2, annual P&L uses the mean of each day’s contribution, $$252\times100\,\overline{C_j^v}$$, for view $$v\in\{L,S,B\}$$.

### Market, beta style and residual volatility

I estimate each stock’s beta and residual volatility from a trailing 252-session regression on the Russell 1000.

- **Market** uses the fitted common return $$m_t$$. Each covered stock has a loading of one, so the market contribution is $$m_t$$ times the net weight in covered stocks.
- **Beta style** uses each stock’s estimated sensitivity to the Russell 1000, shrunk toward one before standardization. The book’s tilt toward lower-beta stocks earns when those stocks outperform higher-beta stocks after accounting for the other factors.
- **Residual volatility** uses the log of the root-mean-square residual before standardization. Its daily style payoff captures how stocks with larger residual swings performed relative to stocks with smaller swings, conditional on the other factors.

I group these three because a beta hedge can leave the lower-risk tilt with net long dollars. For example, a dollar of longs at beta 0.8 and 80 cents of shorts at beta 1.0 give estimated beta exposure $$1.00\times0.8-0.80\times1.0=0$$ and leave 20 cents net long. Ridge’s shorts also have higher residual volatility. The **Market + risk styles** subtotal shows what the net dollars and both relative stock-risk tilts earned together.

The unexplained line reconciles daily gross P&L after market, sector and style attribution, including P&L where factor coverage is missing. Its size depends on the model and its coverage.

## What the book earns and where it takes risk
{: #where-the-return-comes-from }

To see which bets drove the book’s swings, I use covariance so a factor gets credit for moving with the book and for offsetting other bets. In view $$v$$, $$C^v_{j,t}$$ is the daily contribution of factor $$j$$ and $$R_t^{v,\rm gross}$$ is the corresponding gross P&L per dollar of fixed capital.

$$
\operatorname{Share}_{j}^{v}
  = \frac{\operatorname{Cov}_t(C^v_{j,t},R_t^{v,\rm gross})}
         {\operatorname{Var}_t(R_t^{v,\rm gross})}.
$$

The daily contributions, including the remainder, add to gross P&L. By linearity, their covariances with gross P&L add to gross variance. I sum the three daily P&L series before calculating the market subtotal’s share. A negative share means the component dampened realized fluctuations, and a share can exceed 100% when other components provide an offset.

<div class="research-table-scroll" markdown="0">
<table id="table-2" class="research-table comparison-table compact-table attribution-summary">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Full-period gross P&amp;L and variance attribution.</span> P&amp;L is in annual points of capital. Each variance share uses the gross variance of its own leg or combined book.</caption>
  <colgroup><col></colgroup><colgroup span="3"></colgroup><colgroup span="3"></colgroup>
  <thead>
    <tr><th scope="col" rowspan="2">Driver</th><th scope="colgroup" colspan="3">Gross P&amp;L</th><th scope="colgroup" colspan="3">Variance share</th></tr>
    <tr><th scope="col">Long</th><th scope="col">Short</th><th scope="col">Book</th><th scope="col">Long</th><th scope="col">Short</th><th scope="col">Book</th></tr>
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

The longs earned most of their P&L from the market. Their largest style gains came from buying smaller names and buying recent dips. The short side earned on recent bounces that faded, on longer-term losers that kept lagging, and on its tilt toward heavily shorted names. Together those three contributions recouped more than half the short leg’s market drag. The size contributions largely offset because both legs held smaller stocks.

The market dominates risk on each leg. Combining the legs offsets much of that market risk and reinforces the momentum bet, which accounts for nearly a third of combined variance. Reversal contributed far less variance.

### Uncertainty in P&L and risk shares

I draw consecutive 21-session blocks with replacement to rebuild the sample, using the same dates for both legs and every factor. For each resample I recalculate annual P&L and the covariance shares. The middle 95% of 8,000 draws gives intervals of 8.1 to 18.5 points a year for long gross P&L and −7.8 to +2.4 for short gross P&L. The combined momentum variance share spans 27.7% to 34.4%, against 3.6% to 6.7% for reversal. The paired interval for reversal minus momentum annual P&L is −1.9 to +3.1 points.

These intervals hold the fitted payoffs and factor definitions fixed. They measure sensitivity to which dates were observed. The separation in realized risk is much clearer than the ranking by P&L.

Figure 2 lets me make the same comparison over a selected period.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-2" chart="themes" source="/assets/portfolio-attribution/calibrated/styles.json" base="/assets/portfolio-attribution/calibrated/theme-pnl" mobile="/assets/portfolio-attribution/calibrated/theme-pnl_mobile" version="1" label="Annual gross P&L and variance share by factor family and selected dates." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Gross P&amp;L and share of gross variance.</span></p>

## Follow exposure and payoff together

The full-period numbers hide changes in both the holdings and the payoffs. I put their histories together to see whether the book changed the size of the bet or earned something different per unit of exposure.

<div class="research-figure responsive-figure">
  {% include blog-chart.html id="figure-3" chart="family-history" source="/assets/portfolio-attribution/calibrated/style-history.json" base="/assets/portfolio-attribution/calibrated/style-history" mobile="/assets/portfolio-attribution/calibrated/style-history_mobile" version="1" label="Ridge factor exposure by leg, gross P&L and realized variance share by month over the full history." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Factor exposures, P&amp;L and realized risk over time.</span> The date range selects month-end observations calculated over 21 sessions for exposure and 252 for P&amp;L and variance shares.</p>

From 2022 onward, both legs’ momentum loadings moved closer to zero. The fitted momentum payoff per unit rose from 0.68 to 4.32 annualized points, lifting its contribution to the book from 1.83 to 4.23 points a year. With reversal close to flat in the later period, more of the book’s earnings came from the payoff on a smaller momentum bet.
