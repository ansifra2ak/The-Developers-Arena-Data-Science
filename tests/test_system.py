import numpy as np
import pandas as pd
import pytest
from src.data import load_daily,split_daily,ROOT
from src.forecast import fit,predict,windows,load
from main import metrics
from fastapi.testclient import TestClient
from api.main import app
client=TestClient(app)
def test_data():
    raw,d,a=load_daily(); assert len(raw)==2000 and d.index.is_monotonic_increasing
    assert raw.Invoice_ID.is_unique and d.model_input.notna().all()
def test_split():
    _,d,_=load_daily(); a,b,c=split_daily(d); assert len(a)+len(b)+len(c)==len(d); assert a.index.max()<b.index.min()<c.index.min()
def test_missing():
    _,d,_=load_daily(); assert d.loc[~d.observed,'recorded_total'].isna().all(); assert d.model_input.equals(d.recorded_total.ffill())
def test_windows():
    x,y=windows(np.arange(20)); assert x.shape==(6,14) and x[0,-1]==13 and y[0]==14
def test_metrics():
    r=metrics([1,np.nan,3],[2,500,3]); assert r['mae']==.5 and r['n_scored']==2
@pytest.mark.parametrize('name',['Naive','Seasonal naive','Random Forest'])
def test_forecast(name):
    p=predict(fit(name,np.arange(1,50)),30); assert len(p)==30 and np.isfinite(p).all() and (p>=0).all()
@pytest.mark.skipif(not (ROOT/'models/metadata.json').exists(),reason='Train first')
def test_saved_model():
    obj=load(ROOT/'models'); p=predict(obj,30); stored=pd.read_csv(ROOT/'reports/future_forecast.csv').forecast; assert np.allclose(p,stored,rtol=1e-5,atol=1e-5)
@pytest.mark.skipif(not (ROOT/'models/metadata.json').exists(),reason='Train first')
@pytest.mark.parametrize('h',[1,7,14,30])
def test_api(h):
    r=client.post('/forecast',json={'horizon':h}); assert r.status_code==200 and len(r.json()['forecast'])==h
@pytest.mark.parametrize('h',[0,31,-1,1.5,'7',None])
def test_invalid(h): assert client.post('/forecast',json={'horizon':h}).status_code==422
def test_monitor(): assert client.get('/monitor').status_code==200 and client.get('/metrics').status_code==200
@pytest.mark.skipif(not (ROOT/'models/metadata.json').exists(),reason='Train first')
def test_health(): assert client.get('/health').status_code==200 and client.get('/model').status_code==200
