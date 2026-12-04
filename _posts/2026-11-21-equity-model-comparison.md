---
layout: post
interactive_charts: true
title: "Can Tabular Foundation Models Rank Stocks?"
description: "How tabular foundation models learn from examples, and how two of them compare with Ridge and LightGBM for stock ranking."
date: 2026-11-21
last_modified_at: 2026-12-04
categories: ["Signals"]
article_label: Signals · Tabular models
permalink: /quants/equity-model-comparison.html
---

TabPFN and TabICL caught my attention when they started beating tuned tree
ensembles on some tabular benchmarks.[^new-benchmarks] Support for larger tables
made it practical to try one on stocks. With [Ridge as a linear
benchmark]({% link _posts/2025-02-09-combining-predictors.md %}), I wanted to see
how much the choice of model mattered when the predictors stayed the same.
I compare two tabular foundation models, NVIDIA’s Kumo Tabular and Prior Labs’
TabPFN-4, with Ridge and LightGBM, first on their stock rankings and then on what
those rankings earn after trading costs. I was skeptical that a model pretrained
on synthetic tables could rank stocks at all, so before the results I go through
how these models make a prediction and what they assume. It’s an early
experiment, and plenty is left untried.

## Tabular foundation models

### Where the learning happens

Each time I refit Ridge or LightGBM, it starts from scratch. I give it
past stock-dates (one stock on one trading day) with their predictors and the outcomes that followed,
and the fit turns those rows into coefficients or trees. That fit is
where the learning happens. Afterwards the coefficients or trees are all
I need to score new stock-dates, and the rows they came from can go.

A tabular foundation model (TFM) such as TabPFN splits the work
differently. It’s a neural network trained once, mostly or entirely on synthetic tables, before it ever sees my data. I hand the network the past rows with their outcomes together
with the new rows, and the predictions come out of a single forward
pass. So the weights hold nothing about stocks, only a method for learning from the examples in front of them. Figure 1 puts
the two workflows side by side.

