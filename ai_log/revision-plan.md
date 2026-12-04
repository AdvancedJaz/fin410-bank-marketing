# Model experiment plan

Recorded before fitting or scoring revision candidates. The earlier experiment at commit `36522ed` had already scored the last 20% of the CSV. Its output files are preserved in `outputs/original_baseline/`. Revised results on those rows will be reported as exploratory reuse.

The model comparison keeps the original dataset, chronological 60/20/20 boundaries, seed 410, 20% call cap, and 40% recall target. The experiment excludes call duration and uses the recorded campaign call count minus one. For each fit, build dummy columns on the fitting rows, align the scoring frame to those columns, and fit any scaler on the fitting rows alone. Use the fixed chronological validation block for candidate and model selection.

## Planned candidates

Cross these three training and feature settings with the 13 model settings below for 39 validation runs.

| Setting | Fitting rows | Features |
| --- | --- | --- |
| Full | All available fitting rows | Original predictors |
| No macro or calendar | All available fitting rows | Original predictors minus five economic indicators, month, and day of week |
| Recent half | The last half of available fitting rows | Original predictors |

| Model | Candidate settings within each training and feature setting |
| --- | --- |
| Logistic regression | C = 0.01 and 1.0. Use liblinear and no class weighting. |
| Random forest | (depth, minimum leaf size, maximum features) = (6, 10, sqrt), (12, 10, sqrt), and (12, 50, 0.5). Use 120 trees. |
| Gradient boosting | (depth, trees, learning rate) = (1, 100, 0.10) and (2, 150, 0.05). |
| Neural network | Hidden layers (32,) and (32, 16). Use Project 1's early stopping with the internal 15% split from the fitting rows, and set max iterations to 1,000. |
| Linear discriminant analysis | Default settings. |
| K-nearest neighbors | k = 25 and 75. |
| RBF support vector machine | C = 1.0 and gamma = 0.02. Use its decision scores for ranking. |

Scale the dummy-encoded features for logistic regression, neural network, linear discriminant analysis, K-nearest neighbors, and SVM. Leave the tree models' predictors on their original scales. Published settings and the Project 1 code are attributed in the revision log. Use stable descending order for score ties to preserve source order. The call count is the integer floor of 20% of the evaluated batch.

Run candidates in training and feature setting order above, then model and parameter order as listed. Each model family's highest validation recall at the call cap advances, with first grid appearance breaking ties. Select the overall winner by that same rule and save the validation metric ledger plus the locked selections before scoring the final block. Refit each family winner on the combined train and validation rows, using the same feature set and fitting the last half of that combined partition when the recent-half setting wins. Score all locked family winners once for the exploratory comparison. Compare against the original frozen metrics, the random policy, and the stated goal. Do not change the experiment after reading the revised final scores.

The CLI quick run checks one candidate per model using the first setting and only the full fitting partition. The full run supplies the reported numbers.
