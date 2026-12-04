# AI assistance record

Codex created the repository pipeline, notebook, tests, and reproduction instructions in this session after Jasper reported instructor approval for the project. This record covers the work performed in the coding session.

| Task given to Codex | Output kept and checked |
| --- | --- |
| Build a reproducible bank marketing project with the chronological UCI dataset. | Kept the UCI downloader, CSV checksum check, and original row order. Checked the archive and its feature definitions against the UCI source. |
| Compare logistic regression with random forest using a chronological 60/20/20 split and validation recall at a 20% call budget. | Kept the two scikit-learn pipelines and fixed validation grids. Each pipeline learns its preprocessing from its own fitting rows. The test set is scored after both configurations and the model choice are fixed. |
| Use information available before the call and account for unknown categories. | Kept the exclusion of duration and reconstructed prior campaign attempts as the recorded count minus one. Kept the scheduled contact channel and calendar fields and documented what the economic fields assume. Added tests for feature selection, unknown categories, chronological splitting, and the call-budget rule. |
| Make the project runnable in a fresh clone and in Google Colab. | Kept a single modeling implementation, pinned dependencies, CLI commands, and a notebook that runs the same code. |

The rows above paraphrase the actual tasks. They are a record of AI work during preparation. Jasper should add any changes he makes and his own account of what he kept, changed by hand, and verified.

## Model experiment revision

[The revision coding record](revision-coding.md) identifies the class notebook cells used, explains the project-specific code, and records Codex's edits. [The experiment plan](revision-plan.md) was written before the 39 revision candidates were fitted. The earlier project output is preserved under `outputs/original_baseline/`. The revised notebook is the modeling implementation, and the CLI runs its Python cells.

## Deliverable drafting and review

The [revision request](revision-request.txt) is the user's wording. Codex adapted the notebook to the Project 1 section order and direct code-cell style, recorded the [source map and necessary additions](revision-coding.md), and drafted the README, four-page report, and final slides using the writing guide. Report and slide drafts use the locked numerical outputs. They do not claim student-authored prose, personal learning experiences, or manual edits that Jasper has not reported.

Codex checked the candidate definitions against course code, corrected two newline escapes during compilation checks, removed supplemental AP/precision-recall code absent from the class examples, and corrected plot-label clipping. No fitted model settings or selection decisions were changed after the revised final-block scores were read. The overall winner remains the validation winner even though LDA scored higher on the reused final block.

Full command-line and notebook runs independently regenerated identical saved metrics, selections, and figures. The five tests, reduced-grid run, report page count, presentation tables, and document renders were checked. Colab setup was checked locally with simulated clone/install calls; a hosted Colab run has not been verified.

Jasper still needs to run and understand the notebook, revise the written drafts into his own words, and record his actual review decisions and any manual edits here before submitting.
