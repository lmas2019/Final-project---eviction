"""Reproduce the already-passed data-loader thread-limit equivalence check."""
import json
import time
import numpy as np
from martian_network import ROOT, configure, build_model, keras, tf
from martian_fold_cache import load_fold
from keras.src.trainers.data_adapters.array_data_adapter import ArrayDataAdapter


def main():
    configure()
    batches,_,_=load_fold()
    training,validation=[batches[k] for k in ['train','validation']]
    x=[a[:257] for a in training['scaled_x']]
    y=training['scaled_y'][:257]
    vx=[a[:35] for a in validation['scaled_x']]
    vy=validation['scaled_y'][:35]
    keras.utils.set_random_seed(1710)
    standard=build_model()
    keras.utils.set_random_seed(1710)
    bounded=build_model()
    keras.utils.set_random_seed(1710)
    start=time.time()
    a=standard.fit(x,y,validation_data=(vx,vy),epochs=20,batch_size=32,shuffle=True,verbose=0)
    standard_time=time.time()-start
    original=ArrayDataAdapter.get_tf_dataset
    def dataset(self):
        options=tf.data.Options()
        options.threading.private_threadpool_size=2
        options.threading.max_intra_op_parallelism=2
        return original(self).with_options(options)
    ArrayDataAdapter.get_tf_dataset=dataset
    try:
        keras.utils.set_random_seed(1710)
        start=time.time()
        b=bounded.fit(x,y,validation_data=(vx,vy),epochs=20,batch_size=32,shuffle=True,verbose=0)
        bounded_time=time.time()-start
    finally:
        ArrayDataAdapter.get_tf_dataset=original
    difference=max(float(np.max(np.abs(w-v))) for w,v in zip(standard.get_weights(),bounded.get_weights()))
    for w,v in zip(standard.get_weights(),bounded.get_weights()):
        np.testing.assert_allclose(w,v,atol=1e-7,rtol=1e-6)
    for name in a.history:
        np.testing.assert_allclose(a.history[name],b.history[name],atol=1e-7,rtol=1e-6)
    np.testing.assert_allclose(standard(x).numpy(),bounded(x).numpy(),atol=1e-7,rtol=1e-6)
    report={'status':'passed','default_seconds':standard_time,'bounded_seconds':bounded_time,
        'max_weight_abs_difference':difference,'epochs':20,'rows':257,'batch_size':32,
        'validation_rows':35,'change':'Bound data-loader threads to2; unchanged batches/order and verified weights/losses/predictions.'}
    out=ROOT/'output/martian_step4_v1'
    (out/'threadpool_equivalence.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
