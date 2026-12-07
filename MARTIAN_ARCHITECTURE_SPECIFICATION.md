# MARTIAN architecture and evaluation specification

Finalized December 1, 2026 for implementation. Machine-readable settings are in martian_architecture_v1_spec.json. The data/fold dry run is saved under output/martian_architecture_v1. Implementation and the first-seed evaluation are now complete; see MARTIAN_IMPLEMENTATION_RESULTS.md and MARTIAN_STEP4_EVALUATION_RESULTS.md. The JSON design snapshot remains frozen for reproducibility. Step 5 stability and ablation checks are next.

## Recovered author implementation

The correct repository is https://github.com/maryam-tabar/MARTIAN. and the source is https://github.com/maryam-tabar/MARTIAN./blob/main/MARTIAN.py. The trailing period distinguishes it from the URL previously checked. Archived source commit d829db6b7e9eb35e50939434da5f169732d8ad41 and SHA256 metadata are under data/literature/martian/author_code. This resolves the architecture directly from the authors' MultiView_model function.

The repository listing contains MARTIAN.py. The imported myutils module, census_names.csv and original Dallas datasets are absent. Accordingly, the network layers and displayed training settings can follow the source, while input construction, normalization edge cases, source versions and exact train/validation/test assignment require documented reconstruction.

## Network

The network uses three inputs, presented oldest-to-newest for the two histories.

| Branch | Input per tract/example | Layers | Representation width |
|---|---|---|---:|
| Filing history | Six months by one count | LSTM16 -> Dense8 ReLU -> Dense4 ReLU | 4 |
| Regional labor | Six months by eleven indicators | LSTM16 -> Dense8 ReLU -> Dense1 sigmoid | 1 |
| ACS | Eight variables | Dense16 ReLU -> Dense8 ReLU -> Dense1 sigmoid | 1 |
| Fusion | Concatenated branch outputs | Dense1 sigmoid | 1 |

Fusion width is six. The author-compatible Keras parameter count is 3,557 with eleven labor inputs. The ten-employment-only sensitivity has 3,493. These are symbolic checks from the layer dimensions. The actual implementation must confirm model.count_params(), output shapes and a finite forward/backward update.

```mermaid
flowchart LR
  A[Six filing counts] --> B[LSTM 16]
  B --> C[Dense 8 ReLU]
  C --> D[Dense 4 ReLU]
  E[Six months of labor indicators] --> F[LSTM 16]
  F --> G[Dense 8 ReLU]
  G --> H[Dense 1 sigmoid]
  I[Eight ACS variables] --> J[Dense 16 ReLU]
  J --> K[Dense 8 ReLU]
  K --> L[Dense 1 sigmoid]
  D --> M[Concatenate 6 values]
  H --> M
  L --> M
  M --> N[Dense 1 sigmoid]
  N --> O[Inverse target scaling to filing count]
```

The sigmoid prediction is in the training-scaled target range. After inverse min-max scaling, forecasts stay between the training target minimum and maximum. Record how often actual outcomes exceed that maximum, especially when assessing sharp increases.

## Exact variables listed in the code

Order follows the authors' static_feature_list.

| ID | Verified ACS definition |
|---|---|
| S2502_C05_001E | Renter-occupied housing units |
| S2502_C05_018E | Renter householder below high-school completion |
| S2502_C05_019E | Renter householder high-school graduate/equivalent |
| S2502_C05_020E | Renter householder some college/associate degree |
| S2502_C05_021E | Renter householder bachelor's degree or higher |
| S2503_C05_028E | Renter households with income below $20,000 and housing costs at least 30% of income |
| S2503_C05_045E | Renter households with zero/negative household income |
| S1702_C02_018E | Percent below poverty among families receiving SSI/cash assistance |

Verified 2021 and 2024 Census metadata are archived beside the author source. Two definitions refine our earlier paper-narrative interpretation. The rent-burden variable is restricted to income below $20,000. The assistance/poverty variable is a percentage. Earlier broad rent-burden and assistance-family counts remain preserved as preliminary candidate inputs.

Code-matching derivative tables are prepared from held detailed-table cells. The assistance percentage is 100 times below-poverty recipient families divided by all recipient families, rounded to one decimal. Direct subject-table numeric validation, rounding and suppression equivalence remain to be checked. A zero recipient-family denominator gives an undefined percentage. Six 2021 and nine 2024 tracts have that condition. Primary complete-case samples exclude undefined rows with their identities preserved. The county candidate universe remains 198 tracts. This missing-data treatment is our explicit adaptation because the original helper is unavailable.

