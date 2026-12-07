"""Map the latest eligible following-month forecast; no fitting or selection by score."""
from pathlib import Path
import os,json,hashlib,io,zipfile
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import numpy as np
import pandas as pd
import shapefile
from shapely.geometry import shape
from shapely.geometry.polygon import orient
from shapely.ops import transform
from pyproj import Transformer
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch,Patch
from matplotlib.colors import BoundaryNorm
from matplotlib.cm import ScalarMappable

def polygon_path(poly):
    vertices=[];codes=[]
    poly=orient(poly,sign=1)
    for ring in [poly.exterior,*poly.interiors]:
        coords=np.asarray(ring.coords);vertices.extend(coords)
        codes.extend([PlotPath.MOVETO]+[PlotPath.LINETO]*(len(coords)-2)+[PlotPath.CLOSEPOLY])
    return PlotPath(np.asarray(vertices),codes)

def main():
    dest=ROOT/'eviction-pressure';docs=dest/'docs';results=dest/'results'
    pred_path=ROOT/'output/martian_step4_v1/all_predictions.csv'
    exposure_path=ROOT/'output/denominator_alert_review_v1/renter_estimates_2021_2024.csv'
    geometry_path=ROOT/'data/county_replication_audit/tl_2020_09_tract.zip'
    data=pd.read_csv(pred_path,dtype={'GEOID':str})
    data=data[(data.sensitivity=='full_11_labor')&(data.paper_gap_months==3)&data.model.isin(['MARTIAN','trailing6'])]
    issue=max(data.origin);data=data[data.origin==issue].copy()
    first=data[data.model=='MARTIAN'].set_index('GEOID');baseline=data[data.model=='trailing6'].set_index('GEOID').reindex(first.index)
    np.testing.assert_array_equal(first.actual,baseline.actual)
    assert set(first.index)==set(baseline.index) and not first.index.duplicated().any()
    exposure=pd.read_csv(exposure_path,dtype={'GEOID':str});eligible=exposure[pd.to_datetime(exposure.public_release)<=pd.Timestamp(issue+'-01')]
    current=eligible.sort_values('public_release').groupby('GEOID').tail(1).set_index('GEOID')
    mapped=first[['origin','target_month','actual','predicted']].rename(columns={'predicted':'martian_cases'}).join(baseline.predicted.rename('baseline_cases')).join(current[['renter_households','renter_households_moe90','acs_period','public_release']])
    assert mapped[['renter_households','renter_households_moe90']].notna().all().all()
    positive=mapped.renter_households>0
    for col in ['actual','martian_cases','baseline_cases']:mapped[col+'_rate']=1000*mapped[col]/mapped.renter_households.where(positive)
    mapped['exposure_flag']=(mapped.renter_households<100)|(mapped.renter_households_moe90>.5*mapped.renter_households)
    mapped.to_csv(results/'county_map_values.csv')
    project=Transformer.from_crs('EPSG:4269','EPSG:26918',always_xy=True)
    geometries={}
    with zipfile.ZipFile(geometry_path) as archive:
        stem=next(name[:-4] for name in archive.namelist() if name.endswith('.shp'))
        reader=shapefile.Reader(**{ext:io.BytesIO(archive.read(stem+'.'+ext)) for ext in ['shp','shx','dbf']})
        for row in reader.iterShapeRecords():
            props=row.record.as_dict()
            if props['GEOID'].startswith('09009') and int(props['ALAND'])>0:geometries[props['GEOID']]=transform(project.transform,shape(row.shape.__geo_interface__))
    assert len(geometries)==198 and set(mapped.index).issubset(geometries)
    paths={g:[polygon_path(p) for p in ([geo] if geo.geom_type=='Polygon' else geo.geoms)] for g,geo in geometries.items()}
    bounds=np.array([g.bounds for g in geometries.values()]);xmin,ymin=bounds[:,:2].min(axis=0);xmax,ymax=bounds[:,2:].max(axis=0)
    bins=[0,1,2,4,6,10,20,40];cmap=plt.get_cmap('YlOrRd',len(bins)-1);norm=BoundaryNorm(bins,cmap.N,clip=True)
    fig,axes=plt.subplots(1,3,figsize=(15,7.1));fig.subplots_adjust(left=.025,right=.91,top=.80,bottom=.25,wspace=.045)
    month=pd.Timestamp(mapped.target_month.iloc[0]).strftime('%B %Y')
    fig.suptitle(f'New Haven County filing pressure | {month}',x=.035,y=.96,ha='left',fontsize=20,fontweight='bold',color='#16394a')
    fig.text(.035,.905,f'Retrospective following-month comparison | Issue date: {issue}-01 | Latest eligible primary issuance, chosen by date',fontsize=10.5,color='#435d68')
    fig.text(.035,.865,'Observed outcomes and forecasts shown on the same rate scale; seed 1710. Final replication checks pending.',fontsize=10.5,color='#435d68')
    for ax,col,title in zip(axes,['actual_rate','baseline_cases_rate','martian_cases_rate'],['Observed geocoded filings','Six-month average forecast','MARTIAN forecast']):
        for tract,parts in paths.items():
            known=tract in mapped.index and pd.notna(mapped.loc[tract,col])
            color=cmap(norm(mapped.loc[tract,col])) if known else '#dedede'
            hatch='///' if known and mapped.loc[tract,'exposure_flag'] else None
            for path in parts:ax.add_patch(PathPatch(path,facecolor=color,edgecolor='#888888',linewidth=.3,hatch=hatch))
        ax.set(xlim=(xmin-800,xmax+800),ylim=(ymin-800,ymax+800),aspect='equal');ax.set_axis_off();ax.set_title(title,fontsize=12,pad=12)
        for name,lon,lat in [('Waterbury',-73.0515,41.5582),('New Haven',-72.9279,41.3083)]:
            x,y=project.transform(lon,lat);ax.plot(x,y,'.',color='#183543',markersize=3);ax.annotate(name,(x,y),xytext=(3,3),textcoords='offset points',fontsize=7,color='#183543',bbox={'facecolor':'white','alpha':.8,'edgecolor':'none','pad':1})
    axes[0].annotate('N',xy=(.04,.95),xytext=(.04,.82),xycoords='axes fraction',ha='center',arrowprops={'arrowstyle':'->','color':'#16394a'},fontsize=10)
    sx=xmin+1000;sy=ymin+1000;axes[0].plot([sx,sx+10000],[sy,sy],color='#16394a',linewidth=2);axes[0].text(sx+5000,sy+600,'10 km',ha='center',fontsize=9)
    cax=fig.add_axes([.935,.33,.013,.36]);bar=fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=cax,boundaries=bins,ticks=bins,extend='max');bar.set_label('Cases per 1,000 renter households',fontsize=10);bar.ax.set_yticklabels(['0','1','2','4','6','10','20','40+'])
    shown=int(positive.sum());flagged=int((positive&mapped.exposure_flag).sum())
    fig.legend(handles=[Patch(facecolor='white',edgecolor='#888888',hatch='///',label=f'Renter estimate <100 or margin of error >50% of estimate ({flagged} mapped tracts)'),Patch(facecolor='#dedede',edgecolor='#888888',label=f'Unavailable model inputs or nonpositive exposure ({198-shown} tracts)')],loc='lower left',bbox_to_anchor=(.032,.13),frameon=False,fontsize=9)
    fig.text(.035,.108,f'{shown}/198 tracts mapped. Rates use ACS '+str(mapped.acs_period.iloc[0])+' renter estimates, published '+str(mapped.public_release.iloc[0])+'.',fontsize=9,color='#435d68')
    fig.text(.035,.075,'Hatching describes denominator uncertainty, not forecast uncertainty. Same scale across panels; top category includes all rates >=40.',fontsize=9,color='#435d68')
    fig.text(.035,.042,'Sources: saved Eviction Lab filings, Census ACS/TIGER and frozen model outputs. Cases are not households evicted. No live or causal claim.',fontsize=9,color='#435d68')
    fig.savefig(docs/'county_following_month_rates.png',dpi=180);plt.close(fig)
    manifest={'selection':'latest eligible primary following-month issue date, not chosen by model performance','origin':issue,'target_month':mapped.target_month.iloc[0],'mapped_tracts':shown,'candidate_tracts':198,'flagged_exposures':flagged,'reuses_frozen_case_forecasts':True,'denominator':'latest available archived ACS renter estimate released by issue date','sources':[{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [pred_path,exposure_path,geometry_path]],'map_values_sha256':hashlib.sha256((results/'county_map_values.csv').read_bytes()).hexdigest()}
    (results/'county_map_manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps({k:v for k,v in manifest.items() if k!='sources'},indent=2))

if __name__=='__main__':main()
