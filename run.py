"""One-command local setup, training, testing and serving."""
import os,sys,subprocess,venv,time,webbrowser
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
def main():
    folder=ROOT/'.venv'; py=folder/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if not py.exists(): venv.EnvBuilder(with_pip=True).create(folder)
    def run(*args,**kw): return subprocess.run([str(py),*args],check=True,**kw)
    run('-m','pip','install','-r','requirements.txt')
    run('main.py')
    # Ensure the notebook kernel points to this environment, not a global Python.
    run('-m','ipykernel','install','--prefix',str(folder),'--name','python3')
    run('scripts/build_notebooks.py')
    result=subprocess.run([str(py),'-m','pytest','-q'],capture_output=True,text=True)
    (ROOT/'reports/test_results.txt').write_text(result.stdout+result.stderr)
    print(result.stdout+result.stderr,flush=True); result.check_returncode()
    api=subprocess.Popen([str(py),'-m','uvicorn','app.api:app','--host','127.0.0.1','--port','8000'])
    ui=None
    try:
        ui=subprocess.Popen([str(py),'-m','streamlit','run','app/dashboard.py','--server.address','127.0.0.1','--server.port','8501'])
        print('Dashboard: http://127.0.0.1:8501 | API: http://127.0.0.1:8000/docs',flush=True)
        time.sleep(3)
        if api.poll() is not None or ui.poll() is not None: raise RuntimeError('Server startup failed; check terminal and occupied ports')
        webbrowser.open('http://127.0.0.1:8501'); ui.wait()
    except KeyboardInterrupt: pass
    finally:
        for proc in (ui,api):
            if proc is not None and proc.poll() is None: proc.terminate()
        for proc in (ui,api):
            if proc is not None:
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired: proc.kill()
if __name__=='__main__': main()
