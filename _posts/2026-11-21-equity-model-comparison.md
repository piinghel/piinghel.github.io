---
layout: post
interactive_charts: true
title: "Can Tabular Foundation Models Rank Stocks?"
description: "How tabular foundation models learn from examples, and how two of them compare with Ridge and LightGBM for stock ranking."
date: 2026-11-21
last_modified_at: 2026-12-02
categories: ["Signals"]
article_label: Signals · Tabular models
permalink: /quants/equity-model-comparison.html
---

TabPFN and TabICL caught my attention when they started beating tuned tree
ensembles on some tabular benchmarks.[^new-benchmarks] Support for larger tables
made it practical to try one on stocks. With [Ridge as a linear
benchmark]({% link _posts/2025-02-09-combining-predictors.md %}), I wanted to see
how much the choice of model mattered when the predictors stayed the same.
I compare a tabular foundation model with Ridge and LightGBM, first on their
stock rankings and then on what those rankings earn after trading costs. The
ones I test are NVIDIA’s Kumo Tabular and Prior Labs’ TabPFN-4.
I was skeptical that a model pretrained on synthetic tables could rank stocks
at all, so before the results I go through how these models make a prediction
and what they assume. It’s an early experiment on how these models
behave on stock data, and plenty is left untried.

## Tabular foundation models

### Where the learning happens

Each time I refit Ridge or LightGBM, it starts from scratch. I give it
past stock-dates with their predictors and the outcomes that followed,
and the fit turns those rows into coefficients or trees. That fit is
where the learning happens. Afterwards the coefficients or trees are all
I need to score new stock-dates, and the rows they came from can go.

A tabular foundation model (TFM) such as TabPFN splits the work
differently. It’s a neural network that was trained once, before it saw any of my data, mostly or entirely on synthetic tables. Nothing is trained on
my data. I hand the network the past rows with their outcomes together
with the new rows, and the predictions come out of a single forward
pass. So the weights don’t hold anything about stocks. What they hold is
a method for learning from the examples in front of them. Figure 1 puts
the two workflows side by side.

