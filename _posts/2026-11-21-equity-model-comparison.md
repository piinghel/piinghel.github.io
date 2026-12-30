---
layout: post
interactive_charts: true
title: "Can Tabular Foundation Models Rank Stocks?"
description: "I can reconstruct the table I gave Kumo to rank stocks in 1999. What could the network already have known?"
date: 2026-11-21
last_modified_at: 2026-12-30
categories: ["Signals"]
article_label: Signals · Tabular models
permalink: /quants/equity-model-comparison.html
---

Which stocks would Kumo have ranked highest on 8 January 1999?
I can reconstruct the table I gave it to answer that question,
right down to the stocks I left out. I can’t do the same for
the data that went into its weights.

With [Ridge]({% link _posts/2025-02-09-combining-predictors.md %})
I’m quite happy to use a recent version of a linear algebra library
to fit a regression on old data. I can trace the coefficients back to
the observations I used. With a pretrained network, part of the fit
comes with the software.

On some tabular benchmarks, TabPFN and TabICL were already
doing better than tuned tree ensembles.[^new-benchmarks] I was
curious how much of that would carry over to stock returns,
where LightGBM has been a hard benchmark to beat.

I tried NVIDIA’s Kumo Tabular and Prior Labs’ TabPFN-4 with the
same 80 predictors I’d used for Ridge and LightGBM. I was
particularly interested in the handful of stocks at either end
of the ranking. Those are the ones I pass to the portfolio
optimizer.

## Tabular foundation models

### Where the learning happens

Suppose I’ve fitted Ridge and I want to score one more stock. I need
its predictors and the 80 coefficients. With LightGBM I need the
trees. Either way I can put the training data aside.

With a tabular foundation model (TFM), the weights alone won’t tell
me what I’m trying to predict. I supply examples. In this case each
row is a stock on a particular date, with its predictors and the
outcome over the following 20 trading days. I then ask the network
to predict the missing outcomes for a new set of stocks.

The weights stay fixed throughout. Figure 1 shows what I have to
keep from the fit in each case.

