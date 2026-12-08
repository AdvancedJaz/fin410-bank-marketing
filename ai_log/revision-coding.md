# Revision coding record

Jasper asked Codex to experiment with the models and make the code and notebook resemble the downloaded Jupyter notebooks and Project 1. The coordinating Codex agent delegated the notebook, CLI, tests, and technical record. Codex read those source notebooks, wrote the changes, and carried out the checks. The revised notebook exposes the data preparation, validation loop, final comparison, and figures as Python cells.

Codex recorded [the experiment plan](revision-plan.md) before fitting revision candidates. Its SHA-256 is `9c85d32107c736e31322722fdd03b6ba24d15465f60a68e60a908ccbb77516f0`. The official CSV, original split boundaries, call budget, and seed are unchanged. The original metrics, candidate grid, and figure from commit `36522ed` are copied byte-for-byte under `outputs/original_baseline/`. The final-block rows had already been scored, so results there are exploratory. The notebook records the validation winner and family winners before reading the final block's outcomes for the revision.

## Course code used

Cell indexes below start at zero and include markdown cells. Filenames identify the downloads in the local FIN410 class materials.

| Source | Cells | How the code or method was used |
| --- | --- | --- |
| `FIN410_Project_1_JF.ipynb` | 0–4, 7, 9–10, 12, 14, 16 | Section order and plain-language presentation, including the labels Validation Results, Holdout Results, and Confusion Matrix. |
| `FIN410_Project_1_JF.ipynb` | 5–6, 8, 11, 13, 15 | pandas CSV loading, fitting-row dummy encoding and scoring column alignment, scaling fitted on training rows, `MLPClassifier` with early stopping and a 15% internal split, candidate loop and results table, separate refit for the final block, and matplotlib confusion matrix with `itertools.product`. The fixed source-order split is used in place of the shuffled Project 1 folds. |
| `LogisticRegressionNotebook__Ch04-classification-lab.ipynb.ipynb` | 5, 29–30, 63, 103, 112–118, 122–128 | Logistic regression with liblinear and C, LDA probability scores, nearest-neighbor classification, and comparison of predicted positives with random guessing. This notebook's scaler is fitted before its split; the project's fitting-row-only scaling comes from Project 1 instead. Its comparison has no fixed call cap; the 20% budget is Project 2 code. |
| `10206557__Chapter 4 - Logistic Regression_ LDA_ QDA_ and KNN py.ipynb` | 26, 38–43, 52–53 | Separate input and outcome slices, LDA fitting and probability scores, and K-nearest-neighbor fitting patterns. |
| `10206544__German-Credit-Card-To-Be-Filled-Example.ipynb` | 0, 8, 13, 19–20 | Classifier imports include random forest, and the exercises show dummy encoding, basic fitting, and a confusion matrix. |
| `Google Colab_ Tree-Based-Python-Notebook__Ch08-baggboost-lab.ipynb.ipynb` | 55, 60–61, 66–67 | Tree ensemble fitting, feature subsampling, and boosting depth, tree count, and learning rate. The executable example fits a regressor. Cell 66 names the classifier counterpart in prose. Codex adapted the example to binary campaign response with `GradientBoostingClassifier`. |
| `10206565__Chapter 8 - Tree-based Methods py.ipynb` | 0, 31, 35–36, 49, 54 | Forest classifier import, depth-limited decision-tree classification, confusion matrix, and executable forest regression settings. Codex adapted forest regression fitting to the imported classifier for this project's binary outcome. |
| `10206566__Chapter 9 - Support Vector Machines py.ipynb` | 35, 48 | The radial SVC with C = 1 and gamma = 0.02 and ranking by decision scores, which the course example uses for ROC curves. |
| `Use ChatGPT for Prediction of Tabular data__1yI0LtQa1UevOaQ34QPuBaK2yNRNBULFR.ipynb` | 0, 38 | AUROC from labeled examples and model outputs. |
| `10206549__Unsupervised_methods_python3-FIN410.ipynb` and `10206608__Chapter 10 - Unsupervised Learning-Updated.ipynb` | 3 and 12, respectively | The notebooks use NumPy sorting and cumulative sums. This project applies them to ranking scores and accumulating subscription-positive records under a call cap. |

## Project-specific code

- Chronological boundaries, recency slicing, the UCI input columns, and the two feature lists apply the class patterns to this project's data. The revision uses the original pre-call feature policy and adds a feature ablation to check dependence on macroeconomic and calendar information.
- Stable score sorting, the floor of the call cap, the expected random benchmark, and the cumulative gains curve are retained or adapted from the original project. They measure ranking under the stated calling limit. The confusion matrix uses the same calling decision. The revision keeps AUROC from the class source above. Average precision and the precision–recall curve are preserved in the original outputs.
- JSON/CSV output, the SHA-256 checks, and `download_data.py` support verification and repeatability of the input, fixed plan, selected settings, and results. The CLI executes the checked-in notebook cells so that command-line runs and the notebook use a single modeling implementation. Tests exercise those same cell definitions. The Google Colab setup cell fetches the repository support files when needed and installs the pinned dependencies before the model imports.
- A one-thread limit keeps the dense linear algebra from oversubscribing CPU cores during the 39 fits. The installed package pins are the ones already used for the original pipeline. No additional CLI libraries were added.

The rest of the AI assistance record describes the original implementation. This entry records changes and checks performed by Codex.

## Verification

Codex ran the full CLI and all 11 notebook code cells independently with the pinned packages. The notebook ran in an in-process Jupyter kernel from a fresh project directory after extraction and checksum verification of the UCI CSV. The two runs produced byte-identical metrics, validation ledger, selection record, confusion matrix, and exported figures. Codex checked the figures visually, verified the original baseline files against the earlier commit, and ran five unit tests. The Google Colab setup was checked locally with simulated clone and package installation calls.

## Additional graph sources (December 8, 2026)

The nine additional figures reuse plotting patterns already present in the downloaded course notebooks. Cell indexes remain zero-based and include Markdown. The source data, grouping choices, descriptive comparisons, labels, and chart explanations apply those patterns to this project. They are additional display code, not new model methods.

| Source | Cells | Pattern adapted |
| --- | --- | --- |
| `Homework1_JF.ipynb` | 25 | pandas vertical bar chart. |
| `10206546__Chapter 2 - Introduction to Python.ipynb` | 14, 16, 34 | Scatter and histogram with bin and color options. |
| `PythonNotebookChapter2__Ch02-statlearn-lab.ipynb.ipynb` | 100, 103, 115, 246, 255 | Subplot layout, scatterplot, and histogram. |
| `10206565__Chapter 8 - Tree-based Methods py.ipynb` | 6, 44, 55, 60 | Paired histogram panels, scatter comparison, and sorted horizontal bars. The new figures use bars for counts, rates, and recall rather than adding feature importance. |
| `10206566__Chapter 9 - Support Vector Machines py.ipynb` | 48, 58 | Labeled score chart panels and response counts. |
| `Unsupervised-Learning-Scripts__Ch12-unsup-lab.ipynb.ipynb` | 113 | Cross-tabulation of groups and outcomes. |
| `FIN410_Project_1_JF.ipynb` | 15 | Numeric annotations and labeled axes. |
| Project 2 notebook at `35e89bb` | 17, 19 | Saving and displaying figures, plus call budget and target lines. |
