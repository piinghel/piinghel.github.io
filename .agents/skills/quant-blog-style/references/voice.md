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
  puts the return model and its notation up front. Define the symbols beside
  the equation, and use a diagram when the relationships between terms matter.
- Adrian Letchford’s [*A Quant’s Guide to Covariance Matrix Estimation*](https://osquant.com/papers/a-quants-guide-to-covariance-matrix-estimation/)
  starts with a familiar estimate and introduces alternatives through the
  specific problems they address. Let the mathematical argument motivate the
  comparison.
- [Sander Dieleman](https://sander.ai/2023/01/09/diffusion-language.html)
  starts from a puzzle and connects the technical explanation to why that
  puzzle remains unresolved. Let the reader follow the reasoning; introduce
  machinery when it helps answer the question.
- [Max Halford](https://maxhalford.github.io/blog/online-learning-evaluation/)
  develops a concrete comparison and explains why an apparently reasonable
  evaluation misses the practical problem. Give examples a job and explain
  the consequence of a result before moving on.
- [Chip Huyen](https://huyenchip.com/2024/03/14/ai-oss.html)
  makes her choices, effort and judgments visible beside the analysis.
  Honest research experience can carry the voice without decorative banter.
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

Use domain terminology as ordinary working vocabulary. Write “lowest-volatility
decile,” not “the calmest tenth”; use “long and short books” without explaining
that these are groups of stocks. Assume familiarity with Sharpe ratios, beta,
exposure, turnover, leverage and compounding. Explain study-specific definitions
and consequential conventions, such as the denominator for transaction costs.
Keep that precision in straightforward sentences rather than formal, impersonal
methodology prose. Read the wording as something a quant would actually say to
a colleague.

A simple opening can start with the first useful comparison: “Let’s start by
looking at returns, volatility and Sharpe ratios across volatility deciles.”
Let the evidence develop the argument without inserting a tutorial or an
elaborate motivation for a familiar effect. A brief reference to established
papers and a concise economic explanation can provide enough context. Preserve
distinctions between related ideas, such as beta and total volatility, without
turning the opening into a glossary. This is an editorial option, not a fixed
opening for every article.

Keep modelling problems central in modelling articles: the target, predictors,
estimation, dependence between inputs, regularization and evaluation. Follow
those choices through to portfolio outcomes as their application. Do not
replace the modelling argument with a simplified investing explanation.

Use direct technical headings such as "Target and predictors" or "Portfolio
construction" when they identify the content clearly. Avoid elementary
rhetorical questions and tutorial-style phrasing such as "What I ask the
model to predict." Introduce the actual research comparison in professional,
natural prose; conversational tone does not require staged questions or chatty
examples before every concept.

Exercise editorial judgment about what matters. A detail needed to implement
an algorithm does not automatically belong in the article's main argument.
Read the finished article as a continuous explanation: does each concept
arrive when the reader needs it, and does each detail advance the question,
method, evidence or interpretation?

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

Open with the comparison or question the author wants to examine. Include a
motivation or prior when it helps and the record supports it; a familiar
comparison does not need an elaborate justification. React to the evidence
with an actual judgment about its practical value. Treat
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
Don't manufacture personality with jokes, rhetorical questions, dramatic
one-line paragraphs, repeated “I think,” or stock phrases such as “the key
takeaway.” Neither a personal pronoun in every sentence nor extreme brevity
makes a post more human.

Keep limitations that affect the comparison, confidence or decision, usually
once near the result. A failed research comparison can belong in the argument
when it explains a substantive choice. Internal defects, solver warnings,
missing checks and rerun status belong in the private workflow, following the
publication rule in `AGENTS.md`. Resolve issues affecting the evidence before
publishing the result. Describe remaining scientific limitations through the
method's assumptions and scope, without a task-status narrative or promises
of future updates.

Keep limitations that change the headline interpretation visible beside the
claim; a concise existing in-sample box can still serve that purpose.
Footnotes should improve flow without hiding material information. Close on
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
  “The tighter limit reduced concentration and lowered Sharpe.” Give the
  outcome and its scope; keep execution failures
  and incomplete checks in the private workflow. A solver failure is not
  evidence that no feasible solution exists.
- **Calibrate the interpretation.** Replace “The cap makes the portfolio
  safer” with “The cap reduces concentration under the risk model. I still
  want to understand which losses that might protect against.” Like the
  distinction Carver makes between an outcome and risk management, this keeps
  judgment separate from what the observation establishes.

Call a simulation using historical prices a backtest. When the distinction matters, say whether it reused saved forecasts, held positions fixed, or refit the model through time.

## Final read

Read every negative definition as a deletion candidate. Replace “This is not an
independent test” with “The schedules share the same market history.” Replace
“It does not tell us which predictor selected the stocks” with “It attributes
realized returns to the stocks' exposures.” Keep the useful definition once,
near the measure; delete an empty qualification outright.

Finish with the observed trade-off and its material limits. Then read the
paragraphs as continuous speech. Does every
paragraph advance the explanation? Cut repeated setup, repeated caveats and a
second concluding recap. Keep uncertainty where it changes the claim, without
hedging every sentence. Remove any joke, aside or polished-sounding sentence
that draws attention to the writing instead of helping explain the work.