## Training and preprocessing

Follow the author settings of Adam learning rate 0.0002, MSE loss, batch size 32, maximum 200 epochs and early stopping on validation loss with patience 10 and best-weight restoration. Use independent weights for each horizon, fold and seed. Seeds 1710, 1711 and 1712 are our reproducibility choice. Keep Keras defaults explicit in the JSON, including activations, initializers and zero dropout. Original package versions and seeds are unspecified.

Fit min-max scaling on training inputs and targets only. Share each time-series variable's scaler across its six lags. Scale each ACS variable separately. Preserve chronological order within sequences while shuffling independent training samples. Allow validation/test inputs outside the training scale rather than clipping them. Restore the lowest-validation-loss checkpoint and perform no later combined-data refit.

## Horizons and reporting delay

The paper expresses horizons as one, two or three months after the final filing observation. Preserve that meaning. For an issue month o, the filing window is o-7 through o-2. Labor uses o-8 through o-3. Those availability lags are inherited research assumptions, with revised source snapshots.

At May 1, 2025, this design uses October 2024-March 2025 filings and September 2024-February 2025 labor. The three target months are April, May and June 2025. Thus gap1 is a previous-month nowcast under the filing delay, gap2 predicts the issue calendar month, and gap3 predicts the following month. Label issue dates and observation gaps explicitly in reports. A third future calendar-month forecast would require an additional gap4 model as a later extension.

Use 2017-2021 ACS until the January 29, 2026 release of 2020-2024, then the newer values. Intermediate ACS vintages have yet to be reconstructed. The newer 2025 city estimates were released after the current evaluation window and provide current context outside these tract inputs.

## Walk-forward evaluation

Training origin history starts January 2023. Planned test blocks are May-July 2025, August-October 2025, November 2025-January 2026, February-April 2026 and May-July 2026. At each block's first day, select the latest three eligible validation origins whose labels are available by that day. Use all earlier eligible released-label examples for training. Freeze weights and scalers through each block, updating inputs at each issue date. This reconstructs three-month walk-forward blocks with explicit horizon-dependent label purges. The missing helper prevents verification of the authors' exact split behavior.

October 2025 unemployment is missing in both metro series. It makes full-labor histories incomplete at January-June 2026 issue dates. Those origins remain absent in the primary comparison. The employment-only sensitivity omits unemployment and covers all fifteen planned issue dates. After both input and ACS checks, the dry run produces 5,175 eligible primary predictions across three gaps and 8,586 for the employment-only sensitivity. The registry contains all thirty planned sensitivity/gap/fold combinations and identifies empty blocks. These are planned rows, not issued model predictions or performance results.

## Benchmarks, ablations and scoring

The minimum comparison includes latest observation, trailing-three/six means, seasonal naive, ridge, random forest, histogram boosting, flat MLP and single-branch LSTM. Settings and any validation-only selection are specified in JSON. Additional paper comparators require recorded configurations before scoring. The flat model input has 80 entries with eleven labor variables. The single LSTM baseline uses six time steps of filing1, labor11 and current ACS8. Compare every model on matching keys within a sensitivity and gap.

Match the source's metric calculation with inverse-scale count RMSE and Spearman pooled within each test fold, then average the nonempty fold scores. Also show pooled results, per-origin rankings, sample sizes, complete-fold sensitivity, rate errors where denominators are positive and emerging-increase diagnostics. Use the same eligible rows for branch-removal ablations. Retain every seed and report variation. All inspected historical evaluation remains exploratory.

For geographic transfer, form 99 pairs after sorting the 198 candidates by 2023 filing count and GEOID, and use seeded assignment to choose one training and one held-out tract per pair. Restrict fitting, scaling and early stopping to training-side tracts. Held-out local histories remain available as inputs. Missingness filters apply within each side and are disclosed.

## Runtime and implementation gate

The author's code uses TensorFlow/Keras. Target an isolated x64 Python3.12 environment using TensorFlow2.22.0 and Keras3.15.1. A compatible AMD64 interpreter is present, and TensorFlow supplies a cp312 Windows AMD64 wheel. The existing project interpreter is ARM64. Package installation and actual CPU execution are pending step3, where a forward/backward smoke test will establish compatibility before full training. Shared runtime dependencies remain untouched.

Step2 design checks passed for branch dimensions, parameter arithmetic, feature order, actual coverage, chronological validation-label availability and disjoint train/validation origins. Step3 must implement the network and validate tensor shapes, inverse-scaling bounds, optimizer updates and learning on a small batch before running the full suite.
