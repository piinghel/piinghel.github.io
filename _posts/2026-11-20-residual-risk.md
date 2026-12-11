---
layout: post
interactive_charts: true
title: "Factor Risk Models, Part 2: Residual Risk After Sectors and Styles"
description: "On the day NVIDIA fell 17%, an industrial stock made a better hedge than another tech stock. I looked for clues in the previous year’s returns."
date: 2026-11-20
last_modified_at: 2026-12-12
categories: ["Portfolio construction"]
article_label: Factor risk · Part 2 of 2
series_id: factor-risk
series_order: 2
permalink: /quants/residual-risk.html
---

On 27 January 2025, after DeepSeek's low-cost model shook the AI trade, NVIDIA fell 17%. Vertiv, which builds power and cooling for NVIDIA-based data centers and is classified in Industrials, fell 30%. Workday, an HR-software company in the same technology sector as NVIDIA, rose 2%. A pair long $100 of NVIDIA and short $100 of Vertiv made $12.91 that day; the same long against a $100 Workday short lost $19.26. By sector, Workday looks like the hedge, but the shared AI exposure sat with Vertiv, in another sector.[^vertiv]
{: .mathjax-ignore}

The model I built in [*Factor Risk Models, Part 1*]({% link _posts/2026-11-20-factor-risk-sizing.md %}) has no AI factor. Like Barra’s models, it treats the residuals as uncorrelated across stocks.[^use4] If two stocks share a risk the factors miss, the portfolio can look more diversified than it is.

The year before the selloff gave me some reason to prefer Vertiv as a
hedge. After taking out the market, sector and style moves, NVIDIA’s
residual correlation was 0.14 with Vertiv and −0.10 with Workday.
I picked this example knowing what happened on 27 January, though.

To see whether I could have used that information ahead of time, I
estimate the relationships in one year and follow the same stocks through
the next. Then I let the optimizer use the residual correlations, keeping
the factors and idiosyncratic volatilities fixed.

## Residual correlation in the risk forecast

Idiosyncratic returns are the residuals of Part 1's daily cross-sectional regression; I use the two terms interchangeably. Part 1 gave them a diagonal covariance, $$\Omega=\operatorname{diag}(\omega_1^2,\dots,\omega_n^2)$$, with $$\omega_i$$ the idiosyncratic volatility of stock $$i$$. Letting the residuals correlate fills in the off-diagonal entries,

$$
\Omega_{ij}=\rho_{ij}\,\omega_i\,\omega_j,
$$

where $$\rho_{ij}$$ is the residual correlation of stocks $$i$$ and $$j$$ and $$\rho_{ii}=1$$. In matrix form $$\Omega=DRD$$, with $$D=\operatorname{diag}(\omega_1,\dots,\omega_n)$$ and $$R$$ the matrix of the $$\rho_{ij}$$. For portfolio weights $$w$$ the idiosyncratic variance then has two parts:

$$
w^\top\Omega w=\sum_i w_i^2\,\omega_i^2+\sum_{i\neq j}w_i\,w_j\,\rho_{ij}\,\omega_i\,\omega_j .
$$

The first sum is all a diagonal model sees. The second has a term for every pair, and its sign depends on the positions as well as the correlation: a positive $$\rho_{ij}$$ adds risk when $$i$$ and $$j$$ are on the same side and offsets it when one is long and the other short. On 27 January, even with the factor moves taken out, the short in Vertiv earned more than the long in NVIDIA lost, and the pair made $11.26 on residual returns alone. A market-neutral portfolio leans on the diagonal assumption more than most, because much of its factor risk cancels and most of what's left is idiosyncratic.

The awkward part is deciding how much of last year’s correlation to
believe. At the four year-ends before the selloff, my estimate for
NVIDIA and Vertiv ranged from −0.03 to 0.21. Even the sign changed.

