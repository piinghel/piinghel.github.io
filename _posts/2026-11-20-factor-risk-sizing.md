---
layout: post
interactive_charts: true
title: "Factor Risk Models, Part 1: An Introduction"
description: "A risk model can find a good hedge and still get the volatility wrong. I tested the two jobs separately, using the same Ridge forecasts."
date: 2026-11-20
last_modified_at: 2026-12-12
categories: ["Portfolio construction"]
article_label: Factor risk · Part 1 of 2
series_id: factor-risk
series_order: 1
permalink: /quants/factor-risk-sizing.html
---

A portfolio can have no market beta and still carry a large momentum bet. Go long recent winners and short recent losers, hedge out the beta, and when momentum turns both sides can lose together. Equity market-neutral portfolios often use a factor model to see and limit such bets. It splits each stock’s return into a part it shares with other stocks (through the market, its sector and its styles) and an idiosyncratic part. The portfolio’s risk splits the same way. This has been the standard approach since Barra released its first US model in 1975.[^barra-history]

For sizing, I’d been using a simpler rule. In [*From Volatility Scaling to Joint Sizing*]({% link _posts/2026-08-29-joint-sizing.md %}#covariance-and-risk-forecasts)
I took each pair’s historical correlation and cut it in half. Two oil
stocks got the same treatment as an oil stock and a bank.

Here I keep the Ridge forecasts and let a factor model estimate the
correlations from what the stocks have in common. I first check whether it
finds better hedges among the same stocks. Then I see how much of any
advantage survives a three-week holding period and trading costs.

I use the model to estimate the covariance matrix behind the volatility
cap. I limit ex ante beta to ±0.05 and net exposure to ±25%, so the
portfolio can be close to beta neutral without being dollar neutral.
The optimizer also limits sector exposures but leaves style exposures free.

Two other uses of factor models come up in the articles on [attribution]({% link _posts/2026-09-09-portfolio-attribution.md %})
and [taking style bets out of a forecast]({% link _posts/2026-10-26-ridge-style-removal.md %}).

## Why factor models

A covariance matrix for 1,000 stocks has 500,500 different numbers in it, and three years of daily returns give me 756 observations per stock. With fewer dates than stocks the sample matrix is singular. Some portfolios then appear to have no risk at all, and an optimizer will find them. A factor model gets around this by assuming that stocks move together only through a few shared drivers. Here there are 19 (the market, 11 sectors and seven styles), which leaves 190 factor covariances and one idiosyncratic variance per stock to estimate.

Shrinkage also gives me a usable covariance matrix. What I like about
the factor model is that I can read the portfolio. It’s hard to tell
from a list of 150 positions how much momentum I own. With 19 exposures
in front of me, I can see the bet, hedge it or put a limit on it.
Afterwards I can use the same split to see what each bet earned.

There’s a computational saving too. With $$n$$ stocks and $$m$$ factors,
calculating portfolio variance takes about $$nm$$ operations instead of $$n^2$$.

The price is that the factors have to be the right ones. Whatever they miss counts as idiosyncratic, and the model treats it as diversifiable when it may not be.

## The factor model

### The cross-sectional regression

On day $$t$$ a linear factor model writes the stock returns as

$$
r_t=B_{t-1}f_t+\epsilon_t .
$$

- $$r_t\in\mathbb R^n$$ are the close-to-close returns of $$n$$ stocks, about 1,000 in the Russell 1000.
- $$B_{t-1}\in\mathbb R^{n\times m}$$ is the **loadings matrix**, known at the previous close. Row $$i$$ holds stock $$i$$’s loadings.
- $$f_t\in\mathbb R^m$$ are the **factor returns**, with $$m$$ far smaller than $$n$$.
- $$\epsilon_t\in\mathbb R^n$$ are the **idiosyncratic returns**, the residuals of the fit.

This is a cross-sectional regression. The loadings are the regressors and the factor returns are the coefficients, estimated again every day. The columns of $$B$$ are ones for the market, a dummy for each sector and seven styles, so for one stock it reads

$$
r_{i,t}=m_t+d_{g(i),t}+\sum_{k=1}^{7}b_{ik,t-1}\,f_{k,t}+\epsilon_{i,t},
$$

with $$m_t$$ the market return, $$d_{g(i),t}$$ the return of its sector $$g(i)$$ relative to the market, and $$b_{ik,t-1}$$ its loading on style $$k$$ in cross-sectional standard deviations.

### Style loadings

A loading should say how strongly a stock responds to something it shares with other stocks. Each of the seven styles starts from one raw value $$x_i$$ per stock, known at the close.

- Momentum is the sum of daily log returns over 252 sessions, leaving out the latest 21, blended with a trend measure: the share of the last 252 closes at or above their 200-session average.
- Short-term return is the log return over 21 sessions.
- Beta is the slope of daily returns on the Russell 1000 over 252 sessions, shrunk toward one.
- Residual volatility is the log of the root-mean-square residual from that same regression.
- Size is log market capitalization.
- Liquidity is the log of the 63-session median dollar volume divided by market capitalization.
- Short interest is shares sold short divided by shares outstanding, observed at least 21 sessions earlier.

The beta slope is shrunk according to how well it was measured. With $$\widehat\beta_i$$ the fitted slope and $$v_i$$ its sampling variance,

$$
\beta_i^*=1+\frac{0.25}{0.25+v_i}\,(\widehat\beta_i-1),
$$

clipped at ±4. At $$v_i=0.25$$ a slope of 1.6 moves halfway to one and becomes 1.3.

The raw values have different units, and I want a loading of one to mean the same thing for every style, so I put them on one scale. First I clip outliers. With $$\operatorname{MAD}$$ the median absolute deviation across stocks that day,

$$
\begin{aligned}
\tilde x_i&=\operatorname{clip}\bigl(x_i,\;\operatorname{med}(x)\pm s\bigr),\\
s&=5\times1.4826\,\operatorname{MAD}(x).
\end{aligned}
$$

The factor 1.4826 turns a MAD into a standard deviation for normal data. Then, with $$c_i$$ the market capitalization,

$$
b_i=\frac{\tilde x_i-\bar x_c}{\operatorname{sd}(\tilde x)},\qquad
\bar x_c=\frac{\sum_j c_j\tilde x_j}{\sum_j c_j}.
$$

I clip $$b_i$$ at ±4, then scale and clip once more. The mean is cap weighted, so the cap-weighted market has a loading of about zero on every style. The standard deviation is equal weighted, so a few mega-caps don’t set the scale. For momentum I do this to the return and the trend separately, average the two with equal weights, and do it again to the average.

### Estimating the factor returns

The loadings are known the night before. What I don’t know is how much each factor moved, so every day I choose $$m_t$$, the sector moves and the style returns to minimize

$$
\sum_i q_i\,\epsilon_{i,t}^2,\qquad q_i=\sqrt{c_{i,t-1}}.
$$

Larger companies count for more, since a stock with four times the market cap gets twice the weight. Let $$X$$ hold one zero-or-one column per sector and one column per style, and let $$Q=\operatorname{diag}(q_i)$$. The estimate is weighted least squares (WLS),

$$
\widehat\theta_t=(X^\top QX)^{-1}X^\top Q\,r_t .
$$

Each row of $$P=(X^\top QX)^{-1}X^\top Q$$ is a portfolio, and the factor return is that portfolio’s return. Since $$PX=I$$, the momentum portfolio has an exposure of one to momentum, zero on every other style and zero net weight in every sector. These are the **factor-mimicking portfolios**, also called pure factor portfolios. So a momentum return of −2% is the P&L of a long–short portfolio that holds momentum and nothing else the model knows about.

The style entries of $$\widehat\theta_t$$ are the style returns. The sector entries $$h_g$$ still contain the market. I could add 1% to every sector and take 1% off the market and fit the same returns, so I pin the split down by calling the weighted average of the sectors the market:

$$
\begin{aligned}
m_t&=\frac{\sum_g Q_g\,h_g}{\sum_g Q_g},\qquad Q_g=\sum_{i\in g}q_i,\\
d_g&=h_g-m_t .
\end{aligned}
$$

The sector moves $$d_g$$ then average to zero under the same weights.

### A three-stock example

Take three stocks with no sectors and equal weights. Each has a market loading of 1. A is a recent winner with a momentum loading of +1, B a recent loser with −1, and C sits at zero.

{% assign example = site.data.factor_risk_example %}
<div class="matrix-calculation" role="group" aria-label="Market and momentum exposures for stocks A, B and C">
  {% include worked-matrix.html matrix=example.exposures symbol="B" label="Stock loadings" tone="factor" mark_column="Momentum" %}
</div>

Say A falls 4.5%, B falls 0.5% and C falls 4%. The momentum loadings average to zero, so the market move is the average return, −3%. The momentum return is the slope of what’s left,

$$
\begin{aligned}
f&=\frac{\sum_i b_i(r_i-m)}{\sum_i b_i^2}\\
&=\frac{1(-1.5)+(-1)(2.5)}{1^2+(-1)^2}=-2.
\end{aligned}
$$

So momentum lost 2% per unit of loading that day. Figure 1 puts the pieces together. A’s fitted return is $$-3\%+1(-2\%)=-5\%$$, and since it fell only 4.5% its idiosyncratic return is +0.5%. B’s is also +0.5% and C’s is −1%.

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

### Factor and idiosyncratic covariance

For risk I need to know how much the factors move and whether they move together, with recent days weighted more. With a half-life of 63 sessions, the weights and the factor covariance are

$$
\begin{aligned}
a_s&=\frac{0.5^{(t-s)/63}}{\sum_{u\le t}0.5^{(t-u)/63}},\\
\bar f&=\sum_{s\le t}a_s f_s,\\
F&=\sum_{s\le t}a_s\,(f_s-\bar f)(f_s-\bar f)^\top .
\end{aligned}
$$

A day three months back counts half as much as today. Here $$f_s$$ holds the market, sector and style returns of day $$s$$. Each stock’s idiosyncratic variance $$\omega_i^2$$ uses the same weights on its own idiosyncratic returns. Both need at least 60 observations, and both are used from the next session on.

The half-life is a compromise. A short one follows a volatility jump sooner, and a long one is steadier but late. I compared 21 and 126 sessions for the factor covariance on fixed holdings. Over 1999–2021 the forecasts with 21 sessions were a little better, with an interval that includes zero, and after 2021 they were worse. With 126 sessions they were worse in all three parts of 1999–2021 and better after. I kept 63.

### Ex ante portfolio variance

With $$\Omega=\operatorname{diag}(\omega_1^2,\dots,\omega_n^2)$$, the stock covariance is

$$
\Sigma=BFB^\top+\Omega .
$$

For signed weights $$w$$, as fractions of capital, and portfolio factor exposures $$b=B^\top w$$, the ex ante variance splits into a factor and an idiosyncratic part:

$$
w^\top\Sigma w=b^\top F b+\sum_i w_i^2\,\omega_i^2 .
$$

Go 50% long A and 50% short B, so $$w=(0.5,-0.5,0)^\top$$. The market exposure is $$0.5(1)-0.5(1)=0$$ and the momentum exposure is $$0.5(1)-0.5(-1)=1$$. Shorting the loser adds to the bet on the winner. On the day above, the spread made $$0(-3\%)+1(-2\%)=-2\%$$ and the two idiosyncratic returns cancelled.

For the forecast, give the market a daily volatility of 2%, momentum 1%, and no correlation between them. In squared percentage points the factor variance is $$0^2(4)+1^2(1)=1$$. With idiosyncratic volatilities of 2%, 2% and 1%, the idiosyncratic variance is $$0.5^2(4)+0.5^2(4)=2$$. The total is 3, so the spread’s daily volatility is $$\sqrt3\approx1.73\%$$.

I can get the same answer straight from the three matrices below.
Take the A–B entry. In the factor matrix $$BFB^\top$$ it’s $$1\times4\times1+1\times1\times(-1)=3$$.
The shared market move outweighs the opposite momentum moves.
Now try A–A. That’s where the residual variance comes in, taking
the stock’s variance from 5 to 9.

<div class="matrix-calculation" role="group" aria-label="Total stock covariance with a diagonal residual model">
  <div class="matrix-product">
    {% include worked-matrix.html matrix=example.factor_stock_covariance symbol="BFBᵀ" label="Factor piece" tone="factor" mark_row="A" mark_column="B" %}
    <span class="matrix-operator" aria-hidden="true">+</span>
    {% include worked-matrix.html matrix=example.diagonal_residual_covariance symbol="Ω" label="Residual piece" tone="residual" mark_row="A" mark_column="B" %}
  </div>
  <div>
    <span class="matrix-operator" aria-hidden="true">=</span>
    {% include worked-matrix.html matrix=example.total_stock_covariance symbol="Σ" label="Stock covariance" mark_row="A" mark_column="B" %}
  </div>
</div>

Ignoring the covariance between A and B would give me 4.5 squared
percentage points of daily variance. Since I’m long one and short
the other, their positive covariance brings that back down to 3.

$$
\begin{aligned}
w^\top\Sigma w &= 0.25(9)+0.25(9)\\
               &\quad -2(0.25)(3) = 3.
\end{aligned}
$$

The two parts behave differently as the portfolio grows. With $$N$$ positions of size $$1/N$$ and the same idiosyncratic variance $$\omega^2$$, the idiosyncratic part is $$\omega^2/N$$ and shrinks with every name. The factor part $$b^\top Fb$$ doesn’t: it only falls if the exposures $$b$$ do. That’s why a market-neutral portfolio is managed on its factor exposures, and why people watch the idiosyncratic share of variance:

$$
\text{idiosyncratic share}=\frac{\sum_i w_i^2\omega_i^2}{w^\top\Sigma w}.
$$

For the spread it’s $$2/3$$, and the other third is the momentum bet. Paleologo’s *Advanced Portfolio Management* sets risk limits this way, as a maximum share of variance from factors.[^idio]

### What the model assumes

Two thirds of that spread’s variance is idiosyncratic, and a diagonal $$\Omega$$ says that A’s and B’s idiosyncratic returns are uncorrelated. If they share something the factors miss, the risk looks diversified when it isn’t, or a hedge goes uncredited. A market-neutral portfolio leans on this assumption because much of the factor risk cancels.

The model also assumes that yesterday’s loadings say how a stock responds today, that the response is linear, and that $$F$$ and $$\Omega$$ estimated from the past still hold tomorrow.

The loadings and the regression follow the usual recipe for a fundamental model.[^use4] The covariance is plainer than a commercial model’s, which would use several dozen industries and correct for serial correlation, changes in volatility regime, optimized portfolios and extreme idiosyncratic volatilities. I come back to [some of these](#what-id-improve) below.

## Three covariance estimates
{: #what-goes-into-a-position }

There are a few ways to fill in $$\Sigma$$. I could take the factor model as it stands, $$\Sigma=BFB^\top+\Omega$$, and believe that stocks share nothing beyond the named factors. I call this sector and style factors.

Or I could leave the factors out and start from the historical correlations, pulling each one halfway toward zero because they’re estimated with a lot of error. That’s stock shrinkage:

$$
\begin{aligned}
\Sigma&=V\left(\tfrac12R+\tfrac12I\right)V,\\
V&=1.18\operatorname{diag}(\widehat\sigma_1,\dots,\widehat\sigma_n).
\end{aligned}
$$

Here $$R$$ is the correlation of daily stock returns over 756 sessions and $$\widehat\sigma_i$$ the daily volatility over 21. The 1.18 is the fixed adjustment from the [rebalancing backtest]({% link _posts/2026-09-05-rebalancing-luck.md %}). It’s lower than the 1.55 in the joint-sizing article, so for the same budget it allows larger positions.

The third way combines the two. The factor target also keeps half of $$R$$, but it shrinks toward the factor model’s own correlation instead of zero:

$$
\begin{aligned}
\Sigma&=V\left(\tfrac12R+\tfrac12C\right)V,\\
C_{ij}&=\frac{M_{ij}}{\sqrt{M_{ii}M_{jj}}},\\
M&=BFB^\top+\Omega^{1/2}R_\epsilon\,\Omega^{1/2}.
\end{aligned}
$$

$$R_\epsilon$$ is where the diagonal assumption gets relaxed. With $$S$$ the sample correlation of the idiosyncratic returns over 252 sessions,

$$
R_\epsilon=(1-\alpha)S+\alpha I .
$$

I call these residual correlations below. A stock without all 252 observations stays uncorrelated with the rest. I take $$\alpha$$ from Ledoit and Wolf. With $$T=252$$ sessions, $$N$$ stocks and $$z_t$$ the standardized idiosyncratic returns of day $$t$$,

$$
\alpha=\frac{\frac1{T^2}\sum_t\lVert z_t\rVert^4-\frac1T\lVert S\rVert_F^2}{\lVert S\rVert_F^2-N},
$$

kept between 0 and 1. The numerator estimates the sampling error in $$S$$ and the denominator measures how far $$S$$ is from the identity. More error means more shrinkage.

For a pair with a historical correlation of 0.40 and a factor correlation of 0.30, stock shrinkage uses 0.20 and the factor target 0.35.

In a long–short portfolio, at 0.35 the optimizer sees more risk in holding both stocks on the same side, and more of a hedge in going long one and short the other.

As a reference without any correlations I keep volatility scaling. A stock’s initial absolute weight is $$N^{-1}\times0.20/\max(0.05,\widehat\sigma_i)$$, with $$N$$ names on its side and $$\widehat\sigma_i$$ its annualized 60-session volatility.

The cleanest comparison is between stock shrinkage and the factor target, because only the correlation target changes. The sector-and-style model changes every variance as well, and volatility scaling also changes the volatility window and drops the optimizer.

### The objective and constraints

The [Ridge model]({% link _posts/2025-02-09-combining-predictors.md %}#from-predictions-to-portfolios) predicts a stock’s rank on forward return per unit of risk. I turn the score $$s_i$$ into an alpha, up to scale, with the stock’s 21-session daily volatility, $$\mu_i=s_i\widehat\sigma_i$$. At each rebalance the joint optimizers then solve

$$
\begin{aligned}
\max_w\;\; & \mu^\top w - c\lVert w-w_{\rm prev}\rVert_1 \\
\text{s.t.}\;\; & A\,w^\top\Sigma w \le \sigma_{\rm target}^2 \\
& \lVert w\rVert_1 \le G_{\max},\quad |\mathbf{1}^\top w| \le N_{\max} \\
& |\beta^\top w| \le \beta_{\max} \\
& |w_i| \le w_{\max} \\
& |a_g^\top w| \le S_{\max} \\
& \lVert w_{g\cap\ell}\rVert_1 \le q_{\max}\lVert w_\ell\rVert_1 .
\end{aligned}
$$

The weights $$w$$ are signed and $$w_{\rm prev}$$ is what the portfolio holds before trading. Eligible longs stay at or above zero and eligible shorts at or below. The penalty charges $$c$$ per unit of two-way turnover inside the objective, and trading fees apply separately to the fills. The constraints cap annualized variance, gross and net exposure, beta, each stock, each sector $$g$$ (selected by $$a_g$$), and each sector’s share of the long or short sleeve $$\ell$$. Table 1 gives the settings.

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

$$\Sigma$$ enters in one place, the volatility cap. The objective has no risk term, so the optimizer takes as much score as the limits allow. Without the penalty and the other limits the solution is

$$
w^\star=\frac{\sigma_{\rm target}}{\sqrt A}\,\frac{\Sigma^{-1}\mu}{\sqrt{\mu^\top\Sigma^{-1}\mu}} .
$$

The precision matrix $$\Sigma^{-1}$$ sets the relative positions, and the level of $$\Sigma$$ sets their size. Replace $$\Sigma$$ by $$4\Sigma$$ and every position halves. So two risk models can agree on every correlation and still run portfolios of very different size.

New longs come from the top 75 scores in the Russell 1000 and new shorts from the bottom 75, and existing positions can stay beyond that cutoff. The portfolios rebalance every three weeks on $5 million, trade at the next close and take at most 10% of average daily dollar volume on ordinary fills. From 2011 I charge 5 bp on long trades and 7.5 bp on shorts, with higher rates earlier. The portfolio results cover 26 January 1999 through 31 December 2021 and 3 January 2022 through 27 May 2026.

Each portfolio runs as three copies a week apart, the [staggered schedule]({% link _posts/2026-09-05-rebalancing-luck.md %}), and I report the average of each statistic (P&L, volatility, Sharpe, drawdown and turnover) over the three. I measure everything on fixed capital. With $$R_t$$ daily P&L per dollar of capital, annual P&L is $$25200\,\overline R$$ points, the path is $$P_t=100\sum_{s=1}^{t}R_s$$, and drawdown is $$P_t-\max_{0\le u\le t}P_u$$. Volatility and Sharpe are annualized over 252 sessions, and Sharpe uses a zero cash return.

## Hedges on the same stocks
{: #comparing-the-hedges-on-the-same-stocks }

For the first comparison I don’t want a model to win simply by taking
smaller positions. So I give each model the same stocks and the same
dollars on each side. I rank the stocks on the Ridge score, buy the
upper half and short the lower half at equal weights $$w_0$$. I then
let each model find the lowest-risk way to hold the same total score.

$$
\begin{aligned}
\min_w\;\; & w^\top\Sigma w\\
\text{s.t.}\;\; & s^\top w=s^\top w_0,\\
& \textstyle\sum_{\rm long}w_i=\tfrac12,\\
& \textstyle\sum_{\rm short}w_i=-\tfrac12,\\
& \tfrac14|w_{0,i}|\le|w_i|\le3|w_{0,i}| .
\end{aligned}
$$

I could double every entry of $$\Sigma$$ and get exactly the same weights.
Every candidate portfolio would have twice the estimated variance, so
the one with the lowest variance would still be the same.

I draw 75, 100 and 150 stocks, give every estimate the same draws, and measure gross volatility after the next close. The factor model enters with diagonal residuals and with the shrunk residual correlations $$R_\epsilon$$. Figure 2 shows how much volatility the shrunk version saved. If it finds better hedges, the marks sit below zero.

<div id="figure-2" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/stock-draws" mobile="/assets/factor-risk-sizing/stock-draws_mobile" version="2" alt="Across 32 draws at each decision, shrunk residual correlations gave lower spread volatility than either stock shrinkage or diagonal residuals at all three stock counts." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">Realized volatility of matched spreads.</span> Each point shows how much annualized volatility changed when I switched from stock shrinkage or diagonal residuals to shrunk residual correlations. The paired 95% intervals account for six comparisons per period.</p>

Over one session it did, against both alternatives and at all three stock counts. After 2021 the 150-stock spread ran at 3.53% with shrunk residual correlations, 3.69% with diagonal residuals and 3.87% with stock shrinkage.

Over the three weeks I actually hold positions, the advantage held up through 2021 and became less certain after (Table 2). In the later years, shrinking the residual correlations saved 0.13 points for 150 stocks against diagonal residuals, with a simultaneous 95% interval of 0.04 to 0.21. With fewer stocks the interval included zero, as it did against stock shrinkage at all three counts.

<table id="table-2" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Volatility saved by estimating residual correlations.</span> Percentage points relative to the same factor model with zero residual correlations, 2022–May 2026.</caption>
  <thead><tr><th>Total stocks</th><th>1 session</th><th>15 sessions</th></tr></thead>
  <tbody>
    <tr><th>75</th><td>0.12</td><td>0.08</td></tr>
    <tr><th>100</th><td>0.15</td><td>0.07</td></tr>
    <tr><th>150</th><td>0.16</td><td>0.13</td></tr>
  </tbody>
</table>

## Ex ante and realized risk on the same holdings
{: #the-same-holdings-reveal-a-gap-in-risk-forecasts }

A model can pick a good hedge and still misjudge how risky it is. So I fix the holdings and compare each model’s ex ante variance $$v$$ with $$u$$, the mean squared daily return over the holding period. The score is QLIKE,

$$
\operatorname{QLIKE}=x-\log x-1,\qquad x=\frac{u}{v}.
$$

It’s zero for a perfect forecast. Forecasting half the true variance costs 0.31 and forecasting double costs 0.19, so underestimating risk is the more expensive mistake.

On spreads with randomly chosen longs and shorts and equal weights, the factor target had the lower QLIKE at 75, 100 and 150 names after 2021, and all three paired intervals favored it. Both estimates ran high. At 150 names, stock shrinkage forecast 3.6% volatility and the factor target 3.4%, against 2.7% realized.

On a portfolio the optimizer built, the error went the other way. Figure 3 takes the stock-shrinkage portfolio and holds its positions fixed. After 2021, stock shrinkage forecast 7% for its own portfolio while the factor target forecast about 10%. Realized gross risk was 9.6%.

<div id="figure-3" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/fixed-book" mobile="/assets/factor-risk-sizing/fixed-book_mobile" version="3" alt="On the same stock-shrinkage holdings, the two models forecast 7% and about 10% in the later period. Calibration brings both close to the 9.6% realized gross risk." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Risk forecasts on identical holdings.</span> Circles show the original forecasts and diamonds the calibrated ones. For the dashed line, I average squared daily gross returns within each holding period, average across periods, then annualize the square root.</p>

This is a known pattern. Risk models tend to underpredict the risk of optimized portfolios, because stocks that look like good hedges in the sample hedge less well afterwards. Estimation error is a likely reason here too, though I haven’t tested it.

Dividing out the recent error fixes the level. After rescaling each forecast by its mean ratio of realized to forecast variance over the last 52 completed periods, both came out near 9.7%. Stock shrinkage then had the lower QLIKE on its own portfolio after 2021, and on the other two portfolios the interval included zero. But the error depends on the holdings. Stock shrinkage forecast too much risk on the random spreads and too little on the optimized portfolio, so the adjustment has to come from the holdings it will be used on.

## Portfolios after fees
{: #how-the-risk-estimate-changes-the-portfolio}

Now each estimate picks its own positions, so holdings, size and trading all change at once. Table 3 compares them before and after fees, and Figure 4 follows the combined path.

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
  {% include blog-chart.html chart="performance" source="/assets/factor-risk-sizing/performance.json?v=2" base="/assets/factor-risk-sizing/performance" mobile="/assets/factor-risk-sizing/performance_mobile" version="6" label="Fixed-capital net P&L and drawdown for the Ridge portfolios over the selected dates." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Net cumulative P&amp;L and drawdown.</span> The upper panel accumulates the schedules’ mean daily net P&amp;L in points of capital. Each window starts at zero. Drawdown is the point loss from the peak within that window.</p>

All three optimizers had the same 7% budget but ran different amounts of risk. After 2021 the factor target realized 7.25% and stock shrinkage 9.65%. Stock shrinkage earned more in both periods, with more risk and a bigger portfolio, so the returns don’t compare directly.

I expected stock shrinkage to hold up well, and on Sharpe it did. Through 2021 its Sharpe was 1.22 against 1.24 for the factor target. After 2021 the figures were 0.79 and 0.66.

## Where the volatility gap came from
{: #why-the-same-risk-budget-produced-different-volatility }

I gave each optimizer a 7% volatility limit. So how did I end up with 156% gross exposure on average after 2021 with stock shrinkage, and only 123% with the factor target?

I went back through the monthly numbers (Figure 5). From January 2022 to May 2026, the lowest trailing volatility I could find for the stock-shrinkage portfolio was 8.9%. Even in its quietest year it ran well over budget.

<div id="figure-5" class="research-figure responsive-figure">
  {% include blog-chart.html chart="realized-risk" source="/assets/factor-risk-sizing/realized-risk.json?v=2" base="/assets/factor-risk-sizing/realized-risk" mobile="/assets/factor-risk-sizing/realized-risk_mobile" version="3" label="Trailing annualized net volatility against the 7% forecast limit before rolling calibration." %}
</div>
<p class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Realized volatility against the 7% forecast limit.</span> Once a month I calculate volatility from the last 252 daily net returns for each schedule, then average the three estimates. The last observation is 27 May 2026.</p>

I wanted to know how much of that gap I could close without changing a single correlation. At each decision I make the two models agree on the risk of the stock-shrinkage positions $$w_0$$. With $$\Sigma_s$$ the stock-shrinkage covariance and $$\Sigma_f$$ the factor-target one, I rescale

$$
\widetilde\Sigma_f=\frac{w_0^\top\Sigma_s w_0}{w_0^\top\Sigma_f w_0}\,\Sigma_f .
$$

If the forecasts are 7% and 10%, the multiplier is $$7^2/10^2=0.49$$. Every correlation stays as it was, and the two models now agree on how risky that portfolio is. I also rescale the other way, and let each optimizer trade again (Table 4).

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

Read down the columns and the volatility follows the risk level. After 2021, moving to the factor target’s level cut realized volatility by about 2.4 points for either set of correlations. Changing the correlations at a fixed level moved it by less than 0.04 points, with intervals that include zero. The factor target earned less at both levels, but that difference is much less certain.

## Trading with a calibrated risk budget

Matching the models to each other shows where the gap came from, but it doesn’t make either one right about risk. For that I use each portfolio’s own history. Over its last 52 completed holding periods, with $$u_i$$ realized and $$v_i$$ forecast daily variance, the next covariance matrix is multiplied by

$$
k=\frac1{52}\sum_{i=1}^{52}\frac{u_i}{v_i}.
$$

This $$k$$ minimizes the average QLIKE. It assumes the recent ratio carries over: if realized variance has run 20% above forecast, every variance goes up 20% and the optimizer has to hold less.

A fixed or a rolling adjustment did most of the work. A fixed one estimated through 2021 brought the stock-shrinkage portfolio to 7.5% realized volatility afterwards, and the rolling one to 7.1%.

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

With calibration (Table 5), stock shrinkage and the factor target ended up the same size after 2021, at $1.19 of gross exposure per dollar of capital, and both realized close to 7%. Stock shrinkage still earned more in those years, 6.14 points a year against 4.66, but the interval for the net Sharpe difference included zero. Before 2022 the two Sharpes were hardly apart. The diagonal factor model had the lowest Sharpe of the three in both periods and the smallest portfolio.

## Can a better covariance close the gap?
{: #what-id-improve }

The calibration corrects the level after the fact. I also want to know whether a better estimate of $$F$$ and $$\Omega$$ would have been closer to begin with. On its own portfolio the sector and style model forecast 7.0% volatility in both periods, against a realized 8.1% through 2021 and 8.3% after. I hold the filled portfolios fixed, change one part of the estimate at a time with settings from the literature,[^use4] and compare the forecasts. Nothing is traded again.

I start with the half-life. One window of 63 sessions has to follow volatility, which moves quickly, and estimate 171 correlations, which takes more data. I can estimate them apart and put them back together,

$$
F_{kl}=\rho_{kl}\,\sigma_k\,\sigma_l ,
$$

with 63 sessions for the volatilities $$\sigma_k$$ and 504 for the correlations $$\rho_{kl}$$. Stock shrinkage already works this way, with 21 and 756 sessions.

Daily covariances also ignore serial correlation, which can matter when positions are held for three weeks. The Newey–West correction adds the autocovariances $$\Gamma_l$$ at lags $$l$$,

$$
\begin{aligned}
F_{\rm NW}&=\Gamma_0+\sum_{l=1}^{L}k_l\left(\Gamma_l+\Gamma_l^\top\right),\\
k_l&=1-\frac{l}{L+1},
\end{aligned}
$$

and I use five lags for the volatilities and two for the correlations.

The last one concerns $$\Omega$$. The stocks with the lowest estimated volatility tend to be underestimated and the most volatile ones overestimated, so I pull each $$\widehat\sigma_i$$ toward the cap-weighted mean $$\bar\sigma$$ of its size decile, and pull outliers harder:

$$
\begin{aligned}
\sigma_i^{\rm SH}&=v_i\bar\sigma+(1-v_i)\,\widehat\sigma_i,\\
v_i&=\frac{q\,|\widehat\sigma_i-\bar\sigma|}{\Delta_\sigma+q\,|\widehat\sigma_i-\bar\sigma|}.
\end{aligned}
$$

Here $$\Delta_\sigma$$ is the standard deviation of the volatilities in the decile and $$q=0.1$$. Table 6 gives the change in QLIKE on the model’s own portfolio. A negative number is a better forecast.

<table id="table-6" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 6.</span> <span class="caption-title">Change in QLIKE on the factor model’s own portfolio.</span> Against the original model, with joint 95% intervals across the arms tested.</caption>
  <thead><tr><th scope="col">Refinement</th><th scope="col">1999–2021</th><th scope="col">2022–26</th></tr></thead>
  <tbody>
    <tr><th scope="row">Separate half-lives</th><td>−0.023 [−0.044, −0.002]</td><td>−0.046 [−0.083, −0.010]</td></tr>
    <tr><th scope="row">Newey–West</th><td>−0.004 [−0.020, +0.012]</td><td>+0.028 [+0.009, +0.047]</td></tr>
    <tr><th scope="row">Shrunk idiosyncratic volatility</th><td>+0.012 [+0.002, +0.021]</td><td>+0.011 [+0.004, +0.017]</td></tr>
  </tbody>
</table>

Separating the half-lives improved the forecast on this portfolio in both periods. After 2021 it raised ex ante volatility from 7.0% to 7.6%. But it also raised the forecast on the other two portfolios, where the model already ran high in those years, at 11.0% against 9.6% on the stock-shrinkage portfolio, and it didn’t help there. With the rolling calibration the difference was gone, with intervals that include zero on all three portfolios in both periods.

Newey–West is meant for the move over the whole holding period, so I also scored it on that, and no interval excluded zero. Shrinking the idiosyncratic volatilities did remove the bias it targets: the least volatile decile realized 1.09 times its ex ante volatility before and 0.98 after, and the most volatile 0.93 and 0.99. The portfolio’s forecast still got slightly worse, because it was too low to begin with and this lowers it further.

I also looked at the factors themselves. A loading that changes completely from month to month is hard to hedge, and a correlation of at least 0.80 between one month’s loadings and the next is a common rule of thumb. Six of the seven styles average 0.96 or more. Short-term return averages 0.08, because a 21-session return is almost entirely replaced within a month. Collinearity is mild. When I regress each style on the sectors and the other styles, the variance inflation factor $$1/(1-R^2)$$ averages at most 2.8, for residual volatility.

## What I’d keep the factor model for
{: #what-changes-when-the-risk-model-changes }

If you gave me a list of stocks and asked me to hedge them for a day, I’d use the factor model with shrunk residual correlations. Three weeks is a different question. After 2021 I couldn’t tell whether the hedge was any better over that horizon. And once I calibrated both models, the factor target didn’t beat stock shrinkage on return or Sharpe in either period.

The number I keep coming back to is 9.6%. That’s how much volatility I got on a portfolio that stock shrinkage put at 7%. I’d spend time getting that estimate right before tinkering with the half-lives. I held the positions fixed for those tests, so I still don’t know which stocks the optimizer would have picked with the refinements.

Even if I used stock shrinkage for sizing, I’d still want the factor model. Say I’ve got the risk down to 7%. How much of it is momentum? How much is idiosyncratic? And did I earn anything on the momentum bet? I can get at those questions with factor exposures and returns.

If I took it further I’d start with the industries. In [Part 2]({% link _posts/2026-11-20-residual-risk.md %}) most of the co-movement that persists is within sectors, and industry factors could pick that up, at the cost of thin groups where few stocks set the factor return. After that I’d let the optimizer use the refined covariance, together with an adjustment for the combinations it favors. I’d also question the short-term return style. With a stability of 0.08 it behaves more like a signal than a risk factor.

## References

- Menchero, Jose, D. J. Orr, and Jun Wang (2011). [*The Barra US Equity Model (USE4): Methodology Notes*](https://www.top1000funds.com/wp-content/uploads/2011/09/USE4_Methodology_Notes_August_2011.pdf). MSCI.
- Paleologo, Giuseppe A. (2021). [*Advanced Portfolio Management: A Quant’s Guide for Fundamental Investors*](https://www.wiley.com/en-us/advanced-portfolio-management-a-quant%27s-guide-for-fundamental-investors-p-9781119789802). Wiley, §6.3 and §7.2.
- Paleologo, Giuseppe A. [“Linear Models of Asset Returns”](https://www.dropbox.com/scl/fi/1nqzz8zfikjace6g5fa5j/FINC_B8420_3_simple.pdf?rlkey=pj6boer325ci9e3bys5rt5vdz&dl=0). Columbia Quantitative Investing, Lecture 3.
- Pedersen, Lasse Heje, Abhilash Babu, and Ari Levine (2021). “[Enhanced Portfolio Optimization](https://www.aqr.com/Insights/Research/White-Papers/Enhanced-Portfolio-Optimization).” *Financial Analysts Journal*.
- Zhang, Ray (2023). “[Modeling Equities Returns: The Linear Case](https://www.hudsonrivertrading.com/hrtbeat/modeling-equities-returns/).” *The HRT Beat*, Hudson River Trading.

[^barra-history]: Menchero, Orr and Wang (2011), §1.2, which traces the multi-factor risk model to Rosenberg (1974).

[^use4]: The [USE4 methodology notes](https://www.top1000funds.com/wp-content/uploads/2011/09/USE4_Methodology_Notes_August_2011.pdf) describe the same standardization, regression weights and market constraint.

[^idio]: Paleologo (2021), §7.2.1. The book writes it as a cap on the factor share, which is one minus the idiosyncratic share.
