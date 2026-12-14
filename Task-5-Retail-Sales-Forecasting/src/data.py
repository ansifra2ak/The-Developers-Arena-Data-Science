from pathlib import Path
import json
import pandas as pd
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT/'data/raw/supermarket_sales.csv'
def load_daily(path=RAW):
    raw=pd.read_csv(path)
    required={'Invoice_ID','Date','Total','Quantity','Unit_Price','Tax','Product_Line','Branch'}
    if not required.issubset(raw): raise ValueError(f'Missing columns: {required-set(raw)}')
    raw['Date']=pd.to_datetime(raw['Date'],format='%Y-%m-%d',errors='raise')
    for c in ['Total','Quantity','Unit_Price','Tax']:
        raw[c]=pd.to_numeric(raw[c],errors='raise')
        if not np.isfinite(raw[c]).all() or (raw[c]<0).any(): raise ValueError(f'Invalid {c}')
    if raw.Invoice_ID.isna().any() or raw.Invoice_ID.duplicated().any(): raise ValueError('Invalid invoice IDs')
    daily=raw.groupby('Date').Total.sum().asfreq('D').rename('recorded_total').to_frame()
    daily['observed']=daily.recorded_total.notna()
    daily['model_input']=daily.recorded_total.ffill() # only past observations
    audit={'rows':len(raw),'columns':len(raw.columns),'missing_cells':int(raw.isna().sum().sum()),'duplicate_rows':int(raw.duplicated().sum()),'start':str(daily.index.min().date()),'end':str(daily.index.max().date()),'days':len(daily),'observed_days':int(daily.observed.sum()),'missing_dates':[str(x.date()) for x in daily.index[~daily.observed]],'recorded_total':float(raw.Total.sum()),'arithmetic_mismatches':int((abs(raw.Unit_Price*raw.Quantity+raw.Tax-raw.Total)>0.011).sum()),'currency':'Unspecified source units','categories':int(raw.Product_Line.nunique()),'branches':int(raw.Branch.nunique())}
    return raw,daily,audit

def split_daily(daily):
    a=int(len(daily)*.7); b=a+int(round(len(daily)*.15))
    return daily.iloc[:a],daily.iloc[a:b],daily.iloc[b:]

def prepare():
    raw,daily,audit=load_daily()
    daily.to_csv(ROOT/'data/processed/daily_sales.csv')
    (ROOT/'reports/data_quality.json').write_text(json.dumps(audit,indent=2))
    raw.groupby('Product_Line').Total.sum().to_csv(ROOT/'reports/category_totals.csv')
    raw.groupby('Branch').Total.sum().to_csv(ROOT/'reports/branch_totals.csv')
    return daily,audit
