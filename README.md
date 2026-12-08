# Project 2: Smarter Bank Marketing

Jasper Fields — FIN410001 — Individual project

**AI-assisted technical draft for student revision.** The code and saved outputs document the experiment. The assignment requires the written sections to be the student's own writing; review and revise this narrative, the report, and the slides before submission. The AI log identifies the assistance provided and does not claim student work that has not been reported.

## Project Summary

The question is whether a bank can identify at least 40% of positive subscription records while selecting only 20% of contacts for calls. The revised comparison selected **Gradient boosting** from validation recall. It reached **33.88% validation recall** and **38.27% recall on the reused final block**. The latter is an exploratory result because the final block had already been examined in the original experiment.

## Data Mining Methods

The notebook compares logistic regression, random forest, gradient boosting, a neural network, linear discriminant analysis, K-nearest neighbors, and an RBF support vector machine. Its headings, short helper functions, dummy encoding, scaling, loops, displayed tables, and confusion matrix follow Project 1 and the downloaded FIN410 notebooks. The notebook contains the modeling code directly; the command-line runner executes those same cells.

The [locked experiment plan](ai_log/revision-plan.md) specifies 39 configurations. The settings compare the full fitting partition, a feature set without the five economic indicators plus month and weekday, and the most recent half of the fitting partition. The plan and [original baseline](outputs/original_baseline/) were preserved before revised numerical results were available. The plan's SHA-256 is `9c85d32107c736e31322722fdd03b6ba24d15465f60a68e60a908ccbb77516f0`.

## Business Understanding

Each evaluated block has a call cap of 20%. Recall at that cap is the number of positive records selected divided by all positive records in the block. Precision is the number of positive records selected divided by the number of calls. The 40% recall threshold is the proposed project target. Calling 20% at random reaches about 20% of positives in expectation.

These records describe historical contacts and recorded responses. A selected positive record is not proof of a unique customer reached or an additional subscription caused by a call. A live campaign would need its own candidate pool and prospective evaluation.

## Data Understanding

