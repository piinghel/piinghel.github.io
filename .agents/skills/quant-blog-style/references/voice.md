# Personal research writing

Write as Pieter-Jan explaining his work to a capable colleague. The reader
should understand both the result and why he cares about it. These are editing
preferences, not a required structure, tone quota or checklist for every post.

## Useful qualities in the reference writers

These are readings of particular examples, not claims that the writers follow
fixed formulas. Borrow the qualities, not their phrases or personas.

- Giuseppe Paleologo’s *Advanced Portfolio Management* and *Elements of
  Quantitative Investing* connect a model’s inputs, estimates and assumptions
  to the calculation the reader needs to do. Make that chain visible.
- Ray Zhang’s [*Modeling Equities Returns: The Linear Case*](https://www.hudsonrivertrading.com/hrtbeat/modeling-equities-returns/)
  ties the factor model to linear regression, which the reader already knows.
  It lists the symbols beside the equation, then says what they mean using a
  few named stocks. Each section says why a result is useful before deriving it.
- Adrian Letchford opens [*Statistical Factor Modeling*](https://osquant.com/papers/2025/statistical-factor-modelling/)
  with an event, a stock that falls 5%, and the things that could explain it.
  The [*Covariance Matrix Estimation*](https://osquant.com/papers/a-quants-guide-to-covariance-matrix-estimation/)
  guide gives the standard method and its weakness before an alternative, and
  checks a formula’s intuition in the easiest case.
- [Sander Dieleman](https://sander.ai/2023/01/09/diffusion-language.html)
  starts from a puzzle and connects the technical explanation to why that
  puzzle remains unresolved. Let the reader follow the reasoning; introduce
  machinery when it helps answer the question.
- Max Halford explains where the interest came from, the practical snag and
  the workaround ([text classification with zstd](https://maxhalford.github.io/blog/text-classification-zstd/)).
  Each result sits next to a baseline, including when the baseline is more
  accurate. Another post shows why a reasonable evaluation can miss the
  practical problem ([online evaluation](https://maxhalford.github.io/blog/online-learning-evaluation/)).
- Chip Huyen [starts from the simplest version](https://huyenchip.com/2024/07/25/genai-platform.html)
  and adds parts as they are needed. In [her review of AI tools](https://huyenchip.com/2024/03/14/ai-oss.html)
  she explains her cutoffs, offers several explanations for a pattern and says
  which ones she hasn’t checked.
- [Rob Carver](https://qoppac.blogspot.com/2015/12/relating-different-performance-measures.html)
  explains why he used to dismiss drawdown-based sizing, then works through
  the conditions under which he would use it. State the reasoning behind a
  research choice and say what the evidence changed.
- Christoph Molnar starts with a familiar object and follows what happens to
  it, step by step. Use a small example and define what the reader needs at
  each step. For explanatory diagrams, use simple shapes and a little color to
  make the quantities easy to follow. See [*Tabular Foundation Models*](https://tabularfoundationmodels.com/prediction#fig-data-transformation).
  Add implementation detail where it explains a choice in the research.

## Applying this voice

The user's preferred register is a researcher explaining the work naturally
to a knowledgeable, skilled colleague in finance, statistical modelling,
machine learning and portfolio management. Assume that technical audience, rather than writing a
beginner's tutorial or a business presentation. Keep the technical content
rigorous and the prose conversational. Make the author's reasoning visible:
the problem, the genuine prior or expectation when known, what happened, and
how the evidence changes the author's interpretation. Merely reporting
results misses that personal connection. Use the reasoning the work supports.

Explain what is new to a quant and skip what they know. Use “lowest-volatility
decile” and “long and short books” as working vocabulary, and assume Sharpe
ratios, beta, exposure, turnover, leverage and compounding. A tabular foundation
model or a method from another field is new: start from something the reader
already uses, follow one example through, then name the idea. Explain
study-specific definitions and consequential conventions, such as the
denominator for transaction costs. Read the wording as something a quant would
actually say to a colleague.

A simple opening can start with the first useful comparison: “Let’s start by
looking at returns, volatility and Sharpe ratios across volatility deciles.”
A familiar effect needs a brief reference and a concise economic explanation.
Preserve distinctions between related ideas, such as beta and total volatility.

Keep modelling problems central in modelling articles: the target, predictors,
estimation, dependence between inputs, regularization and evaluation. Follow
those choices through to portfolio outcomes as their application. Do not
replace the modelling argument with a simplified investing explanation.

Use short labels for method headings, such as “Target and predictors”, and
statements for result headings when the evidence supports the statement. A real
question can open a section when the following paragraphs work it out. Leave out
questions with an obvious answer.

Give one or two numbers per paragraph, each next to its comparison, and leave
the rest in the table. Keep every number the argument depends on.

## Balanced and critical

Read a result the way a skeptical colleague would. Say what it supports, then
the strongest reason it might not hold: the period, the choices tried, the costs
left out, or another explanation. Keep effect size and uncertainty together.

- “Higher” describes a point estimate. Avoid “beats” or “clearly” when the
  interval is missing or includes zero.
- An interval that includes zero leaves the comparison open. It doesn’t show
  that two methods are the same.
- Where results disagree by period, setting or measure, let the disagreement
  stand.
- Report what a method gives up alongside what it gains.
- Separate what was measured from why it might have happened. Name a tested
  mechanism as tested and an untested one as a possibility.
- Hedge once, where the uncertainty is, and still give a judgment.

## Checklist for a first read

- [ ] **Establish the scope.** Start with the familiar problem. Introduce the
  general idea before the specific model or application. Say what changes in
  this study and what is held fixed. Point to the relevant section of another
  post when it already explains an inherited input or method.
- [ ] **Explain why each choice was made.** Put the practical constraint or
  hypothesis before the method. For a shortcut, spell out what it saves,
  what it might give up and which part of that trade-off the test measures.
- [ ] **Introduce terms when they earn their place.** Give the reader a
  small example or a sequence of events first. Define unfamiliar terms at
  first use. Cut internal labels that can be said plainly.
- [ ] **Connect the sections.** End a section with what the comparison
  showed. Let the open question motivate the next comparison. Prefer a
  single well-placed explanation to a reminder in every section.
  Across articles, link at the point where the earlier result motivates a
  new test. When two posts use different backtests, name the relevant difference
  where it matters for the comparison.
- [ ] **Make the math interpretable.** Say what the quantity measures,
  define what is averaged and work through a small example. Keep timing,
  units, denominators and implementation conventions where they affect
  the result.
- [ ] **Connect figures and tables to the argument.** Give the reader a
  reason to look and point to the part that answers the question. Put the
  interpretation beside the display. Keep styling quiet, make the scale,
  default view and selected period clear, and test the labels on a phone.
- [ ] **Finish with the evidence.** Distinguish what changed, what was held
  fixed and what the comparison leaves open. Credit explanatory references
  next to the idea they illuminate and list them at the end of the article.
- [ ] **Read references as part of the prose.** Put a link in the sentence
  that says what comes from that source. Name an earlier post on first use
  and link to the relevant section. Give academic references enough detail
  to identify the work, including the authors, title, and publication or
  chapter when available.

## Technical details and attribution

When an optimizer is central, introduce the allocation problem, then show the
objective and constraints together. Name the terms just below. Use standard
language such as “turnover penalty” for the cost charged in the objective, and
distinguish it from fees charged on simulated fills. Keep the limits that define
the comparison near the formula. Put incidental calibration constants in the
research record. In the article, explain what an adjustment changes, what
evidence motivated it, and when it would be useful.

Present established methods as established methods. Introduce the idea on its
own terms, then cite a useful explanation when relevant. Distinguish a
source the author likes for its exposition from the original contribution;
leading with a source's name can give familiar material an unintended air of
novelty or imply credit for inventing it.

Keep formal attribution where it supports a specific claim. Mention what a
source explains especially well when that reason is known, without inventing
a reading experience or adding an endorsement.

The user's additional reference is Cliff Asness: choose the strongest one or
two arguments rather than explaining a point several ways, and use footnotes
for secondary qualifications that interrupt the flow. Avoid his combative tone
or sarcasm. Across the references, avoid borrowed personas, forced humour,
emoji, listicle structures or extra length added for personality.

Start from the author's actual question or decision. Preserve useful language
already in the draft. Use first person where it reveals a choice, motivation,
doubt or interpretation supported by the conversation or research. Don't invent
surprise, frustration, expectations, anecdotes or live trading experience.
When a portfolio exposure follows from the predictors or sizing rule, say how
it arises. Use the research to explain its magnitude or consequences.

Include a motivation or prior when it helps and the record supports it. React
to the evidence with an actual judgment about its practical value. Treat
user-supplied sample wording as editorial illustrations: verify its research
status and factual claims before reuse, especially claims that a test is still
unrun or that a portfolio is traded live.

Prefer a concrete example before an unfamiliar formula when it helps the
reader. Round prose numbers sensibly with “about” or “roughly”; retain useful
precision in tables and preserve thresholds and definitions. Brief parentheses
can carry a natural aside. Explain scope through concrete choices such as
holding predictions fixed, without adding repeated negative definitions.

Connect facts through reasoning, not ceremonial transitions. A number should
help the reader understand what changed or why a choice follows. Familiar
technical terms and necessary equations can stay; sounding natural does not
require replacing precision with vague language.

Allow contractions and an occasional aside when they sound like the author.
Don't manufacture personality with jokes, staged questions, dramatic
one-line paragraphs, repeated “I think,” or stock phrases such as “the key
takeaway.” Neither a personal pronoun in every sentence nor extreme brevity
makes a post more human.

Keep limitations that affect the comparison, confidence or decision, usually
once near the result. A failed research comparison can belong in the argument
when it explains a substantive choice. Follow the publication rule in `AGENTS.md` for
internal defects and checks. Describe remaining scientific limitations through the
method's assumptions and scope, without a task-status narrative or promises
of future updates.

A concise existing in-sample box can keep a limitation beside the claim. Footnotes should improve flow without hiding material information. Close on
what the evidence supports and where its reach ends. Link existing shareable
code when useful; an invitation for feedback should be specific and natural, and
never implies permission to publish private data.

## Examples, not reusable templates

Use these to judge the kind of edit, not as sentences to paste into every post.

- **Make a choice intelligible.** Instead of “The experimental configuration
  was held constant,” use “I kept the predictions and trading rules fixed
  because I wanted to see what the risk limits changed.” This is the concrete
  comparison principle illustrated by Halford, not a quotation from him.
- **Report a research dead end plainly.** When supported by completed results:
  “The tighter limit reduced concentration and lowered Sharpe.” Give the outcome and its scope. A solver failure is not
  evidence that no feasible solution exists.
- **Calibrate the interpretation.** Replace “The cap makes the portfolio
  safer” with “The cap reduces concentration under the risk model. I still
  want to understand which losses that might protect against.” Like the
  distinction Carver makes between an outcome and risk management, this keeps
  judgment separate from what the observation establishes.

- **Introduce a figure by its point.** Instead of “Figure 3 groups stocks by
  each model’s score… Compare the annual returns and volatility of the
  equal-weighted groups,” use “Figure 3 shows annual return and volatility,
  before costs, for equal-weighted deciles of each model’s score. If the
  ranking works, returns should climb from left to right.”
- **Follow what was done.** Instead of “The unadjusted book's names carrying the
  50%-removal book's style exposures would have earned a Sharpe ratio of 1.19,”
  use “I kept the unadjusted book's names and gave them the 50%-removal book's
  style exposures. That would have earned a Sharpe ratio of 1.19, almost the
  same as the 1.20 with no removal.”
- **Keep a conclusion as open as the evidence.** Instead of “Medium beat Ridge,”
  use “Medium’s net Sharpe was higher than Ridge’s in both periods, although its
  mean rank IC after 2021 was slightly lower and it traded more.”

Call a simulation using historical prices a backtest. When the distinction matters, say whether it reused saved forecasts, held positions fixed, or refit the model through time.

## Final read

Read every negative definition as a deletion candidate. Replace “This is not an
independent test” with “The schedules share the same market history.” Replace
“It does not tell us which predictor selected the stocks” with “It attributes
realized returns to the stocks' exposures.” Keep the useful definition once,
near the measure; delete an empty qualification outright.

Finish with the observed trade-off and its material limits. Then read the
paragraphs as continuous speech. Does every
paragraph advance the explanation? Cut repeated setup, repeated caveats and a second
concluding recap. Remove any joke, aside or polished-sounding sentence
that draws attention to the writing instead of helping explain the work.