<figure id="figure-1" class="research-figure responsive-figure">
  {% include model-workflows-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Which rows do I still need?</span> The last cell in each row is the outcome. The question mark is the one I’m trying to predict.</figcaption>
</figure>

### Pretraining on synthetic tables

Imagine two tables with the same columns. In one, stocks with high
momentum tend to do well. In the other, momentum only helps among
low-volatility stocks. If I hide the outcomes for half the stocks,
the useful first step is to work out which relationship holds in
the half I can see.

That’s roughly the exercise the network gets during pretraining.
A simulator draws a rule, generates a noisy table from it and hides
some of the outcomes. The network predicts them and the errors feed
back into its weights. On the next table the rule changes. What
carries over is the ability to infer something about the rule from
the examples.

The distribution of tables the simulator generates is the *prior*
in *prior-data fitted networks* (PFNs). The Bayesian prediction
averages over the possible rules, giving more weight to those that
fit the observed rows. Under the conditions in
[Müller et al.](https://arxiv.org/abs/2112.10510), that’s the
prediction that minimizes the pretraining loss. A finite network
trained on a finite sample of tables can only approximate it.

### What happens at prediction time

The historical rows with known outcomes are the *context*. Learning
a relationship from those rows during a forward pass is called
*in-context learning* (ICL).

Figure 2 is a deliberately simple example. The new stock has high
momentum and low volatility. If both characteristics matter, the
first and third stocks in the context should tell me more about it
than the second.

<figure id="figure-2" class="research-figure responsive-figure">
  {% include context-prediction-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">One new row compared with three past rows.</span> Thicker lines mean more weight. I made up the values using the same −1 to +1 scale as in the stock test.</figcaption>
</figure>

I drew the lines as if I were doing nearest neighbours. The
difference is that I haven’t specified a distance. The attention
layers can use the rest of the table to decide how much a difference
in volatility matters. The lines are illustrative. I couldn’t take
a forecast apart afterwards and assign it to three stocks in those
proportions.

At the next refit I update the context with the outcomes that have
become available. The same network could take a table of house
sales tomorrow and predict prices. Christoph Molnar’s
[chapter on in-context learning](https://tabularfoundationmodels.com/prediction)
gives a good account of what happens inside that forward pass.

### The prior and when it matters

With Ridge I can write down exactly how I penalize large
coefficients. With LightGBM I can inspect the splits in each tree.
I find it much harder to say which relationships a pretrained
network will favour when several fit the data about equally well.
That’s precisely the situation I’d expect with stock returns.

Even knowing how the simulator works only gets me so far.
[Davies et al.](https://arxiv.org/abs/2605.06343) compared TabICL’s
synthetic tables with real ones. The simulator covered a narrow
part of the range of real tables, but distance from that range
was a poor guide to prediction accuracy.

I’m more concerned about how the tables are split. On
[TabArena](https://arxiv.org/abs/2506.16791), where these models
do particularly well on small tables, a random split is appropriate
by construction. For stocks I train on one period and predict
another. A relationship that holds across stocks in one period
can disappear in the next.

There’s some evidence that this distinction matters. In
[Cheng et al.](https://arxiv.org/abs/2505.16226), XGBoost stayed
ahead of TabPFN v2 when the distribution shifted between training
and test. The models in [Loza et al.](https://arxiv.org/abs/2607.26000)
also lost accuracy on a held-out domain, though that study didn’t
include a tree benchmark.

### Compared with Ridge and LightGBM

The practical difference for this backtest is in the second row
of Table 1. I can use millions of observations to estimate 80
coefficients. Keeping those observations available to a network
at prediction time is considerably more expensive.

<div class="research-table-scroll" tabindex="0" role="region" aria-label="How Ridge, LightGBM and a tabular foundation model differ">
<table id="table-1" class="research-table">
  <caption><span class="caption-number">Table 1.</span> <span class="caption-title">Ridge, LightGBM and a tabular foundation model.</span> The right-hand column describes Kumo as used in this test.</caption>
  <thead>
    <tr><th scope="col"></th><th scope="col">Ridge</th><th scope="col">LightGBM</th><th scope="col">Tabular foundation model</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">Where it learns</th><td>The fit on my rows</td><td>The fit on my rows</td><td>Pretraining on synthetic tables, then inside the forward pass</td></tr>
    <tr><th scope="row">Kept for prediction</th><td>80 coefficients</td><td>A set of trees</td><td>The fixed weights and the context rows</td></tr>
    <tr><th scope="row">Assumes</th><td>Linear, small coefficients</td><td>Splits on the predictors, added up over trees</td><td>Relationships like the simulator’s, and new rows that look like the context</td></tr>
    <tr><th scope="row">What I choose</th><td>The penalty</td><td>Trees, depth, learning rate</td><td>Which rows enter the context</td></tr>
    <tr><th scope="row">Scale</th><td>Millions of rows cheaply</td><td>Millions of rows cheaply</td><td>Cost grows with the square of the context rows</td></tr>
    <tr><th scope="row">Output</th><td>A point forecast</td><td>A point forecast</td><td>A set of quantiles</td></tr>
  </tbody>
</table>
</div>

I left the network weights alone. Choosing which rows to show the
network still gave me quite a bit of freedom.

### Kumo Tabular and TabPFN-4

[NVIDIA Kumo Tabular](https://build.nvidia.com/nvidia/kumo-tabular/modelcard)
builds on TabICL and TabICLv2, and its weights are public, so I run it on my Mac.
It comes in three sizes, Small, Medium and Large, with about 28, 62 and 216
million parameters, and in the benchmarks of [Qu et al.](https://arxiv.org/abs/2611.23001v1)
accuracy improves with size, most of all for Large over Medium on
tables between 1,000 and 100,000 rows. [TabPFN-4](https://priorlabs.ai/blog-posts/tabpfn-4)
from Prior Labs runs on their servers and takes up to 10 million rows. Its
weights aren’t released, so I can’t pin them, and a later run could give
different numbers.

I’ll describe Kumo in a bit more detail. I couldn’t find the
same level of detail for TabPFN-4.

Kumo first turns each cell into a vector. It then alternates
attention across columns and across rows, ending up with one
vector per row. The last stage is a transformer over those
vectors. It adds the outcomes to the context rows. Each new row
can then attend to the context rows. There’s no direct attention
between the new rows in this stage. Finally, a small network
maps each new row to 999 quantile levels. Figure 3 follows one
new row through these stages.

<figure id="figure-3" class="research-figure responsive-figure">
  {% include tabular-inference-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">How Kumo uses the past rows.</span> I’ve used the same three past rows as in Figure 2. Each strip stands for a row vector. The ticks mark three of the 999 quantile levels.</figcaption>
</figure>

NVIDIA reports that it pretrained Kumo entirely on synthetic tables.
For each table the simulator
draws a random directed graph, sparse in some tables and dense in others. The
root nodes start from random points, and every other node combines its parents’
outputs through random functions from eight families, among them small neural
networks, tree ensembles and Gaussian processes. The features and the target
are assigned to random nodes, so a feature can be a cause of the target or an
effect of it, and the nodes that get no column stay hidden. The network never
sees the graph, so I wouldn’t read its predictions as causal. The simulator
then adds noise, coarse columns, correlated blocks and missing values. The
tables have 2 to 100 features and at most 60,000 rows of independent draws, so
pretraining doesn’t cover grouped or temporal dependence or longer contexts.

The simulator also filters the tables: a small ensemble of shallow trees is fitted
to each table, and the table is redrawn if the trees can’t reliably beat
predicting the mean. On tables of 1,024 rows that rejects 27–37% of the
draws. Tables the trees predict almost perfectly are mostly dropped as
well.

### Why stock ranking is a hard case on paper

That last filter gave me pause. If shallow trees have to do
reasonably well for a table to survive, I’d like to know whether
my stock data would have made it into the training set.

On each signal date I measure the Spearman correlation across stocks
between the forecast and the subsequent outcome. This is the rank
information coefficient (IC). A typical mean IC in this comparison
is around 0.05. That’s a weak relationship. The simulator uses a
different criterion, so I can’t tell whether my table would have
passed.

There’s also less independent information in a million stock-dates
than the row count suggests. A thousand stocks on the same day share
a market move. Two observations on the same stock a day apart share
almost the entire return window. And since I omit dates, the
network has no explicit way to give a recent example more weight
than one from 1999.

At the last refit, Ridge and LightGBM could use 7.34 million rows.
I could fit roughly 1.5% of those into Kumo Medium or Large. Even
that took me well beyond the largest table NVIDIA reports using
in pretraining.

## The stock-ranking test

The daily panel has 7.82 million rows from January 1995 through
May 2026, one row per stock-date. Every model uses the same 80 predictor columns, including
measures of momentum, volatility and liquidity. On each date, I
rank each predictor across the stock universe and put the ranks
on a −1 to +1 scale.

For the target, I take each stock’s Sharpe ratio over the following
20 trading days and rank it on the same scale within its sector
on that date. The models are trying to identify which stocks are
likely to do best against their sector peers. I describe the predictors and
target in more detail in
[*Combining Multiple Predictors: The Linear Case*]({% link _posts/2025-02-09-combining-predictors.md %}#what-i-ask-the-model-to-predict).
I need one number per stock to rank on. For TabPFN-4 I use the point
forecast returned by the regression API. For Kumo I average the predicted
quantiles.

$$
s_{i,t}=\frac{1}{K}\sum_{k=1}^{K}\widehat q_{i,t}(\tau_k).
$$

Here $$\widehat q_{i,t}(\tau_k)$$ is the predicted sector-relative target for stock $$i$$ on date $$t$$ at quantile level $$\tau_k$$, and the score averages all $$K$$ quantiles with equal weight,
which is close to the mean of the predicted distribution. I give up the rest of
the distribution: the spread around that average plays no part here, and I
haven’t tried the median or another summary.

The main test uses an expanding walk-forward window. The history
starts in January 1995 and grows at each refit as more 20-day
outcomes become known. I refit about every two years, call each of those a
fold, and use each fit to score the dates that follow. The foundation models’
context is refreshed at the same refits. The test runs from 1999 through May 27,
2026, with 2022 onward shown separately. Every model scores the same 1.39 million
stock-dates: every eligible stock on three staggered signal calendars.

The portfolios built from these scores rebalance every three weeks, [one
schedule per calendar]({% link _posts/2026-09-05-rebalancing-luck.md %}), and I report the average of each statistic
(return, volatility, Sharpe and turnover, for the deciles and the portfolios)
over the three schedules. I annualize using 252 trading days and use a zero cash
return for Sharpe. Figure 7 instead follows the combined path: the daily P&L
averaged across the three schedules and added up as a share of fixed capital.

For **Ridge**, I use a penalty of $$c=0.1$$. Several predictors overlap,
such as momentum measured over nearby horizons, and the penalty
keeps the coefficients from growing too large as a result. I go
into the penalty choice in
[*Combining Multiple Predictors*]({% link _posts/2025-02-09-combining-predictors.md %}#choosing-the-penalty).
For **LightGBM**, I use 350 trees per fit and skip hyperparameter tuning; other
settings I’ve tried have given similar performance. Its forecast is the mean of
three models.

## Which rows can I leave out?
{: #building-the-context }

My Mac has 16 GB of memory. Even if I’d kept just one day a week
and dropped the middle 40% of stocks on each of those days, I’d
still have had about 760,000 rows for Kumo Small’s last run before
2022. I put the memory requirement at about 35 GiB.

I could have cut the number of predictors or used a shorter history.
I wanted to keep the inputs comparable with LightGBM, and I was
reluctant to throw away whole market cycles. That left two ways
to reduce the table. I could keep fewer dates, or fewer stocks
on each date. I ended up doing both.

### Spacing out the dates

If I keep the same stock on two consecutive days, I’m giving the
network nearly the same example twice. One day drops out of the
one-month momentum calculation and another comes in. The targets
still share 19 of their 20 forward returns.

For Small I kept one date every 30 trading days, or roughly six weeks.
For Medium, Large and TabPFN-4 I kept one every 40, or roughly eight weeks. At either spacing the targets
on neighbouring context dates no longer overlap, but the context holds fewer
distinct market conditions, and comparing Small with the larger models changes
the spacing along with the network.

### Keeping the tails

On each date I kept the stocks in the top and bottom 30% of
realized outcomes. [Coqueret and Guida](https://doi.org/10.1007/s10479-020-03539-2)
used a similar shortcut with boosted trees and retained much of the
return spread between the top and bottom portfolios.

There’s a slightly uncomfortable assumption here. I want to find
stocks with extreme *forecasts*. To save memory I’ve selected
stocks with extreme *outcomes*. A stock that alternates between
the best and worst performers in its sector could make it into
the context every time, even if its expected rank is right in
the middle.

That changes the distribution the network sees. For this application
I can live with a change in the scale of the forecasts if the ranking
survives. I haven’t isolated the effect of this filter on the ranking.

With the same starting day, Medium, Large and TabPFN-4 saw the same
110,167 rows across 186 dates at the last refit.

Figure 4 shows both steps with ten stocks. From day 0 to day 60, Small
keeps three dates and Medium keeps two. The tails filter leaves six stocks
per date, so Small gets 18 labeled rows and Medium gets 12.

<figure id="figure-4" class="research-figure responsive-figure">
  <div class="model-sketch context-sampling" role="img" aria-label="Small samples days 0, 30 and 60. Medium samples days 0 and 40. On each date, six of ten stocks remain after dropping the four middle outcomes. That gives Small 18 rows and Medium 12.">
    <div class="sampling-grid" aria-hidden="true">
      <span>Day</span>
      {% for tick in (0..6) %}<span>{{ tick | times: 10 }}</span>{% endfor %}
      <span>Rows</span>
      {% for step in (3..4) %}
        <span>{% if step == 3 %}Small{% else %}Medium{% endif %}</span>
        {% assign count = 0 %}
        {% for tick in (0..6) %}
          {% assign remainder = tick | modulo: step %}
          {% if remainder == 0 %}
            {% assign count = count | plus: 6 %}
            <span class="sampled-stocks">{% for stock in (1..10) %}<i></i>{% endfor %}</span>
          {% else %}
            <span class="skipped-date"></span>
          {% endif %}
        {% endfor %}
        <strong>{{ count }}</strong>
      {% endfor %}
    </div>
  </div>
  <figcaption class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Which historical rows enter Kumo’s context.</span> Each stack is one date, with ten stocks sorted by outcome. I keep the top three and bottom three and drop the four in the middle.</figcaption>
</figure>

### Averaging over shifted dates

There was no particular reason to start on day zero. I moved the
first date forward by 13 trading days and asked TabPFN-4 to score
exactly the same stocks. Across the three folds I checked first,
the two rankings had an average correlation of just 0.56.

I changed two things at once. I moved the starting day and
shuffled the rows again. Even with the dates held fixed, the
two [TabPFN-4 rankings](#tabpfn-4-row-order) differed.

I tried starting on days 0, 13 and 27. TabPFN-4’s full-period mean rank IC ranged
from 0.048 to 0.053. Kumo Medium was sensitive to the same choice.
Its three rankings correlated 0.54 to 0.61 with each other, with mean
ICs from 0.043 to 0.047.

For Small I spaced the starts ten days apart because it samples every
30 trading days. The rankings agreed even less, with correlations of
0.46 to 0.54 and mean ICs of 0.040 to 0.046.

For Small, Medium and TabPFN-4 I average the three scores for each stock
before ranking it. Medium and TabPFN-4 each see three dates in every
40, with the same stocks on each date. Small sees three dates in every
30. LightGBM’s forecast is also an average of three models.

A stock can appear in all three samples on different dates.
Two observations 13 trading days apart share seven of the 20
daily returns in the target. I get more coverage by averaging,
but the three runs are far from independent.

The three Medium runs agree less with each other than their average agrees with
LightGBM. Their individual rank correlations with LightGBM ranged from 0.65 to
0.71, rising to 0.81 for the average. I saw the same pattern for TabPFN-4
and Small.[^averaging]

[^averaging]: The individual TabPFN-4 runs had rank correlations of 0.62 to 0.70 with LightGBM, against 0.78 for their average. For Small the range was 0.52 to 0.64, against 0.68 for the average.

Over the full history each average beat all three of its members
on mean rank IC. For TabPFN-4 the best single run scored 0.053
and the average scored 0.060. After 2021 the individual ICs
ranged from 0.024 to 0.043 and the average scored 0.041.

How much does the third sample still matter? On each of the 1,429
signal dates I took the 75 highest scores, dropped one sample
from the average and counted how many stocks fell out of the list.
I repeated this for each of the three samples. On average, 16.5
stocks dropped out for Medium and 18.9 for TabPFN-4. At the bottom
of the ranking the figures were 16.2 and 16.9. These are candidates
for a trade. The optimizer can leave them out.

Matching the number of samples makes for a fairer comparison.
I’d hesitate to say that three are enough when leaving one out
changes a quarter of TabPFN-4’s top 75.

The Kumo paper averages over a different source of variation.
Its defaults use 8 estimators for Medium and 16 for Large. Each
sees the same table with a different transformation and column
order. I ran one estimator per sample. I don’t know how much
that costs me in accuracy. A Kumo run takes two to six hours
on my Mac, so Large is still a single run.

### Expanding or rolling

An expanding context assumes the old rows still help. A rolling one spends the
row budget on the last two to three years. I ran the rolling version for a single
Small run only, and it did much worse: over 1999–2021 its net Sharpe was 0.39
against 1.24 for a single expanding Small run, most of the gap coming from the
short portfolio, and after 2021 it lost money before fees. The two runs differ in
the window and in the sampling density, so the comparison doesn’t separate the
two or say whether the larger models would behave the same way.

## Ranking the whole cross-section

Two models can have the same mean rank IC even if one varies much more
from date to date. Figure 5 shows the mean and standard deviation of rank IC
across signal dates and their ratio, the ICIR.

<figure id="figure-5" class="research-figure responsive-figure">
  {% include blog-chart.html chart="rank" source="/assets/equity-model-comparison/rank-metrics.json?v=8" base="/assets/equity-model-comparison/rank-metrics" mobile="/assets/equity-model-comparison/rank-metrics_mobile" version="10" label="Bar plots for rank IC, standard deviation of IC and ICIR by model through May 2026, with selectable periods." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Rank metrics by period.</span> Each metric keeps the same scale across periods.</figcaption>
</figure>

Over the full history TabPFN-4 had the highest mean IC, 0.060 against 0.054 for
LightGBM. The paired 95% interval for that gap, from resampling blocks of 21
trading days, runs from 0.003 to 0.009.

Medium’s mean IC was close to LightGBM’s. The interval for Medium minus LightGBM
ran from −0.0035 to 0.0010. For Small the whole interval was below zero,
from −0.008 to −0.001.

After 2021 the order changed: LightGBM had the highest mean IC, and TabPFN-4 fell
below it, with an interval that includes zero. Medium’s IC bounced around less
from one date to the next than Ridge’s, so its ICIR was higher, 0.42 against 0.34.
Small trailed the others at 0.036, and Small rolling’s IC was negative.

Figure 5 puts one Large run next to the average of three Medium runs.
On that comparison Large’s mean IC was 0.007 lower over the full period,
with an interval of −0.010 to −0.004.
{: #does-the-larger-model-help}

To see what the larger network bought me, I went back to one run
per model with exactly the same rows. Mean IC was 0.0446 for Medium,
0.0455 for Large and 0.0530 for TabPFN-4. The 95% interval for Large
minus Medium ran from −0.0014 to 0.0033.

The small difference in favour of Large also hides a reversal.
Through 2021 Large was ahead of Medium by 0.0024. After 2021 it
trailed by 0.0071. I’d like to know whether that reversal survives
a change of starting day.

## Return and risk by score decile

A model can rank well and still give a weak long–short spread, so I sort each
model’s scores into equal-weighted deciles on the signal date and trade them at
the next close. If the ranking is informative,
return and Sharpe in Figure 6 should rise with the score; I use the same decile
comparison for Ridge in
[*Combining Multiple Predictors*]({% link _posts/2025-02-09-combining-predictors.md %}#figure-3).

<figure id="figure-6" class="research-figure decile-profile-figure responsive-figure">
  {% include blog-chart.html chart="profiles" source="/assets/equity-model-comparison/deciles.json?v=7" base="/assets/equity-model-comparison/scheduled-decile-profile" mobile="/assets/equity-model-comparison/scheduled-decile-profile_mobile" version="13" label="Return, volatility and Sharpe by stock score decile from 1999 through May 2026, with selectable periods and models." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 6.</span> <span class="caption-title">Return, volatility and Sharpe by score decile.</span> Deciles are equal weighted and before costs. Decile 10 holds the highest scores.</figcaption>
</figure>

Over the full history, LightGBM’s top decile earned about 18% a year
and its bottom decile was roughly flat. For Small rolling, even the
lowest-scoring stocks earned about 9% a year, which left much less
room for a long–short spread.

## Returns after portfolio construction

In Figure 6 the stock ranked first gets the same weight as the last
stock in its decile. The optimizer might give it a much smaller
position, or leave it out altogether. It also has to decide whether
an improvement in the forecast warrants a trade.

I start with the 75 highest and 75 lowest scores as candidates for
new positions. Table 2 gives the settings for the
[joint sizing problem]({% link _posts/2026-08-29-joint-sizing.md %}#sizing-under-a-volatility-budget).

<div class="research-table-scroll" tabindex="0" role="region" aria-label="Portfolio construction and cost settings">
<table id="table-2" class="research-table">
  <caption><span class="caption-number">Table 2.</span> <span class="caption-title">Portfolio and cost settings.</span> The same settings apply to each of the three schedules.</caption>
  <thead>
    <tr><th scope="col">Setting</th><th scope="col">Value</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">New candidates</th><td>75 highest and 75 lowest scores; stocks already held stay eligible within a wider rank buffer</td></tr>
    <tr><th scope="row">Capital and risk</th><td>$5 million of simulated capital, 7% ex ante annual volatility target, limits on gross exposure and market beta</td></tr>
    <tr><th scope="row">Liquidity</th><td>Trades capped at 10% of average daily dollar volume over the previous 21 trading days, where I can measure it</td></tr>
    <tr><th scope="row">Turnover penalty</th><td>2.5 basis points for Ridge, 5 for LightGBM, Kumo and TabPFN-4</td></tr>
    <tr><th scope="row">Execution fees</th><td>7.5 basis points on long trades and 10 on shorts through 2010, then 5 and 7.5</td></tr>
  </tbody>
</table>
</div>

The turnover penalty sits in the optimizer’s objective and the fees are charged on
the simulated fills. Two-way turnover is the dollars bought and sold per year across both sides,
divided by fixed capital. Table 3 shows all seven models at 75 candidates per
side, and all but Large and TabPFN-4 at 100 and 150.

<div id="portfolio-breadth" class="equity-breadth">
<fieldset class="equity-breadth-controls">
  <legend>New candidates per side</legend>
  {% for breadth in site.data.equity_portfolio_breadth %}
  <input type="radio" name="equity-breadth" id="equity-breadth-{{ breadth.count }}" value="{{ breadth.count }}"{% if forloop.first %} checked{% endif %} aria-controls="table-3">
  <label for="equity-breadth-{{ breadth.count }}">{{ breadth.count }}</label>
  {% endfor %}
</fieldset>
<div class="research-table-scroll" tabindex="0" role="region" aria-label="Portfolio results before and after execution fees, with turnover">
<table id="table-3" class="research-table comparison-table equity-comparison-table">
  <caption><span class="caption-number">Table 3.</span> <span class="caption-title">Portfolio performance before and after fees.</span> Returns are compounded. Turnover is two-way traded notional per year, in multiples of fixed capital. All figures are annualized.</caption>
  <colgroup span="1"></colgroup><colgroup span="2"></colgroup><colgroup span="3"></colgroup><colgroup span="1"></colgroup>
  <thead>
    <tr><th scope="col" rowspan="2">Model</th><th scope="colgroup" colspan="2">Before fees</th><th scope="colgroup" colspan="3" class="comparison-divider">After fees</th><th scope="col" rowspan="2">Turnover</th></tr>
    <tr><th scope="col">Return</th><th scope="col">Sharpe</th><th scope="col" class="comparison-divider">Return</th><th scope="col">Vol.</th><th scope="col">Sharpe</th></tr>
  </thead>
  {% for breadth in site.data.equity_portfolio_breadth %}
    {% for period in breadth.periods %}
    <tbody data-candidates="{{ breadth.count }}">
      <tr class="period-heading"><th colspan="7" scope="rowgroup">{{ period.label | escape }}</th></tr>
      {% for row in period.rows %}
      <tr>
        <th scope="row">{{ row.model | escape }}</th>
        {% for metric in row.metrics %}
        <td{% if forloop.index == 3 %} class="comparison-divider"{% endif %}>{{ metric | escape }}</td>
        {% endfor %}
      </tr>
      {% endfor %}
    </tbody>
    {% endfor %}
  {% endfor %}
</table>
</div>
</div>

TabPFN-4 had a higher Sharpe before fees than LightGBM over the full
history, 2.27 against 2.17. It also traded about 30% more. After
fees the two Sharpes were 1.97 and 1.94. The 95% interval for the
difference runs from −0.19 to 0.24. I’d have a hard time choosing
between them on that evidence.

Medium’s mean rank IC was close to LightGBM’s, but its net Sharpe
was 1.70. The interval for the difference, −0.45 to −0.01, just
excludes zero. I went back to the daily P&L to see where the gap
came from.

I annualized the mean daily differences so the pieces would add up.
The long portfolios earned about the same. Medium lost an extra
1.1 percentage points of capital a year on the short side and paid
another 0.3 points in fees. Averaging had already halved the loss
on Medium’s short side relative to a single run.

Small gained the most from averaging. Its net Sharpe went from
1.05 to 1.64 as two-way turnover fell from 43 to 36 times capital
a year. Before fees it drew level with Medium, which traded only
28 times capital.

After 2021 Medium had the highest net Sharpe, 1.16 against 1.04
for LightGBM. The advantage came from the long side. With less
than four and a half years of returns, the interval for the
difference runs from −0.34 to 0.58. TabPFN-4 trailed both, again
with intervals that include zero.

Large’s net Sharpe was lower than the three-run Medium average in every
period. Over the full history the interval for the gap was −0.65 to −0.15.
With one run each on the same rows, the gap narrowed to −0.10, with
an interval of −0.33 to 0.14. I’d expected Large to
help, since the paper’s benchmarks mostly improve with size.

The order after 2021 also depends on how many names the optimizer gets.
At 100 and 150 candidates per side LightGBM was slightly ahead of Medium,
with intervals that include zero at all three widths. Over the full history
LightGBM had a higher net Sharpe than Medium at every width, and Medium’s
net Sharpe was higher than Ridge’s at each width in both
periods. The Ridge portfolios use a lower turnover penalty, though, so any gap to
Ridge mixes the forecasts with a trading setting.

## How the P&L built up

Figure 7 shows how those gaps built up over time and how deep the drawdowns
were, on the combined path rather than as compounded returns like Table 3.

<figure id="figure-7" class="research-figure portfolio-path-figure responsive-figure">
  {% include blog-chart.html chart="pnl" source="/assets/equity-model-comparison/net-pnl.json?v=10" base="/assets/equity-model-comparison/net-pnl" mobile="/assets/equity-model-comparison/net-pnl_mobile" version="10" label="Cumulative net P&L and drawdown through May 2026, rescaled to 7% annualized volatility by default." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 7.</span> <span class="caption-title">Cumulative P&amp;L and drawdown after fees.</span> These portfolios use 75 new candidates per side. I average daily P&amp;L across the three schedules and add it up. Both panels show percentages of fixed capital. The chart opens with each path rescaled to 7% annualized volatility in the selected window; clear the checkbox for the original paths. Kumo Small rolling is under <strong>Explore</strong>.</figcaption>
</figure>

TabPFN-4 and LightGBM finished with the highest cumulative P&L over the full
history. At matched volatility, Medium finished well ahead of Ridge, but its
worst drawdown was deeper, 18.5% of capital against 15.1%, and came in April and
May 1999. In 2022–May 2026 Medium finished ahead of LightGBM both at its original
volatility and rescaled to 7%.

## How similarly the models trade

Two portfolios can finish close together even if their models
rank stocks differently. The left side of Table 4 averages rank correlations of
the scores across signal dates; the right side correlates their daily net
returns.

<div role="group" aria-labelledby="table-4">
  <p id="table-4" class="table-caption"><span class="caption-number">Table 4.</span> <span class="caption-title">Correlations between models, 1999–May 2026.</span></p>
  {% include equity-correlation-matrices.html %}
</div>

Medium and TabPFN-4 sit closest to LightGBM on both measures, and
closest to each other, at 0.82 on rankings. That fits with them picking up
some of the nonlinear structure the trees find, although a correlation between
rankings can’t show which structure it is.

## More rows and more trading with TabPFN-4
{: #tabpfn-4 }

I could fit a much larger table into TabPFN-4. I kept every
seventh trading day and every stock, giving me about 1.05 million
rows at the last refit. Mean rank IC was 0.051 and net Sharpe
was 1.88. It’s tempting to conclude that the extra data didn’t
help. I changed the spacing, dropped the tails filter and ran
the model only once. I can’t tell which of those changes mattered.

I was also curious why TabPFN-4 traded so much. I compared the
rankings at consecutive rebalances, about three weeks apart.
Their average correlation was 0.58 for TabPFN-4 and 0.66 for
LightGBM. For Kumo it ranged from 0.51 to 0.63.

Averaging made the rankings more stable for Medium and particularly
for Small, where that correlation started at 0.43. It did little
for TabPFN-4. At the same turnover penalty, the foundation models
traded 28 to 36 times capital a year against about 24.5 for
LightGBM. I haven’t tried raising the penalty for TabPFN-4.

## Does the order of the rows matter for TabPFN-4?
{: #tabpfn-4-row-order }

I’d expect a stock to get the same score whether it’s the first
row I send to TabPFN-4 or the last.

I had two runs on the last fold with the same 110,167 historical
examples and the same 84,243 stock-dates to score. Both used one
estimator and the same model seed. I’d shuffled both tables
differently for each run.

On 4 October 2024, the first signal date in that fold, I ranked
984 stocks. Of the 75 highest-ranked stocks in the first run,
17 dropped out of the top 75 in the second. I wondered whether
a few stocks were swapping places around the cutoff. Eleven
of the 17 fell outside the top 100. Four fell outside the top 150.

Across all 86 dates, the average rank correlation was 0.95.
Even so, an average of 18.5 stocks dropped out of the top 75
and 16 out of the bottom 75. I checked that I’d matched the
scores back to the right stocks and dates. There were no ties
at the top 75 cutoff. The optimizer can leave a candidate out,
so I can’t translate those counts directly into turnover.

[TabPFN issue #800](https://github.com/PriorLabs/TabPFN/issues/800)
describes a related puzzle. With the local regressor, scoring
nine rows together gave slightly different predictions from
scoring them one at a time. In a [follow-up test](https://github.com/PriorLabs/TabPFN/issues/800#issuecomment-4903444425)
the difference disappeared in double precision. In my case
both requests to the hosted model had exactly the same dimensions.
I don’t know whether the same explanation applies.

The control I’m missing is a second call with the rows in
exactly the same order. I’d start there, then shuffle just the
historical examples, then just the stocks to score. I can verify
what I sent to Prior Labs. I can’t verify that the two calls
used identical weights. That leaves me unsure how much of the
difference came from row order. It also leaves open whether
other models would behave the same way.

## Could the models have seen this data?

Suppose I’d estimated a set of Ridge coefficients on data through
2026 and used them to rank stocks in 1999. It wouldn’t help to
remove the dates and tickers from the table. The coefficients
would still contain information I couldn’t have had in 1999.

For the part of the fit I do myself, I can check the dates.
Take a stock ten trading days before a refit. Half its 20-day
return still lies ahead. Even deciding whether to keep that stock
in the tails would use future information. I only consider rows
whose return window ended before the first date I score. Then I
apply the filter. I also checked that I could reconstruct the
inputs to all 42 TabPFN-4 fits byte for byte.

That gets me as far as the context. Both networks came out
after the last return in this backtest. What information had
already made its way into their weights?

[NVIDIA](https://build.nvidia.com/nvidia/kumo-tabular/modelcard)
reports that it trained Kumo entirely on synthetic tables. I can
inspect the weights and read how the [simulator](https://arxiv.org/html/2611.23001v1)
works. I can’t independently reconstruct the training run.

For TabPFN-4 I have less to go on. [Prior Labs](https://docs.priorlabs.ai/api/security.md)
also describes its training data as entirely synthetic. The
[technical preview](https://priorlabs.ai/technical-reports/tabpfn-4-preview)
doesn’t give me a record of what went into the particular version
that scored my stocks, including any subsequent fine-tuning.

Even if I take both statements at face value, I’d still want to
know how the models were chosen. Suppose I tried two simulators,
compared the resulting networks on these stock returns and kept
the better one. Every training row would be synthetic. I’d have
used the same returns to choose the model and to evaluate it.

I have no evidence that either team did this or that either model
saw these returns. The Kumo paper describes using parts of three
real-world benchmarks to make design choices. That’s a reasonable
way to develop a model. It also illustrates why I’d want to know
what went into validation as well as pretraining. From the
information available to me, I can’t rule out leakage.

There’s one more check I can do with the hosted model. I sent
stocks from several dates together, without their outcomes. Could
the predictors from a later date affect an earlier score? Scoring
the first date of the last fold on its own changed the scores
slightly. Padding that day with random rows reproduced the scores
from the full batch. That points to a batch-size effect. I’d want
to repeat the check on other dates, keeping the batch size fixed
and changing only the later rows.

## How far the results go

I chose the spacing, the tails rule and the averaging on this
same history. The intervals hold those choices fixed. They also
hold the sampled dates fixed, so they don’t tell me how much
the result would move if I started on three other days.

I’d apply the same standard to LightGBM. I can check the dates
on the observations that went into each fit. If I use the
backtest to choose a setting, I still need new observations
to tell me whether it helped.

TabPFN can take numeric predictors on their original scales.[^raw-inputs]
I’d still lean towards daily ranks. They’ve helped me with noisy stock
data before. Take a stock with 30% volatility. On a quiet date it might be one of the most
volatile stocks I can buy. On another it might sit right in the middle.
The rank on the −1 to +1 scale
gives the model that comparison directly, though it loses the size of the gaps
between stocks. I’d like to try TabPFN-4 with the same predictors in their
original units, keeping the ranked target and the context rows fixed, and see
whether the daily rank IC changes.

[^raw-inputs]: [Prior Labs’ guidance on unnormalized numeric inputs](https://docs.priorlabs.ai/agentic/tutorials/mcp-claude-skills).

## Would I use the whole table if I could?
{: #takeaways }

I’d start with two more runs of Large. With the same three
starting days for Medium, Large and TabPFN-4, I could compare
them one sample at a time and then average each model’s scores.
I’d give the optimizer 75, 100 and 150 candidates per side.
Only then would I spend much time on a bigger table.

For now I’d keep LightGBM as the benchmark. TabPFN-4’s lead on
rank IC reversed after 2021. Over the full history, after paying
for the extra trading, I’m left with a difference in Sharpe of
0.03. With LightGBM I can also put a date on the end of each
training sample.

There’s a fairly simple way to put a date on what the networks
could have known. Fix the sampling and trading rules, save each
forecast before the next return comes in and record the model
version whenever I can. I’ll still have questions about what went
into the weights. At least I’ll know the forecast came first.

## References

- Molnar, [*Tabular Foundation Models*](https://tabularfoundationmodels.com/).
- Müller et al. (2022), [*Transformers Can Do Bayesian Inference*](https://arxiv.org/abs/2112.10510).
- Qu et al. (2026), [*NVIDIA Kumo Tabular*](https://arxiv.org/abs/2611.23001v1).

[^new-benchmarks]: See the comparisons with tuned tree models in the [TabPFN-2.5 report](https://arxiv.org/abs/2511.08667) and the [TabICLv2 paper](https://proceedings.mlr.press/v306/qu26a.html).
