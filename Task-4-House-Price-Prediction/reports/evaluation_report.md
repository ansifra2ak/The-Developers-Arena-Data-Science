# Evaluation report — Task 4

## Method
300 supplied records; 240 train and 60 held out. Five-fold shuffled training-only CV; fold-local imputation, encoding and scaling. Grid tuning and selection use CV RMSE, not held-out scores. Test comparisons are descriptive only.

## Selected model
Gradient Boosting (engineered features: False). CV RMSE: 1,308,693.23. Held-out MAE 922,459.65; MSE 1,845,043,389,995.01; RMSE 1,358,323.74; R² 0.9870. See model_comparison.csv for all variants.

## Five required questions
1. Predictive power: Area has the largest mean held-out permutation MAE increase (9,895,960.11). See feature_importance.csv; correlated inputs may share importance.
2. Algorithms: compare the CV and held-out metrics in model_comparison.csv; smaller errors and higher R² are desirable.
3. Complexity: the selected model is Gradient Boosting; fit_seconds and CV RMSE show the measured training cost and accuracy trade-off. Prefer simpler models if differences are small.
4. Feature engineering: Raw CV RMSE 1,308,693.23; engineered CV RMSE 1,332,869.08. See paired CV results for every algorithm; extra features are not automatically beneficial.
5. Business implications: use estimates for preliminary pricing and prioritization, not binding valuations; evaluate uncertainty and validate against recent, representative sales before use.

## Limitations
Small dataset, unknown collection method, currency and area/age units; no external validation or geographic/time transfer evidence. No causal claims. Prediction errors are not confidence intervals. No real-market accuracy guarantee.
