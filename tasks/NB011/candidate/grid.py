from pathlib import Path
import sys, hashlib, json, itertools, platform
here=Path(__file__).resolve().parent
root=here.parents[2]
import pandas as pd, numpy as np
def read(p): return pd.read_csv(p,float_precision='round_trip')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def close(x,y,t=1e-6): np.testing.assert_allclose(x,y,rtol=0,atol=t)
def save(x,name): x.to_csv(here/(name+'.csv'),index=False,lineterminator='\r\n')
def inputs():
    hashes=json.loads((root/'tasks/NB901/candidate/integrated/handoff_hashes.json').read_text())
    actual={k:digest(root/k.replace(chr(92),"/")) for k in hashes}
    assert len(actual)==8 and actual==hashes,[(k,v) for k,v in actual.items() if hashes[k]!=v]
    (here/'audit.json').write_text(json.dumps([str(root),platform.platform(),sys.version,pd.__version__,np.__version__,actual,digest(here/'protocol.md')],indent=2))
    a,b,alias,c,p,d,r,s=map(read,(root / k.replace(chr(92), "/") for k in hashes))
    for f,n in zip([a,b,alias,c,p,d,r,s],[6,60,60,60,6,6,60,2688]):
        assert len(f)==n and f.contract.eq('C70-analytic-v1').all() and not f.release.any()
    assert alias.equals(c) and c.direct.all() and c.modal_checked.sum()==15
    assert not r.pressure_accepted.any() and r.achieved.count()==4 and sorted(r.status.value_counts())==[2,4,54]
    assert len(a.merge(b,on=list(a),validate='1:m'))==len(b.merge(c,on=list(b),validate='1:1'))==60
    assert len(c.merge(r.rename(columns={'requested':'e','requested_W':'useful_W'}),on=['ap','state','shape_hash','e','useful_W','modal_checked'],validate='1:1'))==60
    close(c.stroke_m,c.e*1.6256)
    close(c.drag_N*c.TAS_ms,c.useful_W)
    close(c.CL*c.S_m2*c.q_Pa,c.weight_N)
    assert c.width.eq(.0375).all() and c.res.max()<1e-6 and c.useful_W.gt(0).all()
    return c,p.set_index('ap'),d.set_index('ap'),r,s
def scores(x):
    assert x.index.is_unique and x.columns.is_unique and np.isfinite(x).all().all()
    m=x.min(axis=1)
    assert (m>0).all()
    rows=[]
    for k in range(1,4):
        for settings in itertools.combinations(x.columns,k):
            v=x[list(settings)]
            loss=v.min(axis=1)-m
            rows.append(dict(k=k,settings=str(settings),worst=loss.max(),mean_W=loss.mean(),relative=(loss/m).max(),**{f'AP{i}':e for i,e in v.idxmin(axis=1).items()}))
    out=pd.DataFrame(rows)
    for key in ['worst','mean_W','relative']:
        z=out.groupby('k')[key].transform('min')
        out[key+'_tie']=out[key]==z
        out[key+'_capture']=1-out[key]/z.iloc[0] if z.iloc[0]>1e-9 else np.nan
        assert (out.groupby('k')[key].min().diff().dropna()<=0).all()
    return out
def grid():
    c,p,d,r,s=inputs()
    x=c.pivot(index='ap',columns='e',values='useful_W')
    close(x.columns,[-.02,-.0175,-.015,-.01,-.0075,-.005,-.0025,0,.01,.02],0)
    z=scores(x.loc[:5])
    best=z[z.worst_tie].drop_duplicates('k')
    print(best.to_string(index=False))
    close(best.worst,[14.158249,13.507821,0])
    close(best.mean_W,[5.945188,2.701564,0])
    f=best.iloc[0].AP1
    gain=x[f]-x.min(axis=1)
    close(gain,p.adaptive_W)
    close(x[0]-x[f],p.stock_fixed_W)
    close(gain-p.same_pair_75_W,p.paired_change_W)
    rows=[]
    for i in x.index:
        train=x.loc[:5].drop(i,errors='ignore')
        e=train.sub(train.min(axis=1),axis=0).max().idxmin()
        assert e==f
        rows.append(dict(ap=i,stock=x.loc[i,0],fixed=x.loc[i,f],free=x.loc[i].min(),eta=x.loc[i].idxmin(),excluded_fit=e,test_W=x.loc[i,e]-x.loc[i].min()))
    save(pd.DataFrame(rows).merge(p.reset_index().rename(columns={'fixed':'fixed_eta'}),on='ap',validate='1:1'),'anchors')
    save(z,'sets')
    return x
if __name__=='__main__': grid()
