---
published: true
layout: post
interactive_charts: true
toc: true
title: "Reducing Rebalancing Luck"
description: "Staggering three Ridge portfolios lowers realized volatility and narrows the spread of returns across rebalance calendars."
date: 2026-09-05
last_modified_at: 2026-12-11
categories: ["Portfolio construction"]
article_label: Portfolio construction · Rebalancing
permalink: /quants/rebalancing-luck.html
home_after: _posts/2026-08-29-joint-sizing.md
github_repositories:
  - label: Research code
    url: https://github.com/piinghel/rebalance-tranching
---

<link rel="stylesheet" href="{{ '/assets/css/rebalancing-luck.css' | relative_url }}?v=3">

Rebalance every three weeks and you still have to choose which week to start.
Suppose I use Friday signals. I can start this Friday, next Friday, or the
Friday after. Each schedule uses the same Ridge model and sizing rules, yet
the choice can make a sizeable difference to the backtest. Hoffstein, Sibears and
Faber call this rebalance timing luck.

I wanted to see what happens if I put a third of the notional on each
schedule. That's *tranching*. Because the three portfolios get new targets in different weeks,
it might help in two ways. Their daily returns can partly offset each other,
and the result can depend less on which dates I happen to pick.

I keep the Ridge ranking from [*Combining Multiple Predictors:
The Linear Case*]({% link _posts/2025-02-09-combining-predictors.md %}#from-predictions-to-portfolios)
and the trading rules from [*From Volatility Scaling to Joint
Sizing*]({% link _posts/2026-08-29-joint-sizing.md %}#trading-controls) fixed,
and vary only the rebalance dates. I show September 1998–December 2021
and January 2022–May 2026 separately.

## The starting week
{: #the-starting-week-matters }

The starting week alone was enough to pull the paths apart. The three
Friday lines in Figure 1 use the same signal and trading rule and differ
only in the week they start. From January 2022 to May 2026 the weakest
earned 5.73% a year after costs and the strongest 8.95%, while the three
together earned 7.70%. Had I picked the weakest week, the entire portfolio
would have followed that path. In the blend, that schedule carries only a third of each
day's P&L.

<figure id="figure-1" class="research-figure rebalancing-figure responsive-figure">
  {% include blog-chart.html chart="schedules" source="/assets/rebalancing-luck/ridge-paths.json?v=4" base="/assets/rebalancing-luck/ridge-paths" mobile="/assets/rebalancing-luck/ridge-paths_mobile" label="The three Friday starting weeks finish at different levels. The equal-notional blend ends between the strongest and weakest schedules." version="3" %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Three Friday starting weeks.</span> Each selected period starts at 100 and compounds daily net P&amp;L per unit of fixed notional, so the distance between the lines is the effect of the starting week.</figcaption>
</figure>

## Three staggered portfolios
{: #split-the-portfolio-across-three-weeks }

Staggering turns one rebalance every three weeks into a smaller one every
week. The first portfolio in Figure 2 gets a new target in week 1, carries its
positions for two weeks, and rebalances in week 4. The other two portfolios start
one week apart, so one third of the notional comes due each week.

<figure id="figure-2" class="sleeve-figure">
  <table class="sleeve-schedule" aria-label="Two cycles of the staggered rebalance schedule">
    <colgroup span="1"></colgroup><colgroup span="3"></colgroup><colgroup span="3"></colgroup>
    <thead>
      <tr><td></td><th scope="colgroup" colspan="3">First cycle</th><th scope="colgroup" colspan="3">Second cycle</th></tr>
      <tr><th scope="col">Portfolio</th>{% for week in (1..6) %}<th scope="col" aria-label="Week {{ week }}">W{{ week }}</th>{% endfor %}</tr>
    </thead>
    <tbody>
      {% for book in (1..3) %}
      {% assign repeat = book | plus: 3 %}
      <tr>
        <th scope="row">{{ book }} <small>⅓ notional</small></th>
        {% for week in (1..6) %}
        {% if week == book or week == repeat %}
        <td><span class="sleeve-trade" role="img" aria-label="Rebalance">●</span></td>
        {% else %}
        <td><span class="sleeve-hold" role="img" aria-label="Carry positions"></span></td>
        {% endif %}
        {% endfor %}
      </tr>
      {% endfor %}
    </tbody>
  </table>
  <figcaption class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">One portfolio rebalances each week.</span> Dots mark scheduled rebalances. Holidays can shift the signal and fill dates.</figcaption>
</figure>

All three schedules use the same 80 ranking predictors, rank buffer and turnover
penalty. The backtest fills orders at the next session's close and charges
5 bp per dollar traded. It uses the same 7% ex ante risk budget as the
joint-sizing article, but its volatility forecast for the same holdings
is lower than there, so positions are larger.

Each schedule gets one third of the fixed notional. The blend’s positions and daily P&L are both simple averages of the three schedules:

$$
\begin{aligned}
w_{i,t}^{\rm blend}&=\tfrac13\sum_{j=1}^{3}w_{i,t}^{(j)},\\
r_t^{\rm blend}&=\tfrac13\sum_{j=1}^{3}r_{j,t}.
\end{aligned}
$$

The signed weight $$w_{i,t}^{(j)}$$ is stock $$i$$’s position in portfolio $$j$$ on day $$t$$ as a fraction of that portfolio’s notional. If two portfolios are 3% and 1.5% long a stock and the third holds none, the blend is 1.5% long. Likewise, $$r_{j,t}$$ is each portfolio’s daily net P&L per unit of its own notional. The blend’s daily return is just the average, but its volatility also depends on how closely the three portfolios move together.

The order matters when I calculate volatility. For a given weekday, I measure each schedule’s
volatility first and then average the three.
For the blend, I average the daily P&L first and measure the volatility of that
one path. I use the same distinction for return, Sharpe and drawdown. Returns
are compounded and annualized, and Sharpe uses 252 sessions and a zero cash rate.

## Lower volatility
{: #staggering-the-portfolios-lowers-volatility }

The three portfolios share many holdings. When their positions differ, a bad day
for one portfolio can be milder for another, and the less closely they move
together, the more volatility the blend removes. For three portfolios with the
same volatility $$\sigma$$ and pairwise correlation $$\rho$$, the
equal-weight blend has volatility

$$
\sigma_{\mathrm{combined}}=\sigma\sqrt{\frac{1+2\rho}{3}}.
$$

I repeat the Friday comparison for all five weekdays. For every weekday in
both periods, the blend had lower volatility than any of its three
standalone portfolios. In the validation period the average fell from 8.75% to 8.15%.

The reduction was smaller in the later sample, from 9.65% to 9.26%, because
the portfolios moved more closely together: their average correlation rose from
0.80 to 0.88. With similar standalone volatilities, the formula gives
reductions of about 7% and 4%, close to what I find.

With the same average arithmetic return and a little less volatility, the average Sharpe after 2021 rose from 0.81 to 0.84 (Table 1). The compounded return was slightly higher and the drawdown much the same.

<table id="table-1" class="research-table comparison-table risk-performance-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Standalone schedules and weekday blends.</span> Averages across 15 schedules or five blends. Return, volatility and drawdown are percentages.</caption>
  <thead><tr><th>Metric</th><th>Single<br>schedule</th><th>Three<br>tranches</th></tr></thead>
  <tbody>
    <tr class="period-heading"><th colspan="3">September 1998–December 2021</th></tr>
    <tr><th scope="row">Net return</th><td>11.67</td><td>11.73</td></tr>
    <tr><th scope="row">Volatility</th><td>8.75</td><td>8.15</td></tr>
    <tr><th scope="row">Sharpe</th><td>1.30</td><td>1.40</td></tr>
    <tr><th scope="row">Max drawdown</th><td>−18.48</td><td>−17.50</td></tr>
    <tr class="period-heading"><th colspan="3">January 2022–May 2026</th></tr>
    <tr><th scope="row">Net return</th><td>7.62</td><td>7.66</td></tr>
    <tr><th scope="row">Volatility</th><td>9.65</td><td>9.26</td></tr>
    <tr><th scope="row">Sharpe</th><td>0.81</td><td>0.84</td></tr>
    <tr><th scope="row">Max drawdown</th><td>−9.85</td><td>−9.64</td></tr>
  </tbody>
</table>

## Less calendar dispersion
{: #staggering-narrows-the-spread-across-calendars }

The other question is how much the annualized return changes when I pick
a different calendar. With a single portfolio I have 15 choices, one for each
weekday and starting-week combination. With three portfolios I use all the
starting weeks and have five choices left, one per weekday. I measure the
spread as the standard deviation of the annualized returns across the
choices in each case.

Each extra portfolio cut the spread in the later sample. I also tried two
portfolios, which still leaves a choice of which starting week to
skip. Dispersion fell from 1.11 percentage points with one portfolio to 0.62
with two and 0.31 with three.

The fall was smaller in the validation period, from 0.75 to 0.50 points. Even so, the
blends varied more across weekdays than the steadiest single starting week
did, at 0.34 points.

Part of the narrowing is built in, since a blend sits near the middle of
its three portfolios. The backtest measures how large that effect is and how much weekday spread
remains.

Figure 3 shows the ranges. In the later period, the fifteen single
schedules ranged from 5.65% to 9.42% a year and the five blends from 7.13%
to 8.08%. Holding all three starting weeks lifted the weakest outcome and gave up the strongest, but the weekday choice still mattered.

<figure id="figure-3" class="research-figure rebalancing-figure responsive-figure">
  {% include blog-chart.html chart="calendars" source="/assets/rebalancing-luck/ridge-calendars.json?v=7" base="/assets/rebalancing-luck/ridge-calendars" mobile="/assets/rebalancing-luck/ridge-calendars_mobile" label="Annualized net returns for 15 single schedules, 15 pairs and five three-portfolio blends in each period. After 2021, the range narrows from 5.65–9.42% for one portfolio to 7.13–8.08% for three." version="7" %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Return dispersion across schedules and blends.</span> Each dot is one of 15 schedules, 15 same-weekday pairs or five three-portfolio blends. Lines span each group’s range; a narrower range means the calendar choice mattered less.</figcaption>
</figure>

## Week and weekday
{: #the-week-and-weekday-interact }

Which starting week did best depended on the weekday. To measure how much, I
split each calendar's annual return $$R_{dk}$$, for weekday $$d$$ and starting week
$$k$$, into

$$
\begin{aligned}
R_{dk}-\bar R
  &= (\bar R_d-\bar R)+(\bar R_k-\bar R)\\
  &\quad +(R_{dk}-\bar R_d-\bar R_k+\bar R),
\end{aligned}
$$

where $$\bar R$$ is the mean over all 15 calendars, $$\bar R_d$$ the mean for a weekday
and $$\bar R_k$$ the mean for a starting week. The three terms are the weekday, the
starting week and their interaction. Squared and summed over the calendars, they
add up to the total, and Table 2 gives each one's share.

After 2021, the third
starting week was the best of the three with Monday signals at 8.80% a
year, and the weakest with Friday signals at 5.73%. Averaging over weekdays makes the
starting-week differences look small because those differences can reverse.

<table id="table-2" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Sources of calendar dispersion.</span> Shares of squared deviations in annualized net returns across 15 calendars. The interaction measures how the starting-week effect varies by weekday.</caption>
  <thead><tr><th>Component</th><th>1998–2021</th><th>2022–May 2026</th></tr></thead>
  <tbody>
    <tr><th scope="row">Weekday</th><td>45.2</td><td>7.7</td></tr>
    <tr><th scope="row">Starting week</th><td>23.1</td><td>0.2</td></tr>
    <tr><th scope="row">Week × weekday</th><td>31.7</td><td>92.0</td></tr>
  </tbody>
</table>

That interaction accounts for about 92% of the squared differences
from the average calendar return after 2021. The starting week mattered quite
a bit for Friday even though it explained little on average.

## The historical spread
{: #putting-the-spread-in-context }

A calendar that wins in a backtest might have a persistent advantage.
Before preferring it, though, I want to know how unusual the full spread
across the fifteen standalone calendars is. So I build histories in which
no calendar has an edge and see how wide the spread gets anyway.

I give the 15 calendars the same mean daily return, then resample blocks
of 63 sessions. Every calendar gets the same blocks, so the returns still
move together within each sampled block. For each of 2,000 draws, I measure the distance from the
lowest to the highest compounded annual return.

In the validation period, 48% of
the draws produced a range at least as wide as the observed 2.65 points.
In the later period, 87% matched or exceeded the observed 3.77 points.

The block length made little difference: across 21, 63 and 126 sessions,
the frequencies were 45–55% and 87–90%, respectively. So a gap this wide is
common even when every schedule has the same mean daily return, and its
size alone gives me little reason to back the historical winner.

## Smaller trades, more orders
{: #smaller-trades-more-rebalance-cycles }

Staggering slices the same trading into more orders. After 2021 the average
number of orders rose from 2,429 to 7,288 a year, with each portfolio's order
sizes scaled to a third, so the total amount traded stayed the same on
average. Two-way turnover, the value of purchases plus sales divided by
portfolio notional, was 18.83 times notional a year in both cases.

At 5 bp per dollar traded, that works out to 0.94 percentage points a year
after 2021 with or without staggering, and 1.29 points in the validation period. Smaller
orders spread demand for liquidity across dates and may reduce market
impact, while more orders and rebalance cycles can add ticket charges and
operational work. Which matters more depends on order size relative to
available liquidity and how the orders are worked. The backtest prices
traded notional at a flat rate. A study by
Zarattini and Pagani models how these execution trade-offs vary with account
size.

## Weekly thirds
{: #combining-starting-weeks-is-the-better-default }

What I like about weekly thirds is that I can keep the three-week cycle and
take the starting-week decision off the table. In this backtest, the
portfolio moved a little less day to day and the annual return depended
less on the calendar. After 2021 the Sharpe gain was small enough that the way
I price and work the extra orders could outweigh it.

## References

- Corey Hoffstein, Justin Sibears and Nathan Faber, *Rebalancing Timing Luck: The Difference between Hired and Fired*, summarized in [Newfound Research's rebalance timing luck overview](https://www.thinknewfound.com/rebalance-timing-luck).
- Carlo Zarattini and Alberto Pagani, [*The Tranching Dilemma: A Cost-Aware Approach to Mitigate Rebalance Timing Luck in Factor Portfolios*](https://concretumgroup.com/wp-content/uploads/2026/02/The-Tranching-Dilemma.pdf), 14 November 2025 version, PDF pp. 9–14.
