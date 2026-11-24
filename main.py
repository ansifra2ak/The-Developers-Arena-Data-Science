import argparse,json,time,hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.data import ROOT,RAW,prepare,split_daily
from src.forecast import NAMES,fit,predict,save

def metrics(actual,pred):
    actual=np.asarray(actual,dtype=float); pred=np.asarray(pred,dtype=float); mask=np.isfinite(actual)
    a=actual[mask]; p=pred[mask]; e=a-p
    return {'mae':float(np.mean(abs(e))),'rmse':float(np.sqrt(np.mean(e**2))),'wape_pct':float(100*sum(abs(e))/sum(abs(a))) if sum(abs(a)) else None,'n_scored':len(a)}

def train(classical_only=False):
    daily,audit=prepare(); tr,va,te=split_daily(daily); names=NAMES[:4] if classical_only else NAMES
    rows=[]; forecasts=[]
    for name in names:
        for label,hist,target in [('validation',tr,va),('test',pd.concat([tr,va]),te)]:
            start=time.perf_counter(); obj=fit(name,hist.model_input); fit_s=time.perf_counter()-start; start=time.perf_counter(); p=predict(obj,len(target)); pred_s=time.perf_counter()-start
            rows.append({'model':name,'split':label,'fit_seconds':fit_s,'predict_seconds':pred_s,**metrics(target.recorded_total,p)})
            forecasts.extend({'model':name,'split':label,'date':str(d.date()),'actual':a,'forecast':v} for d,a,v in zip(target.index,target.recorded_total,p))
        print('Evaluated',name,flush=True)
    result=pd.DataFrame(rows); best=result[result.split=='validation'].sort_values(['rmse','mae']).iloc[0].model
    result.to_csv(ROOT/'reports/model_comparison.csv',index=False); f=pd.DataFrame(forecasts); f.to_csv(ROOT/'reports/backtest_predictions.csv',index=False)
    obj=fit(best,daily.model_input); save(obj,ROOT/'models'); p=predict(obj,30)
    future=pd.DataFrame({'date':pd.date_range(daily.index[-1]+pd.Timedelta(days=1),periods=30),'forecast':p}); future.to_csv(ROOT/'reports/future_forecast.csv',index=False)
    md={'version':'1.0','model':best,'selection':'lowest validation RMSE; fixed-origin recursive forecast','history_end':audit['end'],'max_horizon':30,'training_days':len(tr),'validation_days':len(va),'test_days':len(te),'classical_only':classical_only,'dataset_sha256':hashlib.sha256(RAW.read_bytes()).hexdigest(),'units':'Unspecified source units','test_metrics':result[(result.model==best)&(result.split=='test')].iloc[0].to_dict()}
    (ROOT/'models/metadata.json').write_text(json.dumps(md,indent=2))
    def chart(name):
        plt.tight_layout(); plt.savefig(ROOT/'visualizations'/f'{name}.png',dpi=130); plt.close()
    daily.recorded_total.plot(figsize=(10,4),title='Daily recorded totals'); chart('daily_sales')
    daily.recorded_total.resample('MS').sum().plot(kind='bar',title='Monthly recorded totals',figsize=(10,4)); chart('monthly_sales')
    result.pivot(index='model',columns='split',values='rmse').plot(kind='bar',title='Fixed-origin RMSE',figsize=(9,4)); chart('model_comparison')
    bestf=f[(f.model==best)&(f.split=='test')].set_index('date'); bestf[['actual','forecast']].plot(title='Held-out forecasts',figsize=(10,4)); chart('backtest')
    future.set_index('date').forecast.plot(title='30 days after last observation',figsize=(10,4)); chart('future_forecast')
    for typ in ['category','branch']:
        pd.read_csv(ROOT/'reports'/f'{typ}_totals.csv',index_col=0).plot(kind='bar',title=f'Recorded totals by {typ}',figsize=(9,4),legend=False); chart(f'{typ}_totals')
    report=f'''# Forecast evaluation\n\nSelected model: {best}. Validation-only selection by RMSE. Train {len(tr)}, validation {len(va)}, test {len(te)} days. Missing observations excluded from scoring; forward-fill uses only prior values. Forecasts start after {audit['end']}; they are historical demonstrations, not current demand predictions.\n\n## Five analysis questions\n1. Architecture: compare validation and test MAE/RMSE/WAPE in model_comparison.csv. Recurrent models may overfit the short history; choose by validation, not complexity.\n2. Preprocessing: daily aggregation, causal forward-fill, 14-day lag windows, training-only scaling for neural models.\n3. Latency: precompute a versioned 30-day forecast at training time and serve slices. Run the API benchmark to measure actual local response times.\n4. Ethics: unknown currency, inconsistent invoice arithmetic, limited history, no individual customer forecasts; do not use as sole purchasing or staffing basis.\n5. Edge cases: reject horizons outside 1–30; missing dates not scored; nonnegative forecasts. No verified future outcomes or calibrated intervals.\n\nTest metrics: {md['test_metrics']}\n'''
    (ROOT/'reports/evaluation.md').write_text(report); print(json.dumps(md,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--classical-only',action='store_true'); train(parser.parse_args().classical_only)
