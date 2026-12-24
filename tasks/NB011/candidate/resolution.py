from grid import *
def evaluate(q,g):
    from report import figure,plt
    from IPython.display import display
    v=q[q.width==.0375]
    z=read('pooled.csv').merge(g,validate='1:1')
    assert len(z)==30
    z=z.merge(v.rename(columns={'e':'best','power':'direct_W'}),on=['state','best'],validate='m:1')
    z=z.merge(v[['state','e','power']].rename(columns={'e':'fixed','power':'fixed_W'}),on=['state','fixed'],validate='m:1')
    close(z.direct_W,z.free_W)
    close(z.fixed_W-z.direct_W,z.gain_W)
    z['mesh_resolution_W']=z.mesh_W.abs()
    z['required_U_below_W']=z.gain_W
    z['count_equivalent']=z.gain_W/z.W_per_count
    z['reversal']=z.gain_W*z.coarse_W<0
    z['combined_U_W']=np.nan
    z['scenario']='rigid refined '+z.group
    z['source']='NB011/solves + D019'
    z['hardware']='none / rigid'
    z['support']='requested only'
    z['comparator']='refit per experiment'
    z['basis']='rigid useful W fixed minus best tested'
    z['signed_W']=z.gain_W
    z['requested']=z.best
    z['uncertainty']='paired mesh only'
    z['feasibility']='unverified'
    z['state_mass_kg']=z.kg
    z['kg']=np.nan
    z['ap']=z.id.where(z.group=='anchors')
    rows=[]
    summary=[]
    for group,t in z.groupby('group'):
        primary=t[t.id<=5] if group=='anchors' else t
        common=None
        table=v[v.state.isin(primary.state)].pivot(index='state',columns='e',values='power')
        shared=table.loc[:,table.notna().all()]
        loss=shared.sub(primary.set_index('state').free_W,axis=0)
        assert len(shared.columns)>3
        f=primary.fixed.iloc[0]
        assert loss[f].max()-loss.max().min()<1e-5
        for r in t.itertuples():
            data=v[v.state==r.state].sort_values('e')
            ok=data.power<=r.free_W+r.mesh_resolution_W
            allowed=set(data[ok].e)
            if r.state in primary.state.values:common=allowed if common is None else common&allowed
            for _,part in data[ok].groupby((~ok).cumsum()):
                rows.append(dict(group=group,state=r.state,min_tested=part.e.min(),max_tested=part.e.max(),tested=str(list(part.e)),resolution_W=r.mesh_resolution_W,scope='mesh proxy, discrete points only'))
        summary.append(dict(group=group,n=len(primary),fixed=f,max_W=loss[f].max(),mean_W=loss[f].mean(),transfer_max_W=loss[-.005].max(),intersection=str(sorted(common)),combined='unresolved',common_trials=len(shared.columns),direct_recovery_W=(primary.set_index('state').free_W-table.min(axis=1)).max()))
    save(pd.DataFrame(rows),'intervals')
    save(pd.DataFrame(summary),'summary')
    save(z,'comparisons')
    display(pd.DataFrame(summary))
    display(z[['group','id','case','state_mass_kg','cg_m','best','fixed','gain_W','transfer_W','mesh_W']])
    fig,axes=plt.subplots(2,2,figsize=(10,6))
    for ax,(group,t) in zip(axes.flat,z.groupby('group')):
        key,label={'mass':('state_mass_kg','Mass (kg)'),'cg':('cg_m','CG aft of datum (m)'),'environment':('q_Pa','Dynamic pressure (Pa)'),'anchors':('id','Anchor number')}[group]
        ax.scatter(t[key],t.best*100,color='#006e71',s=32)
        ax.axhline(t.fixed.iloc[0]*100,color='#bc532f',ls='--')
        ax.set(xlabel=label,ylabel='Requested η (% chord)',title=group.capitalize())
    fig.suptitle('Direct rigid settings    •    dashed line shows common fixed fit')
    figure('schedules')
    h=read('baseline06.csv')
    h=h[~h.scenario.str.startswith('rigid refined')]
    h=pd.concat([h,z],ignore_index=True)
    save(h,'requested06')
    back=read('requested06.csv')
    assert not back.duplicated(['state','scenario']).any() and not back.release.any()
    close(back.signed_W,h.signed_W,0)

