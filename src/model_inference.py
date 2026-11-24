import json, math
import joblib,pandas as pd
from config.settings import MODEL, ROOT, FEATURES

def metadata(): return json.loads((ROOT/'models/model_metadata.json').read_text())
def validate(values,meta):
    if set(values)!=set(FEATURES): raise ValueError('Exactly six property fields required')
    for c,(lo,hi) in meta['bounds'].items():
        v=values[c]
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi: raise ValueError(f'{c} must be between {lo} and {hi}')
        if c in ('Bedrooms','Bathrooms','Age') and int(v)!=v: raise ValueError(f'{c} must be an integer')
    for c,allowed in meta['categories'].items():
        if values[c] not in allowed: raise ValueError(f'Unknown {c}')

def predict(values,model=None,meta=None):
    meta=metadata() if meta is None else meta; validate(values,meta)
    model=joblib.load(MODEL) if model is None else model
    value=float(model.predict(pd.DataFrame([values],columns=FEATURES))[0])
    if not math.isfinite(value) or value<=0: raise ValueError('Prediction outside valid target domain')
    return value
