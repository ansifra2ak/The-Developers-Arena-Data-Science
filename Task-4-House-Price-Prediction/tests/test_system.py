import pytest,joblib,pandas as pd
from fastapi.testclient import TestClient
from config.settings import MODEL,FEATURES,ROOT
from src.data_preprocessing import load_data
from src.feature_engineering import FeatureBuilder
from src.model_inference import predict,metadata
from app.api import app
client=TestClient(app)
def example(): return load_data()[FEATURES].iloc[0].to_dict()
def test_dataset():
    d=load_data();assert len(d)==300;assert d.Property_ID.is_unique;assert not d.isna().any().any()
def test_features():
    d=load_data()[FEATURES];x=FeatureBuilder().fit_transform(d);assert x.Area_per_bedroom.iloc[0]==d.Area.iloc[0]/d.Bedrooms.iloc[0]
def test_splits():
    a=pd.read_csv(ROOT/'data/processed/train.csv');b=pd.read_csv(ROOT/'data/processed/test.csv');assert len(a)==240 and len(b)==60;assert not set(a.Property_ID)&set(b.Property_ID)
def test_models():
    d=pd.read_csv(ROOT/'reports/model_comparison.csv');assert d.model.nunique()==6;assert len(d)==11;assert d.cv_rmse.notna().all()
def test_selection():
    d=pd.read_csv(ROOT/'reports/model_comparison.csv');assert metadata()['algorithm']==d.sort_values('cv_rmse').iloc[0].model
def test_persisted_prediction(): assert predict(example(),joblib.load(MODEL))>0
def test_invalid():
    x=example();x['Area']=-1
    with pytest.raises(ValueError):predict(x)
def test_category():
    x=example();x['Location']='Unknown'
    with pytest.raises(ValueError):predict(x)
def test_api():
    r=client.post('/predict',json=example());assert r.status_code==200;assert r.json()['predicted_price']==pytest.approx(predict(example()))
def test_api_invalid():
    x=example();x['Bedrooms']=0;assert client.post('/predict',json=x).status_code==422
    assert client.post('/predict',json={}).status_code==422
def test_health(): assert client.get('/health').json()['status']=='ok';assert client.get('/model').status_code==200
