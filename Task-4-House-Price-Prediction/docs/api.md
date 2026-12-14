# Local prediction API
Run the launcher; visit http://127.0.0.1:8000/docs for interactive OpenAPI documentation.
- GET `/health` reports metadata availability.
- GET `/model` returns model version, training metadata and input bounds.
- POST `/predict` accepts JSON containing exactly six features.

```json
{"Area":1800,"Bedrooms":3,"Bathrooms":2,"Age":10,"Location":"Suburb","Property_Type":"House"}
```

Response: `predicted_price` (numeric original units), `units`, `version`. Invalid fields, values outside training dataset bounds, unknown categories and missing fields produce HTTP 422. Inference failures return 503. No API key required for this local demo. Do not expose publicly without authentication and security review. Only load trusted serialized models.
