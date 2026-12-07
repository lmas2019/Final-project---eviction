"""Checkpointed, prespecified robustness checks; never overwrite step 4.

Prepare the protocol before fitting. Workers own disjoint deterministic shards.
Original checkpoints supply seed 1710; new seeds are never selected by test loss.
"""
from pathlib import Path
import argparse
import gc
import hashlib
import json
import os
import platform
import subprocess
import sys
import time

os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL','2')
os.environ.setdefault('TF_ENABLE_ONEDNN_OPTS','0')
os.environ.setdefault('OMP_NUM_THREADS','2')
os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
from martian_network import ROOT, MinMax, configure, build_model, keras, tf
from martian_fold_cache import load_fold
import evaluate_martian_step4 as previous
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

OUT=ROOT/'output/martian_step5_v1'
SPEC=ROOT/'martian_step5_v1_spec.json'
NEURAL=['MARTIAN','flat_MLP','single_LSTM']
VARIANTS=['without_filing','without_labor','without_acs']


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+f'.{os.getpid()}.tmp')
    temp.write_text(json.dumps(value,indent=2),encoding='utf-8');temp.replace(path)
def log(message):print(time.strftime('%H:%M:%S')+' '+message,flush=True)


def prepare():
    OUT.mkdir(parents=True,exist_ok=True)
    if SPEC.exists():
        validate();log('Existing protocol and input hashes verified');return
    original=json.loads((ROOT/'martian_architecture_v1_spec.json').read_text())
    counts=pd.read_csv(ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv',dtype={'GEOID':str})
    totals=counts[counts.month.str.startswith('2023')].groupby('GEOID').filings_2020.sum().rename('filings_2023').reset_index().sort_values(['filings_2023','GEOID']).reset_index(drop=True)
    assert len(totals)==198
    rng=np.random.default_rng(1710);assign=[]
    for pair in range(99):
        held=int(rng.integers(0,2))
        for position in range(2):
            row=totals.iloc[pair*2+position]
            assign.append({'GEOID':row.GEOID,'filings_2023':int(row.filings_2023),'pair':pair,'side':'heldout' if position==held else 'train'})
    pd.DataFrame(assign).to_csv(OUT/'geographic_split.csv',index=False)
    folds=pd.read_csv(ROOT/'output/martian_architecture_v1/walk_forward_fold_plan.csv')
    jobs=[]
    for row in folds[folds.test_rows>0].itertuples():
        base={'sensitivity':row.sensitivity,'gap':int(row.paper_gap_months),'fold':row.fold_id}
        for seed in [1711,1712]:jobs.append(base|{'experiment':'repeat','model':'MARTIAN','seed':seed})
        if row.sensitivity=='full_11_labor':
            for variant in VARIANTS:
                for seed in [1710,1711,1712]:jobs.append(base|{'experiment':'ablation','model':variant,'seed':seed})
            for model in previous.MODELS:
                for seed in ([1710,1711,1712] if model=='MARTIAN' else [1710]):
                    jobs.append(base|{'experiment':'spatial','model':model,'seed':seed})
    for i,job in enumerate(jobs):job['job_id']=f'{i:04d}'
    save(OUT/'planned_jobs.json',jobs)
    sources=[ROOT/'martian_architecture_v1_spec.json',ROOT/'output/martian_architecture_v1/sample_availability.csv',ROOT/'output/martian_architecture_v1/walk_forward_fold_plan.csv',ROOT/'output/martian_step4_v1/all_predictions.csv',ROOT/'output/martian_step4_v1/independent_verification.json',ROOT/'scripts/martian_network.py',ROOT/'scripts/martian_fold_cache.py',ROOT/'scripts/evaluate_martian_step4.py',Path(__file__),OUT/'geographic_split.csv',OUT/'planned_jobs.json']+[ROOT/item['file'] for item in original['sources']]
    caches=sorted((ROOT/'output/martian_step4_v1/fold_cache').glob('*/*.pickle'))
    sources+=caches
    protocol={
        'version':'martian_step5_v1','created':'2026-12-07','status':'locked before new fits',
        'purpose':'Complete predefined stability, branch removal and geographic transfer checks; no 211 or calibration',
        'seeds':[1710,1711,1712],
        'repeat_scope':'MARTIAN at all three seeds, both input versions, all gaps/folds. Other temporal benchmark results remain seed1710; no claim of measured benchmark seed variability.',
        'reuse':'Original MARTIAN seed1710 checkpoints/predictions reused unchanged, not refitted',
        'ablation_scope':'Primary full11 cohort only; remove each branch, all three seeds, all nonempty folds and gaps; same eligible train/validation/test rows as full model',
        'ablation_initialization':'Build original full model at paired seed, reuse retained branch initial weights, initialize a new sigmoid fusion head with retained width. Excluded branch has no fitted parameters.',
        'spatial_scope':'Primary full11; original99/99 split rule; fit/scale/early-stop only99training-side tracts; evaluate held-out-side labels. MARTIAN three seeds; all nine minimum comparators at seed1710.',
        'spatial_scope_limit':'Held-out tract filing histories remain inputs; this is label transfer with local history, not cold-start forecasting. Pairing uses2023 totals, before test period.',
        'fixed2021_scope':'Primary MARTIAN all three seeds; matched old/current-complete test keys. Reuse each checkpoint only after proving training AND validation ACS arrays already equal2021 values; otherwise refuse reuse and require a separately versioned refit.',
        'exposure_and_alert_policy':'Preserve step4 fixed2021 rate metrics. December7 released-denominator/alert diagnostics are separate exploratory checks; no threshold or production rule chosen.',
        'training':'Original Adam0.0002,MSE,batch32,max200,patience10,restorebest; training-onlyminmax; deterministicTF; two compute/data threads; no epoch truncation or best-seed selection',
        'metrics':'Per-seed pooled countRMSE/MAE, equal-nonempty-foldRMSE/Spearman, per-origin count/rate ranking; mean/SD across all three seeds, paired ablation differences, spatial full-vs-baseline; no significance claim from three seeds',
        'missingness':'Do not restore rows after removing a branch; primary original eligibility retained. Fixed2021 sensitivity has its explicitly reported intersection cohort.',
        'source_validation':'Direct numeric ACS subject-table validation is a separate gate. Missing-key HTML is not data. Source/release gaps must be reported even if computation passes.',
        'jobs':len(jobs),'new_neural_fits':sum(j['model'] in NEURAL+VARIANTS for j in jobs),
        'sources':[{'file':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p)} for p in dict.fromkeys(sources)],
        'runtime':{'python':platform.python_version(),'tensorflow':tf.__version__,'keras':keras.__version__},
        'reporting':'Retrospective methodological adaptation; original Dallas data/helper unavailable; do not claim exact Dallas reproduction or operational validation'}
    save(SPEC,protocol)
    log(f'Locked {len(jobs)} jobs, {protocol["new_neural_fits"]} new neural fits')