I start by looking for groups of stocks that keep moving together.
Then I do the same for principal components. In both cases the only
part of the risk model I change is $$R$$.

## Groups found in one year still move together in the next

I start with the residuals from the daily fit in Part 1, which takes
out the market, broad sectors and seven style factors. At the end of
each year I group stocks by how closely their residuals
moved together over the past 252 sessions. I then leave the groups
alone for another 252 sessions. I can follow about 93% of the stocks
through both windows, on average.

For each window I take the average correlation of pairs in the same
group and subtract the average for pairs in different groups. That’s
the gap below each matrix in Figure 1.

I’d expect to see blue squares along the diagonal in the middle panel.
I put those stocks next to each other precisely because they moved
together. What interests me is how much of each square I can still
make out a year later, on the right.

I’ve started with December 2021 because that’s when the groups held
up best. Look at the large square just below the middle. Then try
December 2020.
{: #stock-correlations }

<div id="figure-1" class="research-figure responsive-figure">
  {% include blog-chart.html chart="correlations" source="/assets/residual-risk/correlations.json?v=2" base="/assets/residual-risk/matrix" mobile="/assets/residual-risk/matrix_mobile" version="6" label="Stock returns, residuals and the next year’s residuals in the same stock order. For the 850 stocks grouped in December 2021, the residual correlation gap fell from 8.5 to 5 percentage points." %}
  <p class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Stock correlations before and after factor removal.</span> Each year-end has its own groups, outlined in the three panels. The same stocks appear in the same order across all three. Tiles show mean pair correlations, with colours capped at ±40%.</p>
</div>

In 2021, taking out the factors brought average correlation down from
about 25% to almost zero. Stocks in the same group were still 8.5
percentage points more correlated than stocks in different groups.
Over the next 252 sessions that gap was 5 points.

Go back just one year and the comparison changes. The December 2020
groups started with an even wider gap, 9.1 points. A year later only
2.9 points were left.

I’d miss this if I just looked at the average across all pairs.
From January 1999 to May 2026, the average trailing one-year correlation
of stock returns ranged from 11% to 56%. For residuals it stayed within
a tenth of a percentage point of zero.

One fairly simple explanation is that I’ve rediscovered the sectors.
So I shuffled the group labels within each sector. That way each group
kept exactly the same sector mix, but the stocks filling those places
changed.

Figure 2 shows the gap for each set of groups, first over the year
I used to pick them and then over the following year. On average it
fell from 4.7 to 2.1 percentage points.

<div id="figure-2" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/factor-risk-sizing/residuals" mobile="/assets/factor-risk-sizing/residuals_mobile" version="2" alt="Across all 27 year-ends from 1998 to 2024 the residual correlation gap narrowed the following year. The December 2021 groups kept the largest gap, 5.05 percentage points." %}
  <p class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">How much of the gap lasted?</span> Each dot shows the gap when I formed the groups in December. The bar shows the gap for the same pairs over the next 252 sessions.</p>
</div>

How close did the shuffle get? For each year I took the 95th
percentile of the next year’s gaps after shuffling. The highest
of those 27 cutoffs was 0.12 points. Even the weakest result for
the original groups, the ones I picked in December 2006, was 0.78 points.

Most of the persistence was within sectors. Through 2021 the forward gap was about 8 points for same-sector pairs and less than 1 point for cross-sector pairs matched on industry mix. The cross-sector gap was positive in each of those 23 formation years. That points at the sector factors. The model has broad sectors, and finer industry factors would move some of this co-movement from the residuals into the factors. I haven’t tested how much.

## The shared directions persist at a smaller scale

A group puts each stock in one place. Principal component analysis (PCA) instead looks for weighted combinations of stocks whose residuals move together, and these can cut across groups. I divide each stock's residuals by its own idiosyncratic volatility first, so the components describe co-movement rather than size. The first component is the combination with the largest variance. In a typical weekly fit it explained about 3% of the standardized idiosyncratic variance.

What a component means for a portfolio depends on the portfolio's exposure to it. Two stocks that move together have a large common component and a smaller one that sets them against each other. With equal and opposite weights on the two standardized residuals, the common move cancels and the spread’s risk comes from the smaller component.

A component chosen for its large variance will look strong in the window that chose it. So I hold each component's weights fixed and measure its variance over the next 252 sessions, using stocks observed in both windows. Each window is standardized by its own volatilities, so the comparison follows changes in co-movement and leaves out changes in volatility levels. Figure 3 orders the components by the variance they explained when estimated and shows how much each kept a year later, next to an industry-shuffled comparison.

<div id="figure-3" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/residual-risk/directions" mobile="/assets/residual-risk/directions_mobile" version="3" alt="PCA directions lose variance after formation but retain more than shuffled directions with the same industry composition. Through 2021, PCs two through five fall from 14.30 to 4.36 versus 1.64 for the shuffle." %}
  <p class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Principal directions after formation.</span> Compare formation, following-year and industry-shuffled variances on the same doubling scale. One is the reference for uncorrelated residuals. Formation years have equal weight.</p>
</div>

The directions lost most of their formation variance and still kept more than the shuffle. Through 2021, components two through five fell from about 14 units of variance per direction to about 4 the following year, while the industry shuffle came in below 2. The four formation years after that showed the same pattern.

## Three ways to carry residual correlation forward

To test whether these relationships improve risk forecasts, I change $$R$$ and keep the factors and idiosyncratic volatilities fixed. The baseline is $$R=I$$, which gives no credit for residuals that offset. The others start from $$S$$, the trailing 252-session residual correlation matrix, and differ in how much of it they keep:

- Shrinkage pulls every pair toward zero by the same fraction $$\alpha$$, set by the [Ledoit–Wolf formula from Part 1]({% link _posts/2026-11-20-factor-risk-sizing.md %}#what-goes-into-a-position).
- One component keeps only the co-movement along the first principal component and puts the rest of each stock's variance back on the diagonal, so pairs correlate only through that component.
- Components plus shrinkage keeps one or five components at full strength and shrinks the rest of $$S$$ toward zero.

In symbols, a kept component with variance $$\lambda$$ and weights $$q$$ contributes $$\lambda qq^\top$$ to $$S$$. With $$L$$ the sum over the kept components and $$U=S-L$$ the leftover, the three estimates are, in the order above,

$$
\begin{aligned}
R_1&=(1-\alpha)S+\alpha I,\\
R_2&=L+\operatorname{diag}(U),\\
R_3&=L+(1-\delta)U+\delta\operatorname{diag}(U),
\end{aligned}
$$

where $$\operatorname{diag}(\cdot)$$ keeps only a matrix's diagonal and $$\delta$$ is the shrinkage weight.

Each makes a different bet about the next year. Shrinkage assumes a same-group pair and a cross-sector pair fade by the same fraction. A kept component is carried forward at the variance it had in the trailing window. Keeping fewer components can also make a hedge look better than the sample says, because the dropped components are the ones that set correlated stocks against each other.

## The trailing correlation helped within sectors

I score each forecast against the correlations observed over the following 252 sessions. Within each formation year I average the squared errors over the pairs of one kind, then average across years and take the square root:

$$
E=\sqrt{\frac{1}{Y}\sum_{y=1}^{Y}\frac{1}{N_y}\sum_{(i,j)}\bigl(\widehat\rho_{ij,y}-\rho_{ij,y}^{\,\rm next}\bigr)^2}.
$$

Here $$\widehat\rho_{ij,y}$$ is the forecast correlation of stocks $$i$$ and $$j$$ at formation in year $$y$$, $$\rho_{ij,y}^{\,\rm next}$$ is the correlation observed over the next 252 sessions, $$N_y$$ is the number of pairs and $$Y$$ the number of years. Each year counts equally. I multiply $$E$$ by 100 to report the error in correlation points.

Figure 4 shows the change in that error relative to predicting zero correlation, with one panel for each kind of stock pair. For pairs in the same sector and group, carrying the trailing correlation forward cut the error through 2021 from about 17 correlation points (forecasting zero) to 12.

For pairs in different sectors and groups, zero was hard to improve on. Predicting zero or using ordinary shrinkage gave errors of around 8 points, and keeping five components pushed the error higher. An individual cross-sector hedge can be sensitive to a miss of that size.

NVIDIA and Vertiv are one such cross-sector pair, though a single pair says little about the average. At the end of 2024 their trailing residual correlation was 0.13; shrinkage cut it to 0.04, and five components with shrinkage gave 0.10. Over the next 252 sessions the pair realized 0.25, so the trailing estimate came closest.

<div id="figure-4" class="research-figure responsive-figure">
  {% include theme-svg-figure.html base="/assets/residual-risk/pair-errors" mobile="/assets/residual-risk/pair-errors_mobile" version="2" alt="Changes in next-year pair correlation error versus forecasting zero. All estimators improved on zero for stocks in the same sector and cluster. The cross-sector, different-cluster forecasts increased error in both periods." %}
  <p class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Next-year correlation error by stock-pair group.</span> Negative values mean smaller errors than forecasting zero correlation. Units are correlation points. Formation years have equal weight within each panel.</p>
</div>

## Keeping five components overstated their forward risk

The five-component estimate forecast much more variance in its retained directions than the next year delivered. Through 2021 it assigned about 15 units of variance per direction to components two through five, and the following year delivered about 4, close to the ordinary-shrinkage forecast. Ordinary shrinkage also had lower forecast loss for components two through five in all 27 formation years.

Most of that is the fade after formation, since this estimate carries each direction forward at its trailing variance. Shrinking the leftover adds a little more. In the leftover $$U$$, a kept direction has no variance: the stocks' leftover variances and covariances cancel along it. Shrinking the covariances removes part of that cancellation, so the forecast for the direction ends up above its trailing variance $$\lambda$$:

$$
q^\top Rq=\lambda+\delta\,q^\top\operatorname{diag}(U)\,q.
$$

The second term is the shrinkage weight times the stocks' leftover variance along that direction, so it can't be negative.

The effect on forecast portfolio risk was small. On the positions held after fills, dropping residual correlations moved the factor target’s later volatility forecasts by less than a tenth of a percentage point on either set of holdings. One possible reason is that each covariance enters portfolio variance multiplied by the two signed weights, so contributions can cancel across the long and short sides even when individual residual correlations are material.

## What changed in the long/short portfolio

In the backtest, the residual estimate can change which stocks the optimizer holds. I keep the Ridge scores, turnover penalty and [limits from Part 1]({% link _posts/2026-11-20-factor-risk-sizing.md %}#the-objective-and-constraints) fixed, including the 3.5% absolute target weight per stock. I compare what the resulting portfolios delivered after fees.

As in Part 1, each portfolio runs on three staggered schedules and I report the average of each statistic over the three. P&L is in points of fixed capital, annualized over 252 sessions, and Sharpe uses a zero cash return.

<table id="table-1" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Portfolios across residual risk estimates.</span> Net P&amp;L is in annual points of fixed capital. The residual methods share factors and idiosyncratic volatilities.</caption>
  <thead><tr><th>Risk estimate</th><th>Net P&amp;L (pts/yr)</th><th>Volatility</th><th>Sharpe</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="4">January 1999 – December 2021</th></tr>
    <tr><th scope="row">Diagonal residuals</th><td>7.95</td><td>8.12%</td><td>0.98</td></tr>
    <tr><th scope="row">One residual PC</th><td>7.96</td><td>8.02%</td><td>0.99</td></tr>
    <tr><th scope="row">Residual shrinkage</th><td>7.90</td><td>7.89%</td><td>1.00</td></tr>
    <tr><th scope="row">One PC + shrinkage</th><td>7.90</td><td>7.86%</td><td>1.00</td></tr>
    <tr><th scope="row">Five PCs + shrinkage</th><td>7.90</td><td>7.83%</td><td>1.01</td></tr>
    <tr><th scope="row">Stock shrinkage</th><td>10.62</td><td>8.73%</td><td>1.22</td></tr>
    <tr class="period-heading"><th colspan="4">January 2022 – May 2026</th></tr>
    <tr><th scope="row">Diagonal residuals</th><td>2.99</td><td>8.28%</td><td>0.36</td></tr>
    <tr><th scope="row">One residual PC</th><td>3.31</td><td>8.24%</td><td>0.40</td></tr>
    <tr><th scope="row">Residual shrinkage</th><td>4.20</td><td>8.04%</td><td>0.52</td></tr>
    <tr><th scope="row">One PC + shrinkage</th><td>4.14</td><td>8.06%</td><td>0.52</td></tr>
    <tr><th scope="row">Five PCs + shrinkage</th><td>4.22</td><td>7.99%</td><td>0.53</td></tr>
    <tr><th scope="row">Stock shrinkage</th><td>7.64</td><td>9.65%</td><td>0.79</td></tr>
  </tbody>
</table>

After 2021 ordinary residual shrinkage had higher net P&amp;L than diagonal residuals, 4.2 points a year against 3.0, with modestly lower volatility. Its net Sharpe was 0.16 higher, and the paired interval runs from +0.06 to +0.25. Through 2021 it lowered volatility with a small decline in P&amp;L. Adding five components barely moved net Sharpe after 2021, and the paired interval allowed small gains or losses.

Stock shrinkage had the highest net P&amp;L and Sharpe in both periods, at higher volatility than any of the residual estimates. That row is a different covariance model, though, and Part 1 found that most of its extra volatility came from the level of its variance forecast.

## Takeaways

There is co-movement left in the residuals after sectors and styles, and some of it lasts. Groups formed in one year were still about 2 correlation points tighter the next, more than a sector-matched shuffle gives, and most of that sat within sectors. The principal directions held up less well. They kept less than a third of their variance a year later, so keeping five of them at full strength was too much.

In the portfolio, plain shrinkage of the residual correlations did about as well as the more elaborate estimates. After 2021 it earned more than diagonal residuals with a bit less volatility, and adding components on top barely moved it. So if I carry residual correlations forward at all, I'd shrink them and leave the components out.

There’s a catch with the example I started with. When I formed the groups
in December 2024, NVIDIA, Vertiv and Workday ended up in three different
groups. Each stock gets just one label. A relationship with a single
business partner can matter without being strong enough to put the two companies
in the same group.

Since most of the persistent co-movement was within sectors, I’d try
finer industry factors next. I’d still have to look in the residuals
for a link like the one between NVIDIA and Vertiv.

In [*Performance Attribution*]({% link _posts/2026-09-09-portfolio-attribution.md %}#table-2), I turn to the realized P&L of the calibrated stock-shrinkage portfolio and use the factor model to see which exposures earned a return and which drove the portfolio's swings.

## References

- Menchero, Jose, D. J. Orr and Jun Wang (2011). “[The Barra US Equity Model (USE4): Methodology Notes](https://www.top1000funds.com/wp-content/uploads/2011/09/USE4_Methodology_Notes_August_2011.pdf).” MSCI.
- Letchford, Adrian (2025). “[Statistical Factor Modeling](https://osquant.com/papers/2025/statistical-factor-modelling/).” *OSQuant*.

[^use4]: Menchero, Orr and Wang (2011), §§1.3 and 2.1.
[^vertiv]: Vertiv announced the power and cooling design, co-developed with NVIDIA for the GB200 NVL72 platform, on 15 October 2024. The returns are close to close, before fees.
