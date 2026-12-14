import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd,streamlit as st
from config.settings import ROOT
from src.model_inference import metadata,predict
st.set_page_config(page_title='Real Estate Intelligence',page_icon='🏠',layout='wide')
st.title('Real Estate Intelligence | Task 4')
st.caption('Educational model • estimates in original dataset units • not a market valuation')
try: m=metadata()
except OSError: st.error('Run the training launcher first.');st.stop()
a,b,c,d=st.columns(4);a.metric('Selected model',m['algorithm']);b.metric('Test R²',f"{m['test_metrics']['r2']:.4f}");c.metric('Test MAE',f"{m['test_metrics']['mae']:,.0f}");d.metric('Held-out properties',m['test_rows'])
tabs=st.tabs(['Predict price','Model comparison','Feature importance','EDA & diagnostics','Reports'])
with tabs[0]:
    with st.form('property'):
        values={}
        for name,(lo,hi) in m['bounds'].items(): values[name]=st.number_input(name,min_value=lo,max_value=hi,value=(lo+hi)//2,step=1)
        for name,choices in m['categories'].items(): values[name]=st.selectbox(name,choices)
        if st.form_submit_button('Predict property price'):
            try: st.success(f'Estimated price: {predict(values):,.2f} (source units)');st.caption('Historical test MAE is a dataset-level average error, not an individual prediction interval.')
            except Exception as e: st.error(f'Prediction unavailable: {e}')
with tabs[1]:
    st.dataframe(pd.read_csv(ROOT/'reports/model_comparison.csv'));st.image(str(ROOT/'visualizations/model_comparison.png'));st.image(str(ROOT/'visualizations/feature_engineering.png'))
with tabs[2]:
    st.dataframe(pd.read_csv(ROOT/'reports/feature_importance.csv'));st.image(str(ROOT/'visualizations/feature_importance.png'))
with tabs[3]:
    for chart in ['price_distribution','area_price','actual_predicted','residuals']:st.image(str(ROOT/f'visualizations/{chart}.png'))
with tabs[4]:
    st.markdown((ROOT/'reports/evaluation_report.md').read_text())
    for p in sorted((ROOT/'reports').glob('*')): st.download_button(f'Download {p.name}',p.read_bytes(),file_name=p.name)
    st.json(m)
