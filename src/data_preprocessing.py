import numpy as np
import pandas as pd
from config.settings import DATA, FEATURES, NUMERIC, CATEGORICAL, TARGET

def load_data(path=DATA):
    df=pd.read_csv(path)
    required=['Property_ID',*FEATURES,TARGET]
    if not set(required)<=set(df): raise ValueError('Missing required dataset columns')
    df=df[required].drop_duplicates().copy()
    if df.Property_ID.isna().any() or df.Property_ID.duplicated().any(): raise ValueError('Invalid or repeated property IDs')
    for c in NUMERIC+[TARGET]:
        df[c]=pd.to_numeric(df[c], errors='coerce')
    df=df.dropna(subset=[TARGET])
    if not np.isfinite(df[TARGET]).all() or (df[TARGET]<=0).any(): raise ValueError('Invalid target prices')
    for c in NUMERIC:
        df[c]=df[c].replace([np.inf,-np.inf],np.nan)
        if (df[c].dropna()< (1 if c!='Age' else 0)).any(): raise ValueError(f'Invalid {c}')
    for c in CATEGORICAL:
        df[c]=df[c].map(lambda x: x.strip() if isinstance(x,str) and x.strip() else np.nan)
    return df