The [UCI Bank Marketing dataset](https://archive.ics.uci.edu/dataset/222/bank+marketing) supplies `bank-additional-full.csv`: **41,188 rows, 20 original input variables, and the yes/no target `y`**. UCI describes a Portuguese bank's campaigns from May 2008 through November 2010 and provides this file in date order. The data are licensed under **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**. The downloader retrieves the [official archive](https://archive.ics.uci.edu/static/public/222/bank+marketing.zip) and verifies the original CSV's checksum. Data are downloaded into an ignored directory and are not committed.

Moro, S., Rita, P., & Cortez, P. (2014). *Bank marketing* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306

| Source-order partition | Rows | Positive records | Positive rate |
| --- | ---: | ---: | ---: |
| First 60%: training | 24,712 | 1,188 | 4.81% |
| Next 20%: validation | 8,238 | 912 | 11.07% |
| Last 20%: final comparison | 8,238 | 2,540 | 30.83% |

These are disjoint row partitions. The CSV lacks unique client IDs and complete contact dates, so distinct customers and calendar dates across boundaries cannot be verified. The large change in the positive rate is one reason to be cautious about transfer to another period.

## Data Preparation

Call duration is excluded because it is known after the call. The recorded campaign count includes the indexed contact, so subtracting one reconstructs the earlier attempts. The contact channel, month, and weekday are treated as planned information available before that contact. Historical publication vintages of the economic indicators cannot be checked in this CSV. The no-macro/calendar setting tests a reduced feature set without claiming that it solves every timing limitation.

Following Project 1, each fit creates dummy variables using its fitting rows, then aligns the scoring columns to those columns with `reindex`. The scaler is fitted on the fitting rows only. Logistic regression, the neural network, LDA, KNN, and SVM use scaled dummy-encoded inputs; the tree models use the encoded inputs without scaling. Literal `unknown` categories and the documented `pdays=999` sentinel are retained.

## Testing and Evaluation

The first 60% and next 20% of rows select configurations and model families. Validation recall at the 20% call cap is the selection criterion. Grid order breaks exact metric ties; source row order breaks equal prediction scores. The fixed seed is 410. A 20% cap on 8,238 rows allows **1,647 calls** after rounding down.

The [validation ledger](outputs/validation_grid.csv) records all 39 runs. The [selection record](outputs/validation_selection.json) is written before the final comparison. Each family's selected configuration is then fitted on train plus validation, or its later half when the recent-half setting wins. The overall validation winner is `gradient_boosting`, using `no_macro_calendar` and parameters `{"learning_rate": 0.1, "max_depth": 1, "n_estimators": 100}`.

| Model | Validation recall | Exploratory final recall | Final precision | Final AUROC |
| --- | ---: | ---: | ---: | ---: |
| Random calling (expected) | 19.99% | 19.99% | 30.83% | 0.500 |
| Gradient boosting — selected on validation | 33.88% | 38.27% | 59.02% | 0.687 |
| Logistic regression | 30.04% | 39.41% | 60.78% | 0.701 |
| Linear discriminant analysis | 26.97% | 39.57% | 61.02% | 0.698 |
| RBF support vector machine | 25.88% | 36.97% | 57.01% | 0.632 |
| Random forest | 25.77% | 37.32% | 57.56% | 0.733 |
| Neural network | 24.01% | 35.91% | 55.37% | 0.692 |
| K-nearest neighbors | 22.92% | 38.94% | 60.05% | 0.678 |

The original validation-selected forest scored 19.63% validation recall and 36.93% final-block recall. Original logistic regression scored 38.62% final-block recall. Those historical results remain in `outputs/original_baseline/`. Revised comparisons also change the class-style encoding/scaling and candidate settings, so differences cannot all be attributed to a single modeling change. The final block has been reused; these revised scores are not an independent confirmation on new data.

Saved outputs include [all metrics](outputs/metrics.json), [metric tables](outputs/metrics.csv), [cumulative gains](outputs/test_curves.png), and the validation-selected model's [confusion matrix](outputs/test_confusion_matrix.csv).

## Reproduce Everything

Use **Python 3.11**. The verified runs use Python 3.11.15 and the seven exact versions in `requirements.txt`. No API key, private data file, or paid service is required.

```sh
git clone https://github.com/AdvancedJaz/fin410-bank-marketing.git
cd fin410-bank-marketing
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download_data.py
python bank_marketing.py --mode full
```

The single modeling entry point runs all configurations and regenerates the reported tables and figures in `outputs/`. The separate reduced-grid check is `python bank_marketing.py --mode quick`; it writes to `quick_outputs/` and can select different settings. Run the checks with `python -m unittest discover -s tests -v`.

The [notebook](FIN410_Project_2_Bank_Marketing.ipynb) shows each step and its outputs, explains why each model was included, and includes a presentation walkthrough for the gains chart and confusion matrix. It also includes nine additional graphs covering the training data, validation experiments, subscription rates across the source blocks, and exploratory final comparisons. Each graph has a short reading guide; PNG copies are saved in `outputs/figures/`. [Open it in Colab](https://colab.research.google.com/github/AdvancedJaz/fin410-bank-marketing/blob/main/FIN410_Project_2_Bank_Marketing.ipynb). Its setup cell handles public repository files and dependencies in Colab. Local execution starts from the cloned repository after installing `requirements.txt`.

The preserved original two-model comparison can also be reproduced from the repository history, using the same activated Python environment:

```sh
git worktree add --detach ../fin410-original-baseline 36522ed
cd ../fin410-original-baseline
python download_data.py
python bank_marketing.py --mode full
```

This writes the original comparison in the separate worktree. The main checkout contains the revised 39-configuration results.

## Class Code Sources and Necessary Additions

See the [revision coding record](ai_log/revision-coding.md) for class notebook filenames, cell references, borrowed patterns, and the code needed specifically for this project. Download/checksum verification, the call-budget metric and stable ranking, saved experiment records, notebook execution from the CLI, Colab setup, and numerical thread limits support access, repeatability, or the custom objective. They are separated from the modeling patterns used in class. The original course notebooks are not redistributed here.

## Conclusions and Deliverables

The validation-selected model and all family comparisons are reported even when another model scores higher on the final block. Selection was not changed to match the final-block ranking. New, unseen future data would be needed for a fresh confirmatory test.

- [Report draft](report/FIN410_Project_2_Report_Draft.pdf) — four pages of body text plus a separate APA title page and references page, following Jasper’s requested page-count treatment; includes findings, limitations, and an accurately attributed AI-workflow discussion.
- [Final presentation draft](slides/FIN410_Project_2_Final_Presentation.pptx) — 12 slides with saved model charts, a conversational script for the ten minute presentation without timing labels, and optional explanations for questions.
- [Editable Google Docs report](https://docs.google.com/document/d/13019OLMMtmrV8DO28tIiHq45D4yxzEU5BaoBCaMir-E/edit) and [Google Slides presentation](https://docs.google.com/presentation/d/1og28XXkZuMggFMVBkltEeqq_OnPOiKt9okKe-5GeYkg/edit) — school-account copies; the committed PDF/PPTX files remain available without Google access.
- [Class-concept audit](ai_log/class-concepts-audit.json) — verified course sources and explicit adaptations.
- [AI assistance record](ai_log/README.md) — prompts, outputs, review decisions, and the distinction between AI work and student work.

Before submission, Jasper should run and review the notebook, revise drafted prose into his own words, add his actual reflection and manual changes to the AI log, and choose the December 8 or December 10 presentation slot with the instructor. Submit the public repository URL in Canvas only after that review. No Canvas submission or sign-up email has been sent by this workflow.
