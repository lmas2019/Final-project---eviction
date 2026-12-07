import sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import run_martian_step5 as m
import numpy as np
m.configure();m.bound_data_threads();m.validate()
batches,scalers,target=m.load_fold()
small={k:{'scaled_x':[a[:64] for a in b['scaled_x']],'scaled_y':b['scaled_y'][:64]} for k,b in batches.items() if k!='test'}
counts={}
for name,expected in [('without_filing',2229),('without_labor',1619),('without_acs',3267)]:
 m.keras.backend.clear_session();m.keras.utils.set_random_seed(1710)
 model,keep=m.ablated_model(name)
 assert model.count_params()==expected,(name,model.count_params())
 hist=model.fit([small['train']['scaled_x'][i] for i in keep],small['train']['scaled_y'],validation_data=([small['validation']['scaled_x'][i] for i in keep],small['validation']['scaled_y']),epochs=2,batch_size=32,shuffle=True,verbose=0)
 assert all(np.isfinite(a).all() for a in hist.history.values())
 counts[name]=model.count_params()
spatial,s,t=m.subset_and_scale(batches,True)
for scaler,x in zip(s,spatial['train']['x']):
 np.testing.assert_array_equal(scaler.minimum,x.reshape(-1,x.shape[-1]).min(axis=0))
 np.testing.assert_array_equal(scaler.maximum,x.reshape(-1,x.shape[-1]).max(axis=0))
assert len(set(spatial['train']['keys'].GEOID)&set(spatial['test']['keys'].GEOID))==0
assert len(set(spatial['validation']['keys'].GEOID)&set(spatial['test']['keys'].GEOID))==0
report={'status':'passed','ablation_parameters':counts,'all_ablation_training_paths_finite':True,'spatial_sides_disjoint':True,'spatial_scalers_recomputed_from_training_side':True,'smoke_epochs':2,'smoke_data':'training/validation only; no test scoring','production_epochs_unchanged':200}
m.save(m.OUT/'setup_checks.json',report);print(json.dumps(report,indent=2))
