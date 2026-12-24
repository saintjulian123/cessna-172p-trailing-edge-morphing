from grid import *
from scipy.integrate import simpson
def validate():
    b=read('bias.csv')
    checks=[]
    for r in b.query("role=='adaptive'").itertuples():
        if r.status!='conditional inverse equilibrium':continue
        for name in [r.field160,r.field240]:
            path=here/'fields'/(name+'.csv')
            u=read(path).sort_values('ws')
            close(u.ws,np.arange(26,98.01,1.5))
            assert u.status.eq('returned').all() and u.ap.eq(r.ap).all()
            close(u.e,r.target)
            Q=2*simpson(u.Qprime,x=u.ws*.0254)
            if u.mesh.iloc[0]==160:close(Q,r.Qair)
            else:close(abs(Q/r.Qair-1),r.P10)
            assert u.cl_err.abs().max()<=.002 and u.cm_err.abs().max()<=.001
            checks.append(dict(ap=r.ap,path=path.name,sha256=digest(path),Q=Q,cl=u.cl_err.abs().max(),cm=u.cm_err.abs().max()))
        close(1e5*(r.command-r.target),r.Qact)
        assert r.norm<=1e-6 and max(r.P10,r.P11,r.P12)<=.01 and abs(r.dt)<=1e-5 and r.res<=1e-6
    save(pd.DataFrame(checks),'inverse_fields')
    q=read('solves.csv')
    w=read('withheld.csv')
    assert len(w)==12
    for s in w.state.unique():
        es=set(q[(q.state==s)&(q.width==.0375)].e)
        assert set(np.arange(-20,6)/2000)<=es
    z=read('pooled.csv')
    assert len(z)==30 and z.gain_W.min()>=0
    for g,v in z.groupby('group'):
        fit=v.iloc[:5] if g=='anchors' else v
        power={s:dict(zip(y.e,y.power)) for s,y in q[q.width==.0375].groupby('state') if s in set(fit.state)}
        shared=set.intersection(*(set(y) for y in power.values()))
        loss=lambda e:max(y[e]-min(y.values()) for y in power.values())
        close(min(map(loss,shared)),fit.gain_W.max(),1e-8)
        for r in fit.itertuples():close(min(power[r.state].values()),r.free_W,1e-8)
    print('Independent common-setting and state-minimum recovery passed on all direct trials.')
    print('Largest withheld linear error (W)',w.error_W.abs().max())
    print('Same-pair sign changes',len(z[z.coarse_W*z.gain_W<0]))
    print('Common-support mesh scenarios only. Combined uncertainty unavailable.')
def manifest():
    import scipy,matplotlib,nbformat
    files=[p for p in here.iterdir() if p.suffix in ['.csv','.py','.md','.ipynb','.pdf','.png']]
    files+=list((root/'tasks/NB006-loading/results').glob('*.csv'))
    files += list((root/'notebooks').glob('*.ipynb'))
    record=dict(python=sys.version,scipy=scipy.__version__,matplotlib=matplotlib.__version__,pandas=pd.__version__,numpy=np.__version__,nbformat=nbformat.__version__,upstream=json.loads((here/'audit.json').read_text()),sha256={str(f.relative_to(root)):digest(f) for f in files})
    (here/'manifest.json').write_text(json.dumps(record,indent=2))
    (here/'handoff06.sha256').write_text(digest(here/'handoff06.csv')+'  handoff06.csv\n')
