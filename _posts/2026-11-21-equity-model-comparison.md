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
[the data that went into its weights](#could-the-models-have-seen-this-data).

With [Ridge]({% link _posts/2025-02-09-combining-predictors.md %})
I’m quite happy to use a recent linear algebra library to fit a
regression on old data. I can trace every coefficient back to the
observations I used. With a pretrained network, part of the fit
comes with the software.

On some tabular benchmarks, TabPFN and TabICL were already
doing better than tuned tree ensembles.[^new-benchmarks] I was
curious how much of that would carry over to stock returns,
where LightGBM has been a hard benchmark to beat.

I gave NVIDIA’s Kumo Tabular and Prior Labs’ TabPFN-4 the same 80
predictors I’d used for Ridge and LightGBM. I wanted to know
[how well they ranked stocks](#ranking-the-whole-cross-section)
and [how much of any improvement survived trading fees](#table-3).
I score about a thousand stocks at a time, but the optimizer usually
gets just the top and bottom 75 as candidates for new positions.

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

I don’t update the network weights when I give it those examples.
Figure 1 shows what I need to keep from each fit.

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

Table 1 shows why the size of the training set matters here.
Once I’ve fitted Ridge on several million rows, I can put the
80 coefficients in a spreadsheet. With Kumo I still need the
historical examples every time I want a forecast.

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

That leaves me with a choice I never had to make with Ridge.
If I can only keep a fraction of the rows, which ones do I keep?

### Kumo Tabular and TabPFN-4

I can download the weights for [NVIDIA Kumo Tabular](https://build.nvidia.com/nvidia/kumo-tabular/modelcard)
and run it on my Mac. The three sizes, Small, Medium and Large,
have about 28, 62 and 216 million parameters respectively.
Accuracy generally improved with size in the
[published benchmarks](https://arxiv.org/abs/2611.23001v1),
particularly from Medium to Large on tables with 1,000 to
100,000 rows.

I send the rows to Prior Labs for [TabPFN-4](https://priorlabs.ai/blog-posts/tabpfn-4).
The service accepts up to 10 million rows. I can save the inputs
and the forecasts, but I can’t save a copy of the network that
produced them. I also know less about its design.

Kumo builds on TabICL and TabICLv2. Figure 3 follows one stock
through the network. Kumo first turns each cell into a vector.
It alternates attention across columns and rows until it has
one vector per stock-date.

A final transformer takes those vectors and the known outcomes
for the historical rows. Each new row can attend to the historical
ones. At this stage the new rows don’t attend directly to one
another. A small network then predicts 999 quantiles for each
new row.

<figure id="figure-3" class="research-figure responsive-figure">
  {% include tabular-inference-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">How Kumo uses the past rows.</span> I’ve used the same three past rows as in Figure 2. Each strip stands for a row vector. The ticks mark three of the 999 quantile levels.</figcaption>
</figure>

NVIDIA reports that it pretrained Kumo entirely on synthetic tables.
To generate a table, the simulator draws a graph. Each node either
starts with random values or combines the values of its parents
using a function such as a small neural network or a tree ensemble.
The simulator picks some nodes as predictors and one as the target.
A predictor can be a cause of the target or an effect of it.
The network never sees the graph.

The simulator adds noise, correlated predictors and missing values.
Each table has 2 to 100 features and at most 60,000 independently
drawn rows. My stock data have a dependence structure that’s hard
to reproduce that way.

What interested me most was which tables get thrown away.
The simulator fits shallow trees to each one. If they can’t
reliably improve on predicting the mean, it draws another table.
At 1,024 rows, that rules out 27–37% of the draws. It also
discards most tables the trees predict almost perfectly.

### Why stock ranking is a hard case on paper

Would a table of stock returns have survived that filter?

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

Why ranks? Take a stock with 30% volatility. In a quiet market
it might be one of the most volatile stocks I can buy. At other
times it might sit right in the middle. The rank gives the model
that comparison directly, though it loses the size of the gaps
between stocks. TabPFN-4 can also take predictors in their original
units.[^raw-inputs] I haven’t tested which works better here.

[^raw-inputs]: [Prior Labs’ guidance on unnormalized numeric inputs](https://docs.priorlabs.ai/agentic/tutorials/mcp-claude-skills).

For the target, I take each stock’s Sharpe ratio over the following
20 trading days and rank it on the same scale within its sector
on that date. The models are trying to identify which stocks are
likely to do best against their sector peers. I describe the predictors and
target in more detail in
[*Combining Multiple Predictors: The Linear Case*]({% link _posts/2025-02-09-combining-predictors.md %}#what-i-ask-the-model-to-predict).

To rank the stocks I need one score per stock. For TabPFN-4 I use
the point forecast returned by the regression API. For Kumo I average
the predicted quantiles.

$$
s_{i,t}=\frac{1}{K}\sum_{k=1}^{K}\widehat q_{i,t}(\tau_k).
$$

Here $$\widehat q_{i,t}(\tau_k)$$ is the predicted quantile at level
$$\tau_k$$ for stock $$i$$ on date $$t$$. Averaging all $$K$$ quantiles
gives me an approximation to the mean. I ignore the spread around it.

I start with data from January 1995. About every two years I refit
Ridge and LightGBM and update the historical examples for Kumo and
TabPFN-4. At each refit I only use rows whose 20-day outcomes are
already known. I call the stretch of dates scored by one fit a *fold*.

Every model scores the same 1.39 million stock-dates from 1999
through 27 May 2026. I show January 2022 onward separately so I can
see how the comparison changed in the most recent years.

I use three staggered [rebalancing schedules]({% link _posts/2026-09-05-rebalancing-luck.md %}),
each trading every three weeks. I calculate return, volatility,
Sharpe and turnover separately for each schedule and report the
average of each statistic. I use 252 trading days a year and a zero
cash return for Sharpe. Figure 7 shows what happens when I combine
the schedules.

For **Ridge**, I use a penalty of $$c=0.1$$. Several predictors overlap,
such as momentum measured over nearby horizons, and the penalty
keeps the coefficients from growing too large as a result. I go
into the penalty choice in
[*Combining Multiple Predictors*]({% link _posts/2025-02-09-combining-predictors.md %}#choosing-the-penalty).

For **LightGBM**, I average the forecasts from three models with
350 trees each. I kept the settings fixed here because other settings
I’d tried gave similar results.

## Which rows can I leave out?
{: #building-the-context }

My Mac has 16 GB of memory. For Kumo Small’s last refit before 2022,
I estimated I’d need about 35 GiB even if I kept just one day a week
and dropped the middle 40% of stocks on each of those days. That
would still have left about 760,000 rows.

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

Suppose I keep days 0, 40, 80 and so on. If I start on day 13,
I get days 13, 53, 93 and so on. The network now sees a different
set of historical examples. The stocks I ask it to score stay the same.

I tried this with TabPFN-4. Across the first three folds I checked,
the two rankings had an average correlation of just 0.56. I’d also
shuffled the rows again, so I couldn’t attribute the whole difference
to the choice of dates. I’ll come back to [what happened when I kept
every observation and changed the order](#tabpfn-4-row-order).

Across three starting days, 0, 13 and 27, TabPFN-4’s full-period mean
rank IC ranged from 0.048 to 0.053. For Kumo Medium the range was
0.043 to 0.047. The three Medium rankings had pairwise correlations
of 0.54 to 0.61.

For Small I spaced the starts ten days apart because it samples every
30 trading days. The rankings agreed even less, with correlations of
0.46 to 0.54 and mean ICs of 0.040 to 0.046.

For Small, Medium and TabPFN-4 I average the three scores for each
stock before ranking it. Medium and TabPFN-4 each see the same three
dates out of every 40, with the same stocks on each date. Small sees
three dates out of every 30.

There are two sets of dates here. The three starting days determine
which historical examples the network sees. The three rebalancing
schedules determine when the portfolio trades.

A stock can appear in all three samples on different dates.
Two observations 13 trading days apart share seven of the 20
daily returns in the target. I get more coverage by averaging,
but the three runs are far from independent.

The average gave me a ranking closer to LightGBM’s than any
single run did. For Medium, the individual runs had rank correlations
of 0.65 to 0.71 with LightGBM. For the average it was 0.81. I saw
the same pattern for TabPFN-4 and Small.[^averaging]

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

The oldest rows earn their place in an expanding context only if
they still help. I tried spending the same row budget on the last
two to three years instead.

I compared one run of Small with each window. Over 1999–2021 the
rolling version had a net Sharpe of 0.39 against 1.24 for the
expanding version. Most of the gap came from the short side.
After 2021 the rolling version lost money even before fees.
I changed both the length of the history and how densely I
sampled it. I can’t tell which mattered more.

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

After 2021 LightGBM had the highest mean IC. The interval for
TabPFN-4’s gap to LightGBM included zero. Medium’s IC varied less
from date to date than Ridge’s, so its ICIR was higher, 0.42
against 0.34. Small’s mean IC was 0.036. For the rolling version
it was negative.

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

The optimizer cares most about the two ends of the ranking.
How far apart are the returns there? I sort the stocks by score
on each signal date, split them into ten equal-weighted portfolios
and trade at the next close. In Figure 6 I’d like to see returns
and Sharpe rise from the first decile to the last. I use the same
test for Ridge in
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
    <tr><th scope="row">New candidates</th><td>75 highest and 75 lowest scores. Stocks already held stay eligible within a wider rank buffer.</td></tr>
    <tr><th scope="row">Capital and risk</th><td>$5 million of simulated capital, 7% ex ante annual volatility target, limits on gross exposure and market beta</td></tr>
    <tr><th scope="row">Liquidity</th><td>Trades capped at 10% of average daily dollar volume over the previous 21 trading days, where I can measure it</td></tr>
    <tr><th scope="row">Turnover penalty</th><td>2.5 basis points for Ridge, 5 for LightGBM, Kumo and TabPFN-4</td></tr>
    <tr><th scope="row">Execution fees</th><td>7.5 basis points on long trades and 10 on shorts through 2010, then 5 and 7.5</td></tr>
  </tbody>
</table>
</div>

The turnover penalty affects which trades the optimizer chooses. I charge
fees on the trades it makes. Two-way turnover is the total value of purchases
and sales in a year divided by fixed capital.

Table 3 opens with Sharpe after fees for the full backtest and
the years after 2021. Kumo Large uses one sample, while Kumo
Medium and TabPFN-4 each average three. At 75 candidates per
side I can compare all seven models. At 100 and 150 I have
results for all except Large and TabPFN-4.

<div id="portfolio-breadth" class="equity-breadth">
  {% include equity-portfolio-table.html %}
</div>

At 75 candidates per side, TabPFN-4 had a Sharpe of 2.27 before
fees over the full history, against 2.17 for LightGBM. It also
traded about 30% more. After fees the gap shrank to 0.03,
with a Sharpe of 1.97 for TabPFN-4 and 1.94 for LightGBM.
The 95% interval for the difference runs from −0.19 to 0.24.
I’d have a hard time choosing between them on that evidence.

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

It’s easy to misread the gap between Large and Medium in Table 3.
Over the full history, Large’s net Sharpe was 1.29 against 1.70
for Medium. The interval for the difference ran from −0.65 to −0.15.
When I gave both models a single sample with exactly the same rows,
the gap narrowed to −0.10, with an interval of −0.33 to 0.14.
That leaves me much less sure what the extra parameters bought me.

Even the order of Medium and LightGBM after 2021 depends on how
many names the optimizer gets. LightGBM edged ahead at 100 and 150
candidates per side. The intervals include zero at all three widths.

Over the full history LightGBM had a higher net Sharpe than Medium
at every width. Medium in turn had a higher net Sharpe than Ridge
at every width in both periods. Ridge has a lower turnover penalty,
so that comparison also reflects a difference in trading rules.

## How the P&L built up

Table 3 averages statistics across three schedules. In Figure 7 I
average daily P&L across schedules first, then add it up against fixed capital.
That lets me see when the portfolios pulled apart and how much
they lost along the way.

<figure id="figure-7" class="research-figure portfolio-path-figure responsive-figure">
  {% include blog-chart.html chart="pnl" source="/assets/equity-model-comparison/net-pnl.json?v=10" base="/assets/equity-model-comparison/net-pnl" mobile="/assets/equity-model-comparison/net-pnl_mobile" version="10" label="Cumulative net P&L and drawdown through May 2026, rescaled to 7% annualized volatility by default." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 7.</span> <span class="caption-title">Cumulative P&amp;L and drawdown after fees.</span> The portfolios use 75 candidates per side. Both panels show percentages of fixed capital. Each path is rescaled to 7% annualized volatility in the selected window. Clear the checkbox for the original paths. Kumo Small rolling is under <strong>Explore</strong>.</figcaption>
</figure>

TabPFN-4 and LightGBM finished with the highest cumulative P&L over the full
history. At matched volatility, Medium finished well ahead of Ridge, but its
worst drawdown was deeper, 18.5% of capital against 15.1%, and came in April and
May 1999. In 2022–May 2026 Medium finished ahead of LightGBM both at its original
volatility and rescaled to 7%.

## How similarly the models trade

Do similar rankings lead to similar returns? Table 4 compares
the rankings and the portfolios. For the rankings
I calculate the correlation across stocks on each signal date and
average those correlations. For the portfolios I correlate daily
returns after fees.

<div role="group" aria-labelledby="table-4">
  <p id="table-4" class="table-caption"><span class="caption-number">Table 4.</span> <span class="caption-title">Correlations between models, 1999–May 2026.</span></p>
  {% include equity-correlation-matrices.html %}
</div>

Medium and TabPFN-4 were closest to LightGBM on both measures.
Their rankings were even closer to each other, with a correlation
of 0.82. All three models use the same predictors, so the agreement
alone tells me little about which relationships they learned.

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

Earlier I moved the starting date, which changed the historical
examples. Here I kept every observation. I had two runs on the last
fold with the same 110,167 historical examples and the same 84,243
stock-dates to score. Both used one estimator and the same model seed.
I changed the order of the rows in both tables, keeping each stock’s
predictors and any known outcome together.

On 4 October 2024, the first signal date in that fold, I ranked
984 stocks. Of the 75 highest-ranked stocks in the first run,
17 dropped out of the top 75 in the second. I wondered whether
a few stocks were swapping places around the cutoff. Eleven
of the 17 fell outside the top 100. Four fell outside the top 150.

Across all 86 dates, the average rank correlation was 0.95.
Even so, the two top 75 lists shared just 56.5 stocks on average.
So 18.5 stocks dropped out of the top 75 on average. At the
other end of the ranking, 16 dropped out of the bottom 75.

That 18.5 is close to the 18.9 I got earlier when I left one
sample out of the average. Here both runs used a single sample
and every observation was the same.

I checked that I’d matched the scores back to the right stocks
and dates. There were no ties at the top 75 cutoff. These lists
are the optimizer’s starting point. It can leave stocks out,
so the counts alone tell me little about actual turnover.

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

## Would I use the whole table if I could?
{: #takeaways }

Before spending more time on a bigger table, I’d like to know
how much the choice of rows matters for Large. Two more runs
would give me the same three starting days for Medium, Large
and TabPFN-4. I could compare them one sample at a time, then
average each model’s scores and give the optimizer 75, 100 and
150 candidates per side.

For now I’d keep LightGBM as the benchmark. TabPFN-4’s lead on
rank IC reversed after 2021. Over the full history, after paying
for the extra trading, I’m left with a difference in Sharpe of
0.03. With LightGBM I can also put a date on the end of each
training sample.

For the networks, I’d fix the sampling and trading rules, save
each forecast before the next return comes in and record the
model version whenever I can. I’d still have questions about what
went into the weights. At least I’d know the forecast came first.

## References

- Molnar, [*Tabular Foundation Models*](https://tabularfoundationmodels.com/).
- Müller et al. (2022), [*Transformers Can Do Bayesian Inference*](https://arxiv.org/abs/2112.10510).
- Qu et al. (2026), [*NVIDIA Kumo Tabular*](https://arxiv.org/abs/2611.23001v1).

[^new-benchmarks]: See the comparisons with tuned tree models in the [TabPFN-2.5 report](https://arxiv.org/abs/2511.08667) and the [TabICLv2 paper](https://proceedings.mlr.press/v306/qu26a.html).