def validate():
    protocol=json.loads(SPEC.read_text())
    for item in protocol['sources']:
        assert sha(ROOT/item['file'])==item['sha256'],'Locked input/code changed: '+item['file']
    return protocol


def subset_and_scale(batches,spatial=False):
    if not spatial:return batches,None,None
    sides=pd.read_csv(OUT/'geographic_split.csv',dtype={'GEOID':str}).set_index('GEOID').side
    result={}
    for split,b in batches.items():
        required='heldout' if split=='test' else 'train'
        mask=b['keys'].GEOID.map(sides).eq(required).to_numpy()
        result[split]={'keys':b['keys'].loc[mask].reset_index(drop=True),'x':[x[mask] for x in b['x']],'y':b['y'][mask]}
        assert len(result[split]['keys'])>0
    scalers=[MinMax().fit(x) for x in result['train']['x']];target=MinMax().fit(result['train']['y'])
    for b in result.values():
        b['scaled_x']=[s.transform(x) for s,x in zip(scalers,b['x'])];b['scaled_y']=target.transform(b['y'])
    assert set(result['train']['keys'].GEOID).isdisjoint(result['test']['keys'].GEOID)
    assert set(result['validation']['keys'].GEOID).isdisjoint(result['test']['keys'].GEOID)
    return result,scalers,target


def ablated_model(variant):
    full=build_model(11)
    removed={'without_filing':0,'without_labor':1,'without_acs':2}[variant]
    keep=[i for i in range(3) if i!=removed]
    reps=[full.get_layer(name).output for name in ['filing_representation','labor_representation','acs_representation']]
    fused=keras.layers.Concatenate(name='ablation_fusion')([reps[i] for i in keep])
    output=keras.layers.Dense(1,activation='sigmoid',name='ablation_prediction')(fused)
    model=keras.Model([full.inputs[i] for i in keep],output,name=variant)
    model.compile(optimizer=keras.optimizers.Adam(learning_rate=.0002,beta_1=.9,beta_2=.999,epsilon=1e-7),loss='mse')
    return model,keep


