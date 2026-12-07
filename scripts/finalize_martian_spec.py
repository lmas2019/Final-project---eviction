"""Finalize the architecture and dry-run data/fold availability without fitting."""
from pathlib import Path
import hashlib
import json
import math
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/martian_architecture_v1'
OUT.mkdir(parents=True, exist_ok=True)


def prepare_code_features(year):
    frame = pd.read_csv(ROOT/f'output/county_replication_audit/county_198tracts_acs_source_cells_with_moes_{year}.csv',dtype={'GEOID':str}).set_index('GEOID')
    result = pd.DataFrame(index=frame.index)
    result['S2502_C05_001E'] = frame.B25003_E003
    for variable,cell in [('S2502_C05_018E','008'),('S2502_C05_019E','009'),('S2502_C05_020E','010'),('S2502_C05_021E','011')]:
        result[variable] = frame['B25013_E'+cell]
    result['S2503_C05_028E'] = frame.B25106_E028
    result['S2503_C05_045E'] = frame.B25106_E045
    below = ['005','008','013','016','020','023']
    above = ['028','031','036','039','043','046']
    numerator = frame[['B17015_E'+cell for cell in below]].sum(axis=1,min_count=6)
    denominator = frame[['B17015_E'+cell for cell in below+above]].sum(axis=1,min_count=12)
    result['S1702_C02_018E'] = (100*numerator/denominator.where(denominator>0)).round(1)
    result.to_csv(OUT/f'code_feature_derivatives_acs{year}.csv')
    result[result.isna().any(axis=1)].to_csv(OUT/f'undefined_code_features_acs{year}.csv')
    return result


