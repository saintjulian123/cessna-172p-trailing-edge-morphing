from grid import *
from scipy.integrate import simpson
def pressure(d):
    n=root/'tasks/NB901/candidate'
    records=[]
    for i in range(1,5):
        integrals=[]
        for fine in [False,True]:
            f=n/'reconcile04'/('analytic_chord.csv' if fine else 'analytic.csv') if i==1 else n/'integrated'/f"{'chord' if fine else 'loaded'}{i}.csv"
            v=read(f).iloc[-1]
            path=n/'reconcile04'/(v.field+'.csv')
            z=read(path).sort_values('ws')
            close(z.ws,np.arange(26,98.01,1.5))
            close(z.e,d.loc[i,'achieved'],1e-10)
            assert z.ap.eq(i).all() and z.status.eq('returned').all() and z.Tid.eq('T1').all()
            def integral(step):return 2*simpson(z.Qprime.values[::step],x=z.ws.values[::step]*.0254)
            Q=integral(1)
            close(Q,v.Q)
            integrals.append(Q)
            records.append(dict(ap=i,path=str(path.relative_to(root)),sha256=digest(path),mesh=v.mesh,Q=Q,P11=abs(integral(2)/Q-1),P12=z.strip_err.abs().max(),cl_error=z.cl_err.abs().max(),cm_error=z.cm_err.abs().max(),virtual=v.work))
        close(integrals[0],d.loc[i,'Qair'])
        close(abs(integrals[1]/integrals[0]-1),d.loc[i,'P10'])
    z=pd.DataFrame(records)
    for k in ['P11','P12','cl_error','cm_error','virtual']:close(z.groupby('ap')[k].max(),d.loc[:4,k])
    save(z,'pressure')
if __name__=='__main__':pressure(inputs()[2])
