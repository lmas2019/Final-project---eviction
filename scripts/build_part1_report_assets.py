"""Publish small frozen report summaries and render figures; no training."""
from pathlib import Path
import hashlib,json,os,shutil
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

def main():
    dest=ROOT/'eviction-pressure';docs=dest/'docs';results=dest/'results'
    docs.mkdir(parents=True,exist_ok=True);results.mkdir(exist_ok=True)
    mapping={
        'output/martian_step4_v1/summary_metrics.csv':'results/model_summary.csv',
        'output/martian_step4_v1/independent_verification.json':'results/step4_checks.json',
        'output/denominator_alert_review_v1/checks.json':'results/denominator_checks.json',
        'output/denominator_alert_review_v1/independent_checks.json':'results/denominator_independent_checks.json',
        'output/denominator_alert_review_v1/capture_tradeoff.png':'docs/capture_tradeoff.png',
        'output/map_atlas_v2/2026-09_rates.png':'docs/city_rate_map_example.png'}
    manifest=[]
    for source,target in mapping.items():
        path=ROOT/source;copy=dest/target
        if path.exists():shutil.copyfile(path,copy)
        if copy.exists():manifest.append({'source':source,'report_copy':target,'sha256':hashlib.sha256(copy.read_bytes()).hexdigest()})
    if manifest:(results/'asset_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    d=pd.read_csv(results/'model_summary.csv')
    focus=d[(d.sensitivity=='full_11_labor')&(d.paper_gap_months==3)].sort_values('author_mean_fold_rmse')
    assert len(focus)==10 and focus.rows.eq(1725).all()
    labels={'trailing6':'Six-month average','MARTIAN':'MARTIAN','hist_gradient_boosting':'Gradient boosting','random_forest':'Random forest','single_LSTM':'Single LSTM','ridge':'Ridge','flat_MLP':'Flat neural network','trailing3':'Three-month average','latest':'Last observation','seasonal':'Previous-year month'}
    fig,axes=plt.subplots(1,2,figsize=(11,5.8),sharey=True)
    for ax,column,title in zip(axes,['author_mean_fold_rmse','mae'],['Mean-fold RMSE','Mean absolute error']):
        ax.barh(range(len(focus)),focus[column],color=['#b85837' if x=='MARTIAN' else '#2e7276' if x=='trailing6' else '#9cabb9' for x in focus.model],height=.65)
        ax.set_yticks(range(len(focus)),[labels[x] for x in focus.model]);ax.set_title(title,loc='left',fontsize=12,fontweight='bold')
        ax.set_xlim(0,float(focus[column].max())*1.17);ax.set_xlabel('Filings per tract/month (lower is better)');ax.spines[['top','right']].set_visible(False)
        for i,v in enumerate(focus[column]):ax.text(v+.025,i,f'{v:.3f}',va='center',fontsize=9)
    axes[0].invert_yaxis();fig.suptitle('Following-month filing pressure: simple history remains competitive',fontsize=14,fontweight='bold',y=.98)
    fig.text(.02,.015,'Primary county comparison | Seed 1710 | Nine issue months | 1,725 examples per method | Retrospective; final checks pending',fontsize=9)
    fig.tight_layout(rect=[0,.045,1,.95]);fig.savefig(docs/'model_comparison.png',dpi=180);fig.savefig(docs/'model_comparison.svg');plt.close(fig)
    svg=docs/'model_comparison.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8')
    report=dest/'REPORT.md'
    if report.exists():
        table=['| Method | Mean-fold RMSE | Pooled RMSE | MAE |','|---|---:|---:|---:|']
        for row in focus.itertuples():table.append(f'| {labels[row.model]} | {row.author_mean_fold_rmse:.3f} | {row.rmse:.3f} | {row.mae:.3f} |')
        text=report.read_text(encoding='utf-8').replace('<!-- MODEL_TABLE -->','\n'.join(table));report.write_text(text,encoding='utf-8')
    print('Report assets built from saved summaries; no models fitted.')

if __name__=='__main__':main()