<figure id="figure-1" class="research-figure responsive-figure">
  {% include model-workflows-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Where each model learns.</span> Shaded boxes are the steps that change weights. Dashed boxes use the pretrained network as it is.</figcaption>
</figure>

### Pretraining on synthetic tables

The synthetic tables come from a simulator. For each table it draws a
random rule, pushes random numbers through it and adds noise. Some of
the resulting values become predictor columns and one becomes the
target. Every table gets a different rule, so in one the target might
rise steadily with a predictor and in another the predictor might only
matter above some threshold.

Each table is then split into rows where the outcome is shown and rows
where it’s hidden. The network predicts the hidden outcomes, and its
error updates the same weights whatever table it came from. Since the
rule changes from table to table, memorising any one of them doesn’t
help. What does help is reading the labeled rows, working out which
relationships are plausible given them, and predicting the hidden rows
on that basis.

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
which also need the training rows again at prediction time. The
analogy stops there, because here the similarity is learned.

For the stock test, refitting the model just means changing the
context: as more 20-day outcomes become known, I add rows
and run the forward pass again. And the same weights would work on a
different problem. Give them past house sales with floor area as a
predictor and sale price as the target, and they predict house prices,
where Ridge or LightGBM would need a new fit.

Christoph Molnar’s book *Tabular Foundation Models* helped me get
an intuition for this. I’d start with his [chapter on in-context
learning](https://tabularfoundationmodels.com/prediction), where
he draws out how the historical examples enter a prediction.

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

The evidence is less clear.
[Davies et al.](https://arxiv.org/abs/2605.06343) compared the tables from TabICL’s simulator with real ones and found
that the synthetic tables cover a narrow part of the space real tables
occupy. They also found that a table’s distance from the prior didn’t
predict how well the model did on it. So I’m assuming the prior fits,
and the literature doesn’t tell me what it costs if it doesn’t.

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
in. So choosing the context rows is the closest thing to fitting the
model here. I come back to
that below, and to what collapsing the quantiles into one score gives
up.

### NVIDIA Kumo Tabular

For the stock test I use [NVIDIA Kumo Tabular](https://build.nvidia.com/nvidia/kumo-tabular/modelcard),
which builds on TabICL and TabICLv2. This description follows
[the paper by Qu et al.](https://arxiv.org/abs/2611.23001v1) The
models were pretrained on synthetic tables only, and I go through how
those tables are made below.

The network works in three stages. It first embeds every cell. A table
encoder then alternates attention across columns and attention across
rows, and ends with one vector per row. The last stage is a transformer
over those row vectors. The outcomes are added to the context rows’
vectors, and the new rows attend only to context rows, never to each
other, so a stock’s prediction doesn’t depend on which other stocks I
score alongside it. A small network then maps each new row to 999
quantile levels. Figure 3 follows one new row through these stages.

<figure id="figure-3" class="research-figure responsive-figure">
  {% include tabular-inference-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 3.</span> <span class="caption-title">From a table to a prediction.</span> The labeled rows feed into the new row’s representation. The output shows three of the predicted quantile levels.</figcaption>
</figure>

Kumo comes in three sizes, Kumo Small, Medium and Large, with about 28, 62 and 216
million parameters, and I test all of them. I call them Small, Medium and Large below. In the paper’s benchmarks accuracy improves with size, and the
gain of Large over Medium is most pronounced on tables between 1,000 and 100,000
rows.

### What Kumo’s simulator assumes

Nobody writes down the relationships in the synthetic tables. For each
table the simulator draws a random directed graph, sparse in some
tables and dense in others. The root nodes start from random points,
and every other node combines its parents’ outputs through random
functions. Those functions come from eight families, among them small
neural networks, tree ensembles and Gaussian processes. The features
and the target are then assigned to random nodes of the graph. So a
feature can be a cause of the target or an effect of it, and the nodes
that get no column stay hidden.

The simulator then adds noise, coarse columns, correlated blocks and missing
values. The tables have 2 to 100 features and at most 60,000 rows.

Last comes a filter. A small ensemble of shallow trees is fitted to
each table, and the table is redrawn if the trees can’t reliably beat
predicting the mean. On tables of 1,024 rows that rejects 27–37% of the
draws. Tables the trees predict almost perfectly are mostly dropped as
well.

The network never sees the graph, so I wouldn’t read its predictions as causal.

The authors describe the pretraining tables as independent rows and
say pretraining doesn’t cover grouped or temporal dependence, or
contexts longer than those 60,000 rows.

### TabPFN-4

[TabPFN-4](https://priorlabs.ai/blog-posts/tabpfn-4) from Prior Labs is a second
model of the same kind. It runs on their servers and takes up to 10 million rows.
Its weights aren’t released, so I can’t pin them, and a later run could give
different numbers. I give it the same kind of context as Medium and Large: one
trading day in 40, the top and bottom 30% of outcomes on each of those days, and
one estimator, and I rank on the mean of its predicted distribution.

A single run turned out to depend a lot on which days it sampled. When I started
the sampling 13 trading days later, with everything else the same, its scores had
a rank correlation of only 0.56 with the first run’s. Over three starting days, 0,
13 and 27, the mean rank IC was 0.053, 0.049 and 0.048. Reshuffling the order of
the same rows mattered far less, at a correlation of 0.95. So each TabPFN-4
forecast here is the mean of the predictions of those three runs, which together
see three days in every 40. LightGBM’s forecast is also the mean of three models.

Medium depends on its sample just as much. With the same three starting days, its
runs had rank correlations of 0.54 to 0.61 with each other and mean rank ICs of
0.045, 0.047 and 0.043, so Medium’s forecast is also the mean of the predictions
of three runs. Each run takes about four hours on my Mac. Small and Large are
still single runs.

### Why stock ranking is a hard case on paper

The stock panel doesn’t fit those assumptions well.

The signal is weak. The mean rank IC, the cross-sectional rank correlation between score and outcome, is about 0.05 for these models over the full period, which
is the setting where many rules fit the context about equally well and
the prior does most of the work. I can’t tell from the paper whether a
target this weak would have passed the simulator’s filter.

The relationships drift, and the rows aren’t independent. The network
has no notion of time: a row from 1999 counts as much as one from 2021
if its predictors look alike. Stocks on the same date also share that
day’s market. Both are outside what pretraining covered.

Only a sliver of the history fits. In the last fold I passed Medium
about 110,000 of the 7.34 million eligible rows, roughly 1.5%, and
that’s already longer than any table the model saw in pretraining.
Ridge and LightGBM use all of them.

So going in I didn’t expect much. To me it’s also a bit of a black box: it isn’t
clear which relationships it learned from those tables, or whether any of them fit
stock ranking. The results surprised me.

## The stock-ranking test

The daily panel has 7.82 million rows from January 1995 through
May 2026. Each row is one stock on one trading day, a stock-date. Every model uses the same 80 predictor columns, including
measures of momentum, volatility and liquidity. On each date, I
rank each predictor across the stock universe and put the ranks
on a −1 to +1 scale.

For the target, I take each stock’s Sharpe ratio over the following
20 trading days and rank it on the same scale within its sector
on that date. The models are trying to identify which stocks are
likely to do best against their sector peers. Kumo hands me many quantiles per stock and I
need one number to rank on, so I average them:

$$
s_{i,t}=\frac{1}{K}\sum_{k=1}^{K}\widehat q_{i,t}(\tau_k).
$$

Here $$\widehat q_{i,t}(\tau_k)$$ is the predicted sector-relative target for stock $$i$$ on date $$t$$ at quantile level $$\tau_k$$. The score averages all $$K$$ quantiles returned by the model, each with equal weight,
which is close to the mean of the predicted distribution. So each stock gets
one number to set beside the Ridge and LightGBM forecasts. I give up the rest of
the distribution: the spread around that average plays no part here, and I
haven’t tried the median or another summary.
I describe the predictors and target in more detail in
[*Combining Multiple Predictors: The Linear Case*]({% link _posts/2025-02-09-combining-predictors.md %}#what-i-ask-the-model-to-predict).

The main test uses an expanding walk-forward window. The history
starts in January 1995 and grows at each refit as more 20-day
outcomes become known. I use each fit to score the dates that follow.
I refit about every two years and call each of those a fold. Kumo’s context is
refreshed at the same refits. Kumo Small rolling is the exception: it uses a rolling context. The
test runs from 1999 through May 27, 2026, with 2022 onward
shown separately.

For **Ridge**, I use a penalty of $c=0.1$. Several predictors overlap,
such as momentum measured over nearby horizons, and the penalty
keeps the coefficients from growing too large as a result. I go
into the penalty choice in
[*Combining Multiple Predictors*]({% link _posts/2025-02-09-combining-predictors.md %}#choosing-the-penalty).

For **LightGBM**, I use 350 trees per fit and skip hyperparameter tuning
for this comparison. Other settings I’ve tried have given similar
performance, and I prefer to keep the benchmark fast and simple.

## Subsampling the historical context

The expanding window gives Kumo more examples at each refit. At
the last one, there were 7.34 million eligible daily rows with known
outcomes. I wanted examples from across that
history, and I wanted to run the test on my Mac. So I kept all 80
predictors, cut the number of rows in two steps, and then chose between
an expanding and a rolling history.

### Spacing out the dates

Consecutive days carry much of the same information. Take the same
stock on two consecutive trading days. A rolling predictor like
one-month momentum changes as one day enters the window and one drops
out, and the two targets share 19 of their 20 forward returns. So for Small I kept one date every 30 trading days, or roughly six
weeks. For Medium and Large I kept one every 40 trading days, or
roughly eight weeks.

This is the step that saves the most rows, and at either spacing the
targets on neighbouring context dates no longer overlap. The catch is
that the context sees far fewer dates than the daily panel has, so it
holds fewer distinct market conditions. The spacing also differs
between Small and the two larger models, so comparing sizes changes
the spacing along with the network.

### Keeping the tails

The portfolios look for long and short candidates at the top and
bottom of the predicted ranking, so I wanted Kumo to see examples of
both kinds of outcome. On each selected date I sorted the stocks by
their realized target and kept the lowest and highest 30%, dropping
the middle 40%. [Coqueret and Guida](https://doi.org/10.1007/s10479-020-03539-2) used a similar filter to speed up a
boosted-tree backtest while keeping a similar return spread between their top and
bottom portfolios.

The filter assumes that the middle outcomes say little about what
separates the extremes. Their evidence is for boosted trees, though,
and here the filter has a cost that trees don’t face in the same way.
It selects on the outcome, which only the context rows have. Every new
stock-date still gets scored, including the ones that will end up in
the middle, so the context no longer looks like the rows I score. That
goes against the assumption that new rows look like the context. I
can’t tell from this test whether it changes the ordering of the
forecasts or only their level.

In the last Medium and Large fold, spacing out the dates brought the
7.34 million rows down to 183,564. Keeping the tails brought that
down to 110,167 rows across 186 dates. Both models used that same
context and one estimator each.

The paper’s defaults average 8
estimators for Medium and 16 for Large, each seeing the table under a
different transformation and column order, so this is a lighter setup
than the one behind its benchmarks. Molnar’s book gives the reason for
averaging over column orders in TabICL, which Kumo builds on: the
architecture can’t tell apart features that have the same marginal
distribution. Every predictor here is a rank on the same −1 to +1
scale, so they all share one. I haven’t tested whether a single
estimator costs more in that setting.

Memory set the spacing. Weekly sampling with the same tails would have left about
760,000 rows in Small’s last 1999–2021 fold, and I estimated about 35 GiB just to
prepare that context on a 16 GB Mac. In the last fold Medium took about 29 minutes to
prepare and score, and Large about 47 on the same inputs.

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

### Expanding or rolling

An expanding context assumes the old rows still help. A rolling one spends the row
budget on the last two to three years. I ran the expanding version for all three
sizes and the rolling one for Small only. With the recent, short context Small did
much worse: over 1999–2021 its net Sharpe was 0.39 against 1.24, most of the gap
coming from the short portfolio, and after 2021 it lost money before fees. The two
runs differ in the window and in the sampling density, so the comparison doesn’t
separate the two or say whether the larger models would behave the same way.

For prediction I score every eligible stock on the dates the portfolios need.
There are three staggered signal calendars, each with a rebalance roughly every
three weeks. Medium and Large each scored the same 1.39 million stock-dates.

## Ranking the whole cross-section

For each signal date I take the rank correlation between the model scores and the
realized targets across stocks, the **rank information coefficient** (IC). Figure 5
shows its mean and standard deviation across dates and their ratio, the ICIR.

<figure id="figure-5" class="research-figure responsive-figure">
  {% include blog-chart.html chart="rank" source="/assets/equity-model-comparison/rank-metrics.json?v=7" base="/assets/equity-model-comparison/rank-metrics" mobile="/assets/equity-model-comparison/rank-metrics_mobile" version="8" label="Bar plots for rank IC, standard deviation of IC and ICIR by model through May 2026, with selectable periods." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Rank metrics by period.</span> Each metric keeps the same scale across periods.</figcaption>
</figure>

Over the full history Medium’s mean IC was 0.053, level with LightGBM’s 0.054:
the paired interval for the gap runs from −0.0035 to 0.0010. After 2021 LightGBM
had the highest mean IC, at 0.046, with Ridge at 0.044 and Medium at 0.043.
Medium’s IC bounced around less from one date to the next than Ridge’s, though,
so its ICIR was higher, 0.42 versus 0.34. LightGBM led on that too, at 0.43.

TabPFN-4 had the highest mean IC over the full history, 0.060 against 0.054 for
LightGBM, and the paired interval for the gap, 0.003 to 0.009, excludes zero.
After 2021 it was lower, 0.041 against 0.046, with an interval that includes zero.

Both Small runs did worse. Small had a mean IC of 0.025 over that window, and Small
rolling’s was negative, at −0.010.

Large, a single run, ranked worse than Medium. Over the full period its mean
rank IC was 0.007 lower, with a paired 95% interval of −0.010 to −0.004 using
blocks of 21 trading days. Against a single Medium run with the same starting
day the gap was +0.0009, with an interval of −0.0014 to +0.0033, so most of
that difference comes from averaging rather than from the size of the network.
{: #does-the-larger-model-help}

## Return and risk by score decile

A model can rank well and still give a weak long–short spread, so I sort each
model’s scores into equal-weighted deciles on the signal date, trade at the next
close and average the returns over the three schedules. I annualize using 252
trading days and use zero cash return for Sharpe.

Figure 6 shows return, volatility and Sharpe for each decile, with the
lowest scores in decile 1 and the highest in decile 10. If the ranking
is informative, return and Sharpe should rise with the score. I use the same
decile comparison for Ridge in
[*Combining Multiple Predictors*]({% link _posts/2025-02-09-combining-predictors.md %}#figure-3).

<figure id="figure-6" class="research-figure decile-profile-figure responsive-figure">
  {% include blog-chart.html chart="profiles" source="/assets/equity-model-comparison/deciles.json?v=6" base="/assets/equity-model-comparison/scheduled-decile-profile" mobile="/assets/equity-model-comparison/scheduled-decile-profile_mobile" version="11" label="Return, volatility and Sharpe by stock score decile from 1999 through May 2026, with selectable periods and models." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 6.</span> <span class="caption-title">Return, volatility and Sharpe by score decile.</span> Deciles are equal weighted and before costs. Decile 10 holds the highest scores.</figcaption>
</figure>

Over the full history, LightGBM’s top decile earned about 18% a year
and its bottom decile was roughly flat. For Small rolling, even the
lowest-scoring stocks earned about 9% a year. That left much less
room for a long–short spread before sizing or trading fees.

## Returns after portfolio construction

The decile spread weights all names in each tail equally. Sizing
positions changes which stocks drive returns, and trading costs can
change the ordering again. So I give the optimizer the 75 highest- and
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
the simulated fills. I compute each figure per schedule and average across the
three. Two-way turnover counts all dollars bought and sold on both sides, over
fixed capital, annualized.

Table 3 shows all seven models at 75 candidates per side. For all but Large and TabPFN-4, I also tried 100 and 150 with the same forecasts,
sizing rules and fees.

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

Medium was ahead of Small throughout. In 1999–2021 its decile spread had a
Sharpe of 0.94 against 0.68, and after sizing and fees its net Sharpe was 1.81
against 1.24. Small also traded about half as much again.

Over 1999–2021 LightGBM was ahead, and the interval for its gap to
Medium excludes zero. Its net Sharpe was 2.12, against 1.81 for Medium. Resampling blocks of 21 trading days gives a 95% interval of −0.56 to −0.05 for
Medium’s net Sharpe minus LightGBM’s. Over the full history the gap was −0.24,
with an interval of −0.45 to −0.01.

After 2021 the point estimates put Medium first, but the interval
leaves the comparison with LightGBM open. Net Sharpe at 75 candidates
per side was 1.16 for Medium and 1.04 for LightGBM.
The paired 95% interval for Medium’s Sharpe minus LightGBM’s ran from
−0.34 to 0.58 using blocks of 21 trading days. That window is under
four and a half years, which is short for telling two Sharpe ratios
apart.

TabPFN-4 had the highest Sharpe before fees over the full history, 2.27 against
2.17 for LightGBM. It traded about 30% more, though, so after fees the two were
level, at 1.97 and 1.94, with an interval of −0.19 to 0.24 for the gap. Against
Medium the interval for its lead, 0.10 to 0.45, excludes zero. After 2021 its net
Sharpe was 0.82, behind LightGBM and Medium, and those intervals include zero.

Medium’s higher net P&L in that window came from the long side. I annualize the
differences in average daily P&L so the long, short and fee pieces add
up. Compared with LightGBM, Medium
gained 3.5 percentage points on the long side, gave up 1.7 points on
the short side and paid 0.3 points more in fees.

Large fell behind Medium in every period, and the intervals for the net Sharpe
gap exclude zero: −0.65 to −0.15 over the full history and −1.39 to −0.12 after
2021. After 2021 Large gave up about 2.6 percentage points of annualized P&L on
the long side and 2.7 on the short side, and paid another 1.1 in fees. Large is a
single run and Medium the mean of three, though, and the rank comparison above
suggests the averaging accounts for most of the gap. I can’t say how much is the
network.

I’d expected Large to help, since the paper’s benchmarks mostly improve with size.

The order of Medium and LightGBM after 2021 also depends on how many
names the optimizer gets. At 100 candidates per side LightGBM was slightly
ahead, with after-fee Sharpes of 1.14 against 1.10 for Medium, and at 150 it was
1.24 against 1.19. Both models traded more as I gave the
optimizer more names, and the paired intervals for the later Sharpe
gap include zero at all three widths, so I wouldn’t call a winner.

The full-history ordering was steadier. LightGBM led on net Sharpe at
every width, and Medium stayed ahead of Ridge at each width in both
the full history and the later window.

## How the P&L built up

Figure 7 shows when those gaps opened and how deep the drawdowns
were. The curves add up daily net P&L as a share of fixed capital,
while Table 3 gives compounded returns.

<figure id="figure-7" class="research-figure portfolio-path-figure responsive-figure">
  {% include blog-chart.html chart="pnl" source="/assets/equity-model-comparison/net-pnl.json?v=9" base="/assets/equity-model-comparison/net-pnl" mobile="/assets/equity-model-comparison/net-pnl_mobile" version="8" label="Cumulative net P&L and drawdown through May 2026, rescaled to 7% annualized volatility by default." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 7.</span> <span class="caption-title">Cumulative P&amp;L and drawdown after fees.</span> These portfolios use 75 new candidates per side. I average daily P&amp;L across the three schedules and add it up. Both panels show percentages of fixed capital. The chart opens with each path rescaled to 7% annualized volatility in the selected window; clear the checkbox for the original paths. Kumo Small rolling is under <strong>Explore</strong>.</figcaption>
</figure>

TabPFN-4 and LightGBM finished with the highest cumulative P&L over the full
history. At matched volatility, Medium finished well ahead of Ridge, but its
worst drawdown was deeper, 18.5% of capital against 15.1%, and came in April and
May 1999. In 2022–May 2026 Medium finished ahead of LightGBM in both views.

## How similarly the models trade

Two portfolios can finish close together even if their models
rank stocks differently. The left side of Table 4 shows how
closely the rankings agree, averaging rank correlations across
signal dates. The right side shows how closely the portfolios
move together, averaging daily net return correlations across
the three schedules.

<div role="group" aria-labelledby="table-4">
  <p id="table-4" class="table-caption"><span class="caption-number">Table 4.</span> <span class="caption-title">Correlations between models, 1999–May 2026.</span></p>
  {% include equity-correlation-matrices.html %}
</div>

Medium is closer to LightGBM than to Ridge on both the stock
rankings and the daily portfolio returns. That fits with Medium picking
up some of the nonlinear structure the trees find, although a
correlation between rankings can’t show which structure it is.
Medium and TabPFN-4, both means of three runs, sit closest to LightGBM: 0.81 and
0.78 on rankings, 0.77 and 0.76 on net returns. They are also close to each
other, at 0.82 and 0.81.

## More rows and more trading with TabPFN-4
{: #tabpfn-4 }

The hosted model could take far more of the history than my Mac. One run that kept
every seventh trading day and all the stocks, about 1.05 million rows in the last
fold, had a mean rank IC of 0.051 and a net Sharpe of 1.88. It is a single run
next to a mean of three, and it changes both the dates and the tails filter, so it
doesn’t show that more rows help.

The foundation models trade more. The TabPFN-4, Medium and Large portfolios turned
over 28 to 36 times a year, against about 24.5 for LightGBM at the same turnover
penalty. Their scores move faster: from one rebalance to the next, about three
weeks later, the rank correlation of the scores is about 0.58 for TabPFN-4, 0.63
for Medium and 0.57 for Large, against 0.66 for LightGBM. Averaging slowed Medium
down, from 0.59 for a single run and from 31 to 28 times a year in turnover, but
it didn’t slow TabPFN-4, so fees take more of TabPFN-4’s edge: its Sharpe lead
over LightGBM is 0.10 before fees and 0.04 after. I didn’t adjust anything to
reduce the turnover.

### Could the models have seen this data?

The worry with any pretrained model is that it already knows the answer.
My own side of it is simple: at each refit the context only holds labels that had
finished before the first date I score, and the rows carry no tickers or dates.

The network’s side is harder. Kumo’s authors say they pretrained
on artificial tables only. For TabPFN-4 I found no description of the
training data in the [technical preview](https://priorlabs.ai/technical-reports/tabpfn-4-preview).
Prior Labs’ [security page](https://docs.priorlabs.ai/api/security.md) says in general terms that its models train only on synthetic data, without naming
TabPFN-4, and I can’t check it. An earlier release, [TabPFN-2.5](https://arxiv.org/abs/2511.08667), did include a separate variant fine-tuned on real tables. I haven’t seen anything that suggests stock
data was used, but I don’t know what TabPFN-4 was trained on, so I can’t rule
it out.

Both models were also built after my test period ended, and their authors tested on
public benchmarks along the way: Kumo’s validated on subsets of TabArena,
BeyondArena and TALENT. What would settle it is scoring new dates as they arrive.

## How far the results go

This is still a small experiment. For Kumo I ran one spacing and one tails rule per
size. The only context without the tails filter is the TabPFN-4 run with more rows, which
also changes the spacing. Small and Large are single runs, and Medium and TabPFN-4
showed how much one run can depend on the days it samples, so their places could
change with a different sample of the history.
The Ridge portfolios also use a lower turnover penalty than the others, so any gap to
Ridge mixes the forecasts with a trading setting.

The papers don’t fill that gap, because none of them tests a weak,
drifting target like this one. Molnar makes the same point about the
benchmarks: they are mostly high-signal tables with independent rows,
and rankings on messier data can differ. Why Medium holds up is open. One possibility, untested, is that ranking the predictors and the target onto a −1 to +1
scale gives the network a clean, bounded table that looks more like
the simulator’s than raw stock data would.

## What I took away

I’m impressed by how far this got, and most of all by TabPFN-4 once I averaged the
predictions of its three runs. A network trained on synthetic tables ranked stocks better than LightGBM over the full history and was level with it after
fees, at 1.97 against 1.94, and I
probably haven’t got the most out of it yet. Kumo learned its weights on synthetic
tables too, and I gave it only a sliver of the history. Averaged over three runs,
Medium ranked stocks about as well as LightGBM over the full history and its net
Sharpe was higher than Ridge’s in both periods, although after fees it stayed
behind LightGBM over the full history, at 1.70 against 1.94, and it traded more.

Among the other models, LightGBM led on net Sharpe over the full backtest at every
width. I ran TabPFN-4 at 75 candidates only. After 2021 the order depends on how many names I give the
optimizer, and the intervals there include zero too.

I don’t consider this finished, and plenty is still unclear to me, but I find it
very exciting. It’s important to stay skeptical: these are backtests on a history I’ve
used before, with a hosted model whose training data I can’t see. My goal is to
understand these models better, because they might be the future of this kind of
modelling. Next I want to run Small and Large the same way, as the mean of three
runs, since averaging moved Medium this much. After that I’d use the rest of
the predicted distribution, since the mean is all I rank on, and look for a way to
slow the turnover. I’d also like to know what TabPFN-4 was trained on, and whether
more rows help once the runs are averaged. I’ll probably update this
article or write another one.

## References

- Molnar, [*Tabular Foundation Models*](https://tabularfoundationmodels.com/).
- Müller et al. (2022), [*Transformers Can Do Bayesian Inference*](https://arxiv.org/abs/2112.10510).
- Qu et al. (2026), [*NVIDIA Kumo Tabular*](https://arxiv.org/abs/2611.23001v1).

[^new-benchmarks]: See the comparisons with tuned tree models in the [TabPFN-2.5 report](https://arxiv.org/abs/2511.08667) and the [TabICLv2 paper](https://proceedings.mlr.press/v306/qu26a.html).
