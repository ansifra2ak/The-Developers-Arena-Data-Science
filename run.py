import argparse,os,subprocess,sys,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT); os.environ['PYTHONPATH']=str(ROOT)+os.pathsep+os.environ.get('PYTHONPATH','')
parser=argparse.ArgumentParser(); parser.add_argument('--prepare-only',action='store_true'); parser.add_argument('--docker',action='store_true'); args=parser.parse_args()
if args.docker: sys.exit(subprocess.call(['docker','compose','up','--build']))
if sys.version_info[:2]!=(3,12): sys.exit('Use Python 3.12: activate .venv and run python run.py')
py=sys.executable
def run(*cmd): subprocess.run([py,*cmd],check=True)
run('-m','pip','install','-r','requirements.txt') if not args.prepare_only else None
run('-m','ipykernel','install','--sys-prefix','--name','python3'); run('main.py'); run('scripts/build_notebooks.py')
with open(ROOT/'reports/test_results.txt','w') as f:
    p=subprocess.run([py,'-m','pytest','-q'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); print(p.stdout); f.write(p.stdout.replace(str(ROOT),'[PROJECT]')); p.check_returncode()
if args.prepare_only: sys.exit(0)
procs=[]
try:
    procs.append(subprocess.Popen([py,'-m','uvicorn','api.main:app','--host','127.0.0.1','--port','8001']))
    for _ in range(60):
        if procs[0].poll() is not None: raise RuntimeError('API failed; check port 8001')
        try:
            with urllib.request.urlopen('http://127.0.0.1:8001/health',timeout=1): break
        except Exception: time.sleep(1)
    else: raise RuntimeError('API readiness timed out')
    run('scripts/benchmark.py')
    procs.append(subprocess.Popen([py,'-m','streamlit','run','app/dashboard.py','--server.address','127.0.0.1','--server.port','8502']))
    print('Dashboard: http://127.0.0.1:8502 | API: http://127.0.0.1:8001/docs',flush=True)
    while all(p.poll() is None for p in procs): time.sleep(1)
finally:
    for p in procs:
        if p.poll() is None: p.terminate()
    for p in procs:
        try: p.wait(timeout=10)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
