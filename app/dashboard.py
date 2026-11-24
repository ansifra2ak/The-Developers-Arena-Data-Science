import os,json,urllib.request
from pathlib import Path
import pandas as pd
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
API=os.environ.get('RETAIL_API_URL','http://127.0.0.1:8001')
st.set_page_config(page_title='Retail Forecast Intelligence',layout='wide')
st.title('Retail Forecast Intelligence | Task 5')
st.caption('Historical demonstration • Recorded source totals, currency unspecified')
try:
    md=json.loads((ROOT/'models/metadata.json').read_text()); audit=json.loads((ROOT/'reports/data_quality.json').read_text()); comparison=pd.read_csv(ROOT/'reports/model_comparison.csv'); daily=pd.read_csv(ROOT/'data/processed/daily_sales.csv',parse_dates=['Date'])
except FileNotFoundError:
    st.error('Run python main.py before opening the dashboard.'); st.stop()
a,b,c,d=st.columns(4); a.metric('Transactions',audit['rows']); b.metric('Selected model',md['model']); c.metric('Held-out RMSE',f"{md['test_metrics']['rmse']:,.2f}"); d.metric('History ends',md['history_end'])
tabs=st.tabs(['Forecast','Historical analysis','Model comparison','Data quality','Monitoring','Reports'])
def call(path,payload=None):
    request=urllib.request.Request(API+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=10) as response: return json.load(response)
with tabs[0]:
    st.info('Forecast starts after the last observed date, not today. No calibrated uncertainty intervals.')
    horizon=st.slider('Forecast horizon (days)',1,30,7)
    if st.button('Generate forecast',type='primary'):
        try:
            result=call('/forecast',{'horizon':horizon}); st.session_state['forecast']=result
        except Exception as e: st.error(f'API unavailable: {e}')
    if 'forecast' in st.session_state:
        result=st.session_state['forecast']; frame=pd.DataFrame(result['forecast']); st.metric('Forecast total',f"{frame.forecast.sum():,.2f}"); st.line_chart(frame.set_index('date')); st.dataframe(frame,hide_index=True); st.download_button('Download forecast',frame.to_csv(index=False),'forecast.csv','text/csv')
with tabs[1]:
    st.line_chart(daily.set_index('Date').recorded_total)
    for x in ['monthly_sales','category_totals','branch_totals']: st.image(str(ROOT/'visualizations'/f'{x}.png'))
    st.caption('Category and branch figures are descriptive, not category-specific forecasts.')
with tabs[2]:
    st.dataframe(comparison,hide_index=True); st.image(str(ROOT/'visualizations/model_comparison.png')); st.image(str(ROOT/'visualizations/backtest.png'))
with tabs[3]: st.json(audit); st.warning('Invoice arithmetic inconsistencies: use recorded totals only. Missing days are not assumed to have zero sales.')
with tabs[4]:
    st.button('Refresh live metrics')
    try:
        m=call('/monitor'); a,b,c,d=st.columns(4); a.metric('Requests',m['requests']); b.metric('Errors',m['errors']); c.metric('Mean latency (ms)',f"{m['recent_mean_latency_ms']:.2f}"); d.metric('RSS (MB)',f"{m['process_rss_mb']:.1f}"); st.caption(m['scope']); st.caption('Forecast accuracy drift cannot be measured without new observed outcomes.')
    except Exception as e: st.error(str(e))
with tabs[5]:
    st.markdown((ROOT/'reports/evaluation.md').read_text());
    for f in sorted((ROOT/'reports').glob('*')):
        if f.is_file(): st.download_button(f'Download {f.name}',f.read_bytes(),f.name,key=f.name)
