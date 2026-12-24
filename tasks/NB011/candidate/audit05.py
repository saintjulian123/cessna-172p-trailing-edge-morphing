from grid import *
from pressure05 import pressure
sys.path.insert(0,str(root/'src'))
from morphing.loading import limits
def audit():
    c,p,d,r,s=inputs()
    pressure(d)
    env=limits(root)
    n=root/'tasks/NB901/candidate'
    a=read(n/'integrated/analytic_install.csv')
    assert len(a)==18 and a.res.max()<1e-6 and (a.twist-a.tip_est_deg).abs().max()<1e-5
    for k,g in a.groupby('kind'):
        t=g.set_index('ap').sort_index()
        close(t.e,d.fixed if k=='fixed' else d.adaptive)
        close(t.kg,d.kg+t.dm)
        close(t.kg*t.cg,d.kg*d.cg_m+t.dm*2)
    t=a[a.kind=='adaptive'].sort_values('ap')
    close(np.array([env.margins('takeoff',r.kg,r.cg) for r in t.itertuples()],float),d[['headroom_kg','forward_m','aft_m']])
    y=a.pivot(index='ap',columns='kind',values='power')
    close(y.fixed,d.fixed_W)
    close(y.fixed-y.adaptive_zero,d.gross_W)
    close(y.adaptive-y.adaptive_zero,d.mass_cost_W)
    fit=read(n/'fit_equal.csv').query("status=='returned'")
    z=[]
    for m,g in fit.groupby('mesh'):
        u=g.pivot(index='elocal',columns='fitted',values='cd_xf')
        delta=u[True]-u[False]
        err=(delta-delta.loc[0]).abs().max()
        z.append(dict(mesh=m,paired_CD=err,limit=.00002,ratio=err/.00002,unit='section CD',eligibility='model uncertainty open'))
    save(pd.DataFrame(z),'fit_error')
    print(pd.DataFrame(z))
    assert (s.groupby('ap').size()==448).all()
    for k in ('stock_W','gross_W','joint_remaining_W'):
        assert s[k].notna().all()
    assert set(r.status)=={'requested only','conditional','overweight'}
    print('Matched twist, mass moments, envelope, field integration and balances passed')
if __name__=='__main__':audit()
