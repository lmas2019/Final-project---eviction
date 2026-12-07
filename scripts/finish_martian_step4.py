"""Monitor disjoint workers, then aggregate and verify only a complete run."""
from pathlib import Path
import subprocess
import sys
import time
import psutil

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/martian_step4_v1'


def main():
    start=time.time()
    resumed_mlp=False
    background=[]
    while True:
        completed=len(list((OUT/'jobs').glob('*/*/*/*/complete.json')))
        print(f'Evaluation checkpoints: {completed}/270 completed.',flush=True)
        if completed==270:
            break
        workers=[]
        active_models=set()
        for process in psutil.process_iter(['pid','cmdline']):
            if any('run_martian_step4_worker.py' in part for part in (process.info['cmdline'] or [])):
                workers.append(process.pid)
                command=process.info['cmdline']
                if '--models' in command:
                    active_models.update(part for part in command[command.index('--models')+1:] if part in ['MARTIAN','flat_MLP','single_LSTM'])
        mlp_jobs=len(list((OUT/'jobs').glob('*/*/*/flat_MLP/complete.json')))
        if mlp_jobs<27 and 'flat_MLP' not in active_models and len(active_models)<2 and not resumed_mlp:
            # MLP was stopped to relieve real memory pressure; resume once a slot is free.
            logfile=(OUT/'resumed_mlp_worker.log').open('a',encoding='utf-8')
            process=subprocess.Popen([sys.executable,'-u','scripts/run_martian_step4_worker.py','--models','flat_MLP'],
                cwd=ROOT,stdout=logfile,stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            background.append((process,logfile))
            resumed_mlp=True
            workers.append(process.pid)
            print('Resumed remaining MLP fits in the available worker slot.',flush=True)
        if not workers:
            raise RuntimeError('Workers stopped before every job completed; resume missing jobs before finalization.')
        if time.time()-start>6*3600:
            raise RuntimeError('Monitoring limit reached; checkpoints preserved, no completion claimed.')
        time.sleep(45)
    commands=[['scripts/evaluate_martian_step4.py','--summarize-only'],
        ['scripts/verify_martian_step4.py'],['scripts/audit_martian_shortlists.py'],
        ['scripts/report_martian_step4.py']]
    for command in commands:
        print('Running '+command[0],flush=True)
        subprocess.run([sys.executable,*command],cwd=ROOT,check=True)
    print('Verified step4 outputs and report are ready for review. Roadmap/handover completion update follows review.',flush=True)


if __name__=='__main__':
    main()
