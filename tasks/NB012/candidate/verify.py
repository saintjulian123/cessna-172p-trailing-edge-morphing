"""Builder checks only. Synthetic fixtures except candidate balance rows."""
from model import budget,loading,read,save,scenarios,base,np,math,nan,sign
def delta_eta(J,ct,cp,dt,dp):
    return J*(2*ct-J*dt)/(3*cp-J*dp)
def variance(f,a,r):
    return f*f+a*a-2*r*f*a
def run():
    rows=[]
    def check(method,x,y,unit='W',tol=1e-9):
        err=abs(float(x)-float(y))
        rows.append(dict(method=method,observed=float(x),expected=float(y),units=unit,error=err,tolerance=tol,
            accepted=err<=tol,reviewer='NB012 builder',cause='within roundoff' if err<=tol else 'investigate discrepancy',
            rationale='finite difference truncation' if tol>1e-9 else 'absolute floating point guard' if tol else 'exact logic'))
    b=lambda **kw:budget(12,3,100,**kw)
    check('identical',budget(0,1,100)['Ruse'],0)
    check('unit conversion',b(p=1,g=1,continuous=3,other=1)['Bshaft'],8)
    check('no bus',b()['Bshaft'],16)
    check('tracking once',b(tracking=2)['Ruse'],10)
    check('deficit',b(continuous=10)['max_motion'],-1.2)
    check('zero event',b()['min_s'],0,'s')
    check('zero event deficit',math.isinf(b(continuous=10)['min_s']),1,'bool',0)
    for power in [8.8,9]:
        check('no finite repayment',math.isinf(b(continuous=power,E=1)['min_s']),1,'bool',0)
    check('no slope',np.isnan(budget(10,0,20)['max_kg']),1,'bool',0)
    check('zero mass and moment',loading(900,1.1,0,0)['cg'],1.1,'m')
    check('equal mass unequal moment',loading(900,1.1,0,2)['cg'],1.1+2/900,'m')
    check('removed mass and moment',loading(900,1.1,3-2,3*2-2)['cg'],994/901,'m')
    check('forward rejected',loading(900,.8,0,0)['load_ok'],0,'bool',0)
    check('aft rejected',loading(900,1.3,0,0)['load_ok'],0,'bool',0)
    for kw in [dict(p=0),dict(g=-1),dict(rate=-2),dict(E=-1)]:
        try: b(**kw)
        except ValueError: passed=True
        else: passed=False
        check('reject '+str(kw),passed,True,'bool',0)
    for key,slope in [('m',-3),('d',-100),('continuous',-.75/.55)]:
        check('gradient '+key,(b(**{key:.01})['Ruse']-12)/.01,slope,'W per input')
    check('common offset',(50000+20)-(49998+20),2)
    check('covariance independent matrix',variance(3,4,.5),np.array([1,-1])@np.array([[9,6],[6,16]])@[1,-1],'W²')
    check('correlated cancellation',variance(5,5,1),0,'W²')
    J=.73
    P=lambda n:n**3*(.08-.02*J/n)
    U=lambda n:J*n*n*(.07-.03*J/n)
    h=1e-5
    check('fixed V central derivative',(U(1+h)-U(1-h))/(P(1+h)-P(1-h)),delta_eta(J,.07-.03*J,.08-.02*J,-.03,-.02),'ratio',1e-8)
    check('constant mean efficiency',delta_eta(J,.6/J,1,-.6/J**2,0),.6,'ratio')
    check('J per hour to W',b(E=10,rate=4)['motion']*3600,40,'J')
    check('dwell',b(E=88)['min_s'],10,'s')
    for x in read('drive.csv').itertuples():
        if x.nominal_ratio and x.link==.8 and x.share==1 and x.extra_N==0:
            from model import v
            check(f'virtual work {x.design} AP{x.ap}',x.N*x.ideal_N*x.stroke_m,abs(v.at[x.ap,'Qact']*(v.at[x.ap,'target']-v.at[x.ap,'rest'])),'J')
    for z in scenarios():
        if z['design']=='C5' or not np.isfinite(z['Ruse']): continue
        name=z['design']+' AP'+str(z['ap'])
        B,K,W=base(z['ap'])
        m,d,bus=z['dm'],z['counts'],z['Pbus']
        def direct(x,y,t): return (B-K*x-W*y)/.75-t/.55
        check(name+' shaft conservation',direct(m,d,bus),z['Bshaft'])
        for field,unit,f in [('max_kg','kg',lambda x:direct(x,d,bus)),
                             ('max_count','count',lambda x:direct(m,x,bus)),
                             ('max_continuous','W',lambda x:direct(m,d,x+z['motion'])),
                             ('max_J','J',lambda x:direct(m,d,z['continuous']+x*z['rate']/3600))]:
            if field=='max_J' and not z['rate']: continue
            lo,hi=-1e8,1e8
            for _ in range(100):
                mid=(lo+hi)/2
                if f(mid)>0: lo=mid
                else: hi=mid
            check(name+' bisection '+field,mid,z[field],unit,1e-8 if unit=='J' else 1e-9)
    from model import a
    for j,row in a.iterrows():
        check('one count AP'+str(j),row.W_per_count,row.q_Pa*row.TAS_ms*174*.3048**2/10000)
    for hours,group in read('fuel.csv').groupby('h'):
        g=group[group.design=='C2']
        start,end=g.iloc[0],g.iloc[-1]
        burned=(3.3+7*hours)*6*.45359237
        check('fuel mass '+str(hours),start.kg-end.kg,burned,'kg')
        check('fuel moment '+str(hours),start.cg*start.kg-end.cg*end.kg,burned*1.2192,'kg m')
    log=save('verification',rows)
    assert log.accepted.all(),log[~log.accepted]
    return log.groupby('units').error.agg(['size','max'])
if __name__=='__main__': print(run())
