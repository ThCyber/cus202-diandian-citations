# Which Xiaohongshu posts does Diandian cite?

Code and de-identified data for a CUS202 group project (PolyU, 2026/27 Semester 1) on Diandian (点点), the AI search of Xiaohongshu, and Hotel ICON (唯港荟).

Running [`analysis.ipynb`](analysis.ipynb) reproduces the results table of our poster from the collected data: **21 post features → 3 valid, 8 shown not to work, 10 undecided**. Every step of the method is in the notebook, and its last two steps compare each cell with the poster.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ThCyber/cus202-diandian-citations/blob/main/analysis.ipynb)

## How to run

**Google Colab**: click the badge above, then *Runtime → Run all*. The notebook downloads this repository by itself.

**Locally** (Python 3.10 or later):

```
pip install -r requirements.txt
jupyter notebook analysis.ipynb
```

then *Run All*. It takes about 1–2 minutes.

Expected output of the last two steps:

```
84 cells: 80 identical, 4 within permutation error, 0 different
Rules 1 and 2 reproduce the poster: 3 valid, 8 shown not to work
```

The 4 cells are p-values from a permutation test (10,000 shuffles), which vary in the third decimal. Tested with Python 3.10 (pandas 1.5, statsmodels 0.13) and Python 3.12 (pandas 3.1, statsmodels 0.15).

## Method

| Step | What it does |
|---|---|
| 1–2 | Batch A: 25 queries containing "Hotel ICON", each searched 10 times in Diandian (2026-11-12/13). Unit of analysis: (query, post); outcome: number of runs (1–10) in which the post appeared in Diandian's source list |
| 3 | 21 features coded from title and body with keyword rules (`src/`) |
| 4–6 | Cited records only (678); within-query Spearman ρ; Poisson regression with query fixed effects and post-clustered standard errors → rate ratio (RR, 90% CI) |
| 7 | Non-superiority / non-inferiority tests against effect sizes reported in the web GEO literature; Holm correction within each round (14 and 36 tests) |
| 8–9 | Wald tests; sign tests across queries |
| 10 | New data (2026-11-18): 5 query sets × 10 runs; 11 pre-specified hypotheses; permutation tests (10,000 shuffles, seed 20261118); Holm correction over the 11 tests |
| 11–12 | Results table, comparison with the poster, classification rules |

## Data

| File | Content |
|---|---|
| `data/queries.csv` | 25 batch A queries: ID, query text, train/test split, capture date |
| `data/posts.csv` | 322 posts cited at least once in batch A: title, body, author code, likes, number of images, posting date |
| `data/citations_batch_a.csv` | (query, post): number of runs cited and which runs |
| `data/citations_new.csv` | New data: one row per cited post per run (set, query, run, post) |
| `data/uncited_check.csv` | 121 "relevant but uncited" (query, post) pairs checked by hand |

**De-identification.** Post IDs and author names are replaced by codes (`P0001`…, `U001`…); only the hotel's own account name is kept, because the codebook uses it. Post links, image links, user IDs and session information are removed, and posting times are reduced to dates. Titles and body text are kept because the features are coded from them. The posts are public Xiaohongshu content collected for this course project; please do not reuse them for other purposes.

## Repository

```
analysis.ipynb        step-by-step analysis (executed, outputs included)
src/encode.py         codebook: keyword rules for the post features
src/relevance.py      rule for "relevant but uncited" pairs
src/geo_features.py   features from the web GEO literature
data/                 de-identified data (see above)
requirements.txt
```