def bound_data_threads():
    from keras.src.trainers.data_adapters.array_data_adapter import ArrayDataAdapter
    original=ArrayDataAdapter.get_tf_dataset
    def bounded(self):
        options=tf.data.Options();options.threading.private_threadpool_size=2;options.threading.max_intra_op_parallelism=2
        return original(self).with_options(options)
    ArrayDataAdapter.get_tf_dataset=bounded


class Progress(keras.callbacks.Callback):
    def __init__(self,job):super().__init__();self.job=job
    def on_epoch_end(self,epoch,logs=None):
        if epoch==0 or (epoch+1)%50==0:log(f'{self.job}: epoch{epoch+1} val={logs["val_loss"]:.6f}')


def run_job(job):
    directory=OUT/'jobs'/job['job_id'];done=directory/'complete.json'
    if done.exists():return
    directory.mkdir(parents=True,exist_ok=True)
    start=time.time();log('START '+json.dumps(job))
    batches,scalers,target=load_fold(job['fold'],job['gap'],job['sensitivity'])
    if job['experiment']=='spatial':batches,scalers,target=subset_and_scale(batches,True)
    info={};name=job['model'];previous.SEED=job['seed']
    if name in NEURAL+VARIANTS:
        keras.backend.clear_session();gc.collect();keras.utils.set_random_seed(job['seed'])
        if name in VARIANTS:model,keep=ablated_model(name)
        else:model=previous.build_neural(name,batches['train']['x'][1].shape[-1]);keep=None
        def inputs(split):
            return [batches[split]['scaled_x'][i] for i in keep] if keep is not None else previous.neural_inputs(batches[split],name)
        callback=keras.callbacks.EarlyStopping(monitor='val_loss',patience=10,min_delta=0,mode='min',restore_best_weights=True)
        history=model.fit(inputs('train'),batches['train']['scaled_y'],validation_data=(inputs('validation'),batches['validation']['scaled_y']),epochs=200,batch_size=32,shuffle=True,callbacks=[callback,Progress(job['job_id'])],verbose=0)
        assert all(np.isfinite(v).all() for v in history.history.values())
        prediction=target.inverse(model(inputs('test'),training=False).numpy()).ravel()
        model.save(directory/'model.keras');save(directory/'history.json',history.history)
        info={'epochs':len(history.history['loss']),'best_epoch':int(np.argmin(history.history['val_loss']))+1,'best_val_scaled_mse':float(min(history.history['val_loss'])),'parameters':model.count_params()}
        del model;keras.backend.clear_session();gc.collect()
    else:
        prediction,info=previous.fit_predict(name,batches,target,directory,job['job_id'])
    assert len(prediction)==len(batches['test']['keys']) and np.isfinite(prediction).all()
    frame=batches['test']['keys'].copy();frame['experiment']=job['experiment'];frame['model']=name;frame['seed']=job['seed'];frame['fold_id']=job['fold']
    frame['actual']=batches['test']['y'].ravel();frame['predicted']=prediction;frame['reference_trailing3']=batches['test']['x'][0][:,-3:,0].mean(axis=1)
    frame['target_train_min']=float(target.minimum[0]);frame['target_train_max']=float(target.maximum[0])
    frame.to_csv(directory/'predictions.csv',index=False)
    save(directory/'scalers.json',{'inputs':[s.state() for s in scalers],'target':target.state()})
    save(directory/'split_audit.json',{k:{'rows':len(v['keys']),'tracts':sorted(v['keys'].GEOID.unique()),'origins':sorted(v['keys'].origin.unique()),'latest_label':v['keys'].label_assumed_available_at.max()} for k,v in batches.items()})
    save(done,job|info|{'rows':len(frame),'seconds':round(time.time()-start,2),'predictions_sha256':sha(directory/'predictions.csv'),'protocol_sha256':sha(SPEC)})
    log('DONE '+job['job_id']+' '+str(info)+' '+str(round(time.time()-start))+'s')


def worker(shard,shards):
    validate();configure();bound_data_threads()
    jobs=json.loads((OUT/'planned_jobs.json').read_text())
    for i,job in enumerate(jobs):
        if i%shards==shard:run_job(job)
    log(f'Worker {shard} finished')


