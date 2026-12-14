import json,logging,time
from collections import deque
from threading import Lock
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel,Field
import pandas as pd
import psutil
from prometheus_client import Counter,Histogram,generate_latest,CONTENT_TYPE_LATEST
from src.data import ROOT
app=FastAPI(title='Retail Forecast Intelligence',version='1.0')
COUNTER=Counter('retail_api_requests_total','HTTP requests',['method','status'])
LATENCY=Histogram('retail_api_latency_seconds','HTTP latency')
recent=deque(maxlen=1000); lock=Lock(); stats={'requests':0,'errors':0}; log=logging.getLogger('uvicorn.error')
class ForecastRequest(BaseModel):
    horizon:int=Field(default=7,ge=1,le=30,strict=True)
@app.middleware('http')
async def observe(request:Request,call_next):
    start=time.perf_counter(); status=500
    try:
        response=await call_next(request); status=response.status_code; return response
    finally:
        elapsed=time.perf_counter()-start; COUNTER.labels(request.method,str(status)).inc(); LATENCY.observe(elapsed)
        with lock:
            stats['requests']+=1; stats['errors']+=int(status>=400); recent.append(elapsed*1000)
        log.info('method=%s status=%s elapsed_ms=%.2f',request.method,status,elapsed*1000)
def metadata():
    try: return json.loads((ROOT/'models/metadata.json').read_text())
    except (FileNotFoundError,ValueError): raise HTTPException(503,'Train the model first')
@app.get('/health')
def health():
    metadata()
    if not (ROOT/'reports/future_forecast.csv').exists(): raise HTTPException(503,'Forecast missing')
    return {'status':'ready'}
@app.get('/model')
def model(): return metadata()
@app.post('/forecast')
def forecast(req:ForecastRequest):
    md=metadata()
    try: frame=pd.read_csv(ROOT/'reports/future_forecast.csv').head(req.horizon)
    except (FileNotFoundError,ValueError): raise HTTPException(503,'Forecast unavailable')
    if len(frame)!=req.horizon: raise HTTPException(503,'Incomplete forecast')
    return {'model':md['model'],'version':md['version'],'history_end':md['history_end'],'units':md['units'],'forecast':frame.to_dict('records')}
@app.get('/monitor')
def monitor():
    with lock: values=list(recent); counts=dict(stats)
    return {**counts,'recent_mean_latency_ms':sum(values)/len(values) if values else 0,'process_rss_mb':psutil.Process().memory_info().rss/1024**2,'scope':'current API process; resets on restart'}
@app.get('/metrics')
def metrics(): return Response(generate_latest(),media_type=CONTENT_TYPE_LATEST)