<figure id="figure-1" class="research-figure responsive-figure">
  {% include model-workflows-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Where each model learns.</span> Shaded boxes are the steps that change weights. Dashed boxes use the pretrained network as it is.</figcaption>
</figure>

### Pretraining on synthetic tables

The synthetic tables come from a simulator. For each table it draws a
random rule, pushes random numbers through it and adds noise. Some of
the resulting values become predictor columns and one becomes the
target. Every table gets a different rule: in one the target rises steadily with
a predictor (a linear effect), in another a predictor only matters above a
threshold, or only when another predictor is high (an interaction), as momentum
might pay off only among low-volatility stocks.

Each table is then split into rows where the outcome is shown and rows
where it’s hidden. The network predicts the hidden outcomes, and its
error updates the same weights whatever table it came from. Since the
rule changes from table to table, memorising any one of them doesn’t
help. What does help is reading the labeled rows, working out which
relationships are plausible given them, and predicting the hidden rows
on that basis. So the weights store no linear effect or interaction for stocks, only a way of spotting which kind the labeled rows show.

That’s where TabPFN’s name comes from: *prior-data fitted networks*
(PFNs). The *prior* is the mix of tables the simulator produces, and the
network is fitted on data drawn from it. Christoph Molnar calls this
moving “up one level of abstraction”: each training example is a whole prediction task. [Müller et al.](https://arxiv.org/abs/2112.10510) show that the training loss
pushes the network toward the Bayesian prediction under that prior: the
average over all the rules the simulator could have drawn, weighted by
how well each fits the labeled rows. The match is exact only for a
network that can represent that prediction and has been trained to the
optimum, so in practice it’s an approximation.

### What happens at prediction time

For the stock test, the labeled rows are past stock-dates with known
outcomes. They’re called the *context*. Inside the network, each new
row is compared with the context rows, and its prediction leans on the
outcomes of the context rows it resembles. This is *in-context
learning* (ICL), much like putting a few worked examples in a prompt
for a language model.

Figure 2 shows the idea with three past rows and two predictors. The
new row has high momentum and low volatility, like the first and third
past rows, so its prediction lands near their outcomes and the second
row hardly counts.

<figure id="figure-2" class="research-figure responsive-figure">
  {% include context-prediction-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">One new row compared with three past rows.</span> The values are made up, on the same −1 to +1 scale as the predictors and target in the stock test.</figcaption>
</figure>

“Resembles” simplifies what the network does. The comparison runs
through attention layers, and the network learned its own notion of
similarity during pretraining, across all the predictors at once. I
don’t choose a distance, and I can’t read one off afterwards. The
closest familiar models are nearest neighbours and Gaussian processes,
which also need the training rows again at prediction time; here the
similarity is learned.

Refitting the model just means changing the context: as more 20-day outcomes
become known, I add rows and run the forward pass again. The same weights would
predict house prices from past sales, where Ridge or LightGBM would need a new
fit. Christoph Molnar’s [chapter on in-context
learning](https://tabularfoundationmodels.com/prediction) is where I’d start
for an intuition of how the historical examples enter a prediction.

### The prior and when it matters

Every model here comes with a prior. Ridge’s is that the relationship
is linear with small coefficients, and I can see it in the penalty.
LightGBM’s is that the target can be built up from splits on the
predictors. A TFM’s prior is whatever the simulator generated, so it’s
much richer, and it’s also hidden in simulator code I didn’t write.

How much that prior matters depends on the data. With many clean rows,
the labeled rows pin down the relationship and the prior hardly counts.
With few rows or a weak signal, many rules fit the context about equally
well, and the prior decides between them. In the Bayesian reading, a
relationship the simulator never produces gets no weight however many
rows I add.

Whether the prior fits real tables is less clear.
[Davies et al.](https://arxiv.org/abs/2605.06343) compared the tables from TabICL’s simulator with real ones and found
that the synthetic tables cover a narrow part of the space real tables
occupy, but a table’s distance from the prior didn’t predict how well the model
did on it. So I’m assuming the prior fits, and the literature doesn’t tell me
what it costs if it doesn’t.

The second assumption is that the new rows look like the context rows.
[TabArena](https://arxiv.org/abs/2506.16791), a benchmark where TFMs
lead on the smaller tables, only includes datasets where a random split
is appropriate. The studies that test shifted data are less favourable.
[Cheng et al.](https://arxiv.org/abs/2505.16226) found
that XGBoost stayed ahead of TabPFN v2 when the distribution changed
between training and test rows on their datasets.
[Loza et al.](https://arxiv.org/abs/2607.26000) found that
every TFM they tested lost accuracy on rows from a held-out domain,
although they didn’t run trees for comparison.

### Compared with Ridge and LightGBM

Table 1 collects the differences.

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

There are no hyperparameters to search, but I can’t pass every row
in, so choosing the context rows is the closest thing to fitting the
model here.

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

The rest of this section follows the Kumo paper, since TabPFN-4’s architecture and pretraining aren’t published in the
same detail. The network works in three stages. It first embeds every cell. A
table encoder then alternates attention across columns and attention across
rows, and ends with one vector per row. The last stage is a transformer over
those row vectors. The outcomes are added to the context rows’ vectors, and the
new rows attend only to context rows, never to each other, so a stock’s
prediction doesn’t depend on which other stocks I score alongside it. A small
network then maps each new row to 999 quantile levels. Figure 3 follows one new
row through these stages.

<figure id="figure-3" class="research-figure responsive-figure">
  {% include tabular-inference-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">From a table to a prediction.</span> The labeled rows feed into the new row’s representation. The output shows three of the predicted quantile levels.</figcaption>
</figure>

Kumo was pretrained on synthetic tables only. For each table the simulator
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

The stock panel doesn’t fit those assumptions well. The signal is weak: the rank
correlation between score and outcome across stocks is about 0.05 for these
models over the full period. That’s the weak-signal case from above, where the
prior does most of the work. I can’t
tell from the paper whether a target this weak would have passed the simulator’s
filter. The relationships drift, and the rows aren’t independent: the network
has no notion of time, so a row from 1999 counts as much as one from 2021 if its
predictors look alike, and stocks on the same date share that day’s market. And
only a sliver of the history fits in the context. At the last refit Kumo’s context held about
110,000 of the 7.34 million eligible rows, roughly 1.5%, and that’s already longer
than any table it saw in pretraining. Ridge and LightGBM use all of them. So going in I didn’t expect much.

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
Both foundation models return a predicted distribution, and I need one number to
rank on, so I average the predicted quantiles:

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

For **Ridge**, I use a penalty of $c=0.1$. Several predictors overlap,
such as momentum measured over nearby horizons, and the penalty
keeps the coefficients from growing too large as a result. I go
into the penalty choice in
[*Combining Multiple Predictors*]({% link _posts/2025-02-09-combining-predictors.md %}#choosing-the-penalty).
For **LightGBM**, I use 350 trees per fit and skip hyperparameter tuning; other
settings I’ve tried have given similar performance. Its forecast is the mean of
three models.

## Building the context

I wanted examples from across the history and wanted to run Kumo on my Mac, so I
kept all 80 predictors and cut the number of rows in two steps. TabPFN-4 gets the
same kind of context as Medium and Large.

### Spacing out the dates

Consecutive days carry much of the same information. Take the same
stock on two consecutive trading days. A rolling predictor like
one-month momentum changes as one day enters the window and one drops
out, and the two targets share 19 of their 20 forward returns. So for Small I
kept one date every 30 trading days, or roughly six weeks, and for Medium, Large
and TabPFN-4 one every 40, or roughly eight weeks. At either spacing the targets
on neighbouring context dates no longer overlap, but the context holds fewer
distinct market conditions, and comparing Small with the larger models changes
the spacing along with the network.

### Keeping the tails

The portfolios look for long and short candidates at the top and
bottom of the predicted ranking, so I wanted the context to show
both kinds of outcome. On each selected date I sorted the stocks by
their realized target and kept the lowest and highest 30%, dropping
the middle 40%. [Coqueret and Guida](https://doi.org/10.1007/s10479-020-03539-2) used a similar filter to speed up a
boosted-tree backtest while keeping a similar return spread between their top and
bottom portfolios. Their evidence is for boosted trees, though, and here the
filter has a cost that trees don’t face in the same way: it selects on the
outcome, which only the context rows have, so the context no longer looks like
the rows I score. I can’t tell from this test whether that changes the ordering
of the forecasts or only their level.

Together the two steps left 110,167 rows across 186 dates in the last Medium and
Large fold. Memory set the spacing: weekly sampling with the same tails filter would have
left about 760,000 rows in Small’s last fold before 2022, which I estimated would
need about 35 GiB, more than twice the 16 GB on my Mac.

Figure 4 shows both steps on a small example, with spacings of 20 and 30 days
where the test uses 30 and 40. Sampling every 20 trading
days keeps four dates, and every 30 keeps three. The tails filter then
keeps six of the ten stocks on each date, leaving 24 or 18 labeled rows.

<figure id="figure-4" class="research-figure responsive-figure">
  <div class="context-sampling" role="img" aria-label="Sampling every 20 trading days selects days 0, 20, 40 and 60. Sampling every 30 trading days selects days 0, 30 and 60. On each selected date, ten stocks are sorted by the realized prediction target. The lowest three and highest three are kept, and the middle four are skipped.">
    <div aria-hidden="true">
      <div class="context-sampling-heading">Historical dates</div>
      <div class="context-sampling-dates">
        <span>Day</span>
        {% for tick in (0..6) %}
          <span>{{ tick | times: 10 }}</span>
        {% endfor %}
        {% for step in (2..3) %}
          <span>Every {{ step | times: 10 }}</span>
          {% for tick in (0..6) %}
            {% assign remainder = tick | modulo: step %}
            <span class="context-sampling-mark{% if remainder == 0 %} kept{% endif %}"></span>
          {% endfor %}
        {% endfor %}
      </div>
    </div>
    <div aria-hidden="true">
      <div class="context-sampling-heading">Stocks sorted by realized target</div>
      <div class="context-sampling-stocks">
        <div>
          <span>Lowest 30%</span>
          <div class="context-sampling-marks">
            {% for stock in (1..3) %}<span class="context-sampling-mark kept"></span>{% endfor %}
          </div>
        </div>
        <div>
          <span>Middle 40%</span>
          <div class="context-sampling-marks">
            {% for stock in (1..4) %}<span class="context-sampling-mark"></span>{% endfor %}
          </div>
        </div>
        <div>
          <span>Highest 30%</span>
          <div class="context-sampling-marks">
            {% for stock in (1..3) %}<span class="context-sampling-mark kept"></span>{% endfor %}
          </div>
        </div>
      </div>
    </div>
  </div>
  <figcaption class="figure-caption"><span class="caption-number">Figure 4.</span> <span class="caption-title">Which historical rows enter Kumo’s context.</span> Filled marks show the dates and stocks selected in this example.</figcaption>
</figure>

### Averaging over shifted dates

My Mac's memory limits each run to a sample of the dates, and a single run depends a lot on which days it gets. When I started
TabPFN-4’s sampling 13 trading days later, with everything else the same, its
scores had a rank correlation of only 0.56 with the first run’s, while
reshuffling the order of the same rows mattered far less, at 0.95. Across three
starting days, 0, 13 and 27, its mean rank IC ranged from 0.048 to 0.053. Kumo
behaves the same way: Medium’s runs on those days correlated 0.54 to 0.61 with
each other, with mean ICs from 0.043 to 0.047, and Small’s, starting on days 0,
10 and 20 of its 30-day spacing, correlated 0.46 to 0.54, with mean ICs from 0.040
to 0.046.

So the forecasts of TabPFN-4, Medium and Small are each the mean of the
predictions of three runs, which together see three days in every 40, or every 30
for Small, much as LightGBM’s forecast is the mean of three models. Averaging also
moved the forecasts toward LightGBM’s: single TabPFN-4 runs had rank correlations
of 0.62 to 0.70 with LightGBM and their mean 0.78, for Medium 0.65 to 0.71
against 0.81, and for Small 0.52 to 0.64 against 0.68. The three Medium runs agree with each other less than their mean
agrees with LightGBM. So a single run behaves like a single tree: much of its
ranking comes from which rows it happened to see, and with a signal this weak a
different sample of dates can tip the prior toward a different rule. Averaging is
bagging over those samples, and for each model the mean ranked better than any
single run: 0.060 against at most 0.053 for TabPFN-4, 0.053 against 0.047 for
Medium and 0.050 against 0.046 for Small. The averaging is a workaround for that memory limit rather than part of the method: a run that saw every date wouldn't carry this sampling noise, and with more of the data it would probably rank better too.

That is a different averaging from the one in the paper, whose defaults run 8
estimators for Medium and 16 for Large, each seeing the same table under a
different transformation and column order. The architecture can’t tell apart
features with the same marginal distribution, and every predictor here has one,
a rank on the same −1 to +1 scale. I ran one estimator per run and haven’t
tested what that costs. More TabPFN-4
runs cost API calls, and a Kumo run takes two to six hours on my Mac, so Large is
still a single run.

### Expanding or rolling

An expanding context assumes the old rows still help. A rolling one spends the
row budget on the last two to three years. I ran the rolling version for a single
Small run only, and it did much worse: over 1999–2021 its net Sharpe was 0.39
against 1.24 for a single expanding Small run, most of the gap coming from the
short portfolio, and after 2021 it lost money before fees. The two runs differ in
the window and in the sampling density, so the comparison doesn’t separate the
two or say whether the larger models would behave the same way.

## Ranking the whole cross-section

For each signal date I take the rank correlation between the model scores and the
realized targets across stocks, the **rank information coefficient** (IC). Figure 5
shows its mean and standard deviation across dates and their ratio, the ICIR.

<figure id="figure-5" class="research-figure responsive-figure">
  {% include blog-chart.html chart="rank" source="/assets/equity-model-comparison/rank-metrics.json?v=8" base="/assets/equity-model-comparison/rank-metrics" mobile="/assets/equity-model-comparison/rank-metrics_mobile" version="9" label="Bar plots for rank IC, standard deviation of IC and ICIR by model through May 2026, with selectable periods." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Rank metrics by period.</span> Each metric keeps the same scale across periods.</figcaption>
</figure>

Over the full history TabPFN-4 had the highest mean IC, 0.060 against 0.054 for
LightGBM. The paired 95% interval for that gap, from resampling blocks of 21
trading days, runs from 0.003 to 0.009. Medium’s was almost the same as
LightGBM’s, 0.053, with an interval of −0.0035 to 0.0010. Small came in at 0.050,
level with Ridge and with Medium but below LightGBM, with an interval of −0.008 to
−0.001 for that gap.

After 2021 the order changed: LightGBM had the highest mean IC, and TabPFN-4 fell
below it, with an interval that includes zero. Medium’s IC bounced around less
from one date to the next than Ridge’s, so its ICIR was higher, 0.42 against 0.34.
Small trailed the others at 0.036, and Small rolling’s IC was negative.

Large, a single run, ranked worse than Medium: over the full period its mean rank
IC was 0.007 lower, with an interval of −0.010 to −0.004. Against a single Medium
run with the same starting day it was level, so most of that gap comes from
averaging rather than from the size of the network. With a context this small, a
comparison of single runs mostly measures which days each one sampled.
{: #does-the-larger-model-help}

## Return and risk by score decile

A model can rank well and still give a weak long–short spread, so I sort each
model’s scores into equal-weighted deciles on the signal date and trade them at
the next close. If the ranking is informative,
return and Sharpe in Figure 6 should rise with the score; I use the same decile
comparison for Ridge in
[*Combining Multiple Predictors*]({% link _posts/2025-02-09-combining-predictors.md %}#figure-3).

<figure id="figure-6" class="research-figure decile-profile-figure responsive-figure">
  {% include blog-chart.html chart="profiles" source="/assets/equity-model-comparison/deciles.json?v=7" base="/assets/equity-model-comparison/scheduled-decile-profile" mobile="/assets/equity-model-comparison/scheduled-decile-profile_mobile" version="12" label="Return, volatility and Sharpe by stock score decile from 1999 through May 2026, with selectable periods and models." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 6.</span> <span class="caption-title">Return, volatility and Sharpe by score decile.</span> Deciles are equal weighted and before costs. Decile 10 holds the highest scores.</figcaption>
</figure>

Over the full history, LightGBM’s top decile earned about 18% a year
and its bottom decile was roughly flat. For Small rolling, even the
lowest-scoring stocks earned about 9% a year, which left much less
room for a long–short spread.

## Returns after portfolio construction

The decile spread weights all names in each tail equally. Sizing
positions changes which stocks drive returns, and trading costs can
reorder the models again. So I give the optimizer the 75 highest- and
75 lowest-scoring stocks as new candidates and let it size them under a
volatility target. Table 2 lists the settings, and the sizing method is in
[*From Volatility Scaling to Joint Sizing*]({% link _posts/2026-08-29-joint-sizing.md %}#sizing-under-a-volatility-budget).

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

Over the full history TabPFN-4 had the highest Sharpe before fees, 2.27 against
2.17 for LightGBM. It traded about 30% more, though, so after fees the two were
level, at 1.97 and 1.94, with an interval of −0.19 to 0.24 for the gap.

Medium came next after fees, at 1.70, and the interval for its gap to LightGBM,
−0.45 to −0.01, just excludes zero. It ranked stocks about as well as LightGBM, so the
gap is in the tails the optimizer trades. I annualize the differences in average
daily P&L so the long, short and fee pieces add up: the long sides earned the
same, while Medium lost about 1.1 more points of capital a year on the short side
and paid 0.3 more in fees. The short side is also where averaging helped most,
halving the single run’s loss there.

Small gained the most from averaging: its net Sharpe rose from 1.05 for a single
run to 1.64, and before fees it was level with Medium. Its steadier ranking cut
turnover from 43 to 36 times a year, but that is still more than Medium’s 28, so
after fees it stays a little behind.

After 2021 the point estimates put Medium first, at 1.16 against 1.04 for
LightGBM, but over a window of under four and a half years the interval, −0.34 to
0.58, leaves the comparison open. Medium’s higher net P&L there came from the long side,
and TabPFN-4 trailed both, with intervals that include zero.

Large fell behind Medium in every period; over the full history the interval for
the net Sharpe gap, −0.65 to −0.15, excludes zero. As with the rankings, most of
that gap likely comes from Medium being the mean of three runs. I’d expected Large to help, since the
paper’s benchmarks mostly improve with size.

The order after 2021 also depends on how many names the optimizer gets: at 100
and 150 candidates per side LightGBM was slightly ahead of Medium, with intervals
that include zero at all three widths. Over the full history LightGBM led at every
width, and Medium’s net Sharpe was higher than Ridge’s at each width in both
periods. The Ridge portfolios use a lower turnover penalty, though, so any gap to
Ridge mixes the forecasts with a trading setting.

## How the P&L built up

Figure 7 shows how those gaps built up over time and how deep the drawdowns
were, on the combined path rather than as compounded returns like Table 3.

<figure id="figure-7" class="research-figure portfolio-path-figure responsive-figure">
  {% include blog-chart.html chart="pnl" source="/assets/equity-model-comparison/net-pnl.json?v=10" base="/assets/equity-model-comparison/net-pnl" mobile="/assets/equity-model-comparison/net-pnl_mobile" version="9" label="Cumulative net P&L and drawdown through May 2026, rescaled to 7% annualized volatility by default." %}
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

The hosted model can take far more of the history than Kumo can on my Mac. One run that kept
every seventh trading day and all the stocks, about 1.05 million rows in the last
fold, had a mean rank IC of 0.051 and a net Sharpe of 1.88. It is a single run
next to a mean of three, and it also drops the tails filter, so it changes the
design along with the context size.

The foundation models trade more. TabPFN-4 and the three Kumo sizes turned over
28 to 36 times a year, against about 24.5 for LightGBM at the same turnover
penalty. Their scores move faster: from one rebalance to the next, about three
weeks later, the rank correlation of the scores is about 0.58 for TabPFN-4 and
0.51 to 0.63 for Kumo, against 0.66 for LightGBM. Averaging slowed Medium a little
(from 0.59 for a single run) and Small more (from 0.43), but not TabPFN-4, which is
why fees take more of TabPFN-4’s edge over LightGBM. I didn’t adjust
anything to reduce the turnover.

## Could the models have seen this data?

The worry with any pretrained model is that it already knows the answer.
On my side, at each refit the context only holds labels that had
finished before the first date I score, and the rows carry no tickers or dates.

The network’s side is harder. Kumo’s authors say they pretrained
on synthetic tables only. For TabPFN-4 I found no description of the
training data in the [technical preview](https://priorlabs.ai/technical-reports/tabpfn-4-preview).
Prior Labs’ [security page](https://docs.priorlabs.ai/api/security.md) says in general terms that its models train only on synthetic data, without naming
TabPFN-4, and I can’t check it. An earlier release, [TabPFN-2.5](https://arxiv.org/abs/2511.08667), did include a separate variant fine-tuned on real tables. I haven’t seen anything that suggests stock
data was used, but I don’t know what TabPFN-4 was trained on, so I can’t rule
it out.

Both models were also built after my test period ended, so their design choices
were made with that period already in the past; Kumo’s, for instance, were
validated on subsets of TabArena, BeyondArena and TALENT. Only scoring new dates as
they arrive would settle it.

## How far the results go

Each Kumo size ran with a single choice of date spacing and tails filter, so I
don’t know how sensitive its results are to either. The only context without the
tails filter is the TabPFN-4 run with more rows, which also changes the spacing. The spacing, the tails rule and the averaging were chosen on this same
history, and the intervals don’t allow for that. Large’s place could also change
once it’s averaged.

None of the papers tests a weak, drifting target like this one. Molnar makes the
same point about the benchmarks: they are mostly high-signal tables with
independent rows, and rankings on messier data can differ.

TabPFN can take numeric predictors on their original scales.[^raw-inputs]
I still expect the daily cross-sectional ranks to help here. In my experience
they help with noisy stock data, and they tell the model something specific to
the task. A stock with 30% volatility might be among the most volatile stocks
on a quiet date and near the middle on another. The rank on the −1 to +1 scale
gives the model that comparison directly, though it loses the size of the gaps
between stocks. I’d like to try TabPFN-4 with the same predictors in their
original units, keeping the ranked target and the context rows fixed, and see
whether the daily rank IC changes.

[^raw-inputs]: [Prior Labs’ guidance on unnormalized numeric inputs](https://docs.priorlabs.ai/agentic/tutorials/mcp-claude-skills).

## Takeaways

This went further than I expected, especially TabPFN-4 once I averaged the predictions of its three runs. A network pretrained, as far as I can tell, on
synthetic tables ranked stocks better than LightGBM over the full history and was
level with it after fees, and I probably haven’t got the most out of it yet. Kumo
learned its weights on synthetic tables too, and with only a sliver of the history
Medium ranked stocks about as well as LightGBM, though it stayed behind after fees.

These are backtests on a history I’ve
used before, with a hosted model whose training data I can’t see. I want to understand these models better, since they may become a standard tool for this kind of modelling. Averaging three runs was a way around my Mac’s memory: it took out some of the noise from sampling the dates, and it lifted every model I tried it on, in ranking and after fees. None of these models saw all the data, though, and a run on the full context would probably do better still. That’s the first thing I want to test, along with running Large the same way. After that
I’d use the rest of the predicted distribution, since the mean is all I rank on,
and look for a way to slow the turnover.

## References

- Molnar, [*Tabular Foundation Models*](https://tabularfoundationmodels.com/).
- Müller et al. (2022), [*Transformers Can Do Bayesian Inference*](https://arxiv.org/abs/2112.10510).
- Qu et al. (2026), [*NVIDIA Kumo Tabular*](https://arxiv.org/abs/2611.23001v1).

[^new-benchmarks]: See the comparisons with tuned tree models in the [TabPFN-2.5 report](https://arxiv.org/abs/2511.08667) and the [TabICLv2 paper](https://proceedings.mlr.press/v306/qu26a.html).
