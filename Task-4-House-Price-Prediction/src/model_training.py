import json, hashlib, time, platform
from datetime import datetime, timezone
import joblib, numpy as np, pandas as pd, sklearn
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression,Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor,GradientBoostingRegressor
from sklearn.model_selection import train_test_split,KFold,GridSearchCV
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.inspection import permutation_importance
from config.settings import ROOT, DATA, MODEL, FEATURES, TARGET, SEED
from src.data_preprocessing import load_data
from src.feature_engineering import pipeline

def metrics(y,p):
    mse=mean_squared_error(y,p)
    return {'mae':mean_absolute_error(y,p),'mse':mse,'rmse':float(np.sqrt(mse)),'r2':r2_score(y,p)}

def train():
    df=load_data(); X=df[FEATURES]; y=df[TARGET]
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=SEED)
    cv=KFold(5,shuffle=True,random_state=SEED)
    specs=[('Dummy',DummyRegressor(),{}),('Linear Regression',LinearRegression(),{}),('Ridge',Ridge(),{'model__alpha':[.1,1,10,100]}),('Decision Tree',DecisionTreeRegressor(random_state=SEED),{'model__max_depth':[3,5,8,None],'model__min_samples_leaf':[2,5]}),('Random Forest',RandomForestRegressor(n_estimators=100,random_state=SEED,n_jobs=1),{'model__max_depth':[5,10,None],'model__min_samples_leaf':[1,3]}),('Gradient Boosting',GradientBoostingRegressor(random_state=SEED),{'model__n_estimators':[80,150],'model__max_depth':[2,3],'model__learning_rate':[.05,.1]})]
    results=[]; fitted={}
    for name,est,grid in specs:
        for engineered in ([False] if name=='Dummy' else [False,True]):
            start=time.perf_counter(); search=GridSearchCV(pipeline(est,engineered),grid,cv=cv,scoring='neg_root_mean_squared_error',n_jobs=1,error_score='raise')
            search.fit(Xtr,ytr); key=(name,engineered); fitted[key]=search.best_estimator_
            results.append({'model':name,'engineered':engineered,'cv_rmse':-search.best_score_,'cv_rmse_sd':search.cv_results_['std_test_score'][search.best_index_],'fit_seconds':time.perf_counter()-start,'params':json.dumps(search.best_params_)})
    # Select only on training CV, before evaluating held-out rows.
    best=min(results,key=lambda r:r['cv_rmse']); model=fitted[(best['model'],best['engineered'])]
    for r in results: r.update(metrics(yte,fitted[(r['model'],r['engineered'])].predict(Xte)))
    report=pd.DataFrame(results).sort_values('cv_rmse'); report.to_csv(ROOT/'reports/model_comparison.csv',index=False)
    pred=model.predict(Xte); residual=yte.to_numpy()-pred
    pd.DataFrame({'actual':yte.to_numpy(),'predicted':pred,'residual':residual,'property_id':df.loc[Xte.index,'Property_ID'].to_numpy()}).to_csv(ROOT/'reports/test_predictions.csv',index=False)
    imp=permutation_importance(model,Xte,yte,scoring='neg_mean_absolute_error',n_repeats=20,random_state=SEED)
    importance=pd.DataFrame({'feature':FEATURES,'mae_increase':imp.importances_mean,'std':imp.importances_std}).sort_values('mae_increase',ascending=False)
    importance.to_csv(ROOT/'reports/feature_importance.csv',index=False)
    df.loc[Xtr.index].to_csv(ROOT/'data/processed/train.csv',index=False);df.loc[Xte.index].to_csv(ROOT/'data/processed/test.csv',index=False)
    metadata={'version':'1.0','trained_utc':datetime.now(timezone.utc).isoformat(),'algorithm':best['model'],'engineered':best['engineered'],'cv_rmse':best['cv_rmse'],'test_metrics':metrics(yte,pred),'train_rows':len(Xtr),'test_rows':len(Xte),'seed':SEED,'sklearn':sklearn.__version__,'python':platform.python_version(),'dataset_sha256':hashlib.sha256(DATA.read_bytes()).hexdigest(),'bounds':{c:[int(df[c].min()),int(df[c].max())] for c in FEATURES[:4]},'categories':{c:sorted(df[c].unique().tolist()) for c in FEATURES[4:]},'target_units':'Unspecified source price units','parameters':json.loads(best['params'])}
    joblib.dump(model,MODEL,compress=3); (ROOT/'models/model_metadata.json').write_text(json.dumps(metadata,indent=2))
    from src.model_evaluation import generate
    generate(df,report,importance,metadata)
    print('Selected:',best['model'],'engineered:',best['engineered'],'test:',metadata['test_metrics']); return metadata
if __name__=='__main__': train()
