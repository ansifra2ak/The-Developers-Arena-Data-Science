# Data dictionary
Source: Developers Arena `house_prices.csv`, supplied by intern. 300 rows, 8 columns; data origin, currency and units not documented in the CSV. Verify permission before public redistribution. Do not claim these are verified real transactions.

| Field | Type | Meaning / observed domain |
|---|---|---|
| Property_ID | text | unique identifier, never a predictor |
| Area | integer | 520–4999, unit unspecified |
| Bedrooms | integer | 1–5 |
| Bathrooms | integer | 1–3 |
| Age | integer | 0–49, unit unspecified |
| Location | category | City Center, Rural, Suburb |
| Property_Type | category | Apartment, House, Villa |
| Price | integer | target, 3,695,000–58,700,000, currency unspecified |

Train/test files contain the deterministic 80/20 split. Engineered features are computed inside the estimator pipeline, not stored as targets. No records were fabricated.
