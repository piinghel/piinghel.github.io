---
layout: post
interactive_charts: true
title: "Can Tabular Foundation Models Rank Stocks?"
description: "How tabular foundation models learn from examples, and how one compares with Ridge and LightGBM for stock ranking."
date: 2026-11-21
last_modified_at: 2026-12-01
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
ones I test are NVIDIA’s Kumo Tabular and, towards the end, Prior Labs’ TabPFN-4.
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
differently. It’s a neural network that was trained once, before it saw
any of my data, on millions of synthetic tables. Nothing is trained on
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
moving “up one level of abstraction,” because each training example is a
whole prediction task. [Müller et al.](https://arxiv.org/abs/2112.10510) show that the training loss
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

Kumo comes in three sizes, and I test all of them. The regressors have
about 28 million parameters in Small, 62 million in Medium and 216
million in Large. Large doubles the width of the last-stage transformer
relative to Medium, and the wider model needs more memory to represent
each row. In the
paper’s benchmarks accuracy mostly improves with size, and the gain of
Large over Medium is most pronounced on tables between 1,000 and
100,000 rows.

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

The simulator then makes the table messier, the way real tables are.
Columns are read out with noise, and a signal fraction sets the balance
between the two. Some columns are rounded to counts or coarsened to a
few levels. In 30% of tables, blocks of features are made to correlate,
and about a quarter of tables get missing values. The tables have 2 to
100 features and at most 60,000 rows.

Last comes a filter. A small ensemble of shallow trees is fitted to
each table, and the table is redrawn if the trees can’t reliably beat
predicting the mean. On tables of 1,024 rows that rejects 27–37% of the
draws. Tables the trees predict almost perfectly are mostly dropped as
well.

“Random” here means the rule is drawn at random. Every table still
has a relationship in it. The causal graph is only how a table gets
generated. The network is never shown the graph and isn’t asked to
recover it, so I wouldn’t read its predictions as causal.

The authors describe the pretraining tables as independent rows and
say pretraining doesn’t cover grouped or temporal dependence, or
contexts longer than those 60,000 rows.

### Why stock ranking is a hard case on paper

The stock panel doesn’t fit those assumptions well.

The signal is weak. The mean rank IC, the cross-sectional rank correlation
between score and outcome, is around 0.04 in this test, which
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

So going in, I didn’t think this could work. Stock data is very noisy
and the problem is niche, while the model learned everything it knows
from synthetic tables. To me it’s also a bit of a black box: it isn’t
clear which relationships it picked up there, or whether any of them
fit stock ranking. The results surprised me. I’m still skeptical,
though, because in the end it all depends on the assumptions built
into those synthetic tables, and that’s why this much of the article
goes to them.

## The stock-ranking test

The daily panel has 7.82 million rows from January 1995 through
May 2026. Each row is one stock on one trading day. Ridge,
LightGBM and Kumo all use the same 80 predictor columns, including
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
I refresh Kumo’s context when I refit LightGBM. Rolling Small, a second
run of the smallest model, uses the same walk-forward setup with a rolling
context instead. The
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
out, and the two targets share 19 of their 20 forward returns. So for
expanding Small I kept one date every 30 trading days, or roughly six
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
the middle 40%. Coqueret and Guida used a similar filter to speed up a
boosted-tree backtest while keeping a similar return spread between
their top and bottom portfolios. [*Training Trees on Tails with
Applications to Portfolio Choice*](https://doi.org/10.1007/s10479-020-03539-2)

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

Memory set the spacing. The six-week sample kept about 127,000 rows in
Small’s last 1999–2021 fold, which fit on my Mac. Weekly sampling with
the same tails would have left about 760,000 rows in that fold, and I
estimated about 35 GiB just to prepare that context. That was asking
quite a bit of a 16 GB Mac.

Everything ran on the CPU of that machine, a 2023 MacBook Pro with a
10-core M2 Pro. In the last fold, Medium took about 29 minutes to
prepare the context and score the stock-dates, and Large about 47 on the same inputs.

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

An expanding context assumes the old rows still help, and keeps
examples from the whole history. A
rolling context assumes that recent relationships matter more than
coverage, and spends the row budget on the last two to three years. I
ran the expanding version for all three sizes and the rolling one for
Small only.

These cuts apply to the history with known outcomes. For prediction
I score every eligible stock on the dates needed by the portfolios.
There are three staggered signal calendars, each with a rebalance
roughly every three weeks. Medium and Large each scored the same
1.39 million stock-dates across the backtest.

## Ranking the whole cross-section

For each signal date $t$, I rank the model scores and the realized
targets across the stocks that have both. With $S_{it}$ stock $i$’s
rank by score and $R_{it}$ its rank by realized target, the **rank
information coefficient** is the correlation between the two rankings.

$$
\mathrm{IC}_t =
\frac{\sum_i (S_{it}-\bar S_t)(R_{it}-\bar R_t)}
     {\sqrt{\sum_i (S_{it}-\bar S_t)^2}\,\sqrt{\sum_i (R_{it}-\bar R_t)^2}}
$$

The sums and mean ranks $\bar S_t$ and $\bar R_t$ are across stocks
on that date. Figure 5 shows the mean and sample standard deviation of
these ICs across signal dates, along with their ratio, the ICIR,
$\operatorname{mean}_t(\mathrm{IC}_t)/\operatorname{sd}_t(\mathrm{IC}_t)$.

<figure id="figure-5" class="research-figure responsive-figure">
  {% include blog-chart.html chart="rank" source="/assets/equity-model-comparison/rank-metrics.json?v=6" base="/assets/equity-model-comparison/rank-metrics" mobile="/assets/equity-model-comparison/rank-metrics_mobile" version="7" label="Bar plots for rank IC, standard deviation of IC and ICIR by model through May 2026, with selectable periods." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 5.</span> <span class="caption-title">Rank metrics by period.</span> Each metric keeps the same scale across periods.</figcaption>
</figure>

After 2021 LightGBM had the highest mean IC, at 0.046, with Ridge at
0.044 and Medium at 0.040. Medium’s IC bounced around less from one date
to the next than Ridge’s, though, so its ICIR was higher, 0.38 versus 0.34.
LightGBM led on that too.

The two Small runs did worse. Six-week Small (the expanding run) had a mean
IC of 0.025 over that window, and Rolling Small’s was negative, at −0.010.

The interval leaves open whether the larger network ranks better.
Large’s mean rank IC was higher than Medium’s in 1999–2021 and lower
in 2022–May 2026. Over the full period the increase was 0.0009, with a
paired 95% interval of −0.0014 to +0.0032 using blocks of 21 trading
days.
{: #does-the-larger-model-help}

## Return and risk by score decile

A model can rank much of the cross-section well and still give a weak
long–short spread. To see how the stocks at either end of the ranking
perform, I sort each model’s scores into deciles on the signal date
and trade at the next close.
If a decile has $n$ stocks with a return that day, its daily
return is $\sum_i r_i / n$. I average these returns across
the three schedules on days when all three are available. The spread
is the top decile’s daily return minus the bottom decile’s. I compound
returns, annualize using 252 trading days and use zero cash return for Sharpe.

Figure 6 shows return, volatility and Sharpe for each decile, with the
lowest scores in decile 1 and the highest in decile 10. If the ranking
is informative, return and Sharpe should rise with the score. I use the same
decile comparison for Ridge in
[*Combining Multiple Predictors*]({% link _posts/2025-02-09-combining-predictors.md %}#figure-3).

<figure id="figure-6" class="research-figure decile-profile-figure responsive-figure">
  {% include blog-chart.html chart="profiles" source="/assets/equity-model-comparison/deciles.json?v=5" base="/assets/equity-model-comparison/scheduled-decile-profile" mobile="/assets/equity-model-comparison/scheduled-decile-profile_mobile" version="10" label="Return, volatility and Sharpe by stock score decile from 1999 through May 2026, with selectable periods and models." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 6.</span> <span class="caption-title">Return, volatility and Sharpe by score decile.</span> Deciles are equal weighted and before costs. Decile 10 holds the highest scores.</figcaption>
</figure>

Over the full history, LightGBM’s top decile earned about 18% a year
and its bottom decile was roughly flat. For Rolling Small, even the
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
    <tr><th scope="row">Turnover penalty</th><td>2.5 basis points for Ridge, 5 for LightGBM and Kumo</td></tr>
    <tr><th scope="row">Execution fees</th><td>7.5 basis points on long trades and 10 on shorts through 2010, then 5 and 7.5</td></tr>
  </tbody>
</table>
</div>

The turnover penalty sits in the optimizer’s objective and affects how
much it trades, while the fees are charged on the simulated fills. I
use the same holdings for the before- and after-fee figures. I compute
return, volatility, Sharpe and turnover for each schedule, then average
across the three. Two-way turnover adds all dollars bought and sold
across both sides, divides by fixed capital, and annualizes the average
over trading days.

Table 3 shows all six runs at 75 candidates per side. For the
original five, I also tried 100 and 150 with the same forecasts,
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

Sizing and fees changed the order of Small and Medium. In the
1999–2021 decile spread, six-week Small had the higher Sharpe. Once I
sized the portfolios with 75 new candidates per side, Medium was
slightly higher before fees. Small also traded about a third more, so
after fees the gap widened to a net Sharpe of 1.44 for Medium against
1.24 for Small.

Over 1999–2021 LightGBM was ahead, and the interval for its gap to
Medium excludes zero. Its net Sharpe was 2.12, against 1.44 for Medium. Medium also ran at lower
volatility than Ridge.
Resampling the same blocks of 21 trading days for Medium and LightGBM
gives a 95% interval of −0.99 to −0.40 for Medium’s net Sharpe minus
LightGBM’s.

After 2021 the point estimates put Medium first, but the interval
leaves the comparison with LightGBM open. Net Sharpe at 75 candidates
per side was 1.20 for Medium and 1.04 for LightGBM.
The paired 95% interval for Medium’s Sharpe minus LightGBM’s ran from
−0.38 to 0.71 using blocks of 21 trading days. That window is under
four and a half years, which is short for telling two Sharpe ratios
apart.

Medium’s higher net P&L in that window came from the long side. I annualize the
differences in average daily P&L so the long, short and fee pieces add
up. Compared with LightGBM, Medium
gained 5.5 percentage points on the long side, gave up 3.2 points on
the short side and paid 0.6 points more in fees.

Large fell behind Medium after 2021, and here the interval excludes
zero. The paired 95% interval for the
net Sharpe gap was −1.44 to −0.15 with 42-session blocks. Large was
behind in both equal-weight tails: its top decile earned less and its
bottom decile earned more.

In the sized portfolios most of that gap was on the long side. Large gave up about 4.6 percentage points of annualized P&L there and 1.2 on
the short side, and paid another 0.9 in fees. Both models saw the same
context, so the difference comes from the networks. I don’t know why
the larger one did worse here.

I’d expected Large to help: Medium had done better than Small, and the
paper’s benchmarks mostly improve with size.

The order of Medium and LightGBM after 2021 also depends on how many
names the optimizer gets. At 100 candidates per side they were closer,
with after-fee Sharpes of 1.18 and 1.14. At 150, LightGBM moved ahead,
at 1.24 versus 1.12 for Medium. Both models traded more as I gave the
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
  {% include blog-chart.html chart="pnl" source="/assets/equity-model-comparison/net-pnl.json?v=8" base="/assets/equity-model-comparison/net-pnl" mobile="/assets/equity-model-comparison/net-pnl_mobile" version="7" label="Cumulative net P&L and drawdown through May 2026, rescaled to 7% annualized volatility by default." %}
  <figcaption class="figure-caption"><span class="caption-number">Figure 7.</span> <span class="caption-title">Cumulative P&amp;L and drawdown after fees.</span> These portfolios use 75 new candidates per side. I average daily P&amp;L across the three schedules and add it up. Both panels show percentages of fixed capital. The chart opens with each path rescaled to 7% annualized volatility in the selected window; clear the checkbox for the original paths. Rolling Small is under <strong>Explore</strong>.</figcaption>
</figure>

LightGBM finished with the highest cumulative P&L over the full
history. At matched volatility, Medium finished ahead of Ridge
and its worst drawdown was smaller, and the gap between them
narrowed at their original volatilities. In 2022–May 2026 Medium
finished ahead of LightGBM in both views.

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

## TabPFN-4 on the same test
{: #tabpfn-4 }

Kumo’s context was limited by the memory on my Mac, so most of the history
stayed out. [TabPFN-4](https://priorlabs.ai/blog-posts/tabpfn-4) from Prior Labs runs on their servers and takes up to
10 million rows, so I could try a second network and, separately, more
rows. It’s only available through an API, and I can’t pin the weights, so a
later run could give different numbers.

I kept the predictors, the target, the refit dates and the scored
stock-dates, with one estimator and the mean of the predicted distribution.
The first run has exactly the context Medium and Large saw. The second keeps
every seventh trading day and all the stocks, without the tails filter, which
in the last fold comes to 1.05 million rows against 110,167. My API budget
set that spacing. The two runs differ in the dates and in the filter, so a gap between them
could come from either.

Table 5 has the portfolios at 75 candidates per side. LightGBM, Ridge and
the two Kumo models are the same runs as in Table 3.

<div class="research-table-scroll" tabindex="0" role="region" aria-label="TabPFN-4 portfolios after fees against the saved models">
<table id="table-5" class="research-table comparison-table">
  <caption><span class="caption-number">Table 5.</span> <span class="caption-title">TabPFN-4 after fees.</span> 75 candidates per side, averaged over the three schedules. Net Sharpe is also shown for 2022–May 2026.</caption>
  <thead>
    <tr><th scope="col">Model</th><th scope="col">Net return</th><th scope="col">Vol.</th><th scope="col">Net Sharpe</th><th scope="col">Net Sharpe, 2022–May 2026</th><th scope="col">Turnover</th></tr>
  </thead>
  <tbody>
    <tr><th scope="row">LightGBM</th><td>15.5%</td><td>7.6%</td><td>1.94</td><td>1.04</td><td>24.5×</td></tr>
    <tr><th scope="row">TabPFN-4, larger context</th><td>14.7%</td><td>7.4%</td><td>1.88</td><td>0.73</td><td>32.9×</td></tr>
    <tr><th scope="row">TabPFN-4, Kumo’s context</th><td>12.6%</td><td>7.4%</td><td>1.64</td><td>0.92</td><td>33.1×</td></tr>
    <tr><th scope="row">Kumo Medium</th><td>10.8%</td><td>7.6%</td><td>1.39</td><td>1.20</td><td>31.4×</td></tr>
    <tr><th scope="row">Kumo Large</th><td>9.6%</td><td>7.3%</td><td>1.29</td><td>0.42</td><td>35.5×</td></tr>
    <tr><th scope="row">Ridge</th><td>10.2%</td><td>8.9%</td><td>1.14</td><td>0.79</td><td>24.5×</td></tr>
  </tbody>
</table>
</div>

Over the full history the larger context came close to LightGBM, and the
paired 95% interval for the gap, −0.34 to 0.21, leaves that comparison open.
It was ahead of Medium, with an interval of 0.15 to 0.82 for the gap.

The foundation models trade more. The two TabPFN-4 books and both Kumo books turned
over 31 to 36 times a year, against about 24.5 for LightGBM and Ridge, and fees
cost them about 2.7 points of return a year, against 2.0. Their scores move
faster: the rank correlation between one rebalance and the next, about three
weeks later, is 0.55 to 0.59 for these models, 0.66 for LightGBM and 0.69 for Ridge.

Before fees the larger TabPFN-4 run has a Sharpe of 2.20 against 2.17 for
LightGBM, so its small gap to LightGBM opens after trading costs. I didn’t
adjust anything to slow the turnover down.

The larger context had the higher net Sharpe and the lower rank IC, at
0.0508 against 0.0532 with Kumo’s rows. The intervals for both gaps include
zero (−0.06 to 0.55 for the Sharpe), so I don’t have good evidence
that more rows help, and I don’t know why the two measures disagree.

After 2021 both runs trail Medium and LightGBM in net Sharpe, and every
interval includes zero, so those years don’t separate them.

The order of the context rows matters as well. I ran one fold
again with the same rows shuffled differently, and its mean rank IC
went from 0.042 to 0.038. With one estimator, a single run
carries some of that luck, so I wouldn’t read much into small gaps. I
haven’t run the same check on Kumo.

The two TabPFN-4 runs correlate 0.59 in daily net returns, less than the
0.76 between the run on Kumo’s rows and Medium. The larger run correlates
0.68 with LightGBM. So in this test the context changed the portfolio at
least as much as swapping one network for another, though the two runs also
differ in the filter.

### Could the models have seen this data?

The worry with any pretrained model is that it already knows the answer.
My own side of it is simple: at each refit the context only holds labels that had
finished before the first date I score, and the rows carry no tickers or dates.

The network’s side is harder. Kumo’s authors say they pretrained
on artificial tables only. For TabPFN-4 I found no description of the
training data in the [technical preview](https://priorlabs.ai/technical-reports/tabpfn-4-preview).
Prior Labs’ [security page](https://docs.priorlabs.ai/api/security.md) says its models train only on synthetic
data, which I can’t check. An earlier release, [TabPFN-2.5](https://arxiv.org/abs/2511.08667), did include
a version fine-tuned on real tables. I haven’t seen anything that suggests stock
data was used, but I don’t know what TabPFN-4 was trained on, so I can’t rule
it out.

Both models also came out after my test period ended, so their builders
could have known this history. Public benchmarks can shape a
model too: Kumo’s authors say they validated on subsets of some of them
during development. What would settle it is scoring new dates as they arrive.

## A shorter context with Rolling Small

With a short, recent context Small did much worse than with the
spaced-out full history. For expanding Small, spacing out the dates
made room for examples from the whole sample. With Rolling Small, I
sampled recent dates weekly, starting with a two-year window and
growing it to three years.

Over 1999–2021, Rolling Small ranked stocks worse than expanding Small
and had a net Sharpe of 0.39 versus 1.24. The short book accounted for
most of the gap in average net P&L. From 2022 to May 2026, it lost
money before fees at all three candidate widths.

Sliding the context toward recent rows is what Molnar’s book suggests
when the data drift. In this test the rolling context did worse.
The two runs differ in both the window and the sampling density, and I
only ran them for Small, so the comparison doesn’t separate the two or say
whether the larger models would behave the same way.

## How far the results go

This is still a small experiment. I built the context one way. I ran one
spacing and one tails rule for each model size, and I didn’t try other
spacings or a context without the tails filter. So the test doesn’t separate those choices, or show whether Medium would
keep its place with a different sample of the history. The Ridge portfolios also use a lower turnover penalty than
the other two, so the gap between Medium and Ridge mixes the forecasts
with a trading setting.

The papers don’t fill that gap, because none of them tests a weak,
drifting target like this one. Molnar makes the same point about the
benchmarks: they are mostly high-signal tables with independent rows,
and rankings on messier data can differ. Why Medium holds up is open. One possibility, untested, is that ranking the predictors and the target onto a −1 to +1
scale gives the network a clean, bounded table that looks more like
the simulator’s than raw stock data would.

## What I took away

I’m impressed by how far this got. Kumo learned its weights on synthetic
tables, and I gave it only a sliver of the history. Medium’s net Sharpe was
still higher than Ridge’s in both periods, although its mean rank IC after 2021
was slightly lower and it traded more. It also takes a lot of computing power.

The larger model didn’t do better in recent years. From 2022 to May 2026
Large’s net Sharpe was 0.42 against 1.20 for Medium, and it was also behind
in 2017–2021. Both saw the same context, so this says little about what a
larger model would do with more of the history.

LightGBM is still the model to beat. It led on net Sharpe over the full
backtest at every width. TabPFN-4 with the larger context came close at 75
candidates, and the interval includes zero. After 2021 the ordering of Medium and LightGBM
depends on how many names I give the optimizer, and the interval includes
zero at each of the three widths, so those years don’t settle which of the
two is better.

I don’t consider this finished, and plenty is still unclear to me, but I find it very exciting. I want to
understand why the larger context had the higher Sharpe but the lower rank
IC, whether averaging several runs steadies the scores, and what the
rest of the predicted distribution is worth beyond its mean. I also want to
know how much the models’ development touched this period. This is
ongoing research, and I’ll probably update this article or write another one.

## References

- Molnar, [*Tabular Foundation Models*](https://tabularfoundationmodels.com/).
- Müller et al. (2022), [*Transformers Can Do Bayesian Inference*](https://arxiv.org/abs/2112.10510).
- Qu et al. (2026), [*NVIDIA Kumo Tabular*](https://arxiv.org/abs/2611.23001v1).

[^new-benchmarks]: See the comparisons with tuned tree models in the [TabPFN-2.5 report](https://arxiv.org/abs/2511.08667) and the [TabICLv2 paper](https://proceedings.mlr.press/v306/qu26a.html).
