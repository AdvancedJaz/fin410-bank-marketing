# FIN410 Project 2 — Bank Marketing

*Technical preparation draft for Jasper Fields. The commands, feature audit, and tables document the reproducible run. Student-written interpretation and reflection belong in the final submission materials.*

## Problem

Under a budget of 20 calls per 100 eligible contacts, can a model rank the contact records so the selected calls include at least 40% of the recorded term deposit subscriptions? The outcome is recorded as yes or no in the UCI dataset. The 40% recall figure is a project target.

## Dataset

This experiment uses the original `bank-additional-full.csv` from the UCI Bank Marketing archive. It contains **41,188 records, 20 source features, and one binary target**. UCI provides the records in chronological order from May 2008 to November 2010. The data describe phone campaigns by a Portuguese bank and are licensed under CC BY 4.0. [UCI dataset page and license](https://archive.ics.uci.edu/dataset/222/bank+marketing) · [Original UCI download](https://archive.ics.uci.edu/static/public/222/bank+marketing.zip) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Data set]. UCI Machine Learning Repository. [https://doi.org/10.24432/C5K306](https://doi.org/10.24432/C5K306)

Moro, S., Cortez, P., & Rita, P. (2014). A data-driven approach to predict the success of bank telemarketing. *Decision Support Systems, 62*, 22–31. [https://doi.org/10.1016/j.dss.2014.03.001](https://doi.org/10.1016/j.dss.2014.03.001)

## Modeling approach

| Chronological block | Record count | Positive records | Subscription rate |
| --- | ---: | ---: | ---: |
| Train (first 60%) | 24,712 | 1,188 | 4.81% |
| Validation (next 20%) | 8,238 | 912 | 11.07% |
| Test (last 20%) | 8,238 | 2,540 | 30.83% |

The evaluation assumes the bank has selected a date and contact channel for each candidate call and scores the contact before that call. The experiment retrospectively ranks each entire block of logged contacts. A production evaluation would need the eligible scheduling pool before calls and the proposed batch size. These rankings estimate which positive records a call list would include. Estimating additional subscriptions caused by calls would require a different design.

| Feature or group | Scoring-time treatment |
| --- | --- |
| Call duration | Excluded because the length of the indexed call becomes available after it happens. |
| Current campaign call count | Replaced with the recorded count minus one because the source count includes the indexed call. The remaining attempts could be known before that call. |
| Contact channel, month, and weekday | Treated as the planned channel and date for the indexed call. The archive records realized call values, so this assumes the plan matches the record. |
| Client descriptors and campaign history | Treated as information available by the time of scoring. The documented `pdays=999` sentinel stays in the published representation. |
| Economic indicators | Treated as values published by the scoring date. Exact date stamps, release lags, and historical vintages are unavailable in the CSV, so point-in-time availability cannot be verified. |
| Missing or unseen categorical values | The source's literal `unknown` is a category when present in fitted rows. One-hot encoding ignores new categories at scoring time. |

Each candidate fits a scikit-learn pipeline on the training block. Both models use one-hot encoding. Logistic regression scales numeric inputs, while random forest uses the original numeric scale. The full grid tries six configurations per model. The highest validation recall at 20% selects one configuration per model and then selects the model. Configuration ties go to the first grid entry. A cross-model tie goes to logistic regression. For equal prediction scores, the earlier CSV row ranks first. The seed is 410.

The pipeline refits both locked configurations on train plus validation and scores the test block for comparison. The blocks are disjoint by source row. Adjacent blocks may share calendar dates and clients. The CSV omits exact dates and client identifiers, so calendar-date and customer separation cannot be checked.

## Saved full-run results

Each holdout contains 8,238 records. The call cutoff is the floor of 20% of records, or 1,647 calls. Recall divides the number of selected positive records by all positive records in the block. Precision divides the number of selected positive records by 1,647 calls. Random calling reports expected recall and precision at that cutoff. The no-skill ranking references are 0.5 AUROC and the block prevalence, which equals the average precision (AP) of a constant score.

| Validation model | Recall at 20% | Precision at 20% | AUROC | AP |
| --- | ---: | ---: | ---: | ---: |
| Random calling | 19.99% | 11.07% | 0.500 | 0.111 |
| Logistic regression | 9.76% | 5.40% | 0.491 | 0.100 |
| Random forest (selected on validation) | 19.63% | 10.87% | 0.506 | 0.110 |

| Held-out model | Positive records selected | Recall at 20% | Precision at 20% | AUROC | AP |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random calling | 507.8 expected | 19.99% | 30.83% | 0.500 | 0.308 |
| Logistic regression | 981 | 38.62% | 59.56% | 0.703 | 0.532 |
| Random forest (selected on validation) | 938 | 36.93% | 56.95% | 0.733 | 0.523 |

The forest had the highest validation recall among the trained candidates. Both models fell below random expectation on validation and below the 40% project target on test. The subscription rate increased from 4.81% in training to 30.83% in test. Logistic regression selected 43 more positive test records at the same budget. Test results were used for comparison with the choices held fixed.

The saved artifacts include [all metrics](outputs/metrics.json), [a results table](outputs/metrics.csv), [the full validation grid](outputs/validation_grid.csv), and [cumulative gains and precision–recall curves](outputs/test_curves.png).

## Reproduce from a fresh clone

Use Python 3.11. The recorded run used Python 3.11.15. A public UCI download is required only the first time.

```sh
git clone https://github.com/AdvancedJaz/fin410-bank-marketing.git
cd fin410-bank-marketing
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download_data.py
python bank_marketing.py --mode full
```

Full mode generates the tables and figure in `outputs/`. For a smaller grid and separate output in `quick_outputs/`, run `python bank_marketing.py --mode quick`. The two modes can select different configurations. The downloader verifies the CSV by SHA-256 and stores it in the ignored `data/` directory. If UCI was previously downloaded, use `python download_data.py --archive /path/to/bank+marketing.zip` to extract the same checksummed input.

Run the unit tests with `python -m unittest discover -s tests -v`. To reproduce in Colab, open [the notebook](https://colab.research.google.com/github/AdvancedJaz/fin410-bank-marketing/blob/main/FIN410_Project_2_Bank_Marketing.ipynb) and choose **Runtime → Run all**. The notebook uses the same download and modeling entry points.

See [the AI assistance record](ai_log/README.md) and [the coding prompt sent to Codex](ai_log/coding-task.md) for the scope of generated work.

## Before final submission

This repository currently contains the tested code, notebook, environment pins, saved results, and AI assistance record. It is a technical preparation version.

- Jasper must rewrite and review the narrative sections in his own words, explain the code, and record his own review decisions in `ai_log/`.
- Add the student-written report (PDF or Markdown, at most four pages), including findings, limitations, and reflection on AI assistance.
- Add final PowerPoint or PDF presentation slides under `slides/`.
- Check the final assignment and submit the public repository URL in Canvas when these items are complete.
