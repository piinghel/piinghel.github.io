---
layout: post
title: "Reading the Company News in FinTexTS"
description: "Two consecutive news summaries for Disney and Amphenol, and what each adds to what was already public."
date: 2026-12-04
last_modified_at: 2026-12-04
categories: ["Signals"]
article_label: Signals · Financial text
permalink: /quants/fintexts-company-news.html
---

I started this project to get some experience with financial news embeddings. An embedding represents a passage as a vector, which lets me compare two stories even when they use different words. Eventually I’d like to know whether the text adds anything to a stock forecast. For now I want to understand which companies get a summary, what the words describe, and when someone following the company could have known it.

## Where the summaries come from

FinTexTS pairs daily opening, high, low and closing prices for 100 stocks from 2019 through 2023 with summaries drawn from roughly a million financial news articles in the FNSPID collection. The FNSPID team gathered articles through ticker-specific news pages on Nasdaq and combined them with existing news collections. The FinTexTS team then decided which of those stories belonged with each stock on each date. Lee and colleagues used SEC filings to describe each firm’s business and find articles related to it by meaning. A story about a supplier can be relevant even if it never names the customer. A language model groups and summarises the selected material. Each stock-date has separate fields for the economy, the sector, related companies and the company itself, alongside summaries of its filings. Several articles can end up in one paragraph. The public rows give me the resulting text without a source URL or publication time for each summary. [FNSPID collection paper](https://arxiv.org/abs/2402.06698) · [FinTexTS paper, section 3](https://arxiv.org/html/2603.02702v3) · [Public dataset](https://huggingface.co/datasets/EXAONE-BI/FinTexTS)

The paper’s pilot experiment used 64 daily price bars to forecast the next three. Across 12 models, matching news by meaning gave lower errors on normalized prices than matching by keyword or using prices alone. The XForecast competition used embeddings from this dataset for a different question: which direction would a stock move over four weeks? Both give me a reason to look at the text. Whether it adds information to the numerical predictors in my [stock-ranking study]({% link _posts/2026-11-21-equity-model-comparison.md %}) is a separate experiment. [FinTexTS, Table 1](https://arxiv.org/html/2603.02702v1) · [XForecast evaluation](https://arxiv.org/html/2610.16131v1)

The authors also check the matching step directly. They use descriptions from a firm’s filings to retrieve articles, then count a hit whenever the retrieved set contains at least one piece about the target company. For Disney, tuning the encoder on sector labels raised the hit rate from 90.7% to 92.2%. They also ask a language model to grade the summaries for coverage, relevance and diversity. A paragraph about Disney’s plans for Netflix could do well on all three while repeating a fact that had been public for a year. That leaves an opening for a different test on the released summaries: how often can I identify a change and date it? [FinTexTS, Tables 3 and 5](https://arxiv.org/html/2603.02702v3)

## Exploring news coverage

I kept this exploration to the 2019–2021 training data, leaving 2022 for validation and 2023 for a final test. I counted a company as covered on a trading session if at least one of its company-specific news fields contained text. The same 100 stocks appear on all 757 sessions. Table 1 shows how many of those companies had a direct summary on a typical trading day in each year. An empty field tells me that no summary was produced for that company in those fields. It leaves open what was happening at the firm.

<table id="table-1" class="research-table">
  <caption>Table 1. Direct company news on trading days in the training period.</caption>
  <thead><tr><th scope="col">Year</th><th scope="col">Trading days</th><th scope="col">Companies per day</th><th scope="col">With direct news per day (mean)</th></tr></thead>
  <tbody>
    <tr><th scope="row">2019</th><td>252</td><td>100</td><td>33.1</td></tr>
    <tr><th scope="row">2020</th><td>253</td><td>100</td><td>35.6</td></tr>
    <tr><th scope="row">2021</th><td>252</td><td>100</td><td>36.4</td></tr>
  </tbody>
</table>

Figure 1 shows how widely coverage varies even among firms of similar size. Each point is one company. I sorted all 100 companies by their median month-end market cap over the training period, then averaged each firm’s share of covered sessions within groups of 25. From smallest to largest, coverage was 15%, 28%, 38% and 59%. If I keep only the rows containing text, I change which companies enter the experiment before the model reads a word.

<figure class="research-figure" id="figure-1">
  <img src="{{ '/assets/fintexts-company-news/company-coverage.png' | relative_url }}" width="1134" height="684" style="max-width:100%;height:auto" alt="Scatterplot of 100 companies. The share of sessions with direct news generally rises with market cap, with considerable variation among similarly sized firms.">
  <figcaption class="figure-caption">Figure 1. Company news coverage and median month-end market capitalization, 2019–2021.</figcaption>
</figure>

Coverage also seems to follow coverage. Pooling company-days, the chance of a summary was 54% after a covered session and 25% after an uncovered one. But yesterday’s covered group naturally contains more of the firms that get written about most days. Calculating both rates within each company first, then giving every company equal weight, brings them much closer: 41% and 32%. Some of the apparent persistence across days comes from persistent differences across firms.

### Survivorship bias

The universe needs its own check before a strategy test. XForecast selected companies that remained tradable through 2023. Suppose a model learned to buy volatile companies after a sharp fall. In a sample of survivors it could benefit from rebounds while missing the losses on firms that went bankrupt. That is a plausible way to get a misleading result here. I’d want to reconstruct which stocks were eligible on each historical date and include what investors actually received at delisting before interpreting the returns. [XForecast, section 3.3](https://arxiv.org/html/2610.16131v1)

Disney and Amphenol were the two ends of that range, with a company summary on 684 and 12 sessions respectively. I took the first two covered trading days for each and read all the company-specific text on those dates.

## Disney, January 4 and 7, 2019

Friday’s entry ranges from box-office results and upcoming films to the planned Disney+ launch and the expected benefits of buying Fox assets. By Monday, the films and Fox have dropped out. The streaming plan is still there. What Monday adds is Netflix’s role in it. Disney would distribute new films through its own service as its licensing arrangement with Netflix ended.

If I read only those two entries, I might mark the Netflix detail as news on Monday. Disney had actually described that change in August 2017, down to which films it affected. The January 7 summary also makes the withdrawal sound broader than the announcement, which specifically concerned subscription streaming of new theatrical releases starting with the 2019 slate. The detail is new to this pair of summaries, but an investor could have known it well over a year earlier. [Disney’s August 2017 announcement](https://thewaltdisneycompany.com/news/walt-disney-company-acquire-majority-ownership-bamtech/)

There’s a different timing issue in Friday’s entry. The Fox paragraph starts with an expectation about the acquisition and ends with a parenthetical from the company profile saying that debt exchanges were completed on March 20, 2019. Disney confirms that completion date. A January 4 reader could have known about the proposed exchanges. Their completion was still in the future. If I embedded the whole paragraph, that one sentence would go into the model along with everything else. [October offer announcement](https://investors.thewaltdisneycompany.com/news/news-details/2018/The-Walt-Disney-Company-Announces-Commencement-of-Exchange-Offers-and-Consent-Solicitations-for-21st-Century-Fox-America-Inc--Notes-10-05-2018/default.aspx) · [Disney’s record of completion](https://thewaltdisneycompany.com/app/uploads/2019/12/TWDC_IssuePriceStatement.pdf)

## Amphenol, January 22 and 23, 2019

Despite how rarely Amphenol appears, its first two entries fall on consecutive days. Tuesday’s is an earnings preview. It gives a consensus estimate of 98 cents per share and says Amphenol had beaten expectations in each quarter of the preceding year. Wednesday’s entry returns to the same quarter, this time with an observed result. Adjusted earnings came in at 1.05 dollars per share, seven cents above the estimate in Tuesday’s text.

The second entry also adds sales, management’s outlook and separate passages about an acquisition and cash flow. Amphenol’s January 23 release confirms the adjusted earnings figure and quarterly sales of 2.225 billion dollars. It also shows why the word “adjusted” matters here. Reported GAAP earnings were 1.09 dollars per share. I can verify the result directly with the company. The consensus figure comes from the preview in FinTexTS, and its original publication time is still unverified. [Amphenol’s January 23 earnings release](https://investors.amphenol.com/news-and-events/news-details/2019/Fourth-Quarter-2018-Record-Results-Reported-by-Amphenol-Corporation/default.aspx)

## What the embedding sees

In an earlier check I embedded three passages with the same MiniLM model. Apple’s January 3 and 4, 2019 summaries both describe its revenue warning. Their cosine similarity was 0.86, compared with 0.26 between the January 3 Apple summary and a January 4 jobs report. The two Apple passages are close in meaning, as I’d expect. The January 4 passage adds fewer iPhone upgrades as an explanation, yet Apple had already mentioned fewer upgrades in its January 2 letter. The similarity score can point me to a pair worth reading. It can’t date that detail. [Apple’s January 2 letter](https://www.apple.com/newsroom/2019/01/letter-from-tim-cook-to-apple-investors/)

There are two dates to keep track of here. One belongs to the source. Apple’s January 1 filing summary already describes a filing the SEC accepted on January 2 after the market closed. The other belongs to the model that selected, summarised or embedded the text. A modern model can be useful for reading a 2019 document today, but its training may include later descriptions of the event. I don’t know whether that changed these scores. To investigate it, I’d compare representations of the same timestamped source passages using a vocabulary fitted only on past documents and a frozen encoder with a documented training cutoff. [SEC filing record](https://www.sec.gov/Archives/edgar/data/320193/000032019319000002/0000320193-19-000002-index.htm)

## The problem I’d start with

For Amphenol, a paragraph about earnings followed by another paragraph about earnings contains a real update from expectation to outcome. For Disney, Monday adds a detail that had been public since 2017, while Friday contains a sentence that reaches forward into March. Two pairs can show me these cases. They tell me very little about how common each one is.

My first NLP question is whether I can give a model two successive company summaries and have it pick out the specific claims the second one adds or updates. For each claim I’d keep the earlier wording, the changed wording and a dated source where I can find one. I can then check whether the model found the change. To decide whether I could have used it in a forecast, I also need to know when the information became public. The dated sources here establish facts at the day level. The release time of each generated summary is still unknown.

## What I’ll try next

For Amphenol’s January 23 result, MiniLM gave the prior quarter-specific estimate a cosine similarity of 0.795 and the sentence about Amphenol’s history of earnings beats a score of 0.349. I’d now make the choice harder. Can it find the right estimate when another candidate also discusses Amphenol’s earnings, but for a different quarter? Table 2 starts with that exercise.

<table id="table-2" class="research-table">
  <caption>Table 2. What I want to learn from the next examples.</caption>
  <thead><tr><th scope="col">Focus</th><th scope="col">What I’ll do</th><th scope="col">What I’ll check</th></tr></thead>
  <tbody>
    <tr><th scope="row">First session<br>Find the earlier claim</th><td>Read the candidate sentences, mark the correct quarter, then compare MiniLM with TF–IDF word matching.</td><td>Which sentence ranks first? Record how many alternatives there were and where the methods disagree.</td></tr>
    <tr><th scope="row">Next few pairs<br>Identify the update</th><td>Mark what repeated, what changed and which claims have no predecessor. Keep the amount, unit and reporting period.</td><td>Of the changes flagged, how many are real? Of the changes marked by hand, how many were found?</td></tr>
    <tr><th scope="row">Alongside each pair<br>Date the information</th><td>Trace the changed claim to a dated release or filing. Record the encoder version and its training cutoff where known.</td><td>Count claims verified by the forecast cutoff, claims containing later information and claims with timing still unknown.</td></tr>
    <tr><th scope="row">After recurring misses<br>Compare encoders</th><td>Try a finance-specific encoder on the same passages. Keep follow-ups to one announcement together and reserve unseen announcements for scoring.</td><td>Does it retrieve more correct first matches on those unseen cases? Read the cases where it loses as well as those where it improves.</td></tr>
    <tr><th scope="row">Later<br>Test forecast value</th><td>Compare prices alone, prices plus coverage, then prices plus coverage and text on identical stock-dates, including no-news days.</td><td>For four-week direction, compare hit rates with the coverage model and an always-up forecast. For stock ranking, measure the change in daily rank correlation with subsequent returns at the existing forecast horizon.</td></tr>
  </tbody>
</table>

For the first session, one well-understood error would be enough. If both methods find the right earnings release but miss a change from estimated to reported earnings, I’d work on extracting that distinction. If I can’t establish when the result was public, I’d spend the next session on the sources.

For a forecast test I’d fit on 2019–2021, use 2022 for validation and evaluate 2023 once after fixing the design. I’d include a training example only after its outcome was known and assess uncertainty in blocks of dates because four-week returns overlap. If the text appears to help, shuffling it among covered stocks on the same date would test whether the company match matters. A portfolio test would also need historical eligibility, delisting outcomes and trading costs.

## References

- [FinTexTS data](https://huggingface.co/datasets/EXAONE-BI/FinTexTS/tree/6a4ce04ac3f2e8a4ae15a5826e6980b50560eb29/data)
- [Disney’s August 2017 announcement](https://thewaltdisneycompany.com/news/walt-disney-company-acquire-majority-ownership-bamtech/)
- [October offer announcement](https://investors.thewaltdisneycompany.com/news/news-details/2018/The-Walt-Disney-Company-Announces-Commencement-of-Exchange-Offers-and-Consent-Solicitations-for-21st-Century-Fox-America-Inc--Notes-10-05-2018/default.aspx)
- [Disney’s record of completion](https://thewaltdisneycompany.com/app/uploads/2019/12/TWDC_IssuePriceStatement.pdf)
- [Amphenol’s January 23 earnings release](https://investors.amphenol.com/news-and-events/news-details/2019/Fourth-Quarter-2018-Record-Results-Reported-by-Amphenol-Corporation/default.aspx)
