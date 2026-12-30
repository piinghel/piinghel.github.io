---
layout: post
interactive_charts: true
title: "Can Tabular Foundation Models Rank Stocks?"
description: "My Mac has 16 GB of memory. Before I could try Kumo on stocks, I had to decide which rows to leave out."
date: 2026-11-21
last_modified_at: 2026-12-30
categories: ["Signals"]
article_label: Signals · Tabular models
permalink: /quants/equity-model-comparison.html
---

TabPFN and TabICL caught my attention when they started beating tuned tree
ensembles on some tabular benchmarks.[^new-benchmarks] Once these models could handle larger tables, I could try one on stocks. I was skeptical that a model pretrained
on synthetic tables could rank stocks at all.

With [Ridge as a linear
benchmark]({% link _posts/2025-02-09-combining-predictors.md %}), I wanted to see
how much the choice of model mattered when the predictors stayed the same.
I compare two tabular foundation models, NVIDIA’s Kumo Tabular and Prior Labs’
TabPFN-4, with Ridge and LightGBM, first on their stock rankings and then on what
those rankings earn after trading costs.

There’s a wrinkle in calling this a walk-forward test. I can check which
stock returns I gave each model when I asked it to rank stocks in January
1999. Both networks were trained years later, and I know much less
about what went into their weights.

## Tabular foundation models

### Where the learning happens

To score a stock tomorrow with Ridge, I only need its predictors and
the coefficients I estimated. I could put the whole training set aside.
With LightGBM I’d keep the trees. In both cases I start from
scratch at the next refit.

With a tabular foundation model (TFM) such as TabPFN, I still need the old
rows when I make the prediction. Each row describes one stock on one
trading day (a stock-date). I give the network those rows with their
outcomes, then the new rows I want it to score.

The network has already been trained. It uses the examples I give it to
make predictions in a single forward pass, leaving its weights unchanged.
Figure 1 shows what I need to keep around to score one more stock.

