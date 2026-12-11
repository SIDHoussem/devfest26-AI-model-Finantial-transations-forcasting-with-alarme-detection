# Forecast and observed anomaly evaluation

Stage 5 runs the saved CatBoost and LightGBM ensemble on the first 720 target hours of March, June, September, and October 2026. Each prediction uses the forecast available at its +1h, +24h, or +168h origin. Pooled metrics use the combined observations from all four windows.

## Why precision and recall were low

The original 30% relative-error trigger alone accounted for 1,114 of 1,263 false alarms at +1h, 1,096 of 1,233 at +24h, and 946 of 1,109 at +168h in October. A small increase in transactions can exceed 30% when the P50 forecast is low. About 91%–92% of the benchmark peaks missed by the original rule fell inside the estimated P10–P90 band. The benchmark includes calendar and declared event peaks, so it includes high-volume hours the model already anticipated.

## Tuning

Stage 5 evaluated 240 variations of the percentage and z-score rule and 5,000 variations with a recent-volume requirement. The search used March, June, and September only. It selected a common policy by mean F1 across the horizons with a 5% development FAR target per horizon, pooling the three development months. October evaluated the selected settings.

The selected rule requires actual volume of at least 1.2 times the rolling open-hour P75 for Warning or High. Actual must also exceed P50 or exceed its recent same-weekday, same-hour median by more than 5%. The rolling reference uses the 28 days preceding the forecast origin, with at least 64 observed open hours. The same-hour median comes from available comparisons across four prior weeks. High requires a more than 30% excess against P50 and at least two consecutive flagged hours. Critical takes precedence when actual exceeds P99 or its residual z-score exceeds 3.

Conformal calibration and residual scales use earlier predictions whose observations were complete by the first forecast origin. March uses the February 4–21 pilot validation window. Each other fold uses the preceding validation window, with September clipped to the October cutoff for each horizon. The z-score divides the observed minus predicted P50 volume by the sample standard deviation of those residuals on open hours, grouped by bank, channel, and horizon.

## October holdout

| Horizon | Precision original → tuned | Recall original → tuned | F1 original → tuned | FAR original → tuned |
| --- | ---: | ---: | ---: | ---: |
| +1h | 31.91% → 66.04% | 27.68% → 54.28% | 0.296 → 0.596 | 9.46% → 4.47% |
| +24h | 34.03% → 67.96% | 29.62% → 54.82% | 0.317 → 0.607 | 9.24% → 4.16% |
| +168h | 36.45% → 71.23% | 29.44% → 53.52% | 0.326 → 0.611 | 8.32% → 3.50% |

Across the four months pooled, the tuned rule reached 73.39%–75.00% precision and 42.25%–42.48% recall. Pooled FAR was 4.44%–4.77%. June's FAR ranged from 5.45% to 5.92%.

Forecast metrics use all 17,915 bank-and-channel hours with observations per horizon. October WAPE was 17.82%, 18.26%, and 18.51% at +1h, +24h, and +168h. WAPE divides total absolute error by total actual volume. MASE scales errors by the series' 168-hour seasonal-naive training error. The forecast CSV includes weighted quantile loss, bias, R², and coverage.

Alarm metrics use the 15,484 observed open hours per horizon. Warning, High, and Critical all count as alarms. The positive class is a peak proxy combining annotated event peaks and hours with volume at or above the series' training P95. The false-alarm rate is FP ÷ (FP + TN). The alarm CSV also gives TP, FP, TN, FN, specificity, accuracy, and average precision using the ordered severity levels.

The four folds contain zero annotated unexplained-spike hours. Operational anomaly precision, recall, and FAR require labels that cover ordinary as well as anomalous hours. In a separate out-of-sample replay using the March checkpoints, the detector flagged every hour of the three-hour BNK_02 ECOMMERCE spike on April 30 to May 1 at all three horizons. +1h flagged one High and two Critical hours. +24h and +168h flagged three Critical hours each.

- Per-month and pooled forecast results [forecast_metrics.csv](forecast_metrics.csv)
- Tuned alarm results by month and horizon [alarm_metrics.csv](alarm_metrics.csv)
- Original, threshold-only, and tuned comparisons with confusion counts [alarm_comparison.csv](alarm_comparison.csv)
- Thresholds and replay identifier [selected_policy.json](selected_policy.json)
- Annotated spike with observed counts, predicted quantiles, residual scores, and severities [labelled_spike.csv](labelled_spike.csv)
