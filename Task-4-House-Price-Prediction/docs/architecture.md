# Architecture
```mermaid
flowchart TD
 A[CSV] --> B[Schema and quality checks]
 B --> C[80/20 train-test split]
 C --> D[Training-only five-fold grid search]
 D --> E[Fold-local features and preprocessing]
 E --> F[Candidate regressors]
 F --> G[Select by CV RMSE]
 G --> H[Held-out evaluation]
 H --> I[Reports and visualizations]
 G --> J[Versioned Joblib pipeline]
 J --> K[Streamlit prediction UI]
 J --> L[FastAPI inference API]
```
The ID is never used in training. The target is excluded from transformations. Numeric features are median-imputed and standardized; categories are mode-imputed and one-hot encoded; feature engineering is optional and compared within identical folds. Held-out permutation importance measures predictive contribution, not causation.
