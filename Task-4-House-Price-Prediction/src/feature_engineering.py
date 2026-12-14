from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from config.settings import NUMERIC, CATEGORICAL
EXTRA=['Area_per_bedroom','Bathrooms_per_bedroom','Area_age_interaction']
class FeatureBuilder(BaseEstimator,TransformerMixin):
    def __init__(self, enabled=True): self.enabled=enabled
    def fit(self,X,y=None): return self
    def transform(self,X):
        x=X.copy()
        if self.enabled:
            x['Area_per_bedroom']=x.Area/x.Bedrooms.clip(lower=1)
            x['Bathrooms_per_bedroom']=x.Bathrooms/x.Bedrooms.clip(lower=1)
            x['Area_age_interaction']=x.Area*x.Age
        return x

def pipeline(estimator, engineered=False):
    pre=ColumnTransformer([
        ('num',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),NUMERIC+(EXTRA if engineered else [])),
        ('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('encode',OneHotEncoder(handle_unknown='ignore',sparse_output=False))]),CATEGORICAL)])
    return Pipeline([('features',FeatureBuilder(engineered)),('preprocess',pre),('model',estimator)])
