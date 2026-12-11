# Forecast and observed anomaly evaluation

Stage 5 runs the saved CatBoost and LightGBM ensemble on the first 720 target hours of March, June, September, and October 2026. Each prediction uses the forecast available at its +1h, +24h, or +168h origin. Pooled metrics use the combined observations from all four windows.

Conformal calibration and residual scales use earlier predictions whose observations were complete by the first forecast origin. March uses the February 4–21 pilot validation window. Each other fold uses the preceding validation window, with September clipped to the October cutoff for each horizon. The z-score divides the observed minus predicted P50 volume by the sample standard deviation of those residuals on open hours, grouped by bank, channel, and horizon.

## October holdout

| Horizon | MAE (tx/h) | RMSE (tx/h) | WAPE | MASE | P10–P90 coverage | Precision | Recall | F1 | FAR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| +1h | 160.1 | 311.2 | 17.82% | 0.620 | 80.04% | 31.91% | 27.68% | 0.296 | 9.46% |
| +24h | 164.1 | 318.7 | 18.26% | 0.634 | 80.64% | 34.03% | 29.62% | 0.317 | 9.24% |
| +168h | 166.3 | 324.2 | 18.51% | 0.642 | 81.32% | 36.45% | 29.44% | 0.326 | 8.32% |

Forecast metrics use all 17,915 bank-and-channel hours with observations per horizon. WAPE divides total absolute error by total actual volume. MASE scales errors by the series' 168-hour seasonal-naive training error. The forecast CSV also gives weighted quantile loss, bias, R², and upper-tail coverage.

Alarm metrics use the 15,484 observed open hours per horizon. Warning, High, and Critical all count as alarms. The positive class is a peak proxy combining annotated event peaks and hours with volume at or above the series' training P95. The false-alarm rate is FP ÷ (FP + TN). The alarm CSV also gives TP, FP, TN, FN, specificity, accuracy, and average precision using the ordered severity levels.

The four folds contain zero annotated unexplained-spike hours. Operational anomaly precision, recall, and FAR require labels that cover ordinary as well as anomalous hours. In a separate out-of-sample replay using the March checkpoints, the detector flagged every hour of the three-hour BNK_02 ECOMMERCE spike on April 30 to May 1 at all three horizons. +1h flagged one High and two Critical hours. +24h and +168h flagged three Critical hours each.

- Per-month and pooled forecast results [forecast_metrics.csv](forecast_metrics.csv)
- Per-month and pooled alarm results [alarm_metrics.csv](alarm_metrics.csv)
- Annotated spike with observed counts, predicted quantiles, residual scores, and severities [labelled_spike.csv](labelled_spike.csv)
