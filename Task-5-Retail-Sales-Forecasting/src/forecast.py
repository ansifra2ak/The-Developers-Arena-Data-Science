import os
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL','2')
os.environ.setdefault('TF_NUM_INTRAOP_THREADS','2')
os.environ.setdefault('TF_NUM_INTEROP_THREADS','2')
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.arima.model import ARIMA
from pathlib import Path
import joblib
LAG=14
NAMES=['Naive','Seasonal naive','ARIMA','Random Forest','LSTM','GRU']
def windows(y,lag=LAG):
    y=np.asarray(y,dtype=float)
    return np.array([y[i-lag:i] for i in range(lag,len(y))]),y[lag:]

def fit(name,y):
    y=np.asarray(y,dtype=float)
    if len(y)<=LAG or not np.isfinite(y).all(): raise ValueError('Insufficient or invalid history')
    obj={'name':name,'history':y,'model':None,'scaler':None}
    if name=='ARIMA': obj['model']=ARIMA(y,order=(2,0,1)).fit()
    elif name=='Random Forest':
        x,t=windows(y); obj['model']=RandomForestRegressor(n_estimators=120,max_depth=5,random_state=42,n_jobs=2).fit(x,t)
    elif name in ('LSTM','GRU'):
        import tensorflow as tf
        tf.keras.utils.set_random_seed(42)
        tf.keras.backend.clear_session()
        scaler=StandardScaler().fit(y.reshape(-1,1)); z=scaler.transform(y.reshape(-1,1)).ravel(); x,t=windows(z)
        layer=tf.keras.layers.LSTM if name=='LSTM' else tf.keras.layers.GRU
        net=tf.keras.Sequential([tf.keras.Input((LAG,1)),layer(16),tf.keras.layers.Dense(1)])
        net.compile(optimizer='adam',loss='mse'); net.fit(x[...,None],t,epochs=25,batch_size=16,shuffle=False,verbose=0)
        obj.update(model=net,scaler=scaler)
    elif name not in ('Naive','Seasonal naive'): raise ValueError(name)
    return obj

def predict(obj,horizon):
    if not isinstance(horizon,int) or horizon<1: raise ValueError('Invalid horizon')
    name=obj['name']; history=list(obj['history']); m=obj['model']; s=obj['scaler']
    if name=='ARIMA': return np.maximum(0,np.asarray(m.forecast(horizon),dtype=float))
    out=[]
    for _ in range(horizon):
        if name=='Naive': v=history[-1]
        elif name=='Seasonal naive': v=history[-7]
        elif name=='Random Forest': v=m.predict(np.array(history[-LAG:]).reshape(1,-1))[0]
        else:
            z=s.transform(np.array(history[-LAG:]).reshape(-1,1)).reshape(1,LAG,1)
            v=s.inverse_transform(np.asarray(m(z,training=False)).reshape(1,1))[0,0]
        v=max(0,float(v)); out.append(v); history.append(v)
    return np.array(out)

def save(obj,folder):
    folder=Path(folder); folder.mkdir(parents=True,exist_ok=True); payload=dict(obj)
    if obj['name'] in ('LSTM','GRU'):
        obj['model'].save(folder/'best_model.keras'); payload['model']=None
    joblib.dump(payload,folder/'best_model.joblib')

def load(folder):
    folder=Path(folder); obj=joblib.load(folder/'best_model.joblib')
    if obj['name'] in ('LSTM','GRU'):
        import tensorflow as tf
        obj['model']=tf.keras.models.load_model(folder/'best_model.keras',compile=False)
    return obj
