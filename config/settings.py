from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data/raw/house_prices.csv'
MODEL = ROOT/'models/best_model_v1.joblib'
SEED = 42
NUMERIC = ['Area','Bedrooms','Bathrooms','Age']
CATEGORICAL = ['Location','Property_Type']
FEATURES = NUMERIC+CATEGORICAL
TARGET = 'Price'