def core_predictions():
    previous_data=pd.read_csv(ROOT/'output/martian_step4_v1/all_predictions.csv',dtype={'GEOID':str})
    old=previous_data[previous_data.model.eq('MARTIAN')].copy();old['experiment']='repeat'
    files=sorted((OUT/'jobs').glob('*/predictions.csv'))
    frames=[old]+[pd.read_csv(f,dtype={'GEOID':str}) for f in files if f.with_name('complete.json').exists()]
    return pd.concat(frames,ignore_index=True)


def fixed_acs(data):
    spec=json.loads((ROOT/'martian_architecture_v1_spec.json').read_text())
    acs=pd.read_csv(ROOT/'output/martian_architecture_v1/code_feature_derivatives_acs2021.csv',dtype={'GEOID':str}).set_index('GEOID')[spec['features']['acs_order']]
    registry=json.loads((OUT/'planned_jobs.json').read_text());results=[];audits=[]
    primary=data[(data.experiment=='repeat')&(data.sensitivity=='full_11_labor')&(data.model=='MARTIAN')]
    for (seed,gap,fold),frame in primary.groupby(['seed','paper_gap_months','fold_id']):
        batches,scalers,target=load_fold(fold,int(gap),'full_11_labor')
        for split in ['train','validation']:
            old=acs.reindex(batches[split]['keys'].GEOID).to_numpy(dtype='float32')
            np.testing.assert_array_equal(old,batches[split]['x'][2])
        if seed==1710:checkpoint=ROOT/f'output/martian_step4_v1/jobs/full_11_labor/gap{gap}/{fold}/MARTIAN/model.keras'
        else:
            job=next(j for j in registry if j['experiment']=='repeat' and j['sensitivity']=='full_11_labor' and j['gap']==gap and j['fold']==fold and j['seed']==seed)
            checkpoint=OUT/'jobs'/job['job_id']/'model.keras'
        assert checkpoint.exists()
        ordered=frame.sort_values(['origin','GEOID']).reset_index(drop=True)
        assert ordered[['origin','GEOID']].equals(batches['test']['keys'][['origin','GEOID']])
        old=acs.reindex(ordered.GEOID).to_numpy(dtype='float32');complete=np.isfinite(old).all(axis=1)
        inputs=[x[complete] for x in batches['test']['scaled_x']];inputs[2]=scalers[2].transform(old[complete])
        keras.backend.clear_session();model=keras.models.load_model(checkpoint)
        current=target.inverse(model([x[complete] for x in batches['test']['scaled_x']],training=False).numpy()).ravel()
        np.testing.assert_allclose(current,ordered.loc[complete,'predicted'],atol=1e-5,rtol=1e-6)
        changed=ordered.loc[complete].copy();changed['predicted']=target.inverse(model(inputs,training=False).numpy()).ravel();changed['experiment']='fixed2021'
        results.append(changed)
        audits.append({'seed':int(seed),'gap':int(gap),'fold':fold,'original_test_rows':len(frame),'matched_test_rows':int(complete.sum()),'train_and_validation_unchanged':True,'checkpoint_sha256':sha(checkpoint)})
        del model;keras.backend.clear_session();gc.collect()
    save(OUT/'fixed2021_checks.json',audits)
    return pd.concat(results,ignore_index=True)


def basic(frame):
    e=frame.predicted-frame.actual
    return {'rows':len(frame),'origins':frame.origin.nunique(),'rmse':float(np.sqrt(np.mean(e**2))),'mae':float(np.mean(abs(e))),'bias':float(np.mean(e)),'spearman':float(spearmanr(frame.actual,frame.predicted).statistic) if frame.actual.nunique()>1 and frame.predicted.nunique()>1 else None}


