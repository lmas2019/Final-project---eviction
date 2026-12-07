"""Verify vectorized cache equality against the original accepted fold loader."""
import json
import numpy as np
import pandas as pd
from martian_network import ROOT, load_fold as original
from martian_fold_cache import load_fold as fast


def main():
    checks=[]
    for fold,gap,sensitivity in [('2025-05',1,'full_11_labor'),
                                  ('2026-02',3,'employment_only_10')]:
        a=original(fold,gap,sensitivity)
        b=fast(fold,gap,sensitivity)
        for split in a[0]:
            pd.testing.assert_frame_equal(a[0][split]['keys'],b[0][split]['keys'])
            for name in ['x','scaled_x']:
                for left,right in zip(a[0][split][name],b[0][split][name]):
                    np.testing.assert_array_equal(left,right)
            for name in ['y','scaled_y']:
                np.testing.assert_array_equal(a[0][split][name],b[0][split][name])
        assert [s.state() for s in a[1]]==[s.state() for s in b[1]]
        assert a[2].state()==b[2].state()
        checks.append({'fold':fold,'gap':gap,'sensitivity':sensitivity,
                       'all_arrays_and_keys_exactly_equal':True})
    out=ROOT/'output/martian_step4_v1'
    out.mkdir(parents=True,exist_ok=True)
    (out/'fold_cache_equivalence.json').write_text(json.dumps(checks,indent=2))
    print('Passed exact fold-array, key and scaler equality for both vintages.')


if __name__=='__main__':
    main()
