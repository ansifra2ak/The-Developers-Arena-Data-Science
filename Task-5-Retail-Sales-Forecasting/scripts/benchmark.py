import json,time,urllib.request,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run(base='http://127.0.0.1:8001',n=40):
    latencies=[]; errors=0; start=time.perf_counter()
    for _ in range(n):
        t=time.perf_counter()
        try:
            req=urllib.request.Request(base+'/forecast',data=b'{"horizon":30}',headers={'Content-Type':'application/json'})
            with urllib.request.urlopen(req,timeout=10) as r: assert len(json.load(r)['forecast'])==30
            latencies.append((time.perf_counter()-t)*1000)
        except Exception: errors+=1
    elapsed=time.perf_counter()-start
    report={'attempts':n,'successes':len(latencies),'errors':errors,'mean_ms':statistics.mean(latencies) if latencies else None,'p95_ms':sorted(latencies)[max(0,int(.95*len(latencies)+.999)-1)] if latencies else None,'successful_requests_per_second':len(latencies)/elapsed,'scenario':'sequential local HTTP; warm API; cached 30-day forecast'}
    (ROOT/'reports/api_benchmark.json').write_text(json.dumps(report,indent=2)); print(report)
    return report
if __name__=='__main__': run(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8001')
