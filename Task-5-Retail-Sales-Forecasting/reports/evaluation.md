# Forecast evaluation

Selected model: Naive. Validation-only selection by RMSE. Train 255, validation 55, test 55 days. Missing observations excluded from scoring; forward-fill uses only prior values. Forecasts start after 2023-12-31; they are historical demonstrations, not current demand predictions.

## Five analysis questions
1. Architecture: compare validation and test MAE/RMSE/WAPE in model_comparison.csv. Recurrent models may overfit the short history; choose by validation, not complexity.
2. Preprocessing: daily aggregation, causal forward-fill, 14-day lag windows, training-only scaling for neural models.
3. Latency: precompute a versioned 30-day forecast at training time and serve slices. Run the API benchmark to measure actual local response times.
4. Ethics: unknown currency, inconsistent invoice arithmetic, limited history, no individual customer forecasts; do not use as sole purchasing or staffing basis.
5. Edge cases: reject horizons outside 1–30; missing dates not scored; nonnegative forecasts. No verified future outcomes or calibrated intervals.

Test metrics: {'model': 'Naive', 'split': 'test', 'fit_seconds': 3.0166999977154774e-05, 'predict_seconds': 2.0124999991821824e-05, 'mae': 1047.1621818181818, 'rmse': 1265.8601556038702, 'wape_pct': 66.29896784862808, 'n_scored': 55}