<figure id="figure-1" class="research-figure responsive-figure">
  {% include model-workflows-diagram.html %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 1.</span> <span class="caption-title">Which rows do I still need?</span> The last cell in each row is the outcome. The question mark is the one I’m trying to predict.</figcaption>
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
  <figcaption class="figure-caption"><span class="caption-number">Figure 2.</span> <span class="caption-title">One new row compared with three past rows.</span> Thicker lines mean more weight. I made up the values using the same −1 to +1 scale as in the stock test.</figcaption>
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

The signal in the stock returns is weak. On each signal date I measure
how closely the ranking by score matches the ranking by outcome across
stocks. That rank correlation, the information coefficient (IC), averages
about 0.05 over the full period. With a signal that weak I’d expect the
prior to do much of the work. I can’t tell from the paper whether the
target would have passed the filter.

The relationships also change over time, and I don’t give the network
the dates. If two rows look alike, it has no way of knowing that one
comes from 1999 and the other from 2021. And a thousand stocks on the
same day have all lived through the same market move.

Then there’s the size of the table. At the last refit Ridge and LightGBM
could use all 7.34 million eligible rows. I could fit about 110,000 into
Kumo’s context, roughly 1.5% of the history. Even that was longer than
any table it had seen in pretraining. Going in, I didn’t expect much.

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

I wanted to keep all 80 predictors so I could compare Kumo with Ridge
and LightGBM. I also wanted examples from the whole history. That
left me with a slightly odd question. If I can only show Kumo a few
days a year, which days do I pick?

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

Suppose I’d started 13 trading days later. I’d still have a perfectly
reasonable sample of the history. Would I still get much the same ranking?

For TabPFN-4 the two rankings had an average correlation of just 0.56
over the three folds I checked first. Even the order of the rows
mattered. In the last fold, shuffling the same rows gave a score
correlation of 0.95. I shuffled the rows separately for each run, so
some of the variation across starts could come from their order.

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

The three samples of dates are disjoint, but the returns overlap.
Starts 13 trading days apart share seven days of a 20-day outcome.
So the average covers more of the history than one run, and I still
have only one market history to test it on.

The three Medium runs agree less with each other than their average agrees with
LightGBM. Their individual rank correlations with LightGBM ranged from 0.65 to
0.71, rising to 0.81 for the average. I saw the same pattern for TabPFN-4
and Small.[^averaging]

[^averaging]: The individual TabPFN-4 runs had rank correlations of 0.62 to 0.70 with LightGBM, against 0.78 for their average. For Small the range was 0.52 to 0.64, against 0.68 for the average.

Over the full history each model’s average ranked stocks better than
any of its single runs.
TabPFN-4’s mean rank IC rose from 0.053 for the best single run to 0.060.

I don’t know whether three runs are enough. After 2021 TabPFN-4’s
individual ICs ranged from 0.024 to 0.043. Its three-run average
had an IC of 0.041.

The Kumo paper averages predictions in a different way. Its defaults use 8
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
minus Medium ran from −0.0014 to 0.0032, so the effect of model size
is still open.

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
2.17 for LightGBM. It traded about 30% more, though, so the gap narrowed after fees.
Net Sharpe was 1.97 against 1.94, with an interval of −0.19 to 0.24 for the difference.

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

Take a stock ten trading days before a refit. I know its predictors,
but half of its 20-day return still lies ahead. Even deciding whether
it belongs in one of the tails would use future information. So I
require the entire return window to end before the first date I score,
then apply the tails filter. I leave tickers and dates out of the model
inputs.

That check covers the examples I supplied. It tells me very little
about the weights I started with. [NVIDIA’s model card](https://build.nvidia.com/nvidia/kumo-tabular/modelcard)
describes synthetic training data, and the [Kumo paper](https://arxiv.org/html/2611.23001v1)
explains how the tables were generated. The authors also used parts of
three real-world benchmarks to validate design choices. I can rerun the
same Kumo weights, but I can’t reconstruct every choice that went into
them.

For TabPFN-4 I have less to go on. [Prior Labs](https://docs.priorlabs.ai/api/security.md)
says it trains its models exclusively on synthetic data. I couldn’t find
a description of the training data or any subsequent fine-tuning for the
hosted model in the [TabPFN-4 technical preview](https://priorlabs.ai/technical-reports/tabpfn-4-preview).
I have no evidence that either model saw these stock returns. I also can’t
independently rule out information leakage from pretraining.

There’s a separate concern with the hosted model. I sent it stocks from
several dates together, without their outcomes. Could the predictors
from a later date affect an earlier score? On the first date of the
last fold, scoring that day alone changed the scores slightly. Adding
random rows in place of the other dates reproduced the scores from the
full batch. That points to a batch-size effect, though I’ve only checked
one date.

## How far the results go

I chose the spacing, the tails rule and the averaging on this same
history. The intervals hold those choices fixed. They also hold the
sampled dates fixed, so they don’t tell me how much the result would
move if I started on three other days. The one TabPFN-4 run that kept
the middle of the distribution also changed the spacing. I still
don’t know what dropping those stocks cost me.

None of the papers tests a weak, drifting target like this one. Molnar makes the
same point about the benchmarks: they are mostly high-signal tables with
independent rows, and rankings on messier data can differ.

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

I’d try the whole table, but I’d keep the average of three smaller
samples as the benchmark. First I’d run Large on the two starting days
it’s missing. Then I could compare Large, Medium and TabPFN-4 on each
sample and on the average of all three. I’d also want to see how much
the portfolios change when I give the optimizer 75, 100 or 150
candidates per side.

I’m more skeptical about what I can expect from TabPFN-4 going
forward. Its lead over LightGBM on rank IC reversed after 2021, and
the extra trading left little between them on net Sharpe over the full
history. Both networks came out after the backtest ended. The test
I’d put most weight on is to fix the sampling and portfolio rules now,
save each forecast before the returns are known and keep track of
which model version made it. That would give me a period I know the
models couldn’t have seen when they made those forecasts.

## References

- Molnar, [*Tabular Foundation Models*](https://tabularfoundationmodels.com/).
- Müller et al. (2022), [*Transformers Can Do Bayesian Inference*](https://arxiv.org/abs/2112.10510).
- Qu et al. (2026), [*NVIDIA Kumo Tabular*](https://arxiv.org/abs/2611.23001v1).

[^new-benchmarks]: See the comparisons with tuned tree models in the [TabPFN-2.5 report](https://arxiv.org/abs/2511.08667) and the [TabICLv2 paper](https://proceedings.mlr.press/v306/qu26a.html).
