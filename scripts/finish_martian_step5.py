"""Run/resume checkpointed checks with one hidden worker, then verify."""
from pathlib import Path
import json,os,subprocess,sys,time
import psutil
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/martian_step5_v1'

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    lock=OUT/'controller.lock'
    if lock.exists():
        old=json.loads(lock.read_text())
        if psutil.pid_exists(old['pid']):raise RuntimeError('A controller is already running; use status, do not start another.')
        lock.unlink()
    with lock.open('x') as f:json.dump({'pid':os.getpid(),'started':time.strftime('%Y-%m-%d %H:%M:%S')},f)
    try:
        assert json.loads((OUT/'setup_checks.json').read_text())['status']=='passed','Run setup checks first'
        jobs=json.loads((OUT/'planned_jobs.json').read_text())
        with (OUT/'worker.log').open('a',encoding='utf-8') as logfile:
            worker=subprocess.Popen([sys.executable,'-u','scripts/run_martian_step5.py','worker','--shard','0','--shards','1'],cwd=ROOT,stdout=logfile,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            (OUT/'active_worker.json').write_text(json.dumps({'controller_pid':os.getpid(),'worker_pid':worker.pid,'log':'output/martian_step5_v1/worker.log'}))
            while worker.poll() is None:
                done=sum((OUT/'jobs'/j['job_id']/'complete.json').exists() for j in jobs)
                print(time.strftime('%H:%M:%S')+f' {done}/{len(jobs)} jobs complete; worker {worker.pid}',flush=True)
                time.sleep(45)
            if worker.returncode:raise RuntimeError(f'Worker stopped (exit{worker.returncode}); inspect worker.log. Completed checkpoints remain resumable.')
        for python,script,args in [(sys.executable,'scripts/run_martian_step5.py',['summarize']),(str(ROOT/'.venv/Scripts/python.exe'),'scripts/verify_martian_step5.py',[])]:
            subprocess.run([python,script,*args],cwd=ROOT,check=True)
        (OUT/'run_complete.json').write_text(json.dumps({'status':'model_checks_verified','jobs':len(jobs),'source_validation':'separate gate; see report placeholders','report_update':'Review all seed/ablation/spatial results before replacing report placeholders'}))
        print('Model checks verified. Review results before final report claims. No automatic Git push.',flush=True)
    finally:
        if lock.exists() and json.loads(lock.read_text())['pid']==os.getpid():lock.unlink()

if __name__=='__main__':main()
