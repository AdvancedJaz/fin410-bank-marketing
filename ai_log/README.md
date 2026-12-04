# AI assistance record

Codex created the repository pipeline, notebook, tests, and reproduction instructions in this session after Jasper reported instructor approval for the project. This record covers the work performed in the coding session.

| Task given to Codex | Output kept and checked |
| --- | --- |
| Build a reproducible bank marketing project with the chronological UCI dataset. | Kept the UCI downloader, CSV checksum check, and original row order. Checked the archive and its feature definitions against the UCI source. |
| Compare logistic regression with random forest using a chronological 60/20/20 split and validation recall at a 20% call budget. | Kept the two scikit-learn pipelines and fixed validation grids. Each pipeline learns its preprocessing from its own fitting rows. The test set is scored after both configurations and the model choice are fixed. |
| Use information available before the call and account for unknown categories. | Kept the exclusion of duration and reconstructed prior campaign attempts as the recorded count minus one. Kept the scheduled contact channel and calendar fields and documented what the economic fields assume. Added tests for feature selection, unknown categories, chronological splitting, and the call-budget rule. |
| Make the project runnable in a fresh clone and in Google Colab. | Kept a single modeling implementation, pinned dependencies, CLI commands, and a notebook that runs the same code. |

The rows above paraphrase the actual tasks. They are a record of AI work during preparation. Jasper should add any changes he makes and his own account of what he kept, changed by hand, and verified.