def summarize():
    validate();jobs=json.loads((OUT/'planned_jobs.json').read_text())
    assert all((OUT/'jobs'/j['job_id']/'complete.json').exists() for j in jobs),'Cannot report an incomplete run'
    data=core_predictions();configure();data=pd.concat([data,fixed_acs(data)],ignore_index=True)
    denominators=pd.read_csv(ROOT/'output/county_replication_audit/county_198tracts_eight_acs_counts_2021.csv',dtype={'GEOID':str})[['GEOID','renter_households']]
    data=data.drop(columns='renter_households',errors='ignore').merge(denominators,on='GEOID',validate='many_to_one')
    key=['experiment','sensitivity','paper_gap_months','model','seed','origin','GEOID'];assert not data.duplicated(key).any()
    data.to_csv(OUT/'all_predictions.csv',index=False)
    group=['experiment','sensitivity','paper_gap_months','model','seed'];folds=[];origins=[];summary=[]
    for keys,f in data.groupby(group+['fold_id']):folds.append(dict(zip(group+['fold_id'],keys))|basic(f))
    folds=pd.DataFrame(folds);folds.to_csv(OUT/'fold_metrics.csv',index=False)
    for keys,f in data.groupby(group+['origin']):
        valid=f.renter_households>0;r=f[valid];record=dict(zip(group+['origin'],keys))|basic(f)
        record['rate_spearman']=float(spearmanr(r.actual/r.renter_households,r.predicted/r.renter_households).statistic) if len(r)>1 else None
        origins.append(record)
    origins=pd.DataFrame(origins);origins.to_csv(OUT/'origin_metrics.csv',index=False)
    for keys,f in data.groupby(group):
        sub=folds
        for col,v in zip(group,keys):sub=sub[sub[col]==v]
        summary.append(dict(zip(group,keys))|basic(f)|{'mean_fold_rmse':float(sub.rmse.mean()),'mean_fold_spearman':float(sub.spearman.mean()),'nonempty_folds':len(sub)})
    summary=pd.DataFrame(summary);summary.to_csv(OUT/'per_seed_metrics.csv',index=False)
    summary.groupby(group[:-1],dropna=False).agg(seeds=('seed','count'),mean_fold_rmse_mean=('mean_fold_rmse','mean'),mean_fold_rmse_sd=('mean_fold_rmse','std'),pooled_rmse_mean=('rmse','mean'),pooled_rmse_sd=('rmse','std'),mae_mean=('mae','mean'),mae_sd=('mae','std')).reset_index().to_csv(OUT/'seed_summary.csv',index=False)
    paired=[]
    for keys,f in data[data.experiment.isin(['ablation','fixed2021'])].groupby(group):
        exp,sens,gap,model,seed=keys
        reference=data[(data.experiment=='repeat')&(data.sensitivity==sens)&(data.paper_gap_months==gap)&(data.seed==seed)&(data.model=='MARTIAN')]
        p=f.merge(reference,on=['origin','GEOID'],suffixes=('_candidate','_full'),validate='one_to_one');assert len(p)==len(f)
        np.testing.assert_array_equal(p.actual_candidate,p.actual_full)
        diffs=[]
        for fold,pf in p.groupby('fold_id_candidate'):
            diffs.append(np.sqrt(np.mean((pf.predicted_candidate-pf.actual_candidate)**2))-np.sqrt(np.mean((pf.predicted_full-pf.actual_full)**2)))
        paired.append(dict(zip(group,keys))|{'rows':len(p),'mean_fold_rmse_difference_candidate_minus_full':float(np.mean(diffs)),'pooled_rmse_difference_candidate_minus_full':float(np.sqrt(np.mean((p.predicted_candidate-p.actual_candidate)**2))-np.sqrt(np.mean((p.predicted_full-p.actual_full)**2))),'mae_difference_candidate_minus_full':float(np.mean(abs(p.predicted_candidate-p.actual_candidate))-np.mean(abs(p.predicted_full-p.actual_full)))})
    pd.DataFrame(paired).to_csv(OUT/'paired_differences.csv',index=False)
    save(OUT/'computation_checks.json',{'status':'passed','completed_jobs':len(jobs),'new_neural_fits':sum(j['model'] in NEURAL+VARIANTS for j in jobs),'prediction_rows':len(data),'original_inputs_unchanged':True,'same_ablation_keys_checked':True,'fixed2021_train_validation_invariance_checked':True,'source_numeric_validation':'separate gate, see source validation report','no_completed_exact_Dallas_replication_claim':True})
    log('Summary complete; run independent verifier before reporting conclusions')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','worker','summarize','status']);parser.add_argument('--shard',type=int,default=0);parser.add_argument('--shards',type=int,default=2);args=parser.parse_args()
    if args.action=='prepare':prepare()
    elif args.action=='worker':worker(args.shard,args.shards)
    elif args.action=='summarize':summarize()
    else:
        jobs=json.loads((OUT/'planned_jobs.json').read_text());done=[j for j in jobs if (OUT/'jobs'/j['job_id']/'complete.json').exists()]
        log(f'{len(done)}/{len(jobs)} jobs complete')

if __name__=='__main__':main()
