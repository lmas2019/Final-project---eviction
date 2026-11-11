"""Build a local retrospective atlas from saved predictions; no model refit.

Static research figures: common bins, projected geometry, denominator-quality
flags, source dates and forecast origins. No network calls or publication.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
from matplotlib.cm import ScalarMappable
from matplotlib.patches import PathPatch, Patch
from matplotlib.path import Path as MplPath
import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
from shapely.geometry.polygon import orient

parser=argparse.ArgumentParser()
parser.add_argument('--experiment-directory',default='panel_experiment_v2')
parser.add_argument('--output-directory',default='map_atlas_v2')
args=parser.parse_args()
OUT=ROOT/'output'/args.output_directory
OUT.mkdir(parents=True,exist_ok=True)
selection=json.loads((ROOT/'output'/args.experiment_directory/'validation_selection.json').read_text())
source=ROOT/'output'/args.experiment_directory/'evaluation_predictions.csv'
pred=pd.read_csv(source,dtype={'GEOID':str})
names=[selection['selected_baseline'],selection['selected_learned']]
selected=pred[pred.model.isin(names)].copy()
assert selected.scenario.eq('primary').all()
assert not selected.duplicated(['GEOID','target_month','model']).any()
index=['GEOID','target_month']
reference=selected[selected.model.eq(names[0])].set_index(index)
other=selected[selected.model.eq(names[1])].set_index(index).reindex(reference.index)
for col in ['target_filings','target_rate_per1000_2021_renters','renter_households']:
    assert np.allclose(reference[col],other[col])
data=reference[['forecast_origin','target_filings','target_rate_per1000_2021_renters','renter_households','flag_high_denominator_uncertainty']].copy()
data['baseline_rate']=reference.prediction
data['regression_rate']=other.prediction
data['baseline_expected_cases']=data.baseline_rate*data.renter_households/1000
data['regression_expected_cases']=data.regression_rate*data.renter_households/1000
data['baseline_rate_error']=data.baseline_rate-data.target_rate_per1000_2021_renters
data['regression_rate_error']=data.regression_rate-data.target_rate_per1000_2021_renters
data=data.reset_index()
geo_source=ROOT/'output/data_access_audit/new_haven_tracts_2020.geojson'
geo=json.loads(geo_source.read_text())
assert geo['crs']['properties']['name']=='EPSG:4269'
project=Transformer.from_crs('EPSG:4269','EPSG:26918',always_xy=True)
geometries={f['properties']['GEOID']:transform(project.transform,shape(f['geometry'])) for f in geo['features']}
assert set(data.GEOID)==set(geometries) and len(geometries)==32
data['tract_label']=data.GEOID.str[5:9]+'.'+data.GEOID.str[9:]
data.to_csv(OUT/'mapped_tract_month_values.csv',index=False)

def polygon_path(poly):
    # Correct winding preserves holes with matplotlib's nonzero fill rule.
    poly=orient(poly,sign=1)
    vertices=[];codes=[]
    for ring in [poly.exterior,*poly.interiors]:
        xy=np.asarray(ring.coords)
        vertices.extend(xy)
        codes.extend([MplPath.MOVETO]+[MplPath.LINETO]*(len(xy)-2)+[MplPath.CLOSEPOLY])
    return MplPath(np.asarray(vertices),codes)

bounds=np.array([g.bounds for g in geometries.values()])
xmin,ymin=bounds[:,:2].min(axis=0)
xmax,ymax=bounds[:,2:].max(axis=0)
pad=300
bins=np.array([0,1,2,4,6,8,12,20,30],dtype=float)
cmap=plt.get_cmap('YlOrRd',len(bins)-1)
norm=BoundaryNorm(bins,cmap.N,clip=False)
paths={}
for tract,g in geometries.items():
    polygons=[g] if g.geom_type=='Polygon' else list(g.geoms)
    paths[tract]=[polygon_path(poly) for poly in polygons]

def draw(month,mode='rate'):
    d=data[data.target_month.eq(month)].set_index('GEOID')
    assert len(d)==32
    if mode=='rate':
        columns=['target_rate_per1000_2021_renters','baseline_rate','regression_rate']
        unit='Filing cases per 1,000 estimated 2021 renter households'
        suffix='rates'
    else:
        columns=['target_filings','baseline_expected_cases','regression_expected_cases']
        unit='Observed cases / predicted expected cases'
        suffix='counts'
    assert d[columns].notna().all().all()
    assert d[columns].ge(0).all().all() and d[columns].max().max()<bins[-1]
    fig,axes=plt.subplots(1,3,figsize=(15,7))
    fig.subplots_adjust(left=.025,right=.91,bottom=.22,top=.82,wspace=.04)
    title_date=pd.Timestamp(month).strftime('%B %Y')
    fig.suptitle(f'New Haven filing pressure | {title_date}',x=.035,y=.96,ha='left',fontsize=20,fontweight='bold',color='#16394a')
    fig.text(.035,.895,'RETROSPECTIVE COMPARISON  •  simulated forecast origin '+d.forecast_origin.iloc[0]+'  •  32 census tracts',fontsize=10,color='#435d68')
    titles=['Observed geocoded filings','Six-month average forecast','Linear regression forecast']
    for ax,col,title in zip(axes,columns,titles):
        for tract,partpaths in paths.items():
            value=float(d.loc[tract,col])
            uncertain=bool(d.loc[tract,'flag_high_denominator_uncertainty'])
            for path in partpaths:
                ax.add_patch(PathPatch(path,facecolor=cmap(norm(value)),edgecolor='#777777',linewidth=.45,
                                       hatch='///' if uncertain else None))
        ax.set(xlim=(xmin-pad,xmax+pad),ylim=(ymin-pad,ymax+pad),aspect='equal')
        ax.set_axis_off()
        ax.set_title(title,fontsize=12,pad=12)
        if mode=='rate':
            text=f"Area-average rate: {d[col].mean():.2f}"
        else:
            text=f"Sum across mapped tracts: {d[col].sum():.1f}"
        ax.text(.5,-.045,text,transform=ax.transAxes,ha='center',fontsize=10)
    # Projected scale bar and north arrow, without external basemap tiles.
    ax=axes[0]
    sx=xmin+300; sy=ymin+300
    ax.plot([sx,sx+2000],[sy,sy],color='#16394a',linewidth=2)
    ax.text(sx+1000,sy+100,'2 km',ha='center',fontsize=9,color='#16394a')
    ax.annotate('N',xy=(.08,.94),xytext=(.08,.82),xycoords='axes fraction',ha='center',
                arrowprops={'arrowstyle':'->','color':'#16394a'},fontsize=10)
    cax=fig.add_axes([.935,.30,.014,.43])
    cb=fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=cax,ticks=bins,spacing='uniform')
    cb.ax.tick_params(labelsize=9)
    cb.set_label('Rate' if mode=='rate' else 'Cases',fontsize=10)
    fig.text(.035,.155,unit+'  |  Identical color bins across panels and months',fontsize=11,fontweight='bold')
    fig.legend(handles=[Patch(facecolor='white',edgecolor='#777777',hatch='///',label='Renter-estimate margin of error >30% (3 tracts)')],
               loc='lower left',bbox_to_anchor=(.025,.078),frameon=False,fontsize=9)
    fig.text(.035,.062,'Sources: Eviction Lab geocoded tract filings; ACS 2017–2021; saved rolling evaluation. Boundaries: Census 2020, NAD83 / UTM 18N.',fontsize=8,color='#435d68')
    fig.text(.035,.035,'Case filings are not completed evictions or household probabilities. Coverage gaps and revised data remain; publication lags are assumed. Not live triage.',fontsize=8,color='#435d68')
    path=OUT/f'{month}_{suffix}.png'
    fig.savefig(path,dpi=160,facecolor='white')
    if month==data.target_month.max():
        fig.savefig(OUT/f'latest_comparison_{suffix}.svg',facecolor='white')
    plt.close(fig)
    return path.name

atlas=[]
for month,g in data.groupby('target_month',sort=True):
    filename=draw(month)
    atlas.append({'month':month,'rate_map':filename,'observed_mapped_cases':float(g.target_filings.sum()),
                  'baseline_expected_cases':float(g.baseline_expected_cases.sum()),
                  'regression_expected_cases':float(g.regression_expected_cases.sum()),
                  'baseline_MAE_rate':float(g.baseline_rate_error.abs().mean()),
                  'regression_MAE_rate':float(g.regression_rate_error.abs().mean())})
latest=data.target_month.max()
counts_name=draw(latest,'count')
pd.DataFrame(atlas).to_csv(OUT/'monthly_map_summary.csv',index=False)
manifest={'status':'Local static retrospective atlas; no live forecast or publishing',
          'experiment_directory':args.experiment_directory,
          'months':len(atlas),'tracts':len(geometries),'mapped_rows':len(data),
          'excluded_evaluation_months':['2026-01','2026-04'],
          'latest_month':latest,'count_map':counts_name,'rate_bins':bins.tolist(),
          'CRS':'EPSG:26918 from EPSG:4269','models':names,
          'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,geo_source]},
          'note':'Same three denominator-uncertainty tracts hatched in all panels. All outcomes/predictions from saved evaluation; no refit.'}
(OUT/'atlas_manifest.json').write_text(json.dumps(manifest,indent=2))
links='\n'.join(f"- [{r['month']}]({r['rate_map']})" for r in atlas)
(OUT/'ATLAS.md').write_text(f'''# New Haven retrospective filing-pressure atlas

Latest evaluated month: **{latest}**. Compare observed geocoded filing rates, a six-month average forecast, and the validation-selected linear regression. These are historical predictions, not live risk estimates.

## Start here

- [Latest rate comparison]({latest}_rates.png)
- [Latest case-count comparison]({counts_name})
- [All tract-month values](mapped_tract_month_values.csv)
- [Monthly aggregate summaries](monthly_map_summary.csv)

The same color bins are used across all {len(atlas)} months. Hatching marks three tracts with relatively uncertain renter denominators; it is not a prediction interval. Rates use frozen ACS 2017-2021 renter estimates. Count forecasts are expected case counts and may be fractional. No streets, tenant addresses, or service-capacity estimates are plotted. This atlas uses the timing-corrected v2 evaluation beginning March 2025. It shows uncalibrated predictions; exploratory bias corrections are documented separately in ../../BIAS_CORRECTION_RESULTS.md.

January and April 2026 are absent because common model inputs were missing. They were not filled or predicted retrospectively for this atlas. Refer to ../../MODEL_PANEL_NOTES.md, ../../PANEL_MODEL_RESULTS.md, and ../../LIVE_UPDATE_ASSESSMENT.md for timing, evaluation and live-use limitations. Do not infer individual eviction probabilities or allocate support automatically from this atlas.

## Monthly rate comparisons

{links}

## Reproduce

Run `.venv/Scripts/python.exe scripts/build_map_atlas.py` from the project root. Projected official 2020 geometry and saved evaluation outputs are used; this command makes no network requests and does not refit models. Original data and previous results remain unchanged.
''',encoding='utf-8')
print(json.dumps(manifest,indent=2))
