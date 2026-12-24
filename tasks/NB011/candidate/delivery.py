from grid import *
from IPython.display import display
def deliver():
    from audit05 import audit
    audit()
    c,p,d,r,s=inputs()
    geo=read('geometry_checks.csv')
    assert geo.verdict.eq('PASS').all()
    hashes=geo.drop_duplicates('e').set_index('e').shape_hash
    m=read('refined_modes.csv')
    assert len(m)==144 and not m.duplicated(['ap','e','model','I_factor','law']).any()
    display(m.groupby('model')[['static_screen','modal_screen','short','phugoid','fit_camber_over_c']].agg(['min','max']))
    b=read('bias.csv')
    assert len(b)==12
    w=b[b.role=='adaptive'].set_index('ap').copy()
    w['fixed_W']=b[b.role=='fixed'].set_index('ap').power
    w['fixed']=w.rest
    w['achieved']=w.target.where(w.status=='conditional inverse equilibrium')
    w['installed_W']=w.power.where(w.achieved.notna())
    w['signed_W']=w.fixed_W-w.installed_W
    w['state']=d.state
    w['scenario']='biased rest inverse equilibrium'
    w['hardware']='zero net mass limiting case, 100000 J/eta² actuator, NB010 beam'
    w['source']='NB011/bias'
    w['support']=w.status
    w.loc[w.status=='unresolved','reason']='P10 and P12 above 1 percent'
    w['power']=w.installed_W
    w['comparator']='elastic refined fixed'
    w['basis']='useful W fixed minus alternative'
    w['uncertainty']='path, ratings and zero mass credit unresolved'
    w['feasibility']='unverified'
    w['kg']=0.
    w['requested']=w.get('command',np.nan)
    save(w.reset_index(),'inverse')
    display(w[['state','rest','requested','achieved','signed_W','status']])
    h=read('requested06.csv')
    z=read('sets.csv')
    x=c.pivot(index='ap',columns='e',values='useful_W')
    import ast
    rows=[]
    for key in ['worst','mean_W','relative']:
        for a in z[z[key+'_tie']].itertuples():
            es=list(ast.literal_eval(a.settings))
            for i in x.index:
                e=x.loc[i,es].idxmin()
                rows.append(dict(ap=i,state=d.loc[i,'state'],scenario=f'{key} K{a.k} {a.settings}',source='NB009/handoff04 + NB011/sets',fixed=p.loc[i,'fixed'],requested=e,requested_W=x.loc[i,e],basis='rigid useful W fixed minus alternative',hardware='none / rigid',support='requested only',comparator='NB901 sampled rigid fixed',signed_W=x.loc[i,p.loc[i,'fixed']]-x.loc[i,e],uncertainty='combined unresolved',feasibility='unverified',pressure_accepted=False,release=False))
    h=pd.concat([h,w.reset_index(),pd.DataFrame(rows)],ignore_index=True)
    h['contract']='C70-analytic-v1'
    h['achieved_shape_hash']=h.achieved.map(hashes)
    h['command_eta']=h.requested.fillna(h.adaptive)
    h['net_added_kg']=h.kg
    h['fixed_shape_hash']=h.fixed.map(hashes)
    h['requested_shape_hash']=h.requested.map(hashes)
    h['case']=h.state.str.split('/').str[0]
    assert h.fixed_shape_hash.notna().all()
    assert not h.duplicated(['state','scenario']).any() and not h.release.any() and not h.pressure_accepted.any()
    assert len(h)==2838 and h.signed_W.lt(0).any()
    from failures import failures
    failures()
    save(h,'handoff06')
    check=read('handoff06.csv')
    close(check.signed_W,h.signed_W,0)
    assert check[['state','scenario']].equals(h[['state','scenario']])
    print('Candidate records',len(check),'SHA-256',digest(here/'handoff06.csv'))
    print('No release. Missing achieved fields cannot enter an installed comparison.')
if __name__=='__main__':deliver()
