import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from config.settings import ROOT

def generate(df,report,importance,meta):
    dest=ROOT/'visualizations'
    def finish(name):
        plt.tight_layout();plt.savefig(dest/f'{name}.png',dpi=155);plt.close()
    plt.figure(figsize=(8,4));plt.hist(df.Price,bins=20);plt.xlabel('Price (source units)');plt.ylabel('Properties');plt.title('Target distribution');finish('price_distribution')
    plt.figure(figsize=(7,4));plt.scatter(df.Area,df.Price,alpha=.6);plt.xlabel('Area (source units)');plt.ylabel('Price');plt.title('Area and property price');finish('area_price')
    plt.figure(figsize=(9,5));s=report.copy();s['label']=s.model+' / '+s.engineered.map({True:'engineered',False:'raw'});plt.barh(s.label[::-1],s.cv_rmse[::-1]);plt.xlabel('5-fold training CV RMSE');finish('model_comparison')
    plt.figure(figsize=(8,4));plt.barh(importance.feature[::-1],importance.mae_increase[::-1],xerr=importance['std'][::-1]);plt.xlabel('Increase in held-out MAE when shuffled');finish('feature_importance')
    p=pd.read_csv(ROOT/'reports/test_predictions.csv');plt.figure(figsize=(5,5));plt.scatter(p.actual,p.predicted);lo=min(p.actual.min(),p.predicted.min());hi=max(p.actual.max(),p.predicted.max());plt.plot([lo,hi],[lo,hi],'--');plt.xlabel('Actual');plt.ylabel('Predicted');finish('actual_predicted')
    plt.figure(figsize=(7,4));plt.scatter(p.predicted,p.residual);plt.axhline(0,linestyle='--');plt.xlabel('Predicted');plt.ylabel('Actual − predicted');finish('residuals')
    pivot=report[report.model!='Dummy'].pivot(index='model',columns='engineered',values='cv_rmse');pivot.columns=['Raw','Engineered'];pivot.plot.bar(figsize=(9,4));plt.ylabel('Training CV RMSE');finish('feature_engineering')
    m=meta['test_metrics']; raw=report[(report.model==meta['algorithm']) & (~report.engineered)].iloc[0].cv_rmse
    eng=report[(report.model==meta['algorithm']) & (report.engineered)].cv_rmse
    comparison=f'Raw CV RMSE {raw:,.2f}; engineered CV RMSE {eng.iloc[0]:,.2f}.' if len(eng) else 'Dummy baseline has no feature-engineered variant.'
    lines=f'''# Evaluation report — Task 4\n\n## Method\n300 supplied records; {meta['train_rows']} train and {meta['test_rows']} held out. Five-fold shuffled training-only CV; fold-local imputation, encoding and scaling. Grid tuning and selection use CV RMSE, not held-out scores. Test comparisons are descriptive only.\n\n## Selected model\n{meta['algorithm']} (engineered features: {meta['engineered']}). CV RMSE: {meta['cv_rmse']:,.2f}. Held-out MAE {m['mae']:,.2f}; MSE {m['mse']:,.2f}; RMSE {m['rmse']:,.2f}; R² {m['r2']:.4f}. See model_comparison.csv for all variants.\n\n## Five required questions\n1. Predictive power: {importance.iloc[0].feature} has the largest mean held-out permutation MAE increase ({importance.iloc[0].mae_increase:,.2f}). See feature_importance.csv; correlated inputs may share importance.\n2. Algorithms: compare the CV and held-out metrics in model_comparison.csv; smaller errors and higher R² are desirable.\n3. Complexity: the selected model is {meta['algorithm']}; fit_seconds and CV RMSE show the measured training cost and accuracy trade-off. Prefer simpler models if differences are small.\n4. Feature engineering: {comparison} See paired CV results for every algorithm; extra features are not automatically beneficial.\n5. Business implications: use estimates for preliminary pricing and prioritization, not binding valuations; evaluate uncertainty and validate against recent, representative sales before use.\n\n## Limitations\nSmall dataset, unknown collection method, currency and area/age units; no external validation or geographic/time transfer evidence. No causal claims. Prediction errors are not confidence intervals. No real-market accuracy guarantee.\n'''
    (ROOT/'reports/evaluation_report.md').write_text(lines)
