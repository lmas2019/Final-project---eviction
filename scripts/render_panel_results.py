"""Render saved experiment results without refitting models."""
from pathlib import Path
import json
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

def render(out=None):
    out=out or ROOT/'output/panel_experiment_v2'
    em=pd.read_csv(out/'evaluation_metrics.csv').sort_values('MAE_rate')
    selected=json.loads((out/'validation_selection.json').read_text())
    monthly=pd.read_csv(out/'errors_by_month.csv')
    fig,axes=plt.subplots(1,2,figsize=(13,5),layout='constrained')
    labels=em.model.str.replace('history_structural_dynamic_state','all_groups').str.replace('history_structural_dynamic','structure_dynamics').str.replace('history_structural','structure')
    axes[0].barh(labels.iloc[::-1],em.MAE_rate.iloc[::-1],color='#286b81')
    axes[0].set(title='Exploratory evaluation: average rate error',xlabel='Cases per 1,000 estimated 2021 renters')
    for key,label in [('selected_baseline','Validation-selected baseline'),('selected_learned','Validation-selected regression')]:
        d=monthly[monthly.model.eq(selected[key])]
        axes[1].plot(pd.to_datetime(d.target_month),d.MAE_rate,marker='.',label=label)
    locator=mdates.AutoDateLocator(minticks=4,maxticks=6)
    axes[1].xaxis.set_major_locator(locator)
    axes[1].xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    axes[1].set(title='Same evaluation tracts and months',ylabel='MAE of filing rate',xlabel='Target month (gaps omitted)')
    axes[1].legend(fontsize=8)
    fig.savefig(out/'model_comparison.png',dpi=160)
    plt.close(fig)

if __name__=='__main__':
    render()
