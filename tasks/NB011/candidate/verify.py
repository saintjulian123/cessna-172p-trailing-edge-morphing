from installed import *
import csv, ast
def supported(costs,settings):
    rows=[[r[e] for e in settings if e in r and np.isfinite(r[e])] for r in costs]
    if not all(rows):raise ValueError('uncovered state')
    return [min(row) for row in rows]
def interpolate(xs,ys,x):
    if not min(xs)<=x<=max(xs):raise ValueError('outside support')
    y=np.interp(x,xs,ys)
    if not np.isfinite(y):raise ValueError('failed cell')
    return y
def verify():
    from unittest import TestCase
    test=TestCase()
    x=grid()
    records=list(csv.DictReader(open(root/'tasks/NB010/candidate/handoff05.csv')))
    raw=[{float(r['requested']):float(r['requested_W']) for r in records if int(r['ap'])==i} for i in range(1,6)]
    data=read('sets.csv')
    assert len(data)==175
    for k in range(1,4):
        choices=[]
        for mask in range(1024):
            if mask.bit_count()!=k:continue
            settings=tuple(e for j,e in enumerate(sorted(raw[0])) if mask>>j&1)
            a=supported(raw,settings)
            loss=[p-min(r.values()) for p,r in zip(a,raw)]
            choices.append((max(loss),settings))
        selected=data[(data.k==k)&data.worst_tie].iloc[0]
        assert min(choices)==(selected.worst,ast.literal_eval(selected.settings))
        assert len(choices)==sum(data.k==k)
    assert supported([{0:0}, {1:1}],[0,1])==[0,1]
    for v in [{},{1:np.nan},{1:np.inf}]:
        with test.assertRaises(ValueError):supported([{1:0},v],[1])
    for e in (-1,.5,1,1.5,3):
        with test.assertRaises(ValueError):interpolate([0,1,2],[0,np.nan,1],e)
    for bad in (pd.concat([x,x]),x.mask(x==x.min().min())):
        with test.assertRaises(AssertionError):scores(bad)
    ties=scores(pd.DataFrame([[1.,1.,1.]],columns=[-1,0,1]))
    assert ties.worst_tie.all() and ties.worst_capture.isna().all() and ties.AP0.iloc[0]==-1
    c,p,d,r,s=inputs()
    assert (p.loc[p.fixed==p.best,'adaptive_W']==0).all()
    a=c[c.modal_checked]
    close(a.SM,-a.c_ref_m*a.Cma/(a.MAC_m*a.CLa))
    assert len(read('anchors.csv'))==6
    print('Independent exhaustive masks, ties, identity, missing, infeasible, duplicate, interpolation and extrapolation tests passed.')
    print(data[data.relative_tie][['k','settings','relative']].head())
    return install()
if __name__=='__main__': print(verify())
