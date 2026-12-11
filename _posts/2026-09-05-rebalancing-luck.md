---
published: true
layout: post
interactive_charts: true
toc: true
title: "Reducing Rebalancing Luck"
description: "The same Ridge backtest gave me three different answers, depending on which Friday I started. So I tried all three at once."
date: 2026-09-05
last_modified_at: 2026-12-12
categories: ["Portfolio construction"]
article_label: Portfolio construction · Rebalancing
permalink: /quants/rebalancing-luck.html
home_after: _posts/2026-08-29-joint-sizing.md
github_repositories:
  - label: Research code
    url: https://github.com/piinghel/rebalance-tranching
---

<link rel="stylesheet" href="{{ '/assets/css/rebalancing-luck.css' | relative_url }}?v=4">

Rebalance every three weeks and you still have to choose which week to start.
Suppose I use Friday signals. I can start this Friday, next Friday, or the
Friday after. Each schedule uses the same Ridge model and sizing rules, yet
the choice can make a sizeable difference to the backtest. Hoffstein, Sibears and
Faber call this rebalance timing luck.

I could pick a Friday and live with the result. But if I’m happy to
rebalance a third of the portfolio each week, I can use all three
Fridays. Each third still goes three weeks between rebalances. That’s
*tranching*.

I keep the Ridge ranking from [*Combining Multiple Predictors:
The Linear Case*]({% link _posts/2025-02-09-combining-predictors.md %}#from-predictions-to-portfolios)
and the trading rules from [*From Volatility Scaling to Joint
Sizing*]({% link _posts/2026-08-29-joint-sizing.md %}#trading-controls) fixed,
and vary only the rebalance dates. I show September 1998–December 2021
and January 2022–May 2026 separately.

## The starting week
{: #the-starting-week-matters }

From January 2022 to May 2026 I could have reported either 5.73% or
8.95% a year after costs for the same Ridge strategy. Both numbers
come from Friday signals. All I changed was which Friday came first
(Figure 1).

Putting a third of the notional on each schedule gave 7.70% a year.
That still leaves me with a choice of weekday, which I’ll come back to.

<figure id="figure-1" class="research-figure rebalancing-figure responsive-figure">
  {% include blog-chart.html chart="schedules" source="/assets/rebalancing-luck/ridge-paths.json?v=4" base="/assets/rebalancing-luck/ridge-paths" mobile="/assets/rebalancing-luck/ridge-paths_mobile" label="The three Friday starting weeks finish at different levels. The equal-notional blend ends between the strongest and weakest schedules." version="3" %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Three Friday starting weeks.</span> Each selected period starts at 100 and compounds daily net P&amp;L per unit of fixed notional, so the distance between the lines is the effect of the starting week.</figcaption>
</figure>

## Three staggered portfolios
{: #split-the-portfolio-across-three-weeks }

Take the first portfolio in Figure 2. I give it a new target in week 1.
By week 4, when it’s due for another rebalance, I’ve already done the
same for the other two. From then on one third comes up each week.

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

Suppose two of the portfolios are 3% and 1.5% long the same stock and
the third doesn’t hold it. That leaves me 1.5% long overall. Each
schedule gets a third of the fixed notional, so I can average the
positions and the daily P&L in exactly the same way.

$$
\begin{aligned}
w_{i,t}^{\rm blend}&=\tfrac13\sum_{j=1}^{3}w_{i,t}^{(j)},\\
r_t^{\rm blend}&=\tfrac13\sum_{j=1}^{3}r_{j,t}.
\end{aligned}
$$

Here $$w_{i,t}^{(j)}$$ is the signed weight of stock $$i$$ in portfolio
$$j$$ on day $$t$$, and $$r_{j,t}$$ is that portfolio’s daily net P&L
per unit of its own notional.

With volatility the order matters. If I calculate volatility for each
Friday schedule and then average, I get the risk of a typical schedule.
To get the risk I’d have taken holding all three, I average the daily
P&L first. I make the same distinction for return, Sharpe and drawdown.
I compound and annualize returns and use 252 sessions and a zero cash
rate for Sharpe.

## Lower volatility
{: #staggering-the-portfolios-lowers-volatility }

If all three schedules held the same stocks at the same weights every
day, staggering wouldn’t save me any risk. They do share a lot of
positions, so it’s worth checking how much room there is for a saving.
With the same volatility $$\sigma$$ on each schedule and a common
pairwise correlation $$\rho$$, the blend’s volatility is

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

Choosing a single schedule means picking a weekday and a starting
week. That gives me 15 ways to run the backtest. With two portfolios
I still have to decide which week to leave out. With three, all I have
left to pick is the weekday.

How much does that last choice matter? After 2021 the standard deviation
of annualized net returns across calendars was 1.11 percentage points
with one portfolio, 0.62 with two and 0.31 with three.

I’d expect some narrowing just from averaging. In the validation
period the spread fell from 0.75 to 0.50 points. I could have got it
down to 0.34 by picking the single starting week with the least
variation across weekdays, but I only know which one that was in hindsight.

Look at the two ends of the top row for January 2022–May 2026 in
Figure 3. Both are Tuesdays. Starting in week 2 gave 5.65% a year,
and starting in week 3 gave 9.42%. That’s the entire spread
across 15 backtests, just one Tuesday apart. Giving each Tuesday
schedule a third of the capital gave me 7.58%.

<figure id="figure-3" class="research-figure rebalancing-figure responsive-figure">
  {% include blog-chart.html chart="calendars" source="/assets/rebalancing-luck/ridge-calendars.json?v=7" base="/assets/rebalancing-luck/ridge-calendars" mobile="/assets/rebalancing-luck/ridge-calendars_mobile" label="Annualized net returns for 15 single schedules, 15 pairs and five three-portfolio blends in each period. After 2021, the range narrows from 5.65–9.42% for one portfolio to 7.13–8.08% for three." version="7" %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">Return dispersion across schedules and blends.</span> Each dot is one of 15 schedules, 15 same-weekday pairs or five three-portfolio blends. Lines span each group’s range; a narrower range means the calendar choice mattered less.</figcaption>
</figure>

## Week and weekday
{: #the-week-and-weekday-interact }

Holding all three starting weeks narrowed the range to 7.13–8.08%
a year after 2021. What makes picking a single week so awkward is
that week 3, the best one for Tuesdays, was the worst one for Fridays.

To put a number on that reversal, I split each calendar’s annualized
net return $$R_{dk}$$, for weekday $$d$$ and starting week $$k$$, into
three parts around the overall mean.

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

<table id="table-2" class="research-table comparison-table compact-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Sources of calendar dispersion.</span> Shares of squared deviations in annualized net returns across 15 calendars. The interaction measures how the starting-week effect varies by weekday.</caption>
  <thead><tr><th>Component</th><th>1998–2021</th><th>2022–May 2026</th></tr></thead>
  <tbody>
    <tr><th scope="row">Weekday</th><td>45.2</td><td>7.7</td></tr>
    <tr><th scope="row">Starting week</th><td>23.1</td><td>0.2</td></tr>
    <tr><th scope="row">Week × weekday</th><td>31.7</td><td>92.0</td></tr>
  </tbody>
</table>

Averaging across weekdays, the starting week accounts for just 0.2%
of the variation after 2021. But that average puts the 8.80% I got
from week 3 on Mondays together with the 5.73% I got on Fridays.
The interaction accounts for 92%.

## The historical spread
{: #putting-the-spread-in-context }

The Tuesday results are 3.77 percentage points apart. Before I read
anything into that, I want to know how often I’d see a gap that wide
somewhere among 15 calendars just by chance.

I give the 15 calendars the same mean daily return, then resample blocks
of 63 sessions. Every calendar gets the same blocks, so the returns still
move together within each sampled block. For each of 2,000 draws, I measure the distance from the
lowest to the highest compounded annual return.

In the validation period, 48% of
the draws produced a range at least as wide as the observed 2.65 points.
In the later period, 87% matched or exceeded the observed 3.77 points.

I also tried blocks of 21 and 126 sessions. Across all three block
lengths I got 45–55% in the validation period and 87–90% after 2021.

If I’d only run the backtest that gave me 9.42%, I’d have missed
the 5.65% sitting one Tuesday away. With gaps that wide showing up
so often even when I give every schedule the same mean return, I
wouldn’t pick a starting week on the back of that result.

## Smaller trades, more orders
{: #smaller-trades-more-rebalance-cycles }

Staggering roughly tripled the number of orders after 2021, from 2,429
to 7,288 a year on average. Each order was a third of the size it would
have been on its own schedule, so the total amount traded barely changed.
I measure two-way turnover by adding up purchases and sales and dividing
by portfolio notional. After 2021 it averaged 18.83 times a year either way.

At 5 bp per dollar traded, that works out to 0.94 percentage points a year
after 2021 with or without staggering, and 1.29 points in the validation period.
Since I charge the same fee per dollar traded, the extra orders add
nothing to the cost in this backtest.

In practice I’d want to know how large the orders were relative to the
liquidity available on each date. Smaller orders might move prices less,
but there are more tickets to pay for and more rebalances to manage.
Zarattini and Pagani model how that trade-off changes with account size.

## Weekly thirds
{: #combining-starting-weeks-is-the-better-default }

I’d split the portfolio in thirds. What appeals to me is that I can
keep the three-week holding period without having to defend one
particular Friday. I’d be less inclined to do it for the Sharpe gain
alone. After 2021 it was 0.03, small enough that the cost of handling
the extra orders could easily matter more.

## References

- Corey Hoffstein, Justin Sibears and Nathan Faber, *Rebalancing Timing Luck: The Difference between Hired and Fired*, summarized in [Newfound Research's rebalance timing luck overview](https://www.thinknewfound.com/rebalance-timing-luck).
- Carlo Zarattini and Alberto Pagani, [*The Tranching Dilemma: A Cost-Aware Approach to Mitigate Rebalance Timing Luck in Factor Portfolios*](https://concretumgroup.com/wp-content/uploads/2026/02/The-Tranching-Dilemma.pdf), 14 November 2025 version, PDF pp. 9–14.
