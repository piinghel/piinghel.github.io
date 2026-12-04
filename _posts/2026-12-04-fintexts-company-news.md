---
layout: post
title: "Reading the Company News in FinTexTS"
description: "Two consecutive news summaries for Disney and Amphenol, and what each adds to what was already public."
date: 2026-12-04
categories: ["Signals"]
article_label: Signals · Financial text
permalink: /quants/fintexts-company-news.html
---

I’d like to understand whether company news can add anything to an equity forecast. FinTexTS gives me a row for each company and date, with prices and short summaries of what was written about the company. Before turning those paragraphs into model inputs, I wanted to read two successive entries and see what the second one actually adds.

In the [stock-ranking study]({% link _posts/2026-11-21-equity-model-comparison.md %}), each stock already had a set of numerical predictors. With news, even having an observation depends on which company I pick. I started with the two ends of the coverage range. Across the 757 trading sessions in 2019–2021, Disney had a company summary on 684 days. Amphenol had one on 12. These counts tell me how often there is text to read. An empty field leaves open what was happening at the company. For each firm I took its first two covered trading days in the sample and read all the company-specific text on those dates. [FinTexTS data](https://huggingface.co/datasets/EXAONE-BI/FinTexTS/tree/6a4ce04ac3f2e8a4ae15a5826e6980b50560eb29/data)

## Disney, January 4 and 7, 2019

Friday’s entry ranges from box-office results and upcoming films to the planned Disney+ launch and the expected benefits of buying Fox assets. By Monday, the films and Fox have dropped out. The streaming plan is still there. What Monday adds is Netflix’s role in it. Disney would distribute new films through its own service as its licensing arrangement with Netflix ended.

If I read only those two entries, I might mark the Netflix detail as news on Monday. Disney had actually described that change in August 2017, down to which films it affected. The January 7 summary also makes the withdrawal sound broader than the announcement, which specifically concerned subscription streaming of new theatrical releases starting with the 2019 slate. The detail is new to this pair of summaries, but an investor could have known it well over a year earlier. [Disney’s August 2017 announcement](https://thewaltdisneycompany.com/news/walt-disney-company-acquire-majority-ownership-bamtech/)

There’s a different timing issue in Friday’s entry. The Fox paragraph starts with an expectation about the acquisition and ends with a parenthetical from the company profile saying that debt exchanges were completed on March 20, 2019. Disney confirms that completion date. A January 4 reader could have known about the proposed exchanges. Their completion was still in the future. If I embedded the whole paragraph, that one sentence would go into the model along with everything else. [October offer announcement](https://investors.thewaltdisneycompany.com/news/news-details/2018/The-Walt-Disney-Company-Announces-Commencement-of-Exchange-Offers-and-Consent-Solicitations-for-21st-Century-Fox-America-Inc--Notes-10-05-2018/default.aspx) · [Disney’s record of completion](https://thewaltdisneycompany.com/app/uploads/2019/12/TWDC_IssuePriceStatement.pdf)

## Amphenol, January 22 and 23, 2019

Despite how rarely Amphenol appears, its first two entries fall on consecutive days. Tuesday’s is an earnings preview. It gives a consensus estimate of $0.98 per share and says Amphenol had beaten expectations in each quarter of the preceding year. Wednesday’s entry returns to the same quarter, this time with an observed result. Adjusted earnings came in at $1.05, seven cents above the estimate in Tuesday’s text.

The second entry also adds sales, management’s outlook and separate passages about an acquisition and cash flow. Amphenol’s January 23 release confirms the adjusted earnings figure and $2.225 billion in quarterly sales. It also shows why the word “adjusted” matters here. Reported GAAP earnings were $1.09. I can verify the result directly with the company. The consensus figure comes from the preview in FinTexTS, and its original publication time is still unverified. [Amphenol’s January 23 earnings release](https://investors.amphenol.com/news-and-events/news-details/2019/Fourth-Quarter-2018-Record-Results-Reported-by-Amphenol-Corporation/default.aspx)

## The problem I’d start with

For Amphenol, a paragraph about earnings followed by another paragraph about earnings contains a real update from expectation to outcome. For Disney, Monday adds a detail that had been public since 2017, while Friday contains a sentence that reaches forward into March. Two pairs can show me these cases. They tell me very little about how common each one is.

My first NLP question is whether I can give a model two successive company summaries and have it pick out the specific claims the second one adds or updates. For each claim I’d keep the earlier wording, the changed wording and a dated source where I can find one. I can then check whether the model found the change. To decide whether I could have used it in a forecast, I also need to know when the information became public. The dated sources here establish facts at the day level. The release time of each generated summary is still unknown.

If I get as far as testing returns, I’d keep the stock-dates and the existing forecast fixed. First I’d add only an indicator for whether a company has a summary that day. Then I’d add what the text says changed. With Disney appearing so much more often than Amphenol, I’d want to know how much I could get from the presence of coverage alone.

## References

- [FinTexTS data](https://huggingface.co/datasets/EXAONE-BI/FinTexTS/tree/6a4ce04ac3f2e8a4ae15a5826e6980b50560eb29/data)
- [Disney’s August 2017 announcement](https://thewaltdisneycompany.com/news/walt-disney-company-acquire-majority-ownership-bamtech/)
- [October offer announcement](https://investors.thewaltdisneycompany.com/news/news-details/2018/The-Walt-Disney-Company-Announces-Commencement-of-Exchange-Offers-and-Consent-Solicitations-for-21st-Century-Fox-America-Inc--Notes-10-05-2018/default.aspx)
- [Disney’s record of completion](https://thewaltdisneycompany.com/app/uploads/2019/12/TWDC_IssuePriceStatement.pdf)
- [Amphenol’s January 23 earnings release](https://investors.amphenol.com/news-and-events/news-details/2019/Fourth-Quarter-2018-Record-Results-Reported-by-Amphenol-Corporation/default.aspx)
