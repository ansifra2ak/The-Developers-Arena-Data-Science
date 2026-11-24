from pathlib import Path
import nbformat as n
from nbclient import NotebookClient
ROOT=Path(__file__).resolve().parents[1]
notebooks=[('01_data_exploration','Inspect transaction schema, date coverage and data quality.',"from src.data import load_daily\nraw,daily,audit=load_daily()\nprint(audit)\ndaily.recorded_total.plot(title='Daily recorded totals')"),('02_time_series_preprocessing','Inspect chronological splits and causal lag windows.',"from src.data import load_daily,split_daily\nfrom src.forecast import windows\n_,daily,_=load_daily()\ntr,va,te=split_daily(daily)\nprint([(str(x.index[0].date()),str(x.index[-1].date()),len(x)) for x in (tr,va,te)])\nx,y=windows(tr.model_input)\nprint(x.shape,y.shape)"),('03_model_comparison','Review the output of the six-model training pipeline.',"import pandas as pd\npd.read_csv('reports/model_comparison.csv')"),('04_forecast_evaluation','Inspect test forecasts and future demonstration.',"import pandas as pd\nimport json\nprint(json.load(open('models/metadata.json')))\npd.read_csv('reports/future_forecast.csv').set_index('date').plot(title='Historical forecast demonstration')")]
for name,desc,code in notebooks:
    nb=n.v4.new_notebook(cells=[n.v4.new_markdown_cell('# '+name+'\n'+desc),n.v4.new_code_cell(code)],metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}})
    NotebookClient(nb,timeout=180,kernel_name='python3',resources={'metadata':{'path':str(ROOT)}}).execute(); n.write(nb,ROOT/'notebooks'/f'{name}.ipynb')