def main():
    acs_old = prepare_code_features(2021)
    acs_new = prepare_code_features(2024)
    acs_columns = list(acs_old.columns)
    assert len(acs_columns)==8 and set(acs_old.index)==set(acs_new.index)
    registry=pd.read_csv(ROOT/'output/county_replication_audit/county_tract_to_labor_area.csv',dtype={'GEOID':str,'labor_area_code':str})
    counts=pd.read_csv(ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv',dtype={'GEOID':str})
    counts['period']=pd.PeriodIndex(pd.to_datetime(counts.month),freq='M')
    lookup=counts.set_index(['GEOID','period']).filings_2020
    labor_paths={'35300':ROOT/'output/martian_inputs/bls_metro_labor_monthly_wide.csv',
        '47930':ROOT/'output/county_replication_audit/waterbury_shelton_labor_monthly_wide.csv'}
    labor={}
    for area,path in labor_paths.items():
        frame=pd.read_csv(path)
        frame['period']=pd.PeriodIndex(frame.month,freq='M')
        labor[area]=frame.drop(columns='month').set_index('period')
    labor_columns=sorted(labor['35300'].columns)
    assert len(labor_columns)==11 and set(labor_columns)==set(labor['47930'].columns)
    origins=pd.period_range('2023-01','2026-07',freq='M')
    availability=[]
    for sensitivity in ['full_11_labor','employment_only_10']:
        columns=labor_columns if sensitivity=='full_11_labor' else [name for name in labor_columns if name!='metro_unemployment_rate']
        for origin in origins:
            date=origin.to_timestamp()
            acs=acs_new if date>=pd.Timestamp('2026-01-29') else acs_old
            filing_months=[origin-offset for offset in range(7,1,-1)]
            labor_months=[origin-offset for offset in range(8,2,-1)]
            labor_complete={area:np.isfinite(values.reindex(labor_months)[columns].to_numpy()).all() for area,values in labor.items()}
            for row in registry.itertuples():
                filing_values=np.array([lookup.get((row.GEOID,month),np.nan) for month in filing_months])
                static=acs.loc[row.GEOID,acs_columns].to_numpy(dtype=float)
                available=np.isfinite(filing_values).all() and labor_complete[row.labor_area_code] and np.isfinite(static).all()
                for horizon in [1,2,3]:
                    target=origin-2+horizon
                    value=lookup.get((row.GEOID,target),np.nan)
                    availability.append({'sensitivity':sensitivity,'GEOID':row.GEOID,'origin':str(origin),
                        'paper_gap_months':horizon,'target_month':str(target),
                        'label_assumed_available_at':str((target+2).to_timestamp().date()),
                        'inputs_complete':bool(available),'outcome_present':bool(np.isfinite(value)),
                        'latest_filing_month':str(origin-2),'latest_labor_month':str(origin-3),
                        'acs_period':'2020-2024' if date>=pd.Timestamp('2026-01-29') else '2017-2021'})
    data=pd.DataFrame(availability)
    assert not data.duplicated(['sensitivity','GEOID','origin','paper_gap_months']).any()
    data.to_csv(OUT/'sample_availability.csv',index=False)
    folds=[]
    starts=pd.PeriodIndex(pd.date_range('2025-05-01','2026-07-01',freq='3MS'),freq='M')
    for sensitivity in ['full_11_labor','employment_only_10']:
        for horizon in [1,2,3]:
            eligible=data[(data.sensitivity==sensitivity)&data.paper_gap_months.eq(horizon)&data.inputs_complete&data.outcome_present]
            for first in starts:
                fit_date=first.to_timestamp()
                planned=[str(first+offset) for offset in range(3) if first+offset<=pd.Period('2026-07','M')]
                known=eligible[(eligible.origin<str(first))&(pd.to_datetime(eligible.label_assumed_available_at)<=fit_date)]
                val_origins=sorted(known.origin.unique())[-3:]
                train=known[~known.origin.isin(val_origins)]
                validation=known[known.origin.isin(val_origins)]
                test=eligible[eligible.origin.isin(planned)]
                assert len(val_origins)==3 and len(validation)>=180*3 and len(train)>=180*12
                assert set(train.origin).isdisjoint(val_origins)
                assert pd.to_datetime(validation.label_assumed_available_at).max()<=fit_date
                assert pd.to_datetime(train.label_assumed_available_at).max()<=fit_date
                assert not set(train.GEOID)-set(registry.GEOID)
                folds.append({'sensitivity':sensitivity,'paper_gap_months':horizon,'fold_id':str(first),
                    'fit_date':str(fit_date.date()),'planned_test_origins':','.join(planned),
                    'available_test_origins':','.join(sorted(test.origin.unique())),
                    'validation_origins':','.join(val_origins),'training_rows':len(train),
                    'validation_rows':len(validation),'test_rows':len(test),
                    'latest_validation_label_available':validation.label_assumed_available_at.max(),
                    'status':'ready' if len(test) else 'no eligible test origins'})
    fold_frame=pd.DataFrame(folds)
    fold_frame.to_csv(OUT/'walk_forward_fold_plan.csv',index=False)

    source_paths=[ROOT/'data/literature/martian/ijcai22_martian.pdf',ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv',
        ROOT/'output/county_replication_audit/county_198tracts_eight_acs_counts_2021.csv',ROOT/'output/county_replication_audit/county_198tracts_eight_acs_counts_2024.csv',
        ROOT/'output/county_replication_audit/county_tract_to_labor_area.csv',*labor_paths.values()]
    specification={
        'version':'martian_county_architecture_v1','status':'finalized for implementation; data/fold dry-run verified; tensor implementation pending',
        'paper_url':'https://pike.psu.edu/publications/ijcai22.pdf',
        'scope':{'geography':'legacy New Haven County, 198 study tracts','target':'monthly filing case count',
            '211':'deferred extension after core replication','rate_denominator':'fixed 2017-2021 renters, evaluate positive denominators only; 197 tracts',
            'zero_renter_tract':'09009175501 remains in count training/scoring'},
        'paper_reported':{'history_months':6,'filing_branch':'LSTM then two dense layers','labor_branch':'LSTM then two dense layers',
            'static_branch':'MLP','fusion':'concatenate three representations and output layer','loss':'MSE','optimizer':'Adam','learning_rate':0.0002,
            'batch_size':32,'max_epochs':200,'early_stopping_patience':10,'scaling':'training-only min-max','paper_gaps':[1,2,3],
            'walk_forward_window_months':3,'metrics':['inverse-scale count RMSE','Spearman']},
        'architecture_choices':{
            'engine':'PyTorch 2.15.0 CPU, isolated x64 Python 3.12 environment',
            'filing_input_shape':['batch',6,1], 'labor_input_shape':['batch',6,11], 'acs_input_shape':['batch',8],
            'filing_lstm':{'hidden_size':32,'num_layers':1,'bidirectional':False,'batch_first':True,'bias':True,'state_reset':'zero for each independent sample'},
            'filing_dense':[{'in':32,'out':16,'activation':'relu'},{'in':16,'out':8,'activation':'relu'}],
            'labor_lstm':{'hidden_size':32,'num_layers':1,'bidirectional':False,'batch_first':True,'bias':True,'state_reset':'zero for each independent sample'},
            'labor_dense':[{'in':32,'out':16,'activation':'relu'},{'in':16,'out':8,'activation':'relu'}],
            'acs_dense':[{'in':8,'out':16,'activation':'relu'},{'in':16,'out':8,'activation':'relu'}],
            'fusion_width':24,'output':{'in':24,'out':1,'activation':'linear'},
            'dropout':0.0,'initialization':'seeded PyTorch module defaults, documented at implementation','dtype':'float32',
            'expected_trainable_parameters_pytorch_two_bias_lstm':11873},
        'features':{'filing':'chronologically ordered counts, oldest to newest','labor_order':labor_columns,'acs_order':acs_columns,
            'seasonality':'not added to the primary three-view network; seasonal historical baseline retained',
            'metro_assignment':'35300 New Haven for135tracts;47930 Waterbury-Shelton for63tracts'},
        'timing_choices':{'origin':'first day of calendar month o','filing_window':'o-7 through o-2',
            'labor_window':'o-8 through o-3','paper_target':'o-2+n for n=1,2,3',
            'known_label_date':'target month plus2, first day; assumed availability',
            'example_origin':'2025-05-01','example_filing_window':['2024-10','2025-03'],
            'example_labor_window':['2024-09','2025-02'], 'example_targets':['2025-04','2025-05','2025-06'],
            'interpretation':'gap1 is a previous-month nowcast under the assumed filing delay; gap2=current-origin month forecast, gap3=following month forecast',
            'optional_operational_extension':'an additional gap4 model would provide a third future calendar target; outside core gaps1-3 comparison'},
        'vintages':{'primary':'2017-2021 ACS before2026-01-29;2020-2024 on/after release',
            'acs2021_release':'2022-12-08','acs2024_release':'2026-01-29',
            'limitation':'Intermediate2022/2023 releases not reconstructed; primary uses two archived vintages.',
            'sensitivity':'fixed2021 ACS on identical keys;2025 city estimates are outside primary inputs'},
        'scalers':{'filings':'one feature scaler shared across six lags, fit on training inputs only',
            'labor':'one scaler per indicator, shared across time positions, training only',
            'acs':'one scaler per count feature, training only','target':'one global training-target scaler',
            'range':[0,1],'constant_feature':'training constant maps to0, denominator1 as sklearn convention',
            'out_of_range':'allow extrapolation; no clipping scaled validation or test inputs',
            'inverse_transform':'before all original-unit metrics'},
        'training_choices':{'separate_weights':'one model per gap/fold/seed','seeds':[1710,1711,1712],
            'adam_betas':[0.9,0.999],'adam_epsilon':1e-8,'weight_decay':0.0,
            'early_stop_monitor':'validation MSE','min_delta':0.0,'restore_best_checkpoint':True,
            'shuffle_training_samples':True,'shuffle_within_sequence':False,'sample_weighting':'equal',
            'post_stopping_refit':False,'deterministic':'seed Python/NumPy/torch; CPU deterministic algorithms; record runtime versions',
            'thread_count':2},
        'fold_choices':{'training_origin_start':'2023-01','test_origins':['2025-05','2026-08'],
            'test_blocks':'three calendar origins, final partial block August2026',
            'validation':'latest3 complete eligible origins with labels available at block fit date',
            'training':'all earlier eligible origins excluding validation, with released labels',
            'fit_frequency':'once at block start; freeze weights/scalers within block; inputs update per origin',
            'hyperparameters':'fixed here; no outcome-driven search','arch_selection':'none, fixed architecture across seeds',
            'label_overlap':'horizon-dependent label availability purges unavailable outcomes',
            'exposure_to_outcomes':'historical dates already inspected, exploratory replication'},
        'missingness':{'primary':'exclude incomplete histories; never replace source gaps with zero',
            'source_gap':'metro unemployment October2025 missing in both regions',
            'affected_primary_origins':['2026-01','2026-02','2026-03','2026-04','2026-05','2026-06'],
            'sensitivity':'drop unemployment feature, keep ten sector histories; independently versioned comparison',
            'ablations':'use full-model primary eligible keys for paired comparisons'},
        'benchmarks':{'minimum':['latest available','trailing3','trailing6','same target month last year','ridge','random forest','hist gradient boosting','single-branch LSTM','flat MLP'],
            'expanded_paper_suite':['support-vector regression','XGBoost','LightGBM','GRU','TabNet'],
            'fairness':'same gap,training labels,validation,test keys; flatten sequences for tabular models; benchmark settings locked before scoring',
            'labels':'report which subset of the paper suite is implemented'},
        'evaluation':{'primary':'mean across nonempty test origins of count RMSE; report raw and zero-clipped predictions, with clipping predefined',
            'ranking':'mean per-origin Spearman on counts, average ranks for ties; omit undefined correlation and report number omitted',
            'additional':['pooled count RMSE','count MAE','rate MAE on197eligibletracts','per-metro/tract-size errors','top3/top5 level and increase capture'],
            'seeds':'report every seed and mean/SD; no best-seed selection','folds':'report every planned/empty/partial fold',
            'uncertainty':'descriptive paired month-block resampling preserving all tracts, interpret small dependent sample',
            'negative_predictions':'retain raw counts; report clipped-at-zero count metrics as operational comparison; choose neither rule after scoring',
            'event_reference':'latest available3-month mean frozen at origin; event>=2 cases AND>=2 per1000 fixed renters; illustrative',
            'nowcast':'gap1 alert results labeled nowcast; no pre-event warning-time claim'},
        'ablations':['remove filing branch','remove labor branch','remove ACS branch'],
        'geographic_transfer':{'holdout':'99 training tracts,99 held-out tracts,seed1710',
            'split':'sort by2023 total filings then GEOID,form99adjacentpairs,seeded coin assignsone perpairtoheldout',
            'scaling_and_early_stopping':'training-side tracts only','heldout_inputs':'their historical counts available as inputs; heldout labels never used in fitting',
            'limitation':'tests spatial label transfer with known local history, not a history-free cold start'},
        'runtime':{'current_python':'3.13 ARM64,torch absent','compatible_interpreter':'C:/Users/lisas/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',
            'compatible_interpreter_architecture':'3.12 AMD64,verified','environment_plan':'create project-local .venv-martian-x64; install packages there; preserve existing environment',
            'verification':'public torch2.15 wheel metadata has win_amd64 wheels and no win_arm64 wheel; no installation performed in step2',
            'implementation_acceptance':['shape/parameter check','forward/backward update','inverse-scaling round-trip','causal fold checks','small batch overfit sanity check']},
        'sources':[{'file':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in source_paths],
    }
    author_metadata=json.loads((ROOT/'data/literature/martian/author_code/source.json').read_text())
    specification['author_source']={'repository':'https://github.com/maryam-tabar/MARTIAN.',
        'commit':author_metadata['commit'],'sha256':author_metadata['sha256'],
        'available':'MARTIAN.py','missing':'myutils.py, census_names.csv and Dallas datasets absent from repository listing',
        'code_vs_paper':'Source code resolves widths/activations and uses two ACS definitions more specific than the paper narrative.'}
    specification['architecture_choices']={
        'provenance':'Layer definitions copied conceptually from author MultiView_model, not guessed widths',
        'engine':'TensorFlow2.22.0 with Keras3.15.1 in isolated x64 Python3.12 environment',
        'filing_input_shape':['batch',6,1],'labor_input_shape':['batch',6,11],'acs_input_shape':['batch',8],
        'filing_branch':[{'type':'LSTM','units':16,'return_sequences':False}, {'type':'Dense','units':8,'activation':'relu'}, {'type':'Dense','units':4,'activation':'relu'}],
        'labor_branch':[{'type':'LSTM','units':16,'return_sequences':False}, {'type':'Dense','units':8,'activation':'relu'}, {'type':'Dense','units':1,'activation':'sigmoid'}],
        'acs_branch':[{'type':'Dense','units':16,'activation':'relu'}, {'type':'Dense','units':8,'activation':'relu'}, {'type':'Dense','units':1,'activation':'sigmoid'}],
        'fusion':'concatenate filing4,labor1,ACS1 => width6',
        'output':{'type':'Dense','units':1,'activation':'sigmoid'},
        'defaults':'Keras LSTM tanh, recurrent sigmoid, GlorotUniform input kernel, Orthogonal recurrent kernel, zero biases with unit forget bias, dropout0, recurrent_dropout0, statefulFalse. Dense GlorotUniform and zero bias.',
        'expected_parameters_full11':3557,'expected_parameters_employment10':3493,
        'dtype':'float32','independent_samples':'Reset recurrent state for each sample; preserve sequence order.'}
    specification['features']['paper_code_exact_acs_ids']=acs_columns
    specification['features']['code_definition_corrections']={
        'S2503_C05_028E':'Count of renter households with income below20000 AND housing costs>=30% of income, B25106_E028. Earlier all-income burden count was a paper-narrative approximation.',
        'S1702_C02_018E':'Percent below poverty among families receiving SSI/cash assistance, rather than a count. Derive100*below/(below+above),round1decimal; direct subject-table validation pending.',
        'derivation_files':'output/martian_architecture_v1/code_feature_derivatives_acs2021.csv and acs2024.csv',
        'zero_denominator':'Undefined percentages remain missing. Six2021 and nine2024 tracts require exclusion from complete-case primary samples. Counts retained in candidate universe.'}
    specification['paper_reported']['static_branch']='MLP16relu->8relu->1sigmoid, as author code'
    specification['paper_reported']['filing_branch']='LSTM16->Dense8relu->Dense4relu, as author code'
    specification['paper_reported']['labor_branch']='LSTM16->Dense8relu->Dense1sigmoid, as author code'
    specification['paper_reported']['fusion']='Concatenate width6->Dense1sigmoid, as author code'
    specification['training_choices']['adam_epsilon']=1e-7
    specification['training_choices']['initialization']='Seeded Keras defaults, record runtime versions and numerical differences from unavailable original environment'
    specification['training_choices']['deterministic']='Seed Python/NumPy/tf.keras, enable TensorFlow deterministic operations, record platform and versions'
    specification['fold_choices']['test_origins']=['2025-05','2026-07']
    specification['fold_choices']['test_blocks']='five planned blocks of three calendar origins. Incomplete-input rows excluded with coverage report.'
    specification['fold_choices']['author_driver']='validation-start loop Oct2020,Jan2021,Apr2021,Jul2021 yields Jan-Dec2021 test blocks; helper controls actual data split and is missing'
    specification['fold_choices']['deviation']='Our date ranges and label-availability purges are reconstructed adaptations, not verified author helper behavior.'
    specification['evaluation']['primary']='Author-style mean nonempty-fold count RMSE and fold Spearman using inverse-scaled predictions pooled within each fold; report sample sizes and incomplete folds.'
    specification['evaluation']['ranking']='Spearman pooled within each fold to match author metric helper; also report per-origin rank correlation for geographic interpretation.'
    specification['evaluation']['negative_predictions']='Sigmoid plus inverse min-max yields values within training target range. Report training target maxima and out-of-range actual outcomes; no post-hoc activation change.'
    specification['evaluation']['additional']+=['pooled all-fold scores','calendar-origin metrics','equal/full-fold-only sensitivity','training-range exceedances']
    specification['evaluation']['additional']=[value.replace('rate MAE on197eligibletracts','rate MAE on complete-case samples with positive fixed2021 renter denominator') for value in specification['evaluation']['additional']]
    specification['scalers']['acs']='one scaler per ACS variable, including the poverty percentage, training only'
    specification['benchmarks']['locked_minimum_settings']={
        'historical':'Use available filing counts at each origin, including same target month previous year; no fitted scalers required',
        'ridge':'Flatten80inputs, training min-max X and y; alpha from[0.1,1,10,100] chosen only by fold validation RMSE, smallest alpha breaks ties',
        'random_forest':'Flatten80inputs,100trees,max_depth8,min_samples_leaf8,max_features1.0,seed as neural run,n_jobs2; fixed settings',
        'hist_gradient_boosting':'Flatten80inputs,max_iter100,max_depth3,learning_rate0.05,l2_regularization10,early_stoppingFalse;fixed settings',
        'flat_MLP':'Flatten80inputs,Dense32relu->Dense16relu->Dense1sigmoid; same neural optimizer/stopping settings',
        'single_LSTM':'Concatenate filing1+labor11+currentACS8 repeated at six time steps =>6x20; LSTM16->Dense8relu->Dense1sigmoid; same training settings',
        'expanded_suite':'Additional models require their own recorded settings before scoring; omission disclosed in replication report'}
    specification['missingness']['undefined_subject_percent']='Exclude incomplete ACS samples in primary; report six2021/nine2024 undefined-denominator tracts and actual sample keys. myutils missing-value behavior is unknown.'
    specification['runtime']={'current_environment':'Python3.13 ARM64, TensorFlow absent',
        'engine':'TensorFlow2.22.0/Keras3.15.1 matching author framework',
        'compatible_interpreter':'C:/Users/lisas/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',
        'compatible_interpreter_architecture':'Python3.12 AMD64 verified',
        'environment_plan':'Create project-local .venv-martian-x64, leave shared runtime dependencies untouched',
        'package_check':'TensorFlow2.22.0 cp312 win_amd64 wheel exists; install and CPU forward/backward compatibility remain pending',
        'no_install_in_step2':True,
        'implementation_acceptance':['Keras parameter count3557','branch shapes4/1/1 and fusion6','forward/backward finite loss','sigmoid and inverse-scaling bounds','causal fold checks','tiny-batch learning sanity check']}
    additional_sources=[ROOT/'data/literature/martian/author_code/MARTIAN.py',ROOT/'data/literature/martian/author_code/acs2021_subject_variable_metadata.json',
        ROOT/'data/literature/martian/author_code/acs2024_subject_variable_metadata.json',
        ROOT/'output/county_replication_audit/county_198tracts_acs_source_cells_with_moes_2021.csv',ROOT/'output/county_replication_audit/county_198tracts_acs_source_cells_with_moes_2024.csv']
    specification['sources'] += [{'file':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in additional_sources]
    parameter_count=4*16*(1+16+1)+(16*8+8)+(8*4+4)+4*16*(11+16+1)+(16*8+8)+(8+1)+(8*16+16)+(16*8+8)+(8+1)+(6+1)
    assert parameter_count==3557
    spec_path=ROOT/'martian_architecture_v1_spec.json'
    spec_path.write_text(json.dumps(specification,indent=2))
    counts_by=data[data.origin.between('2025-05','2026-07')].groupby(['sensitivity','paper_gap_months']).agg(eligible_rows=('inputs_complete','sum'),planned_rows=('GEOID','size')).reset_index()
    counts_by.to_csv(OUT/'evaluation_coverage_plan.csv',index=False)
    assert counts_by[counts_by.sensitivity.eq('full_11_labor')].eligible_rows.eq(1725).all()
    assert counts_by[counts_by.sensitivity.eq('employment_only_10')].eligible_rows.eq(2862).all()
    summary={'architecture_parameters':parameter_count,'candidate_tracts':198,'complete_acs_2021_tracts':192,'complete_acs_2024_tracts':189,
        'primary_test_origins':9,'sensitivity_test_origins':15,
        'primary_predictions_all_three_gaps':1725*3,'sensitivity_predictions_all_three_gaps':2862*3,
        'fold_records':len(fold_frame),'primary_nonempty_fold_gap_pairs':int(((fold_frame.sensitivity=='full_11_labor')&(fold_frame.test_rows>0)).sum()),
        'shape_check':'symbolic dimensions and parameter formula verified; actual tensor execution awaits step3',
        'spec_sha256':hashlib.sha256(spec_path.read_bytes()).hexdigest()}
    (OUT/'design_checks.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
