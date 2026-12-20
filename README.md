# Measuring how Taiwanese news media portray the KMT and the DPP, 2012–2026

**An open, reproducible study · code, method and early results · [website](https://chih-kai-wang.github.io/tw-media-lean/)**

[English](#english) · [繁體中文](#繁體中文)

> **Status, 20 December 2026 (observation wrapped up).** The 2026 local elections were held on 28 November, and live observation ran through 20 December (wrapped up early from the original 28 December target). §8.4 and [docs/post-election-summary.md](docs/post-election-summary.md) summarise the election and the three weeks after. The scores describe how news reports present each party.

---

<a id="english"></a>

## Abstract

This project measures how 13 Taiwanese news outlets present the Kuomintang (KMT) and the Democratic Progressive Party (DPP), month by month from 2012 to 2026, with uncertainty intervals, using only public data and methods anyone can rerun.

A large language model (LLM), Gemini 3.8 Flash, reads about 14,000 articles without seeing the outlet's name and scores each party from −2 (very negative) to +2 (very positive). A small Chinese text model is then trained to imitate those scores, and it scores the remaining articles: 561,173 so far, of which 371,847 are political. A random-walk model smooths each outlet's monthly averages.

The labels are checked in several ways. Each party's own press releases should read as positive for that party, and they do: 90% of KMT releases and 94% of DPP releases. Swapping the party names in an article should swap the scores; the leftover effect is 0.07 points on a 4-point scale. Three other models from different companies rank the outlets almost the same way (rank correlation 0.96–0.99).

The outlets spread from FTV News (DPP more favourable by 1.36 points in 2024–26) to China Times and The Storm Media (KMT more favourable by 0.64).

## Contents

1. [Introduction](#1-introduction)
2. [Background](#2-background)
3. [Data](#3-data)
4. [Labelling with a language model](#4-labelling-with-a-language-model)
5. [The decision model](#5-the-decision-model)
6. [Checking the labels](#6-checking-the-labels)
7. [Trends over time](#7-trends-over-time)
8. [Watching the 2026 election](#8-watching-the-2026-election)
   - [8.3 The campaign weeks so far](#83-the-campaign-weeks-so-far)
   - [8.4 Polling day and after: a first look](#84-polling-day-and-after-a-first-look)
9. [What did not work](#9-what-did-not-work)
10. [Results](#10-results)
   - [10.1 Other patterns](#101-other-patterns)
11. [Not done yet](#11-not-done-yet)
- [Appendix A. Reproducing the results](#appendix-a-reproducing-the-results)
- [Appendix B. Where each part lives in the code](#appendix-b-where-each-part-lives-in-the-code)
- [Appendix C. How the project was run](#appendix-c-how-the-project-was-run)
- [Licence and data use](#licence-and-data-use)
- [References](#references)

---

## 1. Introduction

### 1.1 The question

Taiwanese readers often describe outlets as "blue" (closer to the KMT) or "green" (closer to the DPP), but these labels are rarely measured. This project asks a narrower question that can be measured:

> In articles that mention a party, how positively or negatively is that party presented, and how has this changed since 2012?

The two parties are scored separately, each on its own scale. An outlet can be harsh on both, or kind to both. The third party, the Taiwan People's Party (TPP), is labelled too, but its scores are not yet reliable enough to publish (§5.3).

### 1.2 Why it is hard

1. **There is no answer key.** Nobody has scored hundreds of thousands of Taiwanese articles for how they present each party.
2. **Scale.** Thirteen outlets over fifteen years is far too much text to read, or even to send to a large model at a reasonable cost.
3. **Incomplete archives.** Outlets keep their old articles for different lengths of time, and the Internet Archive holds only part of the rest, so some outlets start later than 2012 (Table 3.1).
4. **Who governs matters.** The party in government is the subject of most policy news and receives most criticism. The KMT governed until May 2016, the DPP since then, so part of any change across 2016 reflects the change of government.

### 1.3 Our approach

```
     news websites, 2012–2026                 party press releases
  (monthly random sample + live feed)          (known stance: anchors)
                 │                                       │
                 ▼                                       │
   an LLM labels ~14,000 articles  ◄─────────────────────┘
   (outlet name hidden, fixed codebook)
                 │                      checks: anchors, party-swap test,
                 │                      three other LLMs, a reworded prompt,
                 ▼                      a word-based method that uses no LLM
   a small Chinese model learns to imitate the LLM
                 │
                 ▼
   it scores every sampled article (561,173)
                 │
                 ▼
   a random-walk model smooths each outlet × party × month,
   with 95% intervals and known events (change of government, owner)
                 │
                 ▼
   website, data files, report
```

---

## 2. Background

**Stance.** For each article and each party it mentions, the label is an integer from −2 (strongly negative) to +2 (strongly positive), with 0 for neutral or balanced. The rules are in [docs/codebook.md](docs/codebook.md). The key rule is that the label describes how the article presents the party: a scandal reported plainly, with the party's response, is −1; the same scandal told in loaded words and from one side only is −2.

**Outlet score.** An outlet's score for a party in a period is the mean stance over its articles that mention the party. The summary used below is the KMT score minus the DPP score: positive means the KMT is presented more favourably than the DPP.

**Language model as labeller.** A large language model can follow a written codebook and label text at a fraction of the cost of human labellers (Gilardi et al., 2023). It can also carry its own biases, which is why §6 exists.

**Distillation.** Sending every article to a large model costs money each time. Instead, a small model (BERT, about 100 million parameters) is trained on the large model's labels. Running it afterwards is free, and the same model gives the same answer every time.

**Calibration.** A model trained this way tends to pull its scores toward the middle. Calibration fits a straight line that maps the small model's scores back onto the large model's scale (§5.2).

---

## 3. Data

### 3.1 Outlets

| Outlet | 中文 | Earliest data | Where the history comes from |
|---|---|---|---|
| Central News Agency (CNA) | 中央社 | 2012 | own site; Internet Archive before 2014-07 |
| Liberty Times | 自由時報 | 2012 | own site |
| United Daily News | 聯合報 | 2015 | Internet Archive (its robots.txt excludes the pre-2015 paths) |
| China Times | 中國時報 | 2012 | own site |
| ETtoday | ETtoday | 2012 | own site |
| TVBS | TVBS | 2013 | own site |
| SET News | 三立 | 2013-10 | own site |
| FTV News | 民視 | 2012 | Internet Archive to 2017; own site from 2019; no 2018 |
| EBC News | 東森 | 2018-03 | own site |
| Public Television Service (PTS) | 公視 | 2012 | own site |
| The Storm Media | 風傳媒 | 2014 | own site |
| Mirror Media | 鏡週刊 | 2016-11 | Internet Archive |
| CTi News (added 12 Nov 2026) | 中天 | 2024-07 | Internet Archive (ctinews.com) for 2024-07 to 2025-12, own site's monthly sitemaps from 2026-01; no politics section, so political articles are drawn from its main-news section (要聞) by keyword; its earlier site 中天快點TV (2013-12 to 2024-06) is being collected from the Internet Archive |

**Table 3.1.** The outlets. CTi News was added on 12 November 2026. Its cable channel lost its licence in December 2020, and its news site keeps lists of articles only from January 2026, so July 2024 to December 2025 comes from the Internet Archive at up to 100 political articles a month, and its earlier site (中天快點TV, from December 2013) is still being collected. It is on the website and in §10 but not in Table 10.1. Details in [docs/collection-status.md](docs/collection-status.md) and [docs/archive-url-schemes.md](docs/archive-url-schemes.md).

### 3.2 Two ways of collecting

- **Historical sample (to September 2026).** For each outlet and month, up to 300 politics articles are drawn at random. The sampler takes turns across months, so an interrupted run still covers every month evenly.
- **Live collection (from 31 October 2026).** Every hour, the newest articles are read from each outlet's sitemap, in every section.

The switch between the two changes what is collected, and §8.2 shows what that does to the trends.

Social platforms (YouTube, PTT, LINE TODAY) are also collected, but they are not part of the results yet.

### 3.3 Collection rules

- An honest User-Agent, robots.txt obeyed, at most one request per second per site.
- No logging in, and no getting around blocks or bot checks. A source that blocks us is dropped.
- One exception to the robots.txt rule: Meta's Ad Library, a public transparency database whose robots.txt disallows all automated access. Meta's official API for it needs a separate identity check, so we read the public pages and the downloadable report with open-source tools, without logging in, at one page every 15 seconds ([docs/meta-ads.md](docs/meta-ads.md)).
- Sources whose robots.txt says `ai-train=no` (PTT, CNA) are labelled and scored, but never used to train a model.
- Article text is not republished. Only URLs, titles, labels and aggregates are. User names on discussion platforms are hashed ([docs/privacy.md](docs/privacy.md)).

---

## 4. Labelling with a language model

Each article is sent to the model with a fixed codebook ([docs/codebook.md](docs/codebook.md)), without the outlet's name. The model returns JSON with:

- whether the article is about Taiwanese politics;
- its genre and main topic;
- for each of the three parties: whether it is mentioned, how prominent it is (0–3), whether its people are quoted, and its stance (−2 to +2).

**Why a language model.** The author did not label articles by hand, for two reasons: the author's own labels could carry personal political leanings, which is what the study measures, and one person cannot label tens of thousands of articles. Language models from several different companies and model families were used instead, so that they can be checked against each other.

The main labeller (the "teacher") is **Gemini 3.8 Flash**, run as Google Cloud Vertex AI batch jobs. It labelled 13,920 news articles and press releases for training, balanced across outlets and periods. It also labels a sample of live articles every week (§8.1).

Three more models labelled the same 2,836 articles as a check (§6.3): Gemini 3.5 Flash-Lite (Google), gpt-oss-120b (OpenAI, open weights) and Llama 4 Maverick (Meta, open weights). The plan allowed at most one model from a Chinese company; none was available on Vertex AI at the time, so none is included.

---

## 5. The decision model

### 5.1 Architecture

The decision model is `ckiplab/bert-base-chinese` with one small classifier ("head") per codebook question, reading the first 512 characters of each article. It was trained for 3 epochs on 11,106 articles, with 1,342 for validation and 1,472 held out for testing. The split is by article.

Training samples are weighted by 1/√(articles in that outlet × period), so large outlets do not dominate. The stance classes are weighted too. Each head's probabilities are temperature-calibrated on the validation set.

### 5.2 Calibrating the stance scale

The model outputs a probability for each of the five stance values. Its raw score $x$ is the expected value:

```math
x = \sum_{k=-2}^{2} k \, p_k \qquad (5.1)
```

On the validation set, for each party, we fit the raw score against the teacher's label $t$, then invert the line:

```math
x = c + d\,t \quad\Rightarrow\quad \text{calibrated} = \frac{x - c}{d} \qquad (5.2)
```

Fitting this way round gives calibrated scores whose average matches the teacher's in every group, which is what outlet averages need. The opposite fit, predicting $t$ from $x$, minimises the error on each article but pulls every average toward the middle (§9).

### 5.3 Test results

The pass criteria were written down before training: for both parties, mean shift smaller than 0.03 and slope greater than 0.8.

| Party | Articles | Shift (model − teacher) | Slope | Mean absolute difference | Used |
|---|---:|---:|---:|---:|---|
| KMT | 886 | −0.008 | 0.96 | 0.44 | yes |
| DPP | 1,028 | −0.019 | 0.93 | 0.41 | yes |
| TPP | 183 | −0.034 | 1.17 | 0.66 | **no** |

**Table 5.1.** Decision model v1 against the teacher on the held-out test set ([docs/decision-model.md](docs/decision-model.md)).

TPP is not used: with only 183 test articles, the calibration had to stretch the scale almost three-fold, and errors on individual articles became large.

On outlet × period cells with at least 30 articles per party (38 cells), the model's KMT − DPP agrees with the teacher's with rank correlation 0.96, mean absolute difference 0.15 and overall shift −0.01. Scores for single articles are noisier than the teacher's; the model is meant for averages over hundreds of articles.

---

## 6. Checking the labels

The labels are checked against things that anyone can rerun.

### 6.1 Known-stance anchors

A party's own press releases should present that party positively. Over 2012–2026, the teacher scored the party itself as positive in 893 of 996 KMT releases (90%) and 924 of 988 DPP releases (94%), in years of both governments ([docs/bulk-annotation.md](docs/bulk-annotation.md)). Press releases are clearer than news, so this is an upper bound on accuracy.

### 6.2 Party-swap test

Politicians' names are replaced by placeholders that keep the party (for example "KMT person A"), using a list of 301 politicians. Then every KMT term is swapped with the matching DPP term. The content stays the same, and only the party labels are reversed. An unbiased labeller should give the swapped article's DPP the score it gave the original's KMT.

```math
\text{label effect} = \tfrac12\big[(s'_{\text{DPP}} - s_{\text{KMT}}) + (s_{\text{DPP}} - s'_{\text{KMT}})\big] \qquad (6.1)
```

Here $s$ is the original score and $s'$ the swapped one. A positive value favours the DPP label and a negative one the KMT label.

| Model | Label effect | 95% interval | Articles |
|---|---:|---|---:|
| Gemini 3.8 Flash (teacher) | −0.07 | [−0.10, −0.03] | 478 |
| gpt-oss-120b | +0.01 | [−0.03, +0.05] | 465 |
| Llama 4 Maverick | −0.06 | [−0.11, −0.02] | 486 |

**Table 6.1.** Party-swap test ([docs/swap-test.md](docs/swap-test.md), [docs/jury-agreement.md](docs/jury-agreement.md)).

The teacher gives the same content about 0.07 points more when it is labelled KMT. This is real but small: the outlets are about 2 points apart (Table 10.1).

### 6.3 Other models

On the same 2,836 articles, agreement on individual articles is moderate. Krippendorff's α between all four models is 0.65 for KMT and 0.71 for DPP. The ranking of outlets, however, is nearly the same: the rank correlation with the teacher is 0.99 for Gemini 3.5 Flash-Lite, 0.96 for gpt-oss and 0.98 for Llama 4. The two ends, FTV News and SET News against China Times and United Daily News, are the same for every model.

Some outlets do depend on the model. Liberty Times is clearly DPP-leaning under Gemini (−0.50) and near the middle under gpt-oss (−0.06). PTS is near the middle under Gemini (+0.02) and DPP-leaning under Llama 4 (−0.44).

Articles where the three main models disagree by 2 points or more are listed in [docs/jury-disagreements.md](docs/jury-disagreements.md). They are 4% of KMT judgements and 3% of DPP judgements.

### 6.4 A reworded prompt

On 595 articles, the codebook was given with different wording, the party order reversed and the scale described from positive to negative. The teacher barely changed: α was 0.84–0.96 and the outlet ranking correlation 0.99. The open models changed more (rank correlations 0.85 and 0.81), about as much as they differ from each other ([docs/prompt-sensitivity.md](docs/prompt-sensitivity.md)).

### 6.5 A method without any language model

Following Gentzkow & Shapiro (2010), we found the words that most separate KMT from DPP legislators in parliamentary questions, and counted which side's words each outlet uses. It sorted press releases correctly, but its outlet ranking disagreed between legislative terms and with the LLM (rank correlations −0.08 to 0.53). We report it as a weak check only ([docs/phrase-baseline-comparison.md](docs/phrase-baseline-comparison.md)).

---

## 7. Trends over time

For each outlet and party, the monthly mean stance $y_t$ is treated as a noisy reading of a slowly moving true level $\mu_t$:

```math
\mu_t = \mu_{t-1} + \eta_t,\quad \eta_t \sim N(0,\ \tau^2 \cdot \text{jump}_t); \qquad y_t = \mu_t + \varepsilon_t,\quad \varepsilon_t \sim N(0,\ v_t) \qquad (7.1)
```

- $v_t$ is the variance of the month's mean: the spread between articles divided by their number. Months with few articles get wide intervals.
- $\tau$ is chosen by maximum likelihood.
- A Kalman filter and RTS smoother give the exact mean and 95% interval for every month, and months without articles are bridged.

**Known events.** $\text{jump}_t = 1$ except in months with a known event, where it is 25. In those months the model allows a step five times the usual size, but does not say which way or whether one happens. The events come from fixed rules in `config/events.yaml`: the change of government on 20 May 2016, a change of controlling owner, and a new chair at outlets without a controlling shareholder.

Removing the events changes no outlet's overall ranking (rank correlation 1.00), and no monthly mean by more than 0.07 ([docs/trend-model.md](docs/trend-model.md)). A version without events is kept for the planned study of money flows, so that steps found there cannot be blamed on the model.

---

## 8. Watching the 2026 election

### 8.1 Weekly drift check

Articles published after the model was trained could differ from its training data, for example because of new candidates or new topics. Every week during the campaign, about 5 live articles per outlet per day go to the teacher, and the model is compared with the teacher on those articles. The alert thresholds were set before the first week: |shift| > 0.10 or slope < 0.70. Action is taken only after two alerts in a row.

| Week | Party | Articles | Shift | Slope | Alert |
|---|---|---:|---:|---:|---|
| 28 Oct – 2 Nov (test split only) | KMT | 44 | +0.163 | 0.77 | yes |
| | DPP | 54 | −0.168 | 0.86 | yes |
| 3 – 6 Nov | KMT | 170 | +0.033 | 0.80 | no |
| | DPP | 186 | +0.001 | 0.86 | no |
| 7 – 9 Nov | KMT | 133 | +0.146 | 0.68 | yes |
| | DPP | 145 | −0.018 | 0.80 | no |
| 10 – 15 Nov | KMT | 271 | +0.059 | 0.78 | no |
| | DPP | 298 | −0.075 | 0.80 | no |
| 16 – 22 Nov | KMT | 331 | +0.065 | 0.76 | no |
| | DPP | 360 | −0.034 | 0.76 | no |
| 23 – 29 Nov | KMT | 975 | +0.065 | 0.73 | no |
| | DPP | 1,078 | −0.051 | 0.82 | no |
| 30 Nov – 6 Dec | KMT | 333 | +0.141 | 0.57 | yes |
| | DPP | 319 | −0.188 | 0.65 | yes |
| 7 – 13 Dec | KMT | 290 | +0.066 | 0.51 | yes |
| | DPP | 310 | −0.133 | 0.61 | yes |
| 14 – 20 Dec | KMT | 257 | +0.102 | 0.58 | yes |
| | DPP | 262 | −0.104 | 0.72 | yes |

**Table 8.1.** Drift on live articles ([docs/drift-monitor.md](docs/drift-monitor.md)).

During the campaign (10–29 November), the KMT shift stayed within the threshold (+0.059 to +0.065), though the election-week slope (0.73) was close to the alert line. In all three post-election weeks (30 November – 20 December), both parties crossed the alert threshold: the KMT slope fell to 0.51–0.58 (shift +0.066 to +0.141) and the DPP shift widened to −0.104 to −0.188 (slope 0.61–0.72). We ran leave-one-week-out linear recalibration (`scripts/recalibrate_stance.py`) across all nine post-training live batches, and it raised MAE on every held-out week (KMT 0.42–0.51 → 0.56–0.69; DPP 0.39–0.47 → 0.46–0.61). The calibration therefore stays as `tw-media-lean-v1`, and post-election weekly changes follow the teacher's own labels ([docs/post-election-summary.md](docs/post-election-summary.md)).

### 8.2 The step at the data boundary

Most outlets' KMT scores step up between September (historical sample) and October 2026 (live collection). [docs/source-switch.md](docs/source-switch.md) splits the step into its parts:

| Cause | Size (median across outlets) |
|---|---|
| Whole step, KMT, politics section only | +0.25 (DPP +0.03) |
| The usual pre-election rise in the historical sample, the same months in 2014 / 2018 / 2022 / 2026 | +0.06 / +0.11 / +0.12 / +0.24 |
| The two ways of collecting, compared on the same month: October 2026 (3 outlets) / November 2026 (10 outlets) | +0.08 (−0.07) / +0.05 (DPP −0.01) |
| The model is more lenient to the KMT than the teacher on live articles | +0.08 (DPP −0.05) |
| Other sections in the live feed | matters mostly for United Daily News |

**Table 8.2.** Why the trends step up at the boundary.

Most of the step across this boundary is therefore explained by the data and the model. With the November 2026 historical sample completed across 10 outlets, the usual pre-election rise inside the historical sample itself (+0.24) already accounts for most of the politics-section step (+0.25); the pure collection difference in the November same-month comparison is small (median +0.05 for the KMT, −0.01 for the DPP). The website says so next to the charts.

### 8.3 The campaign weeks so far

The trend charts smooth across the boundary of §8.2, so part of any change there comes from the data. [docs/campaign-weeks.md](docs/campaign-weeks.md) uses live articles only (published from 31 October), so every number in it comes from one collection. Table 8.3 gives raw weekly means for whole weeks, Monday to Sunday.

| Outlet | 2–8 Nov | 9–15 Nov | 16–22 Nov | 23–29 Nov | Change |
|---|---:|---:|---:|---:|---:|
| FTV News | −1.40 | −1.16 | −1.33 | −1.34 | +0.06 |
| SET News | −0.96 | −0.72 | −0.85 | −0.78 | +0.18 |
| Liberty Times | −0.49 | −0.39 | −0.44 | −0.44 | +0.05 |
| Mirror Media | −0.47 | −0.41 | −0.41 | −0.26 | +0.21 |
| CNA | −0.05 | +0.01 | −0.09 | −0.11 | −0.06 |
| PTS | +0.17 | +0.17 | +0.24 | +0.18 | +0.02 |
| EBC | +0.40 | +0.29 | +0.25 | +0.26 | −0.14 |
| ETtoday | +0.33 | +0.42 | +0.40 | +0.28 | −0.06 |
| TVBS | +0.33 | +0.48 | +0.42 | +0.34 | +0.01 |
| United Daily News | +0.56 | +0.50 | +0.49 | +0.44 | −0.12 |
| The Storm Media | +0.73 | +0.61 | +0.57 | +0.53 | −0.20 |
| China Times | +0.83 | +0.82 | +0.72 | +0.64 | −0.19 |
| CTi News | — | +0.96 | +0.88 | +0.66 | −0.30 |

**Table 8.3.** KMT − DPP on live articles, raw weekly means. Change is the last week minus the first. CTi News joined live collection on 12 November.

- **The order holds.** All four weeks give the same order as the historical sample (§10): FTV and SET at the DPP end, China Times and CTi at the KMT end, CNA and PTS near zero.
- **Short swings follow single news events and fade within days.** FTV and SET moved about 0.24 towards the middle in the second week because their DPP scores dipped on 9–12 November, when the most negative articles were about singer Lo Ta-yu's criticism of Tsai Ing-wen and the DPP; in the third week they were back near their first-week level. The KMT-leaning outlets' KMT score dipped on 17–20 November (+0.20 against +0.31 for the period), when the most negative articles were DPP rebuttals in the dispute over solar panels at reservoirs, and a KMT branch disciplining Taipei city councillor Chin Hui-chu. It dipped again on 25–26 November (+0.15 against +0.30), when the most negative articles reported the DPP's attacks in the last days of the campaign: the cancelled venue for Puma Shen's eve-of-poll rally, the DPP's rebuttals in the dispute over claims that Shen took Soros money, and President Lai's and Premier Cho's rally speeches.
- **The KMT-leaning outlets read lower in the fourth week** (CTi, China Times and The Storm Media by 0.19 to 0.30 against the first week). That week holds polling day and the day after, when each camp turned kinder to the other party, and the teacher check of the election week shows that the model under-scored the KMT-leaning outlets that week (§8.4), so this drop is mostly the model and the vote weekend.

| Data | Outlets | KMT: weekend − weekday | DPP: weekend − weekday |
|---|---|---:|---:|
| 2026 live, 4 weeks without 28–29 Nov | KMT-leaning | **+0.13** | +0.07 |
| | DPP-leaning | +0.07 | **+0.11** |
| Historical sample, campaign months | KMT-leaning | **+0.10** | +0.06 |
| | DPP-leaning | +0.15 | **+0.05** |
| Historical sample, other months | KMT-leaning | **+0.09** | +0.01 |
| | DPP-leaning | +0.05 | **+0.07** |
| Historical sample, teacher's labels | KMT-leaning | **+0.04** | +0.00 |
| | DPP-leaning | +0.11 | **+0.06** |

**Table 8.4.** Weekend coverage is friendlier. Bold marks the party each group leans towards. 95% intervals are in docs/campaign-weeks.md. Polling day (Saturday 28 November) and the day after are left out of the 2026 row (§8.4).

Both parties score higher on Saturdays and Sundays, in the 2026 live weeks and across the historical sample; with the teacher's own labels three of the four cells point the same way, by less. The party an outlet leans towards gains more at weekends in the 2026 live weeks and in ordinary historical months, and less clearly in past campaign months and the teacher's labels, so that part is tentative. One likely reason is that weekends carry fewer legislative clashes and more rallies, visits and local events. A week that is only partly collected and includes a weekend therefore reads high: read the newest week on the website once it is complete.

---

### 8.4 Polling day and after: a first look

The vote was on 28 November. By CNA's count, the KMT won 11 of the 22 mayor and county-magistrate seats, the DPP 10 and an independent 1. [docs/election-2026.md](docs/election-2026.md) gives the tables; live articles only, data to 29 November.

- **The order matches the 2022 local election.** Over the campaign, the 11 outlets with data in both years rank in nearly the same order as in October–November 2022 (Spearman 0.96).
- **In the final week the two camps drew apart, mostly on the KMT side.** The decision model shows 12 of 13 outlets moving towards the DPP over 23–27 November, but the teacher's own labels on the election-week sample (15 articles per outlet per day) disagree: KMT-leaning outlets became more favourable to the KMT (+0.18), DPP-leaning outlets slightly more favourable to the DPP (−0.07), and CNA and PTS moved towards the DPP (−0.20). The model barely moved the KMT-leaning outlets (+0.03) and overstated the DPP-leaning ones (−0.31), in line with its low KMT slope that week (0.73). Groups have 91 to 402 teacher-labelled articles; the direction follows the teacher.
- **On polling day and the day after, each camp was kinder to the other party.** DPP-leaning outlets scored the KMT 0.24 higher than over the campaign, and KMT-leaning outlets scored the DPP 0.17 higher (CTi +0.48, China Times +0.30), while scores for their own party held or fell. Coverage turned to victory and concession speeches and congratulations, and the gap between the parties narrowed at 12 of 13 outlets (PTS, with 31 articles, is the exception). Live collection lost about five hours on the evening of 29 November and recovered only part of it. Both days were a weekend, but the weekend effect (§8.3) is 0.05–0.15 for both parties, too small to explain this.
- **The negative coverage of the other party is mostly campaign sparring.** Over the campaign, 42–44% of strongly negative reports on the rival party have titles about attacks, controversies or investigations, and about 10% mention policy, records or plans. Only 9% of all political titles are about policy. When the title is about policy, each camp's tone towards the other party is far milder (−0.10 to −0.19, against about −0.70 for attack titles). Whether this leaves voters knowing candidates' controversies better than their records needs survey data, which this project does not have.
- **Over the three weeks after polling day (30 November – 20 December), the two media camps converged sharply under teacher labels.** Compared with the campaign (3–27 November), the average gap between KMT-leaning and DPP-leaning outlets narrowed from 1.41 to 0.83 points: KMT-leaning outlets fell from +0.55 to +0.14 (mainly KMT +0.18 → −0.14), DPP-leaning outlets moved from −0.85 to −0.69 (mainly DPP +0.43 → +0.23), and CNA and PTS stayed near zero (−0.13 → −0.16). Because the decision model drifted after the vote (§8.1), these post-election figures come from the teacher's own labels (1,325 articles; [docs/post-election-summary.md](docs/post-election-summary.md)).

## 9. What did not work

| Idea | Result | Our explanation |
|---|---|---|
| Decision model v0, raw expected stance | slope 0.45–0.57; cells shifted by −0.18 to −0.21 | Expected values pull toward the middle, and noise in the teacher's labels flattens the slope. Rebalancing the data did not fix it; calibration did (v1). |
| Calibrating by predicting the teacher from the model | the slope got smaller | That fit minimises error on each article and so shrinks averages toward the mean. We use the inverse fit (5.2). |
| TPP stance from the decision model | slope 0.51 before calibration; errors on single articles of 0.66 after | Too few training articles mention the TPP. TPP stays with the LLM labels. |
| Word-based method as an outlet ranking | rankings disagree between legislative terms (−0.22 to 0.50) | Written questions carry few partisan words, news is short, and character n-grams are coarse. Kept as a weak check. |
| Refitting the stance calibration on live weeks | held-out shift unchanged or worse | The live shift varies from week to week; a fixed linear map cannot follow it. |
| Gemini 3.5 Flash-Lite as a juror | only 78% of press releases correct | Used only for ranking checks. |
| Facebook posts, Threads, Dcard, TikTok | not collected | Login walls, robots.txt bans, bot checks, or research access limited to other regions or to institutions. Only Meta's Ad Library is collected (§3.3). |

**Table 9.1.** Ideas we tested and rejected.

---

## 10. Results

The website shows every outlet and party month by month, with intervals and events: **https://chih-kai-wang.github.io/tw-media-lean/**. Table 10.1 summarises it.

| Outlet | 2012–15 | 2016–19 | 2020–23 | 2024 – Sep 2026 |
|---|---:|---:|---:|---:|
| FTV News 民視 | −0.37 | −0.76 | −0.99 | −1.36 |
| SET News 三立 | −0.78 | −0.67 | −0.66 | −0.89 |
| Liberty Times 自由時報 | −0.73 | −0.37 | −0.38 | −0.50 |
| CNA 中央社 | +0.06 | −0.23 | −0.29 | −0.23 |
| Mirror Media 鏡週刊 | — | +0.00 | −0.10 | −0.16 |
| PTS 公視 | −0.15 | −0.02 | −0.04 | −0.01 |
| TVBS | −0.20 | +0.07 | +0.16 | +0.18 |
| EBC News 東森 | — | +0.03 | +0.23 | +0.22 |
| ETtoday | −0.05 | +0.15 | +0.32 | +0.26 |
| United Daily News 聯合報 | −0.15 | +0.22 | +0.36 | +0.39 |
| China Times 中國時報 | +0.14 | +0.47 | +0.73 | +0.64 |
| The Storm Media 風傳媒 | −0.07 | +0.17 | +0.60 | +0.64 |

**Table 10.1.** KMT score minus DPP score (positive: the KMT is presented more favourably). Each value is the smoothed monthly mean, weighted by articles, from the decision model v1 trend fit of 11 November 2026. The fit covers 117,728 political articles mentioning the KMT and 130,392 mentioning the DPP. "—" means fewer than 30 articles. The last column stops at September 2026, before the data boundary of §8.2. United Daily News 2012–15 covers 2015 only. FTV News changes source between 2017 (Internet Archive) and 2019 (its own site), and its score drops by about 0.6 across that gap; how much of the drop is the change of source is not yet known.

**CTi News**, January to September 2026: KMT +0.03, DPP −0.45, gap +0.48 (1,435 articles mentioning the KMT), between United Daily News and The Storm Media in the same months, and with the same pattern of a neutral KMT score and a negative DPP score. CTi has no politics section, so its sample is political articles from its main-news section (§3.1). Since 10 November the weekly drift batches include CTi articles, so the teacher labels a sample of CTi every week.

Read the table with these points in mind:

- **It is a position on a defined scale**: how favourably articles present each party, as judged by a language model. It measures presentation only.
- **The labels come from one LLM**, checked as in §6. The ranking holds across four models, but some outlets depend on the model, for example Liberty Times and PTS (§6.3).
- **The labeller favours the KMT label by about 0.07** for the same content (§6.2). This is not subtracted from the table.
- **Government and opposition.** The KMT governed in 2012–15 and the DPP from 2016. Most outlets move toward the KMT after 2016, and part of that is the general tendency to criticise whoever governs.
- **Topics are not controlled.** An outlet that covers more scandals will score lower for the party involved.

### 10.1 Other patterns

[docs/findings.md](docs/findings.md) lists patterns beyond the ranking. They use the historical sample only (to September 2026), and are checked against the teacher's own labels and against a fixed set of six outlets present every year.

1. **Outlets lean mainly by covering the other party badly.** The KMT-leaning outlets are about neutral on the KMT; their gap comes almost entirely from negative DPP coverage (China Times: KMT +0.01, DPP −0.62). The DPP-leaning outlets are clearly negative on the KMT and only mildly positive on the DPP (FTV News: −1.03 and +0.33). No outlet presents the KMT clearly positively on average.
2. **The lean holds within every topic.** Giving every outlet the same mix of topics changes no outlet's gap by more than 0.05, and the outlets are about as far apart within every topic.
3. **Opinion pieces lean 1.4–3 times more than news, again through the other party.** Under the teacher's labels, most of The Storm Media's lean comes from its commentary.
4. **The outlets drew apart around 2018–2019, about three years after the 2016 change of government.** Among the six outlets, the spread of KMT − DPP was 0.3–0.4 in 2014–2017 and 0.55–0.70 from 2019.
5. **The governing party is presented worse.** The average gap moved by about 0.3 between KMT and DPP government, about 0.15 per party, gradually over several years.
6. **The model finds known events by itself.** The months in which all outlets moved together match, among others, the 2017 fight over the infrastructure budget, the August 2017 blackout and the June 2023 #MeToo cases.

Two observations did not survive the checks: a peak of polarisation in July 2025 depends on which outlets are counted, and FTV News's drop between 2017 and 2019 coincides with its change of data source (Table 10.1).

---

## 11. Not done yet

- **Money flows (Method F).** Government procurement, government advertising, political donations and ownership records are collected ([docs/money-sources.md](docs/money-sources.md)). One finding so far: these media companies made no corporate political donations in the open records, while candidates and parties paid them about NT$638 million in 2016–2025, mostly for advertising. Money also flows from the outlets to Meta. From November 2019 to 17 December 2026, the two main Facebook pages of United Daily News (udn.com and 聯合報) have paid about NT$9.1 million for ads that Meta files under social issues, elections or politics, more than the DPP's central page (NT$4.9 million) and the KMT's (NT$2.3 million). Mirror Media (NT$3.4 million), FTV (NT$3.3 million) and SET (NT$1.7 million) follow; CNA has no such ads. The ads mix two things: paid promotion of the outlet's own political news (FTV's pages promoted campaign stories in November 2026), and sponsored content for companies and government bodies, such as sustainability features and road-safety campaigns, which Meta also files as issue ads ([docs/meta-ads.md](docs/meta-ads.md)). The event study linking money to coverage is planned for January 2027.
- **Release of the model and data** on Hugging Face, and a technical report.
- **TPP scores** from the decision model.
- **Social platforms** in the results.

---

## Appendix A. Reproducing the results

**Install.** Install [uv](https://docs.astral.sh/uv/) (Python 3.12+), then:

```bash
uv sync                  # collection and analysis
uv sync --extra train    # also the decision model (PyTorch, transformers)
uv run pytest
```

**Collect.**

```bash
uv run twmedia collect                    # live: news sites, YouTube, PTT, LINE TODAY
uv run twmedia history cna ltn ettoday    # monthly historical sample; resumable
uv run twmedia status
```

Records go to `data/raw/<source>/<YYYY-MM-DD>.jsonl`. The `data/` folder is not in git, and article text is not redistributed. YouTube needs `YOUTUBE_API_KEY` in `.env`.

**Label.** This step needs a Google Cloud project with Vertex AI; the project settings go in `.env` (see `scripts/vertex_batch.py`).

```bash
uv run python scripts/vertex_batch.py build history
uv run python scripts/vertex_batch.py submit history
uv run python scripts/vertex_batch.py fetch history
```

**Train and score.** Training was run on a Kaggle GPU.

```bash
python scripts/train_decision_model.py --base ckiplab/bert-base-chinese --epochs 3
uv run --extra train python scripts/calibrate_stance.py data/models/tw-media-lean-v1
uv run --extra train python scripts/predict_decision_model.py --model data/models/tw-media-lean-v1 --sources "hist_*" --political-only
uv run --extra train python scripts/predict_decision_model.py --model data/models/tw-media-lean-v1 --sources "news_*"
```

**Trends and website.**

```bash
uv run python scripts/fit_trends.py --labels model
uv run python scripts/fit_trends.py --labels model --period week --since 2026-08-01
uv run python scripts/export_site.py      # writes docs/assets/trends.json
```

The website is the single file `docs/index.html`, served by GitHub Pages. To preview it locally, run `python3 -m http.server --directory docs`.

## Appendix B. Where each part lives in the code

| Section | Files |
|---|---|
| §3 collection | `src/twmedia/collectors/` (`news.py`, `history.py`, `youtube.py`, `ptt.py`, `line_today.py`), `src/twmedia/http.py`, `config/sources.yaml` |
| §4 labelling | `src/twmedia/annotate.py` (prompt from the codebook), `scripts/vertex_batch.py` |
| §5 decision model | `scripts/train_decision_model.py`, `calibrate_stance.py`, `predict_decision_model.py`, `compare_model_cells.py` |
| §6 checks | `scripts/swap_test.py`, `compare_jurors.py`, `compare_prompts.py`, `jury_disagreements.py`, `phrase_baseline.py`, `report_bulk.py`; `config/politicians.yaml` |
| §7 trends | `src/twmedia/trend.py`, `scripts/fit_trends.py`, `config/events.yaml` |
| §8 election | `scripts/monitor_drift.py`, `recalibrate_stance.py`, `check_source_switch.py`, `campaign_weeks.py`, `election_wrapup.py`, `post_election_summary.py` |
| §10 website | `scripts/export_site.py`, `docs/index.html` |
| §10.1 other patterns | `scripts/findings.py` |
| §11 money | `scripts/money/`; Meta Ad Library: `scripts/meta_adlibrary.py`, `meta_report_download.py`, `meta_ads_report.py` |

**Technical settings.** BERT base Chinese (CKIP), maximum 512 characters, 3 epochs, learning rate 3 × 10⁻⁵, batch 16. LLM labels come from Vertex AI batch prediction with JSON output. The trend model uses a Kalman filter and RTS smoother, with $\tau$ chosen on a grid by marginal likelihood and an event variance multiplier of 25.

## Appendix C. How the project was run

The project was carried out by AI coding agents (Claude Code sessions) under the supervision of the human owner, who set the goals, approved spending and public actions, and made the final decisions. Pass criteria and alert thresholds were written down before the results they judge (§5.3, §8.1). Day-to-day records are in [PLAN.md](PLAN.md) and the files in [docs/](docs/).

## Licence and data use

The code is under the [MIT licence](LICENSE). The derived data and model will carry their own licences when released. Article text is not redistributed. United Daily News reserves AI uses in its robots.txt; it is included as non-commercial academic research and disclosed here. Privacy policy: [docs/privacy.md](docs/privacy.md).

## References

- Gentzkow, M. & Shapiro, J. (2010). What drives media slant? *Econometrica*.
- Gentzkow, M., Shapiro, J. & Taddy, M. (2019). Measuring group differences in high-dimensional choices. *Econometrica*.
- Di Tella, R. & Franceschelli, I. (2011). Government advertising and media coverage of corruption scandals. *AEJ: Applied*.
- Gilardi, F., Alizadeh, M. & Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. *PNAS*.
- Martin, A. & Quinn, K. (2002). Dynamic ideal point estimation via MCMC. *Political Analysis*.
- Reuters Institute, [Digital News Report 2026: Taiwan](https://reutersinstitute.politics.ox.ac.uk/digital-news-report/2026/taiwan).

---

<a id="繁體中文"></a>

# 台灣新聞媒體如何呈現國民黨與民進黨（2012–2026）

**公開、可重現的研究 · 程式碼、方法與初步結果 · [網站](https://chih-kai-wang.github.io/tw-media-lean/)**

> **狀態（2026 年 12 月 20 日，觀測結案）**：2026 年九合一選舉於 11 月 28 日投票，即時觀測原訂至 12 月 28 日，已提前於 12 月 20 日收尾結案。選戰與選後三週的整理見 8.4 節與 [docs/post-election-summary.md](docs/post-election-summary.md)。分數描述的是新聞怎麼呈現各政黨。

## 摘要

本專案量化台灣 13 家新聞媒體 2012 至 2026 年間每個月如何呈現國民黨與民進黨，附不確定區間，只用公開資料與任何人都能重跑的方法。

大型語言模型（LLM）Gemini 3.8 Flash 在看不到媒體名稱的情況下讀約 1.4 萬篇文章，替每個政黨打 −2（很負面）到 +2（很正面）的分數。接著訓練一個小型中文模型模仿這些分數，由它替其餘文章評分：目前共 561,173 篇，其中 371,847 篇是政治新聞。最後用隨機漫步模型平滑每家媒體的月平均。

標籤用幾種方式檢查。各黨自己的新聞稿應該被判為對自己有利，實際上國民黨新聞稿判對 90%、民進黨新聞稿判對 94%。把文章中的黨名對調，分數應該跟著對調，剩下的偏差是 4 分量尺上的 0.07 分。另外三個不同公司的模型對媒體的排序幾乎相同（排名相關 0.96–0.99）。

各媒體的位置從民視（2024–26 年民進黨較受正面呈現，差 1.36 分）分布到中國時報與風傳媒（國民黨較受正面呈現，差 0.64 分）。

## 目錄

1. [前言](#1-前言)
2. [背景知識](#2-背景知識)
3. [資料](#3-資料)
4. [用語言模型標註](#4-用語言模型標註)
5. [決策模型](#5-決策模型)
6. [標籤的檢驗](#6-標籤的檢驗)
7. [隨時間的變化](#7-隨時間的變化)
8. [觀測 2026 年選舉](#8-觀測-2026-年選舉)
   - [8.3 選戰期間的週資料](#83-選戰期間的週資料)
   - [8.4 投票日與選後：初步整理](#84-投票日與選後初步整理)
9. [沒有用的做法](#9-沒有用的做法)
10. [結果](#10-結果)
   - [10.1 其他規律](#101-其他規律)
11. [還沒完成的部分](#11-還沒完成的部分)
- [附錄 A 重現結果](#附錄-a-重現結果)
- [附錄 B 各部分在程式碼中的位置](#附錄-b-各部分在程式碼中的位置)
- [附錄 C 專案的運作方式](#附錄-c-專案的運作方式)
- [授權與資料使用](#授權與資料使用)
- [參考文獻](#參考文獻)

---

## 1. 前言

### 1.1 問題

台灣讀者常說某家媒體「偏藍」或「偏綠」，但這些說法很少被量測過。本專案問一個較窄、可以量測的問題：

> 在提到某個政黨的文章裡，這個政黨被呈現得多正面或多負面？2012 年以來有什麼變化？

兩個政黨各自評分，各有一條量尺。一家媒體可能對兩黨都嚴厲，也可能對兩黨都友善。民眾黨也有標註，但它的分數還不夠可靠，暫不公開（第 5.3 節）。

### 1.2 為什麼難

1. **沒有標準答案。** 沒有人替數十萬篇台灣新聞，就各政黨被呈現的方式打過分。
2. **規模。** 13 家媒體、15 年的文章，多到不可能全部讀完，也無法以合理成本全部送給大型模型。
3. **存檔不完整。** 各家保留舊文章的時間不同，Internet Archive 也只存了一部分，所以有些媒體晚於 2012 年才有資料（表 3.1）。
4. **誰執政有影響。** 執政黨是多數政策新聞的主角，也承受多數批評。2016 年 5 月以前由國民黨執政，之後由民進黨執政，所以跨過 2016 年的變化，一部分反映的是政黨輪替。

### 1.3 我們的做法

```
     新聞網站，2012–2026                       政黨新聞稿
  （每月隨機抽樣＋即時收集）                  （已知立場：錨點）
                 │                                   │
                 ▼                                   │
   LLM 標註約 1.4 萬篇  ◄────────────────────────────┘
   （看不到媒體名稱，固定的標註規則）
                 │                      檢驗：錨點、政黨對調、
                 │                      另外三個 LLM、改寫提示詞、
                 ▼                      不用 LLM 的用語方法
   小型中文模型學著模仿 LLM
                 │
                 ▼
   替所有抽樣文章評分（561,173 篇）
                 │
                 ▼
   隨機漫步模型平滑每個「媒體 × 政黨 × 月」，
   附 95% 區間與已知事件（政黨輪替、經營者變更）
                 │
                 ▼
   網站、資料檔、報告
```

---

## 2. 背景知識

**立場。** 每篇文章對提到的每個政黨，標一個 −2（強烈負面）到 +2（強烈正面）的整數，0 表示中立或正負平衡。規則在 [docs/codebook.md](docs/codebook.md)。最重要的原則是：標的是文章怎麼呈現該黨：平實報導一件醜聞、並給該黨回應空間，是 −1；用帶情緒的字眼、只呈現單方說法，才是 −2。

**媒體分數。** 某家媒體在某段期間對某黨的分數，是它提到該黨的文章的平均立場。下文使用的摘要是「國民黨分數減民進黨分數」：正值表示國民黨被呈現得比民進黨正面。

**用語言模型標註。** 大型語言模型能照著寫好的標註規則判斷文字，成本只有人工標註的一小部分（Gilardi et al., 2023）。它也可能帶有自己的偏誤，所以才有第 6 節。

**蒸餾。** 每篇文章都送給大型模型，每次都要花錢。改用大型模型的標籤訓練一個小模型（BERT，約 1 億個參數）。小模型之後執行不用花錢，同一篇文章每次也給出相同答案。

**校準。** 這樣訓練出來的模型，分數容易被拉向中間。校準是擬合一條直線，把小模型的分數對回大型模型的量尺（第 5.2 節）。

---

## 3. 資料

### 3.1 媒體

| 媒體 | 最早資料 | 歷史資料來源 |
|---|---|---|
| 中央社 | 2012 | 自家網站；2014-07 以前用 Internet Archive |
| 自由時報 | 2012 | 自家網站 |
| 聯合報 | 2015 | Internet Archive（2015 年以前的路徑被聯合報的 robots.txt 排除） |
| 中國時報 | 2012 | 自家網站 |
| ETtoday | 2012 | 自家網站 |
| TVBS | 2013 | 自家網站 |
| 三立 | 2013-10 | 自家網站 |
| 民視 | 2012 | 2017 年以前用 Internet Archive；2019 年起用自家網站；缺 2018 年 |
| 東森 | 2018-03 | 自家網站 |
| 公視 | 2012 | 自家網站 |
| 風傳媒 | 2014 | 自家網站 |
| 鏡週刊 | 2016-11 | Internet Archive |
| 中天（2026-11-12 加入） | 2024-07 | 2024-07 到 2025-12 用 Internet Archive（ctinews.com），2026-01 起用自家網站的每月 sitemap；沒有政治版，從「要聞」版依關鍵字抽政治新聞；更早的中天快點TV（2013-12 到 2024-06）正在從 Internet Archive 收集 |

**表 3.1** 各家媒體。中天於 2026 年 11 月 12 日加入。中天新聞台在 2020 年 12 月失去執照，中天新聞網的文章清單只回溯到 2026 年 1 月，所以 2024 年 7 月到 2025 年底的文章來自 Internet Archive，每月最多 100 篇政治新聞；更早的中天快點TV（2013 年 12 月起）仍在收集。中天出現在網站與第 10 節，表 10.1 沒有它。細節見 [docs/collection-status.md](docs/collection-status.md) 與 [docs/archive-url-schemes.md](docs/archive-url-schemes.md)。

### 3.2 兩種收集方式

- **歷史抽樣（到 2026 年 9 月）**：每家媒體每個月隨機抽至多 300 篇政治新聞。各月份輪流抽，中途停止時，各月仍平均分布。
- **即時收集（2026 年 10 月 31 日起）**：每小時從各家 sitemap 讀取最新文章，各版面都收。

兩種方式收到的文章不同，第 8.2 節說明這對趨勢的影響。

社群平台（YouTube、PTT、LINE TODAY）也有收集，但還沒放進結果。

### 3.3 收集原則

- 使用誠實的 User-Agent，遵守 robots.txt，每個網站每秒至多一個請求。
- 不登入，也不繞過封鎖或機器人驗證；被封鎖的來源就停止收集。
- robots.txt 的唯一例外是 Meta 廣告檔案庫：這是公開的透明度資料庫，robots.txt 禁止一切自動存取，官方 API 又要另行身分驗證，所以我們用開源工具讀取公開網頁與可下載的報告，不登入，每 15 秒一頁（[docs/meta-ads.md](docs/meta-ads.md)）。
- robots.txt 標示 `ai-train=no` 的來源（PTT、中央社）可以標註與評分，但不用來訓練模型。
- 不轉載新聞全文，只公開網址、標題、標籤與彙總結果。討論平台的帳號一律雜湊（[docs/privacy.md](docs/privacy.md)）。

---

## 4. 用語言模型標註

每篇文章連同固定的標註規則（[docs/codebook.md](docs/codebook.md)）送給模型，不附媒體名稱。模型回傳 JSON，內容包括：

- 這篇是否與台灣政治有關；
- 文章類型與主要議題；
- 三個政黨各自是否被提及、份量（0–3）、是否直接引述該黨人士、立場（−2 到 +2）。

**為什麼用語言模型。** 作者沒有自己動手標註，原因有兩個：作者擔心自己的標註會帶入個人的主觀政治傾向，而這正是本研究要量測的東西；一個人的人力也不足以標註數萬篇文章。因此改用語言模型，並找來不同公司、不同家族的模型，彼此對照檢查。

主要的標註模型（下稱「老師」）是 **Gemini 3.8 Flash**，以 Google Cloud Vertex AI 批次工作執行。它標了 13,920 篇新聞與新聞稿作為訓練資料，在各媒體與各時期之間平衡抽樣。選舉期間，它每週也標一批即時文章（第 8.1 節）。

另外三個模型標了同一批 2,836 篇作為檢驗（第 6.3 節）：Gemini 3.5 Flash-Lite（Google）、gpt-oss-120b（OpenAI，開放權重）、Llama 4 Maverick（Meta，開放權重）。研究設計允許至多一個中國公司的模型，但當時 Vertex AI 上沒有可用的，所以沒有納入。

---

## 5. 決策模型

### 5.1 架構

決策模型是 `ckiplab/bert-base-chinese`，每個標註問題接一個小分類頭，讀每篇文章的前 512 字。訓練 3 輪，訓練集 11,106 篇、驗證集 1,342 篇，另留 1,472 篇當測試集，依文章切分。

訓練樣本依 1/√（該媒體 × 時期的篇數）加權，避免大媒體主導；立場類別也加權。每個分類頭的機率都在驗證集上做溫度校準。

### 5.2 立場量尺校準

模型對五個立場值各輸出一個機率，原始分數 $x$ 是期望值：

```math
x = \sum_{k=-2}^{2} k \, p_k \qquad (5.1)
```

在驗證集上，對每個政黨擬合原始分數與老師標籤 $t$ 的直線，再反解：

```math
x = c + d\,t \quad\Rightarrow\quad \text{校正分數} = \frac{x - c}{d} \qquad (5.2)
```

這個方向的擬合，讓校正後的分數在每個群組的平均都與老師一致，這正是媒體平均需要的。反方向的擬合（用 $x$ 預測 $t$）會讓每篇的誤差最小，但把所有平均拉向中間（第 9 節）。

### 5.3 測試結果

達標標準在訓練前就已寫下：兩黨的平均偏移都小於 0.03，斜率都大於 0.8。

| 政黨 | 篇數 | 偏移（模型 − 老師） | 斜率 | 平均絕對差 | 使用 |
|---|---:|---:|---:|---:|---|
| 國民黨 | 886 | −0.008 | 0.96 | 0.44 | 是 |
| 民進黨 | 1,028 | −0.019 | 0.93 | 0.41 | 是 |
| 民眾黨 | 183 | −0.034 | 1.17 | 0.66 | **否** |

**表 5.1** 決策模型 v1 在測試集上與老師的比較（[docs/decision-model.md](docs/decision-model.md)）。

民眾黨不使用：測試文章只有 183 篇，校準時量尺要放大將近三倍，單篇誤差變得很大。

在兩黨各至少 30 篇的「媒體 × 時期」格子上（38 格），模型的「國民黨 − 民進黨」與老師的排名相關為 0.96，平均絕對差 0.15，整體偏移 −0.01。單篇分數的雜訊比老師大，這個模型是用來算數百篇文章的平均。

---

## 6. 標籤的檢驗

標籤用任何人都能重跑的方式檢驗。

### 6.1 已知立場錨點

政黨自己的新聞稿應該對自己正面。2012–2026 年間，老師把 996 篇國民黨新聞稿中的 893 篇（90%）、988 篇民進黨新聞稿中的 924 篇（94%）判為對自己黨正面，兩黨執政期都是如此（[docs/bulk-annotation.md](docs/bulk-annotation.md)）。新聞稿比新聞立場鮮明，所以這是準確率的上限。

### 6.2 政黨對調測試

先用 301 位政治人物的名單，把人名換成帶黨籍的代號（例如「國民黨籍人士甲」），再把所有國民黨字詞與對應的民進黨字詞互換。內容不變，只有黨派標籤相反。沒有偏誤的標註者，對調版給民進黨的分數，應該等於原版給國民黨的分數。

```math
\text{標籤效應} = \tfrac12\big[(s'_{\text{DPP}} - s_{\text{KMT}}) + (s_{\text{DPP}} - s'_{\text{KMT}})\big] \qquad (6.1)
```

其中 $s$ 是原版分數，$s'$ 是對調版分數。正值表示偏向民進黨標籤，負值表示偏向國民黨標籤。

| 模型 | 標籤效應 | 95% 區間 | 篇數 |
|---|---:|---|---:|
| Gemini 3.8 Flash（老師） | −0.07 | [−0.10, −0.03] | 478 |
| gpt-oss-120b | +0.01 | [−0.03, +0.05] | 465 |
| Llama 4 Maverick | −0.06 | [−0.11, −0.02] | 486 |

**表 6.1** 政黨對調測試（[docs/swap-test.md](docs/swap-test.md)、[docs/jury-agreement.md](docs/jury-agreement.md)）。

同樣的內容標成國民黨時，老師平均多給約 0.07 分。這個偏誤確實存在但很小：各媒體之間相差約 2 分（表 10.1）。

### 6.3 其他模型

在同一批 2,836 篇上，逐篇的一致程度中等：四個模型的 Krippendorff's α，國民黨 0.65、民進黨 0.71。但媒體排序幾乎相同：與老師的排名相關，Gemini 3.5 Flash-Lite 0.99、gpt-oss 0.96、Llama 4 0.98。兩端（民視、三立對中國時報、聯合報）在每個模型下都一樣。

有些媒體的位置取決於模型。自由時報在 Gemini 下明顯偏民進黨（−0.50），在 gpt-oss 下接近中間（−0.06）；公視在 Gemini 下接近中間（+0.02），在 Llama 4 下偏民進黨（−0.44）。

三個主要模型意見相差 2 分以上的文章列在 [docs/jury-disagreements.md](docs/jury-disagreements.md)，占國民黨判斷的 4%、民進黨判斷的 3%。

### 6.4 改寫提示詞

在 595 篇文章上，把標註規則換一種措辭、政黨順序倒過來、量尺改為由正到負描述。老師幾乎不受影響：α 0.84–0.96，媒體排名相關 0.99。開源模型變動較大（排名相關 0.85 與 0.81），幅度和它們彼此之間的差異相近（[docs/prompt-sensitivity.md](docs/prompt-sensitivity.md)）。

### 6.5 不用任何語言模型的方法

仿照 Gentzkow & Shapiro (2010)，從立委質詢中找出最能區分國民黨與民進黨立委的詞，再數各媒體較常用哪一邊的詞。它能正確區分新聞稿，但對媒體的排序在不同屆期之間不一致，與 LLM 的排名相關也只有 −0.08 到 0.53。因此只當作弱檢查（[docs/phrase-baseline-comparison.md](docs/phrase-baseline-comparison.md)）。

---

## 7. 隨時間的變化

每家媒體、每個政黨的月平均立場 $y_t$，視為一個緩慢移動的真實水準 $\mu_t$ 加上雜訊：

```math
\mu_t = \mu_{t-1} + \eta_t,\quad \eta_t \sim N(0,\ \tau^2 \cdot \text{jump}_t); \qquad y_t = \mu_t + \varepsilon_t,\quad \varepsilon_t \sim N(0,\ v_t) \qquad (7.1)
```

- $v_t$ 是該月平均的變異數：文章之間的離散程度除以篇數。文章少的月份，區間較寬。
- $\tau$ 以最大概似選出。
- 用卡爾曼濾波加 RTS 平滑，求出每個月的精確平均與 95% 區間；沒有文章的月份由隨機漫步銜接。

**已知事件。** $\text{jump}_t$ 平常是 1，有已知事件的月份是 25。這些月份允許的變動是平常的 5 倍，但不指定方向，也不保證會有變動。事件依 `config/events.yaml` 的固定規則選出：2016 年 5 月 20 日政黨輪替、控制者變更，以及沒有控制股東的媒體更換董事長。

拿掉事件後，各媒體的整體排序不變（排名相關 1.00），任何一個月的平均變動都不超過 0.07（[docs/trend-model.md](docs/trend-model.md)）。不含事件的版本另外保留，給之後的資金關聯分析使用，這樣在那裡找到的變化不能歸咎於模型。

---

## 8. 觀測 2026 年選舉

### 8.1 每週漂移檢查

模型訓練之後才刊出的文章，可能和訓練資料不同，例如出現新的候選人或新的議題。選戰期間每週從即時文章中，每家媒體每天抽約 5 篇給老師標註，在同一批文章上比較模型與老師。警示門檻在第一週之前就已訂定：偏移絕對值大於 0.10，或斜率小於 0.70。連續兩週超過門檻才處理。

| 週 | 政黨 | 篇數 | 偏移 | 斜率 | 警示 |
|---|---|---:|---:|---:|---|
| 10/28–11/02（僅測試切分） | 國民黨 | 44 | +0.163 | 0.77 | 是 |
| | 民進黨 | 54 | −0.168 | 0.86 | 是 |
| 11/03–11/06 | 國民黨 | 170 | +0.033 | 0.80 | 否 |
| | 民進黨 | 186 | +0.001 | 0.86 | 否 |
| 11/07–11/09 | 國民黨 | 133 | +0.146 | 0.68 | 是 |
| | 民進黨 | 145 | −0.018 | 0.80 | 否 |
| 11/10–11/15 | 國民黨 | 271 | +0.059 | 0.78 | 否 |
| | 民進黨 | 298 | −0.075 | 0.80 | 否 |
| 11/16–11/22 | 國民黨 | 331 | +0.065 | 0.76 | 否 |
| | 民進黨 | 360 | −0.034 | 0.76 | 否 |
| 11/23–11/29 | 國民黨 | 975 | +0.065 | 0.73 | 否 |
| | 民進黨 | 1,078 | −0.051 | 0.82 | 否 |
| 11/30–12/06 | 國民黨 | 333 | +0.141 | 0.57 | 是 |
| | 民進黨 | 319 | −0.188 | 0.65 | 是 |
| 12/07–12/13 | 國民黨 | 290 | +0.066 | 0.51 | 是 |
| | 民進黨 | 310 | −0.133 | 0.61 | 是 |
| 12/14–12/20 | 國民黨 | 257 | +0.102 | 0.58 | 是 |
| | 民進黨 | 262 | −0.104 | 0.72 | 是 |

**表 8.1** 即時文章上的漂移（[docs/drift-monitor.md](docs/drift-monitor.md)）。

選戰期間（11/10–11/29）國民黨偏移維持在門檻內（+0.059 至 +0.065），但選舉週斜率（0.73）已接近警示線。選後三週（11/30–12/20）兩黨皆連續觸發警示：國民黨斜率降至 0.51–0.58（偏移 +0.066 至 +0.141），民進黨偏移擴大為 −0.104 至 −0.188（斜率 0.61–0.72）。我們以 9 個即時批次執行 `scripts/recalibrate_stance.py` 逐週留出驗證，結果每一週的平均絕對差（MAE）均升高（國民黨 0.42–0.51 → 0.56–0.69；民進黨 0.39–0.47 → 0.46–0.61）。因此維持 `tw-media-lean-v1` 原校準，選後週變化以老師模型的直接標註結果為準（[docs/post-election-summary.md](docs/post-election-summary.md)）。

### 8.2 資料分界上的跳動

多數媒體的國民黨分數，在 2026 年 9 月（歷史抽樣）到 10 月（即時收集）之間往上跳。[docs/source-switch.md](docs/source-switch.md) 把這個跳動拆成幾個部分：

| 原因 | 幅度（各媒體中位數） |
|---|---|
| 整體跳動，國民黨，只看政治版 | +0.25（民進黨 +0.03） |
| 歷史抽樣中的選前固定上升，2014／2018／2022／2026 同月份 | +0.06／+0.11／+0.12／+0.24 |
| 同一個月比較兩種收集方式：2026 年 10 月（3 家）／11 月（10 家） | +0.08（−0.07）／+0.05（民進黨 −0.01） |
| 在即時文章上，模型對國民黨比老師寬鬆 | +0.08（民進黨 −0.05） |
| 即時收集包含其他版面 | 主要影響聯合報 |

**表 8.2** 趨勢在分界上往上跳的原因。

補齊 10 家媒體的 2026 年 11 月歷史抽樣後，純歷史抽樣本身的選前上升（+0.24）已占政治版跳動（+0.25）的絕大部分，11 月同月雙管道的純收集方式差異較小（中位數國民黨 +0.05、民進黨 −0.01）。網站在圖旁註明了這一點。

### 8.3 選戰期間的週資料

趨勢圖跨過 8.2 節的分界做平滑，所以分界附近的變化有一部分來自資料本身。[docs/campaign-weeks.md](docs/campaign-weeks.md) 只用即時收集的文章（10/31 起刊出），所有數字都來自同一種收集方式。表 8.3 是完整週（週一到週日）的原始平均。

| 媒體 | 11/02–11/08 | 11/09–11/15 | 11/16–11/22 | 11/23–11/29 | 變化 |
|---|---:|---:|---:|---:|---:|
| 民視 | −1.40 | −1.16 | −1.33 | −1.34 | +0.06 |
| 三立 | −0.96 | −0.72 | −0.85 | −0.78 | +0.18 |
| 自由時報 | −0.49 | −0.39 | −0.44 | −0.44 | +0.05 |
| 鏡週刊 | −0.47 | −0.41 | −0.41 | −0.26 | +0.21 |
| 中央社 | −0.05 | +0.01 | −0.09 | −0.11 | −0.06 |
| 公視 | +0.17 | +0.17 | +0.24 | +0.18 | +0.02 |
| 東森 | +0.40 | +0.29 | +0.25 | +0.26 | −0.14 |
| ETtoday | +0.33 | +0.42 | +0.40 | +0.28 | −0.06 |
| TVBS | +0.33 | +0.48 | +0.42 | +0.34 | +0.01 |
| 聯合報 | +0.56 | +0.50 | +0.49 | +0.44 | −0.12 |
| 風傳媒 | +0.73 | +0.61 | +0.57 | +0.53 | −0.20 |
| 中國時報 | +0.83 | +0.82 | +0.72 | +0.64 | −0.19 |
| 中天 | — | +0.96 | +0.88 | +0.66 | −0.30 |

**表 8.3** 即時文章上的「國民黨 − 民進黨」原始週平均。變化為最後一週減第一週。中天 11/12 才加入即時收集。

- **排序不變。**四週的排序都和歷史抽樣（第 10 節）相同：民視、三立在偏民進黨的一端，中國時報、中天在偏國民黨的一端，中央社、公視接近 0。
- **短期起伏對得上單一新聞事件，幾天內就消退。**第二週民視、三立往中間移了約 0.24 分，原因是兩家對民進黨的分數在 11/09–11/12 下降，這幾天分數最低的文章主要是歌手羅大佑批評蔡英文與民進黨的發言；第三週兩家回到接近第一週的位置。偏國民黨媒體的國民黨分數在 11/17–11/20 下降（+0.20，期間平均 +0.31），這幾天分數最低的文章主要是水庫光電板爭議中民進黨對國民黨的反擊，以及國民黨內部對秦慧珠的處分。11/25–11/26 又下降一次（+0.15，期間平均 +0.30），這幾天分數最低的文章主要是選前最後幾天民進黨對國民黨的攻擊：沈伯洋選前之夜場地被取消的爭議、「索羅斯補助」爭議中的反擊，以及賴清德、卓榮泰造勢時的批評。
- **偏國民黨的媒體第四週較低**（中天、中國時報、風傳媒比第一週低 0.19 到 0.30 分）。這一週包含投票日與隔天，各陣營對另一黨變得友善；選舉週的老師核對也顯示決策模型低估了偏國民黨媒體當週的分數（8.4 節），所以這個下降主要來自模型與投票週末。

| 資料 | 媒體 | 國民黨：週末 − 平日 | 民進黨：週末 − 平日 |
|---|---|---:|---:|
| 2026 即時，4 週，不含 11/28–29 | 偏國民黨 | **+0.13** | +0.07 |
| | 偏民進黨 | +0.07 | **+0.11** |
| 歷史抽樣，選前月份 | 偏國民黨 | **+0.10** | +0.06 |
| | 偏民進黨 | +0.15 | **+0.05** |
| 歷史抽樣，其他月份 | 偏國民黨 | **+0.09** | +0.01 |
| | 偏民進黨 | +0.05 | **+0.07** |
| 歷史抽樣，老師的標籤 | 偏國民黨 | **+0.04** | +0.00 |
| | 偏民進黨 | +0.11 | **+0.06** |

**表 8.4** 週末的報導比較友善。粗體為該組媒體偏好的政黨；95% 區間見 docs/campaign-weeks.md。投票日（11/28，週六）與隔天不列入 2026 年那一列（8.4 節）。

週六、週日刊出的政治新聞，兩黨的分數都比平日高，2026 年即時資料與整個歷史抽樣都是如此；用老師自己的標籤重算，四項中有三項方向相同，幅度較小。媒體偏好的那一黨週末上升較多，這在 2026 年即時資料與歷史上的平常月份看得到，在過去的選前月份與老師的標籤裡較不明顯，目前只算初步觀察。可能的原因是週末立法院的攻防較少，造勢、參訪與地方活動的報導較多。因此只收集了部分天數、又剛好包含週末的那一週，分數會偏高；網站上最新一週的數字，要等整週收齊後再看。

---

### 8.4 投票日與選後：初步整理

11 月 28 日投票。依中央社的整理，22 個縣市長中國民黨 11 席、民進黨 10 席、無黨籍 1 席。表格見 [docs/election-2026.md](docs/election-2026.md)；只用即時收集的文章，資料到 11 月 29 日。

- **排序和 2022 年地方選舉幾乎一樣。** 兩次選舉都有資料的 11 家，整個選戰期間的排序和 2022 年 10–11 月的相關為 0.96。
- **最後一週，兩個陣營的距離拉大，主要在偏國民黨的一側。** 依決策模型，11 月 23–27 日 13 家中有 12 家往民進黨方向移動；但選舉週抽給老師模型的文章（每家每天 15 篇），用老師自己的標籤算，偏國民黨的媒體更偏國民黨（+0.18），偏民進黨的媒體略為更偏民進黨（−0.07），中央社與公視往民進黨移動（−0.20）。決策模型給偏國民黨媒體的變化幾乎沒有（+0.03），給偏民進黨媒體的則過大（−0.31），和它這一週偏低的國民黨斜率（0.73）一致。每組有 91 到 402 篇老師標註，方向以老師的標籤為準。
- **投票日與隔天，各陣營對另一黨變得友善。** 偏民進黨的媒體給國民黨的分數比選戰期間高 0.24 分，偏國民黨的媒體給民進黨高 0.17 分（中天 +0.48、中國時報 +0.30），對自己偏好政黨的分數持平或下降。報導轉向勝選感言、敗選致詞與互相祝賀，13 家中有 12 家的兩黨分數差縮小（公視例外，只有 31 篇）。11 月 29 日晚間約五小時的即時收集中斷，事後只補回一部分。這兩天是週末，但週末效應（8.3 節）兩黨都只有 0.05–0.15 分，解釋不了這麼大的變化。
- **對另一黨的負面報導，主要是選戰中的攻防與爭議。** 選戰期間，對另一黨強烈負面的報導，42–44% 的標題是攻防、爭議或偵辦，提到政見、政績或規劃的約一成；全部政治新聞的標題只有 9% 談政見。標題談政見時，各陣營對另一黨的語氣溫和得多（−0.10 到 −0.19，攻防類標題約 −0.70）。選民是否因此比較熟悉候選人的爭議、比較不熟悉政績，需要調查資料才能檢驗，本研究沒有這類資料。
- **選後三週（11/30–12/20），老師標籤顯示兩陣營明顯收斂。** 相較選戰期間（11/03–11/27），偏國民黨媒體與偏民進黨媒體的平均差距由 1.41 分縮小至 0.83 分：偏國民黨媒體從 +0.55 降至 +0.14（主因國民黨 +0.18 → −0.14），偏民進黨媒體從 −0.85 移至 −0.69（主因民進黨 +0.43 → +0.23），中央社與公視幾乎持平（−0.13 → −0.16）。由於決策模型在選後三週觸發漂移警示（8.1 節），這段期間的變化以老師模型的直接標註為準（1,325 篇；[docs/post-election-summary.md](docs/post-election-summary.md)）。

## 9. 沒有用的做法

| 做法 | 結果 | 我們的解釋 |
|---|---|---|
| 決策模型 v0，直接用立場期望值 | 斜率 0.45–0.57；格子整體偏移 −0.18 到 −0.21 | 期望值會被拉向中間，老師標籤的雜訊也讓斜率變平。重新平衡資料沒有解決，校準才解決（v1）。 |
| 用模型分數預測老師分數來校準 | 斜率反而變小 | 這種擬合讓每篇的誤差最小，所以會把平均往中間壓。改用反向擬合（式 5.2）。 |
| 用決策模型給民眾黨立場 | 校準前斜率 0.51；校準後單篇誤差 0.66 | 提到民眾黨的訓練文章太少。民眾黨維持用 LLM 標籤。 |
| 用語方法排序媒體 | 不同屆期的排序互相矛盾（−0.22 到 0.50） | 書面質詢的黨派用語少、新聞篇幅短、字元 n-gram 太粗。保留為弱檢查。 |
| 用即時批次重新擬合立場校準 | 被留下那週的偏移不變或更大 | 即時文章的偏移每週不同，固定的直線跟不上。 |
| 讓 Gemini 3.5 Flash-Lite 當陪審員 | 新聞稿只判對 78% | 只用來檢驗排序，不列入陪審團。 |
| Facebook 貼文、Threads、Dcard、TikTok | 沒有收集 | 登入牆、robots.txt 禁止、機器人驗證，或研究管道只開放給其他地區或學術機構。Meta 平台只收集廣告檔案庫（§3.3）。 |

**表 9.1** 測試過但放棄的做法。

---

## 10. 結果

網站逐月呈現每家媒體、每個政黨的分數，附區間與事件：**https://chih-kai-wang.github.io/tw-media-lean/**。表 10.1 是摘要。

| 媒體 | 2012–15 | 2016–19 | 2020–23 | 2024–2026/09 |
|---|---:|---:|---:|---:|
| 民視 | −0.37 | −0.76 | −0.99 | −1.36 |
| 三立 | −0.78 | −0.67 | −0.66 | −0.89 |
| 自由時報 | −0.73 | −0.37 | −0.38 | −0.50 |
| 中央社 | +0.06 | −0.23 | −0.29 | −0.23 |
| 鏡週刊 | — | +0.00 | −0.10 | −0.16 |
| 公視 | −0.15 | −0.02 | −0.04 | −0.01 |
| TVBS | −0.20 | +0.07 | +0.16 | +0.18 |
| 東森 | — | +0.03 | +0.23 | +0.22 |
| ETtoday | −0.05 | +0.15 | +0.32 | +0.26 |
| 聯合報 | −0.15 | +0.22 | +0.36 | +0.39 |
| 中國時報 | +0.14 | +0.47 | +0.73 | +0.64 |
| 風傳媒 | −0.07 | +0.17 | +0.60 | +0.64 |

**表 10.1** 國民黨分數減民進黨分數（正值：國民黨被呈現得較正面）。每個數值是平滑後的月平均，依篇數加權，取自決策模型 v1 於 2026 年 11 月 11 日的趨勢擬合；涵蓋提到國民黨的政治新聞 117,728 篇、提到民進黨的 130,392 篇。「—」表示少於 30 篇。最後一欄到 2026 年 9 月為止，在第 8.2 節的資料分界之前。聯合報 2012–15 只有 2015 年。民視在 2017 年（Internet Archive）與 2019 年（自家網站）之間換了資料來源，分數在這個缺口前後下降約 0.6；其中多少來自來源改變，目前還不知道。

**中天**，2026 年 1–9 月：國民黨 +0.03、民進黨 −0.45，差距 +0.48（提到國民黨的 1,435 篇），同期介於聯合報與風傳媒之間，型態同樣是國民黨中性、民進黨負面。中天沒有政治版，樣本取自「要聞」版中的政治新聞（第 3.1 節）。11/10 起每週的漂移檢查批次都包含中天的文章，老師模型每週會標一部分中天的報導。

讀這張表時請注意：

- **這是在定義好的量尺上的位置**：由語言模型判斷的、文章呈現各政黨的正負程度。它只衡量呈現方式。
- **標籤來自單一 LLM**，並經過第 6 節的檢驗。排序在四個模型之間一致，但有些媒體的位置取決於模型，例如自由時報與公視（第 6.3 節）。
- **標註模型對國民黨標籤約多給 0.07 分**（第 6.2 節）。表中沒有扣除。
- **執政與在野。** 2012–15 年國民黨執政，2016 年起民進黨執政。多數媒體在 2016 年後往國民黨方向移動，其中一部分是「批評執政者」的一般傾向。
- **沒有控制議題。** 較常報導醜聞的媒體，涉事政黨的分數會較低。

### 10.1 其他規律

[docs/findings.md](docs/findings.md) 整理媒體排序以外的規律。只用歷史抽樣（到 2026 年 9 月），並用老師模型自己的標籤、以及每年都有資料的固定 6 家媒體重算檢查。

1. **傾向主要來自對另一黨的負面報導。** 偏國民黨的媒體對國民黨大約中性，差距幾乎全來自對民進黨的負面報導（中國時報：國民黨 +0.01、民進黨 −0.62）。偏民進黨的媒體對國民黨明顯負面，對民進黨只是微幅正面（民視：−1.03 與 +0.33）。沒有一家媒體對國民黨的平均是明顯正面的。
2. **傾向在每個議題裡都存在。** 讓每家媒體套用同一個議題比例，差距的變化都不超過 0.05；在每個議題裡，媒體之間的距離也差不多大。
3. **評論的傾向是新聞的 1.4 到 3 倍，同樣來自對另一黨更負面。** 老師標籤下，風傳媒的傾向大多來自評論。
4. **媒體之間的距離在 2018–2019 年拉大，比 2016 年政黨輪替晚了約三年。** 固定 6 家媒體「國民黨 − 民進黨」的標準差，2014–2017 年約 0.3–0.4，2019 年起為 0.55–0.70。
5. **執政黨被呈現得較差。** 從國民黨執政到民進黨執政，平均差距移動約 0.3，相當於每黨約 0.15 分，而且是逐年移動。
6. **模型自己找到了已知事件。** 所有媒體一起偏離的月份，對得上 2017 年前瞻條例的立法院衝突、2017 年 8 月大停電、2023 年 6 月 #MeToo 事件等。

有兩項觀察沒有通過檢查：2025 年 7 月的極化高峰取決於計入哪些媒體；民視 2017 到 2019 年間的下降與資料來源改變重疊（表 10.1）。

---

## 11. 還沒完成的部分

- **資金關聯（方法 F）。** 政府採購、政策宣導、政治獻金與所有權資料已經收集（[docs/money-sources.md](docs/money-sources.md)）。目前的一項發現：在公開紀錄中，這些媒體公司沒有營利事業政治獻金；反方向，2016–2025 年候選人與政黨付給它們約 6.38 億元，以宣傳支出為主。媒體也付錢給 Meta：2019 年 11 月到 2026 年 12 月 17 日，聯合報的兩個主要粉專（udn.com 聯合新聞網、聯合報）在被 Meta 歸為社會議題、選舉或政治類的廣告上花了約 910 萬元，多於民進黨中央粉專（約 491 萬元）與國民黨中央粉專（約 229 萬元）。其次是鏡週刊（約 342 萬元）、民視（約 325 萬元）、三立（約 168 萬元）；中央社沒有這類廣告。這些廣告包含兩類：媒體付費推廣自己的政治新聞（例如民視在 2026 年 11 月推廣選舉新聞），以及替企業或政府機關製作的贊助內容（例如永續專題、交通安全宣導），後者也被 Meta 歸為議題廣告（[docs/meta-ads.md](docs/meta-ads.md)）。連結資金與報導的事件研究預計 2027 年 1 月進行。
- 在 Hugging Face **公開模型與資料**，以及技術報告。
- 決策模型的**民眾黨分數**。
- 把**社群平台**納入結果。

---

## 附錄 A 重現結果

**安裝。** 先安裝 [uv](https://docs.astral.sh/uv/)（Python 3.12 以上），然後：

```bash
uv sync                  # 收集與分析
uv sync --extra train    # 另外安裝決策模型所需（PyTorch、transformers）
uv run pytest
```

**收集。**

```bash
uv run twmedia collect                    # 即時：新聞網站、YouTube、PTT、LINE TODAY
uv run twmedia history cna ltn ettoday    # 每月歷史抽樣，中斷後可接續
uv run twmedia status
```

紀錄存在 `data/raw/<來源>/<YYYY-MM-DD>.jsonl`。`data/` 不進 git，也不轉載原文。YouTube 需要在 `.env` 設定 `YOUTUBE_API_KEY`。

**標註。** 這一步需要一個啟用 Vertex AI 的 Google Cloud 專案，專案設定寫在 `.env`（見 `scripts/vertex_batch.py`）。

```bash
uv run python scripts/vertex_batch.py build history
uv run python scripts/vertex_batch.py submit history
uv run python scripts/vertex_batch.py fetch history
```

**訓練與評分。** 訓練在 Kaggle GPU 上執行。

```bash
python scripts/train_decision_model.py --base ckiplab/bert-base-chinese --epochs 3
uv run --extra train python scripts/calibrate_stance.py data/models/tw-media-lean-v1
uv run --extra train python scripts/predict_decision_model.py --model data/models/tw-media-lean-v1 --sources "hist_*" --political-only
uv run --extra train python scripts/predict_decision_model.py --model data/models/tw-media-lean-v1 --sources "news_*"
```

**趨勢與網站。**

```bash
uv run python scripts/fit_trends.py --labels model
uv run python scripts/fit_trends.py --labels model --period week --since 2026-08-01
uv run python scripts/export_site.py      # 寫出 docs/assets/trends.json
```

網站只有一個檔案 `docs/index.html`，由 GitHub Pages 提供。要在本機預覽，執行 `python3 -m http.server --directory docs`。

## 附錄 B 各部分在程式碼中的位置

| 章節 | 檔案 |
|---|---|
| 第 3 節 收集 | `src/twmedia/collectors/`（`news.py`、`history.py`、`youtube.py`、`ptt.py`、`line_today.py`）、`src/twmedia/http.py`、`config/sources.yaml` |
| 第 4 節 標註 | `src/twmedia/annotate.py`（由標註規則產生提示詞）、`scripts/vertex_batch.py` |
| 第 5 節 決策模型 | `scripts/train_decision_model.py`、`calibrate_stance.py`、`predict_decision_model.py`、`compare_model_cells.py` |
| 第 6 節 檢驗 | `scripts/swap_test.py`、`compare_jurors.py`、`compare_prompts.py`、`jury_disagreements.py`、`phrase_baseline.py`、`report_bulk.py`；`config/politicians.yaml` |
| 第 7 節 趨勢 | `src/twmedia/trend.py`、`scripts/fit_trends.py`、`config/events.yaml` |
| 第 8 節 選舉 | `scripts/monitor_drift.py`、`recalibrate_stance.py`、`check_source_switch.py`、`campaign_weeks.py`、`election_wrapup.py`、`post_election_summary.py` |
| 第 10 節 網站 | `scripts/export_site.py`、`docs/index.html` |
| 第 10.1 節 其他規律 | `scripts/findings.py` |
| 第 11 節 資金 | `scripts/money/`；Meta 廣告檔案庫：`scripts/meta_adlibrary.py`、`meta_report_download.py`、`meta_ads_report.py` |

**技術設定。** CKIP 的 BERT base 中文模型，最長 512 字，訓練 3 輪，學習率 3 × 10⁻⁵，批次 16。LLM 標籤來自 Vertex AI 批次預測，輸出 JSON。趨勢模型用卡爾曼濾波加 RTS 平滑，$\tau$ 以邊際概似在格點上選出，事件變異數倍數為 25。

## 附錄 C 專案的運作方式

本專案由 AI 程式代理（Claude Code 對話）在人類擁有者監督下完成；擁有者設定目標、核准花費與公開動作，並做最後決定。達標標準與警示門檻都在看到結果之前寫下（第 5.3、8.1 節）。日常紀錄在 [PLAN.md](PLAN.md) 與 [docs/](docs/) 的各份文件。

## 授權與資料使用

程式碼採 [MIT 授權](LICENSE)。衍生資料與模型公開時另行標示授權。不轉載新聞原文。聯合報在 robots.txt 中保留 AI 用途；本研究為非營利學術研究，仍納入分析，並在此揭露。隱私權政策見 [docs/privacy.md](docs/privacy.md)。

## 參考文獻

見英文版 [References](#references)。
